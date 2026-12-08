#!/usr/bin/env python3
"""Step 5 analysis: tables, speedups, crossover points, energy, figures.

Reads the sweep output in results/raw/ (requests-*.csv and tegrastats-*.log)
and writes to results/:
  summary_runs.csv     one row per run (mode, task, users, rep)
  summary.csv          mean and 95% CI across repeats per (mode, task, users)
  best_mode.md         best mode per task and user count, and crossover points
  fig_speedup.png      speedup vs users (needs matplotlib)
  fig_energy.png       energy per token vs users (needs matplotlib)

Usage: python3 analysis/analyze.py [--raw results/raw] [--out results]
Only the standard library is needed for the tables; figures need matplotlib.
"""
import argparse
import csv
import glob
import math
import os
import re
import statistics as st
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

# Two-sided 95% t critical values by degrees of freedom.
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447,
       7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228}
MODES = ["none", "draft", "ngram", "ngram4"]


def ci95(xs):
    xs = [x for x in xs if x is not None and not math.isnan(x)]
    if not xs:
        return float("nan"), float("nan"), 0
    m = st.mean(xs)
    if len(xs) < 2:
        return m, float("nan"), len(xs)
    half = T95.get(len(xs) - 1, 1.96) * st.stdev(xs) / math.sqrt(len(xs))
    return m, half, len(xs)


def pct(xs, p):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def load_requests(raw):
    rows = []
    for path in sorted(glob.glob(os.path.join(raw, "requests-*.csv"))):
        with open(path) as f:
            rows += list(csv.DictReader(f))
    return rows


def load_power(raw, tz):
    """Return sorted list of (epoch, VDD_IN watts) from all tegrastats logs."""
    pat = re.compile(r"^(\d\d-\d\d-\d{4} \d\d:\d\d:\d\d).*?VDD_IN (\d+)mW")
    out = []
    for path in glob.glob(os.path.join(raw, "tegrastats-*.log")):
        with open(path, errors="replace") as f:
            for line in f:
                m = pat.match(line)
                if m:
                    t = datetime.strptime(m.group(1), "%m-%d-%Y %H:%M:%S")
                    out.append((t.replace(tzinfo=tz).timestamp(),
                                int(m.group(2)) / 1000.0))
    return sorted(out)


def mean_power(power, t0, t1):
    vals = [w for t, w in power if t0 <= t <= t1 + 1]
    return st.mean(vals) if vals else float("nan")


def per_run(rows, power):
    groups = defaultdict(list)
    for r in rows:
        if r["mode"] == "warmup":
            continue
        groups[(r["mode"], r["task"], int(r["users"]), int(r["rep"]))].append(r)
    runs = []
    for (mode, task, users, rep), rs in sorted(groups.items()):
        ok = [r for r in rs if r["ok"] == "1"]
        if not ok:
            continue
        t0 = min(float(r["t_start"]) for r in ok)
        t1 = max(float(r["t_start"]) + float(r["latency_s"]) for r in ok)
        wall = t1 - t0
        tokens = sum(int(r["predicted_n"] or 0) for r in ok)
        lat = [float(r["latency_s"]) for r in ok]
        ttft = [float(r["ttft_s"]) for r in ok if r["ttft_s"]]
        dn = sum(int(r["draft_n"] or 0) for r in ok)
        da = sum(int(r["draft_n_accepted"] or 0) for r in ok)
        watts = mean_power(power, t0, t1)
        tps = tokens / wall if wall > 0 else float("nan")
        runs.append({
            "mode": mode, "task": task, "users": users, "rep": rep,
            "requests": len(rs), "failed": len(rs) - len(ok),
            "tokens": tokens, "wall_s": round(wall, 2),
            "tok_per_s": tps,
            "lat_mean_s": st.mean(lat), "lat_p95_s": pct(lat, 0.95),
            "ttft_mean_s": st.mean(ttft) if ttft else float("nan"),
            "accept_rate": da / dn if dn else float("nan"),
            "power_w": watts,
            "j_per_token": watts / tps if tps and not math.isnan(watts) else float("nan"),
        })
    return runs


def summarize(runs):
    by = defaultdict(list)
    for r in runs:
        by[(r["mode"], r["task"], r["users"])].append(r)
    base = {(r["task"], r["users"], r["rep"]): r["tok_per_s"]
            for r in runs if r["mode"] == "none"}
    out = []
    for (mode, task, users), rs in sorted(by.items(),
                                          key=lambda k: (k[0][1], MODES.index(k[0][0]) if k[0][0] in MODES else 9, k[0][2])):
        row = {"mode": mode, "task": task, "users": users, "reps": len(rs)}
        for key in ["tok_per_s", "lat_mean_s", "lat_p95_s", "ttft_mean_s",
                    "accept_rate", "power_w", "j_per_token"]:
            m, h, _ = ci95([r[key] for r in rs])
            row[key], row[key + "_ci"] = m, h
        # Speedup paired by repeat number against plain decoding.
        sp = [r["tok_per_s"] / base[(task, users, r["rep"])]
              for r in rs if (task, users, r["rep"]) in base]
        m, h, _ = ci95(sp)
        row["speedup"], row["speedup_ci"] = m, h
        out.append(row)
    return out


def verdict(s, h):
    """faster / slower / no clear difference, from the speedup and its 95% CI."""
    if math.isnan(s):
        return "n/a"
    if math.isnan(h):
        h = 0.0
    # Must be outside the CI and at least 3% away from 1.0 to count.
    if s - h > 1.0 and s > 1.03:
        return "faster"
    if s + h < 1.0 and s < 0.97:
        return "slower"
    return "no clear difference"


