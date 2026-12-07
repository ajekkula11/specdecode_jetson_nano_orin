#!/bin/bash
# Full sweep: 3 modes x 4 user levels x 2 tasks x REPS repeats.
# Run on the Jetson from the repo root, inside tmux:
#   sudo jetson_clocks
#   bash bench/run_sweep.sh            # full sweep (5 repeats)
#   REPS=1 USERS="1 2" bash bench/run_sweep.sh   # quick test
set -u

LLAMA=${LLAMA:-$HOME/llama.cpp/build/bin/llama-server}
MODELS=${MODELS:-$HOME/models}
TARGET=$MODELS/Qwen_Qwen3-4B-Q4_K_M.gguf
DRAFT=$MODELS/Qwen_Qwen3-0.6B-Q4_K_M.gguf
REPS=${REPS:-5}
USERS=${USERS:-"1 2 4 8"}
TASKS=${TASKS:-"summarize chat"}
MODES=${MODES:-"none draft ngram"}
REQS=${REQS:-4}
OUT=${OUT:-results/raw}
STAMP=$(date +%Y%m%d-%H%M%S)
CSV=$OUT/requests-$STAMP.csv
mkdir -p "$OUT"

# Refuse to start if another server or sweep is already running; two sweeps
# would share one server and spoil each other's timings.
exec 9>/tmp/run_sweep.lock
if ! flock -n 9; then
  echo "another sweep is already running; stop it first" >&2
  exit 1
fi
if pgrep -x llama-server >/dev/null; then
  echo "a llama-server is already running; stop it first (pkill llama-server)" >&2
  exit 1
fi

# Same server settings for every mode: 8 slots of 1024 tokens, q8_0 KV cache.
# -lm dio avoids the page-cache double count that caused out-of-memory errors.
# -cram 0 turns off the host-RAM prompt cache (default 8 GiB). On the Jetson it
# shares memory with the GPU; it filled RAM and swap and froze the board.
COMMON="-m $TARGET -ngl 99 -np 8 -c 8192 -fa on -ctk q8_0 -ctv q8_0 -lm dio -cram 0 --port 8080"

server_args() {
  case $1 in
    none)  echo "$COMMON" ;;
    draft) echo "$COMMON -md $DRAFT -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type draft-simple" ;;
    ngram) echo "$COMMON --spec-type ngram-simple" ;;
    # Tuned n-gram (rerun after the main sweep): 4-token lookup, 16-token draft.
    ngram4) echo "$COMMON --spec-type ngram-simple --spec-ngram-simple-size-n 4 --spec-ngram-simple-size-m 16" ;;
  esac
}

drop_caches() {
  sync
  if ! echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1; then
    echo "warning: could not drop caches (run 'sudo -v' first or see README)" >&2
  fi
}

wait_ready() {
  for _ in $(seq 1 180); do
    curl -sf http://127.0.0.1:8080/health >/dev/null && return 0
    sleep 1
  done
  return 1
}

for mode in $MODES; do
  drop_caches
  # shellcheck disable=SC2046
  $LLAMA $(server_args "$mode") > "$OUT/server-$mode-$STAMP.log" 2>&1 &
  SERVER=$!
  if ! wait_ready; then
    echo "server for mode $mode did not start; see $OUT/server-$mode-$STAMP.log" >&2
    kill $SERVER 2>/dev/null; wait $SERVER 2>/dev/null
    continue
  fi
  free -m > "$OUT/mem-$mode-$STAMP.txt"
  ( while kill -0 $SERVER 2>/dev/null; do echo "$(date +%T) $(free -m | awk '/Mem:/{print "avail_mb="$7}') $(free -m | awk '/Swap:/{print "swap_used_mb="$3}')"; sleep 30; done ) >> "$OUT/memwatch-$mode-$STAMP.log" &

  # Warm-up request, not recorded.
  python3 bench/loadgen.py --users 1 --requests 1 --task chat --mode warmup \
    --rep 0 --out "$OUT/warmup-$STAMP.csv" >/dev/null

  tegrastats --interval 100 --logfile "$OUT/tegrastats-$mode-$STAMP.log" &
  TEGRA=$!

  for rep in $(seq 1 "$REPS"); do
    for task in $TASKS; do
      for users in $(echo $USERS | tr ' ' '\n' | shuf); do
        echo "$(date +%T) mode=$mode rep=$rep task=$task users=$users start" \
          >> "$OUT/runs-$STAMP.log"
        python3 bench/loadgen.py --users "$users" --requests "$REQS" \
          --task "$task" --mode "$mode" --rep "$rep" --out "$CSV" \
          | tee -a "$OUT/runs-$STAMP.log"
        echo "$(date +%T) mode=$mode rep=$rep task=$task users=$users end" \
          >> "$OUT/runs-$STAMP.log"
      done
    done
  done

  kill $TEGRA 2>/dev/null
  free -m >> "$OUT/mem-$mode-$STAMP.txt"
  kill $SERVER; wait $SERVER 2>/dev/null
  sleep 5
done

echo "done. results in $CSV"
