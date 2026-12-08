#!/usr/bin/env python3
"""Dip check: time per generation step, raw model (llama-batched-bench) vs llama-server.

Reads results/raw/batched-bench-dip.txt and the plain-mode (none) rows of
results/raw/requests-*.csv, writes results/dip_check.md.

Usage (from the repo root): python3 analysis/dip_check.py
"""
import csv
import glob
import statistics as st
from collections import defaultdict

bench = {}
with open("results/raw/batched-bench-dip.txt") as f:
    for line in f:
        p = [x.strip() for x in line.split("|")]
        if len(p) > 8 and p[1].isdigit():
            tg, b, t_tg = int(p[2]), int(p[3]), float(p[7])
            bench[b] = t_tg / tg * 1000

server = defaultdict(list)
for path in glob.glob("results/raw/requests-*.csv"):
    with open(path) as f:
        for r in csv.DictReader(f):
            if r["mode"] == "none" and r["ok"] == "1" and int(r["predicted_n"] or 0) > 0:
                server[(r["task"], int(r["users"]))].append(
                    float(r["predicted_ms"]) / int(r["predicted_n"]))

users = sorted(set(bench) | {u for _, u in server})
out = ["# Dip check: where does the 4-user slowdown come from?\n",
       "Time per generation step in milliseconds, plain decoding (no speculation), Qwen3-4B.",
       "Raw model: `llama-batched-bench` with the sweep's settings (`-c 8192 -fa on -ctk/-ctv q8_0`), "
       "128-token prompt, 128 generated tokens, B requests decoded together.",
       "Server: median over requests of `predicted_ms / predicted_n` reported by llama-server in the sweep.\n",
       "| Requests | " + " | ".join(str(u) for u in users) + " |",
       "|---|" + "---|" * len(users),
       "| Raw model | " + " | ".join(f"{bench[u]:.0f}" if u in bench else "" for u in users) + " |"]
for task in ("chat", "summarize"):
    out.append(f"| Server, {task} | " + " | ".join(
        f"{st.median(server[(task, u)]):.0f}" if server.get((task, u)) else "" for u in users) + " |")
out.append("\nThe raw model has no dip at 4 (51 ms, one of the fastest), so the GPU kernels are not the cause. "
           "Through llama-server the step time rises sharply from 3 to 6 requests and falls again at 8, "
           "when all 8 server slots are busy (chat: 54 ms at 1 and 69 ms at 8, but 96 to 119 ms at 3 to 6). "
           "So the slowdown comes from how the server runs a partly filled set of slots. Summaries are slower "
           "at every load above 1 because their longer prompts (about 420 tokens) are processed in between "
           "decode steps. The exact mechanism was not investigated. Draft and plain both go through the same "
           "server, so the speedup comparison is unaffected.")
open("results/dip_check.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
