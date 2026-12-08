# Results

Full sweep run 2026-12-04, 18:08 to 20:39 PT, on the Jetson Orin Nano Super (25W, `jetson_clocks`, headless).
Qwen3-4B Q4_K_M target, Qwen3-0.6B Q4_K_M draft, llama.cpp `a4e5552`, 8 slots of 1024 tokens, q8_0 KV cache.
120 runs (3 modes x 4 user levels x 2 tasks x 5 repeats), plus 40 runs of tuned n-gram on 2026-12-06, 4 requests per user, max 256 output tokens, temperature 0. 0 failed requests.

Generated with `python3 analysis/analyze.py`.

| File | Contents |
|---|---|
| `raw/requests-*.csv` | one row per request |
| `raw/tegrastats-*.log` | power, temperature, memory at 100 ms |
| `raw/memwatch-*.log` | available memory every 30 s (flat, no swap) |
| `summary_runs.csv` | one row per run |
| `summary.csv` | mean and 95% CI per mode, task, user count |
| `best_mode.md` | tables, best mode, crossover |
| `fig_speedup.png`, `fig_energy.png` | figures |

## Headline

**Draft model (0.6B on 4B):**

| Users | Chat speedup | Summarize speedup |
|---|---|---|
| 1 | 1.24x (faster) | 1.12x (faster) |
| 2 | 1.33x (CI too wide to call) | 1.18x (CI too wide to call) |
| 3 | 1.43x (faster) | 1.23x (CI too wide to call) |
| 4 | 1.16x (faster) | 0.99x (no difference) |
| 5 | 1.20x (CI too wide to call) | 1.02x (no difference) |
| 6 | 0.94x (slower) | 0.92x (CI too wide to call) |
| 8 | 0.82x (slower) | 0.66x (slower) |

Users 3, 5 and 6 come from a second sweep (2026-12-07, plain and draft only, same settings; speedups compare runs from the same sweep).

Crossover: for chat, draft is clearly faster up to 4 users and clearly slower from 6, so the crossover is **between 5 and 6 users**. For summarization the gain is smaller and fades earlier: the speedup is about 1.0x at 4 and 5 users and clearly below 1 at 8, so the crossover is **around 4 to 5 users**.

**N-gram (`ngram-simple`, default settings):** no clear speedup or slowdown at any user count. Acceptance was 0 to 10%: the default needs a 12-token exact match, and summaries rarely copy 12 tokens in a row. In the smoke test (1.7B model, single request), a word-for-word copy prompt reached 120.4 tokens/s against 43.5 for plain decoding of a short question, so the mode works when text is copied exactly.

**Tuned n-gram (`ngram4`: 4-token match, 16-token draft), rerun 2026-12-06:** acceptance rose to about 9 to 10%. Same pattern as the draft model, but smaller: 1.04x at 1 user on summaries (clearly faster), no clear difference at 2 and 4 users, and clearly slower at 8 users (0.86x chat, 0.89x summaries). Its speedups use the plain-decoding runs from the main sweep as the baseline, recorded two days earlier with the same settings.

**Energy per token:** draft mode uses less energy per token wherever it is faster (for example 0.77 vs 1.05 J/token, chat, 1 user) and more at 8 users.

**Load-aware switch (Step 6), measured 2026-12-06:** full table in [switch_test.md](switch_test.md), timeline in `fig_switch.png`. Traffic: 1 user for 3 min, 8 users for 3 min, 1 user for 3 min, 3 repeats per policy, 1,054 requests, 0 failed.

| Policy | Tokens/s (whole trace) | vs always plain | p95 latency (s) |
|---|---|---|---|
| always plain | 48.9 ± 2.1 | 1.00x | 18.6 |
| always draft | 39.6 ± 1.1 | 0.81x | 31.1 |
| switch | 38.8 ± 1.4 | 0.79x | 58.6 |

The switch fired correctly every time (about 13 s after the load changed, then about 17 s draining and 42 s restarting), but each switch serves nothing for about a minute. With 3-minute phases that cost wipes out the gain, so the switch ends up no better than always draft and worse than always plain. An ideal switch with no restart cost would reach about 1.07x of always plain. A simple model built from the measured rates predicts 0.82x at 3-minute phases (measured 0.79x) and break-even with always plain only at phases of about 11 minutes. The busy phase dominates the total tokens, which is why always plain wins the whole trace even though draft is 1.26x faster in the quiet phases.

Cross-checks with the sweep: draft at 1 user is 1.26x here and 1.24x in the sweep. Plain at 8 users is about 104 tokens/s here and 72 in the sweep, because the sweep's fixed request count includes a tail where fewer than 8 users are still running, while the trace holds 8 users steady.

## Things to note in the paper

- **Mid-load slowdown in llama-server** (see [dip_check.md](dip_check.md)). Through the server, plain decoding takes about 96 to 119 ms per step at 3 to 6 users (chat) but 69 ms at 8. A raw benchmark of the same model (`llama-batched-bench`) shows no such dip (51 to 63 ms per step at 1 to 8 requests), so the GPU kernels are not the cause; it comes from how the server handles a partly filled set of slots. Mechanism not investigated. Draft and plain both run through the same server, so speedups are still comparable.
- **Wide CIs at 2 and 4 users** come from closed-loop timing: output lengths vary, so users finish at different times.
- The first sweep attempt crashed from memory exhaustion (the server's 8 GB host prompt cache); fixed with `-cram 0`. Those partial results are not used.