def crossover(summary, mode, task):
    pts = sorted((r["users"], r["speedup"], r["speedup_ci"]) for r in summary
                 if r["mode"] == mode and r["task"] == task)
    if not pts:
        return "no data"
    v = [(u, s, verdict(s, h)) for u, s, h in pts]
    faster = [u for u, _, x in v if x == "faster"]
    slower = [u for u, _, x in v if x == "slower"]
    detail = ", ".join(f"{u}u {s:.2f}x ({x})" for u, s, x in v)
    if not faster and not slower:
        return f"never clearly faster or slower than plain decoding [{detail}]"
    if not slower:
        return f"clearly faster up to {max(faster)} user(s), never clearly slower [{detail}]"
    if not faster:
        return f"never clearly faster; clearly slower from {min(slower)} users [{detail}]"
    return (f"clearly faster up to {max(faster)} user(s), clearly slower from "
            f"{min(slower)} users; crossover lies between [{detail}]")


def fmt(x, nd=2):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{nd}f}"


def write_outputs(runs, summary, out):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "summary_runs.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(runs[0].keys()))
        w.writeheader()
        w.writerows(runs)
    with open(os.path.join(out, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    tasks = sorted({r["task"] for r in summary})
    users = sorted({r["users"] for r in summary})
    lines = ["# Results summary", "",
             "Mean of repeats; ± is the 95% confidence interval (t-distribution).", ""]
    for task in tasks:
        lines += [f"## {task}", "",
                  "| Users | Mode | Tokens/s total | Speedup vs none | Mean latency (s) | Accept rate | J/token |",
                  "|---|---|---|---|---|---|---|"]
        for u in users:
            for mode in MODES:
                r = next((x for x in summary if x["task"] == task and x["users"] == u and x["mode"] == mode), None)
                if not r:
                    continue
                lines.append(
                    f"| {u} | {mode} | {fmt(r['tok_per_s'],1)} ± {fmt(r['tok_per_s_ci'],1)} "
                    f"| {fmt(r['speedup'])} ± {fmt(r['speedup_ci'])} "
                    f"| {fmt(r['lat_mean_s'],1)} | {fmt(r['accept_rate'])} | {fmt(r['j_per_token'],3)} |")
        lines += ["", "**Best mode by user count (highest tokens/s):**", ""]
        for u in users:
            cands = [x for x in summary if x["task"] == task and x["users"] == u]
            if cands:
                best = max(cands, key=lambda x: x["tok_per_s"])
                lines.append(f"- {u} user(s): {best['mode']} ({fmt(best['tok_per_s'],1)} tok/s)")
        lines += ["", "**Crossover (judged by the 95% CI of the speedup):**", ""]
        for mode in ["draft", "ngram", "ngram4"]:
            lines.append(f"- {mode}: {crossover(summary, mode, task)}")
        lines.append("")
    with open(os.path.join(out, "best_mode.md"), "w") as f:
        f.write("\n".join(lines))
    return tasks, users


def plot(summary, tasks, out):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as e:
        print(f"skipping figures (matplotlib unavailable: {type(e).__name__})")
        return
    colors = {"none": "#6b7280", "draft": "#2563eb", "ngram": "#d97706", "ngram4": "#059669"}
    for key, ylabel, fname, modes in [
        ("speedup", "Speedup vs plain decoding", "fig_speedup.png", ["draft", "ngram", "ngram4"]),
        ("j_per_token", "Energy per token (J)", "fig_energy.png", MODES),
    ]:
        fig, axes = plt.subplots(1, len(tasks), figsize=(4.2 * len(tasks), 3.2), sharey=True)
        axes = axes if len(tasks) > 1 else [axes]
        for ax, task in zip(axes, tasks):
            for mode in modes:
                pts = sorted((r["users"], r[key], r[key + "_ci"]) for r in summary
                             if r["task"] == task and r["mode"] == mode)
                if not pts:
                    continue
                xs, ys, es = zip(*pts)
                es = [0 if math.isnan(e) else e for e in es]
                ax.errorbar(xs, ys, yerr=es, marker="o", capsize=3, label=mode, color=colors[mode])
            if key == "speedup":
                ax.axhline(1.0, color="black", lw=0.8, ls="--")
            ax.set_xscale("log", base=2)
            levels = sorted({r["users"] for r in summary})
            ax.set_xticks(levels)
            ax.set_xticklabels([str(u) for u in levels])
            ax.minorticks_off()
            ax.set_xlabel("Concurrent users")
            ax.set_title(task)
            ax.grid(alpha=0.3)
        axes[0].set_ylabel(ylabel)
        axes[-1].legend(frameon=False)
        fig.tight_layout()
        fig.savefig(os.path.join(out, fname), dpi=200)
        plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="results/raw")
    ap.add_argument("--out", default="results")
    ap.add_argument("--tz", default="America/Los_Angeles",
                    help="time zone the Jetson's clock uses (for tegrastats)")
    args = ap.parse_args()

    rows = load_requests(args.raw)
    if not rows:
        raise SystemExit(f"no requests-*.csv found in {args.raw}")
    power = load_power(args.raw, ZoneInfo(args.tz))
    runs = per_run(rows, power)
    summary = summarize(runs)
    tasks, _ = write_outputs(runs, summary, args.out)
    plot(summary, tasks, args.out)
    failed = sum(r["failed"] for r in runs)
    print(f"{len(runs)} runs, {failed} failed requests, {len(power)} power samples")
    print(open(os.path.join(args.out, "best_mode.md")).read())


if __name__ == "__main__":
    main()
