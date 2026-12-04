#!/usr/bin/env python3
"""Closed-loop load generator for llama-server (standard library only).

N users run at the same time. Each user sends K prompts one after another
to /v1/chat/completions with streaming on, temperature 0, max_tokens 256,
and prompt caching off. One CSV row is written per request.

Example:
  python3 bench/loadgen.py --users 4 --task summarize --mode draft --rep 1 \
      --out results/raw/requests.csv
"""
import argparse
import csv
import json
import os
import threading
import time
import urllib.request

FIELDS = ["mode", "task", "users", "rep", "user", "req", "prompt_id",
          "t_start", "ttft_s", "latency_s", "prompt_n", "predicted_n",
          "predicted_ms", "draft_n", "draft_n_accepted", "ok", "error"]


def load_prompts(task):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "prompts", f"{task}.jsonl")
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def one_request(url, prompt, max_tokens):
    body = json.dumps({
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0,
        "stream": True,
        "cache_prompt": False,
    }).encode()
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    ttft = None
    timings = {}
    with urllib.request.urlopen(req, timeout=600) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            if "timings" in chunk:
                timings = chunk["timings"]
            for ch in chunk.get("choices", []):
                d = ch.get("delta", {})
                if ttft is None and (d.get("content") or d.get("reasoning_content")):
                    ttft = time.time() - t0
    return t0, ttft, time.time() - t0, timings


def user_loop(uid, args, prompts, rows, lock):
    for k in range(args.requests):
        # Different users start at different prompts so no two run the same one.
        p = prompts[(uid * args.requests + k + args.rep * 7) % len(prompts)]
        row = {"mode": args.mode, "task": args.task, "users": args.users,
               "rep": args.rep, "user": uid, "req": k, "prompt_id": p["id"]}
        try:
            t0, ttft, lat, tm = one_request(args.url, p["prompt"], args.max_tokens)
            row.update(t_start=round(t0, 3),
                       ttft_s=round(ttft, 4) if ttft is not None else "",
                       latency_s=round(lat, 4),
                       prompt_n=tm.get("prompt_n", ""),
                       predicted_n=tm.get("predicted_n", ""),
                       predicted_ms=tm.get("predicted_ms", ""),
                       draft_n=tm.get("draft_n", 0),
                       draft_n_accepted=tm.get("draft_n_accepted", 0),
                       ok=1, error="")
        except Exception as e:  # keep going; failures are logged, not hidden
            row.update(ok=0, error=f"{type(e).__name__}: {e}"[:200])
        with lock:
            rows.append(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--users", type=int, required=True)
    ap.add_argument("--task", choices=["summarize", "chat"], required=True)
    ap.add_argument("--mode", required=True, help="label only: none, draft, ngram")
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--requests", type=int, default=4, help="requests per user")
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--url", default="http://127.0.0.1:8080/v1/chat/completions")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    prompts = load_prompts(args.task)
    rows, lock = [], threading.Lock()
    threads = [threading.Thread(target=user_loop, args=(u, args, prompts, rows, lock))
               for u in range(args.users)]
    wall0 = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    wall = time.time() - wall0

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    new = not os.path.exists(args.out)
    with open(args.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["user"], r["req"])))

    ok = [r for r in rows if r["ok"] == 1]
    toks = sum(int(r["predicted_n"] or 0) for r in ok)
    print(f"{args.mode} {args.task} users={args.users} rep={args.rep}: "
          f"{len(ok)}/{len(rows)} ok, {toks} tokens in {wall:.1f}s "
          f"= {toks / wall:.1f} tok/s total")


if __name__ == "__main__":
    main()
