#!/usr/bin/env python3
"""Step 6: estimate a load-aware speculation switch from the sweep results.

The pinned llama.cpp cannot turn speculation on or off per request, so a
real switch has to restart the server in the other mode. This script
estimates, for a quiet -> busy -> quiet traffic trace, how many tokens each
fixed mode and the switch would generate, using:
  - measured total tokens/s per (mode, task, users) from results/summary.csv
  - measured server start-up time per mode from results/raw/server-*.log
During a restart no tokens are generated.

Usage: python3 analysis/switch_sim.py [--phase-s 180] [--threshold 4]
Writes results/switch_sim.md.
"""
import argparse
import csv
import glob
import os
import re

TRACE_USERS = [1, 8, 1]  # quiet, busy, quiet


def load_tps(path):
    tps = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            tps[(r["mode"], r["task"], int(r["users"]))] = float(r["tok_per_s"])
    return tps


def load_startup(raw):
    """Seconds from server launch to 'listening', per mode (log time is min.sec.ms.us)."""
    out = {}
    pat = re.compile(r"^(\d+)\.(\d+)\.(\d+)\.(\d+) .*listening on")
    for path in glob.glob(os.path.join(raw, "server-*.log")):
        mode = os.path.basename(path).split("-")[1]
        with open(path, errors="replace") as f:
            for line in f:
                m = pat.match(line)
                if m:
                    out[mode] = int(m.group(1)) * 60 + int(m.group(2)) + int(m.group(3)) / 1000
                    break
    return out


def run(tps, startup, task, phase_s, threshold, restart_scale=1.0):
    rows = []
    for mode in ["none", "draft"]:
        tokens = sum(tps[(mode, task, u)] * phase_s for u in TRACE_USERS)
        rows.append((f"always {mode}", tokens, 0))
    # Switch: draft at or below the threshold, plain above it.
    tokens, restarts, cur = 0.0, 0, None
    for u in TRACE_USERS:
        want = "draft" if u <= threshold else "none"
        lost = 0.0
        if cur is not None and want != cur:
            lost = startup[want] * restart_scale
            restarts += 1
        tokens += tps[(want, task, u)] * max(phase_s - lost, 0)
        cur = want
    rows.append(("switch (restart)", tokens, restarts))
    ideal = sum(tps[("draft" if u <= threshold else "none", task, u)] * phase_s for u in TRACE_USERS)
    rows.append(("switch (instant, upper bound)", ideal, 0))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="results/summary.csv")
    ap.add_argument("--raw", default="results/raw")
    ap.add_argument("--phase-s", type=float, default=180)
    ap.add_argument("--threshold", type=int, default=4)
    ap.add_argument("--out", default="results/switch_sim.md")
    args = ap.parse_args()

    tps = load_tps(args.summary)
    startup = load_startup(args.raw)
    lines = ["# Load-aware switch (estimated)", "",
             f"Trace: {TRACE_USERS} users, {args.phase_s:.0f} s per phase. "
             f"Switch rule: draft model at or below {args.threshold} users, plain decoding above.",
             "Measured server start-up time (lost per switch): "
             + ", ".join(f"{m} {s:.1f} s" for m, s in sorted(startup.items())) + ".", ""]
    for task in sorted({k[1] for k in tps}):
        rows = run(tps, startup, task, args.phase_s, args.threshold)
        base = rows[0][1]
        lines += [f"## {task}", "", "| Policy | Tokens | vs always none | Restarts |", "|---|---|---|---|"]
        for name, tok, rs in rows:
            lines.append(f"| {name} | {tok:,.0f} | {tok / base:.2f}x | {rs} |")
        # Break-even: how long can a phase be before the restarting switch pays off?
        for p in [60, 180, 600, 1800]:
            r = run(tps, startup, task, p, args.threshold)
            best_fixed = max(r[0][1], r[1][1])
            lines.append(f"- {p} s phases: switch {r[2][1] / best_fixed:.2f}x of best fixed mode")
        lines.append("")
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
