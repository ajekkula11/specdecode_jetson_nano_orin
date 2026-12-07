#!/usr/bin/env python3
"""Step 6: load-aware speculation switch (standard library only).

A small HTTP proxy in front of llama-server. Clients talk to the proxy
(port 8081); the proxy runs llama-server itself on port 8080 and forwards
requests to it. Once a second it counts active requests (running plus
waiting). If the count stays on the other side of the threshold for
--hold-s seconds, it switches modes:
  active <= threshold -> draft-model speculation
  active >  threshold -> plain decoding (no speculation)

The pinned llama.cpp cannot change speculation per request, so a switch
means: stop admitting new requests, let running ones finish, stop the
server, drop the page cache, start the server in the other mode, and
let the waiting requests through. Every switch is logged.

Usage (on the Jetson, from the repo root):
  python3 bench/switch_proxy.py --threshold 4 --log results/raw/switch-events.csv
"""
import argparse
import csv
import http.client
import os
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOME = os.path.expanduser("~")
LLAMA = os.environ.get("LLAMA", f"{HOME}/llama.cpp/build/bin/llama-server")
MODELS = os.environ.get("MODELS", f"{HOME}/models")
TARGET = f"{MODELS}/Qwen_Qwen3-4B-Q4_K_M.gguf"
DRAFT = f"{MODELS}/Qwen_Qwen3-0.6B-Q4_K_M.gguf"
BACKEND_PORT = 8080

# Same settings as bench/run_sweep.sh, so results are comparable.
COMMON = ["-m", TARGET, "-ngl", "99", "-np", "8", "-c", "8192", "-fa", "on",
          "-ctk", "q8_0", "-ctv", "q8_0", "-lm", "dio", "-cram", "0",
          "--port", str(BACKEND_PORT)]
MODE_ARGS = {
    "none": [],
    "draft": ["-md", DRAFT, "-ngld", "99", "-ctkd", "q8_0", "-ctvd", "q8_0",
              "--spec-type", "draft-simple"],
}


class Switch:
    def __init__(self, threshold, hold_s, log_path, server_log):
        self.threshold = threshold
        self.hold_s = hold_s
        self.log_path = log_path
        self.server_log = server_log
        self.cv = threading.Condition()
        self.running = 0      # requests being served by the backend
        self.waiting = 0      # requests waiting at the gate
        self.gate_open = False
        self.mode = None
        self.proc = None
        self.t0 = time.time()

    # ---- backend control -------------------------------------------------
    def _drop_caches(self):
        subprocess.run("sync; echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null",
                       shell=True, check=False)

    def _start_backend(self, mode):
        self._drop_caches()
        log = open(f"{self.server_log}-{mode}-{int(time.time())}.log", "w")
        self.proc = subprocess.Popen([LLAMA] + COMMON + MODE_ARGS[mode],
                                     stdout=log, stderr=subprocess.STDOUT)
        for _ in range(240):
            if self.proc.poll() is not None:
                raise RuntimeError(f"llama-server ({mode}) exited during start-up")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{BACKEND_PORT}/health", timeout=2) as r:
                    if r.status == 200:
                        return
            except Exception:
                pass
            time.sleep(0.5)
        raise RuntimeError(f"llama-server ({mode}) did not become ready")

    def _stop_backend(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.proc = None

    def _log(self, event, mode, active, seconds=""):
        new = not os.path.exists(self.log_path)
        with open(self.log_path, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["t", "event", "mode", "active", "seconds"])
            w.writerow([round(time.time(), 3), event, mode, active, seconds])

    def start(self, mode):
        t = time.time()
        self._start_backend(mode)
        with self.cv:
            self.mode = mode
            self.gate_open = True
            self.cv.notify_all()
        self._log("start", mode, 0, round(time.time() - t, 2))

    def switch_to(self, mode, active):
        t = time.time()
        with self.cv:
            self.gate_open = False
            while self.running > 0:          # let running requests finish
                self.cv.wait()
        t_drained = time.time()
        self._stop_backend()
        self._start_backend(mode)
        with self.cv:
            self.mode = mode
            self.gate_open = True
            self.cv.notify_all()
        self._log("switch", mode, active,
                  f"drain {t_drained - t:.1f} + restart {time.time() - t_drained:.1f}")

    def controller(self):
        pending_since = None
        while True:
            time.sleep(1)
            with self.cv:
                active = self.running + self.waiting
                cur = self.mode
            want = "draft" if active <= self.threshold else "none"
            if cur is None or want == cur:
                pending_since = None
                continue
            pending_since = pending_since or time.time()
            if time.time() - pending_since >= self.hold_s:
                try:
                    self.switch_to(want, active)
                except Exception as e:
                    # A failed restart would leave the gate closed forever.
                    self._log("error", want, active, str(e)[:100])
                    print(f"switch to {want} failed: {e}", flush=True)
                    self._stop_backend()
                    os._exit(1)
                pending_since = None

    # ---- request admission ----------------------------------------------
    def admit(self):
        with self.cv:
            self.waiting += 1
            while not self.gate_open:
                self.cv.wait()
            self.waiting -= 1
            self.running += 1

    def release(self):
        with self.cv:
            self.running -= 1
            self.cv.notify_all()


SW = None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def do_GET(self):
        ok = SW.gate_open and SW.mode is not None
        body = b'{"status":"ok"}' if ok else b'{"status":"switching"}'
        self.send_response(200 if ok else 503)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        SW.admit()
        try:
            conn = http.client.HTTPConnection("127.0.0.1", BACKEND_PORT, timeout=600)
            conn.request("POST", self.path, body=body,
                         headers={"Content-Type": "application/json"})
            r = conn.getresponse()
            self.send_response(r.status)
            self.send_header("Content-Type", r.getheader("Content-Type", "application/json"))
            self.send_header("Connection", "close")
            self.end_headers()
            while True:
                chunk = r.read1(4096) if hasattr(r, "read1") else r.read(4096)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
            conn.close()
        finally:
            SW.release()
        self.close_connection = True


def main():
    global SW
    ap = argparse.ArgumentParser()
    ap.add_argument("--threshold", type=int, default=4)
    ap.add_argument("--hold-s", type=float, default=10)
    ap.add_argument("--port", type=int, default=8081)
    ap.add_argument("--start-mode", default="draft", choices=["none", "draft"])
    ap.add_argument("--log", default="results/raw/switch-events.csv")
    ap.add_argument("--server-log", default="results/raw/server-switch")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)
    SW = Switch(args.threshold, args.hold_s, args.log, args.server_log)
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    srv.daemon_threads = True

    def on_term(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, on_term)
    try:
        SW.start(args.start_mode)
        threading.Thread(target=SW.controller, daemon=True).start()
        print(f"switch proxy on :{args.port}, threshold {args.threshold}, "
              f"start mode {args.start_mode}", flush=True)
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        SW._stop_backend()


if __name__ == "__main__":
    sys.exit(main())
