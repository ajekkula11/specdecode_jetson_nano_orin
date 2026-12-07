#!/usr/bin/env python3
"""Step 6 traffic trace: quiet, then busy, then quiet (standard library only).

Each phase runs a fixed number of closed-loop users for a fixed time. A
user keeps sending chat prompts until the phase ends; a request still
running at the end of a phase is allowed to finish and is counted in that
phase. One CSV row per request.

Example:
  python3 bench/trace.py --policy switch --rep 1 --url http://127.0.0.1:8081/v1/chat/completions \
      --out results/raw/trace.csv
"""
import argparse
import csv
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loadgen import load_prompts, one_request  # noqa: E402

FIELDS = ["policy", "rep", "phase", "users", "user", "prompt_id", "t_start",
          "ttft_s", "latency_s", "predicted_n", "draft_n", "draft_n_accepted",
          "ok", "error"]


def user_loop(phase, users, uid, deadline, args, prompts, rows, lock, counter):
    while time.time() < deadline:
        with lock:
            k = counter[0]
            counter[0] += 1
        p = prompts[(k + args.rep * 11) % len(prompts)]
        row = {"policy": args.policy, "rep": args.rep, "phase": phase,
               "users": users, "user": uid, "prompt_id": p["id"]}
        try:
            t0, ttft, lat, tm = one_request(args.url, p["prompt"], args.max_tokens)
            row.update(t_start=round(t0, 3),
                       ttft_s=round(ttft, 4) if ttft is not None else "",
                       latency_s=round(lat, 4),
                       predicted_n=tm.get("predicted_n", ""),
                       draft_n=tm.get("draft_n", 0),
                       draft_n_accepted=tm.get("draft_n_accepted", 0),
                       ok=1, error="")
        except Exception as e:
            row.update(t_start=round(time.time(), 3), ok=0,
                       error=f"{type(e).__name__}: {e}"[:200])
            time.sleep(1)
        with lock:
            rows.append(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", required=True, help="label: none, draft, switch")
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--phases", default="1:180,8:180,1:180",
                    help="comma-separated users:seconds")
    ap.add_argument("--task", default="chat", choices=["chat", "summarize"])
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--url", default="http://127.0.0.1:8080/v1/chat/completions")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    prompts = load_prompts(args.task)
    phases = [tuple(int(x) for x in p.split(":")) for p in args.phases.split(",")]
    rows, lock, counter = [], threading.Lock(), [0]
    t_begin = time.time()
    for i, (users, secs) in enumerate(phases):
        deadline = time.time() + secs
        threads = [threading.Thread(target=user_loop,
                                    args=(i, users, u, deadline, args, prompts, rows, lock, counter))
                   for u in range(users)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    wall = time.time() - t_begin

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    new = not os.path.exists(args.out)
    with open(args.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["phase"], r["user"], r["t_start"])))
    ok = [r for r in rows if r["ok"] == 1]
    toks = sum(int(r["predicted_n"] or 0) for r in ok)
    print(json.dumps({"policy": args.policy, "rep": args.rep, "ok": len(ok),
                      "failed": len(rows) - len(ok), "tokens": toks,
                      "wall_s": round(wall, 1), "tok_per_s": round(toks / wall, 1)}))


if __name__ == "__main__":
    main()
