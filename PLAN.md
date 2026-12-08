# Project Plan

Goal: find the number of concurrent users at which speculative decoding stops helping on an 8 GB Jetson Orin Nano, then test a simple on/off switch built from that number. Keep to the minimum scope in the [README](README.md#scope). Anything marked **optional** is done only after Step 6 is finished.

Each step ends with a **done when** check and a **GitHub update** (commit plus a status line in the README).

---

## Step 0. Repository and scope ✅

- Create the GitHub repo with README, plan, hardware specs.
- Freeze scope: one model pair, three modes, four load levels, two tasks, 5 repeats.

**Done when:** repo is up and the README shows the scope.

---

## Step 1. Prepare the board

1. Switch to headless boot to free memory: `sudo systemctl set-default multi-user.target`, then reboot. Check `free -h`; expect well over 3.6 GiB available.
2. Fix power and clocks for every run: `sudo nvpmodel -m 1` (25W) and `sudo jetson_clocks`. Stay in 25W for the whole study so results are comparable. (MAXN SUPER is faster but runs hotter; skip it.)
3. Build `llama-server` with CUDA (commands in the README). Record the exact commit with `git rev-parse HEAD` and save it to `bench/LLAMA_CPP_COMMIT`.
4. Download the two models as `Q4_K_M` GGUF into `models/`:
   - Target: Qwen3-1.7B (for example from `bartowski/Qwen_Qwen3-1.7B-GGUF`)
   - Draft: Qwen3-0.6B (for example from `bartowski/Qwen_Qwen3-0.6B-GGUF`)
   - Both use the same tokenizer, which draft-model speculation requires.
5. Smoke test each mode with one request:
   - none: `llama-server -m target.gguf -ngl 99 -np 1 -c 2048`
   - draft: add `-md draft.gguf -ngld 99 --spec-type draft-simple` (speculation is off by default; `-md` alone does nothing)
   - n-gram: add `--spec-type ngram-simple` (no draft model)
6. Turn off Qwen3's thinking mode in every request by adding `/no_think` to the prompt, so output lengths are comparable across runs.
7. Check the flag names against `llama-server --help` for the pinned commit, since they change between versions.

**Done when:** all three modes answer a request on the GPU, and `tegrastats` shows GPU activity.

**GitHub update:** commit `bench/LLAMA_CPP_COMMIT` and a `bench/server_cmds.md` with the three exact launch commands.

---

## Step 2. Go/no-go check at 1 user

Run 20 summarization prompts at 1 user in each mode and compare generated tokens/sec.

- If draft mode is at least 1.1x faster than no speculation, keep Qwen3-1.7B as the target.
- If it is not, the target is too small for speculation to pay off. Switch the target to Qwen3-4B `Q4_K_M` (same draft), cut the per-slot context to 1024 tokens, and use `q8_0` KV cache (`-ctk q8_0 -ctv q8_0`, plus the draft equivalents) to fit 8 slots.

This one check prevents a null result caused by a bad model choice.

**Done when:** one model pair is chosen and written in the README.

**Result:** 1.7B target with draft was 0.67x (slower). 4B target with draft was 1.24x (open question) and 1.90x (copy task). Chosen pair: Qwen3-4B + Qwen3-0.6B. Servers must start with `-lm dio` (see `bench/server_cmds.md`).

---

## Step 3. Benchmark harness

Write three small pieces in `bench/`:

1. **`prompts/`**: two fixed prompt sets of 40 prompts each.
   - Summarization: news articles from the CNN/DailyMail test split, cut to about 600 tokens.
   - Chat: open-ended questions from a public instruction set (for example Alpaca or MT-Bench first turns).
2. **`loadgen.py`**: opens N concurrent users (N = 1, 2, 4, 8). Each user sends prompts one after another (closed loop) to `/v1/chat/completions` with streaming on, `temperature=0`, `max_tokens=256`. Logs one CSV row per request: start time, time to first token, end time, tokens generated, and the server's draft acceptance stats when available.
3. **`run_sweep.sh`**: for each mode, clear the file cache (`sync; echo 3 > /proc/sys/vm/drop_caches`, needed on the Jetson or the GPU can fail to allocate memory), start `llama-server` with `-np 8`, wait for it to load, start `tegrastats --interval 100 --logfile ...`, run `loadgen.py` for each load level and task, then stop the server. Repeat 5 times with shuffled order of load levels.

Use the same settings in every run: context 2048 per slot, same prompts, same output length, one warm-up request before measuring.

**Done when:** a full sweep at one load level runs unattended and writes CSV plus power logs to `results/raw/`.

**GitHub update:** commit the harness and one sample result file.

---

## Step 4. Main sweep

Run the full grid:

| Factor | Levels |
|---|---|
| Mode | none, draft, n-gram |
| Concurrent users | 1, 2, 4, 8 |
| Task | summarization, chat |
| Repeats | 5 |

That is 120 runs. At roughly 1 to 2 minutes each, the sweep fits in one overnight run. Check board temperature in the logs; if it throttles, add a 60 second cool-down between runs.

Also record peak memory use per mode at 8 users (from `tegrastats` RAM field). This shows how much the draft model costs on unified memory.

**Done when:** all 120 runs are in `results/raw/` with no failed requests (or failures are logged and explained).

**GitHub update:** commit raw results and a short `results/README.md` describing the columns.

---

## Step 5. Analysis

On the Mac, in one notebook or script (`analysis/analyze.py`):

1. For each mode, task, and user count: mean total tokens/sec, mean and 95th percentile latency, time to first token, energy per token (average power divided by tokens/sec).
2. 95% confidence intervals across the 5 repeats (t-distribution, n = 5).
3. **Speedup** = tokens/sec of a speculation mode divided by tokens/sec of no speculation, at the same user count and task.
4. **Crossover point** = the user count where speedup drops below 1.0. If it falls between two tested levels, report it as "between 2 and 4 users" rather than interpolating.
5. Two figures: speedup vs. users (one line per mode, one panel per task), and energy per token vs. users.
6. The results table from the research goal: best mode at each user count for each task.

**Done when:** the table, two figures, and crossover points are saved in `results/`.

**GitHub update:** commit the analysis script, figures, and table. Update the README status with the headline numbers.

---

## Step 6. Load-aware switch ✅

Keep it to one rule: **if active requests are at or below the crossover count, use speculation; above it, turn speculation off.** The threshold comes straight from Step 5. No offline lookup table and no learning.

Implementation, simplest first:

1. Check whether the pinned `llama-server` accepts a per-request speculation setting (for example `speculative.n_max: 0` in the request body). If it does, the switch is a tiny Python proxy that counts in-flight requests and sets that field on each request.
2. If per-request control is not available, the proxy restarts the server in the other mode when the load crosses the threshold, with a short hold time so it does not flip back and forth. Report the restart cost.

Test: one traffic trace that goes 1 user for 3 minutes, 8 users for 3 minutes, 1 user for 3 minutes. Run it 5 times each with: always none, always draft, always n-gram, and the switch. Compare total tokens/sec, mean latency, and energy per token.

**Done when:** the switch has a results table against the three fixed settings.

**Status:** option 1 is not available in the pinned build, so the switch restarts the server (option 2, about 35 to 42 s per restart). A first estimate from sweep data is in [results/switch_sim.md](results/switch_sim.md). The real switch is `bench/switch_proxy.py` (threshold 4, 10 s hold), driven by `bench/trace.py` through `bench/run_switch_test.sh`. To keep the run near 1.5 hours it uses 3 repeats and compares the switch with always none and always draft only, since n-gram never clearly helped at any load.

**Result:** the switch works but loses: 0.79x of always plain over the whole trace (always draft 0.81x), because each switch serves nothing for about a minute. Break-even needs phases of about 11 minutes. Details in [results/switch_test.md](results/switch_test.md).

**GitHub update:** commit the proxy, trace script, and results.

---

## Step 7. Write the paper

IEEE conference template (two columns, 6 to 8 pages), written in LaTeX on Overleaf. Sections:

1. Introduction: the question and the three findings.
2. Background and related work: the five papers and the gap table.
3. Setup: board, power mode, models, llama.cpp commit, tasks, metrics.
4. Results: crossover table and the two figures.
5. Load-aware switch: design and results.
6. Discussion and limitations: one board, one model pair, two tasks, greedy decoding only.
7. Conclusion.
8. AI-use disclosure.

Write sections 3 and 4 first, since they come straight from the results.

**Done when:** a full draft PDF is in `paper/`.

**Status:** first full draft written in LaTeX with the IEEE conference template (`paper/main.tex`, `paper/refs.bib`, built PDF `paper/main.pdf`, 4 pages). Figures are read from `results/`. Author name and affiliation are placeholders.

**GitHub update:** commit the LaTeX source and PDF.

---

## Step 8. Review and submit

- Check every number in the paper against `results/`.
- Check every citation against the source paper.
- Make sure a reader could repeat the study from the README alone.
- Tag the release in GitHub (`v1.0`).

---

## Optional, only if Steps 1 to 6 finish early

- Third task type (code editing, which also copies from the input).

## Not doing

Multi-GPU serving, edge-to-cloud setups, training a new draft model, EAGLE or other trained drafters, MAXN SUPER power mode, TensorRT-LLM or vLLM ports.
