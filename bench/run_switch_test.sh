#!/bin/bash
# Step 6 test: quiet -> busy -> quiet chat traffic, 3 policies x REPS repeats.
# Policies: always none, always draft, and the load-aware switch.
# Run on the Jetson from the repo root, inside tmux (about 1.5 hours):
#   sudo jetson_clocks
#   bash bench/run_switch_test.sh
# Quick test: REPS=1 PHASES="1:30,8:30,1:30" bash bench/run_switch_test.sh
set -u

LLAMA=${LLAMA:-$HOME/llama.cpp/build/bin/llama-server}
MODELS=${MODELS:-$HOME/models}
TARGET=$MODELS/Qwen_Qwen3-4B-Q4_K_M.gguf
DRAFT=$MODELS/Qwen_Qwen3-0.6B-Q4_K_M.gguf
REPS=${REPS:-3}
PHASES=${PHASES:-"1:180,8:180,1:180"}
POLICIES=${POLICIES:-"none draft switch"}
THRESHOLD=${THRESHOLD:-4}
OUT=${OUT:-results/raw}
STAMP=$(date +%Y%m%d-%H%M%S)
CSV=$OUT/trace-$STAMP.csv
LOG=$OUT/switch-runs-$STAMP.log
mkdir -p "$OUT"

exec 9>/tmp/run_sweep.lock
if ! flock -n 9; then
  echo "another sweep or switch test is already running; stop it first" >&2
  exit 1
fi
if pgrep -x llama-server >/dev/null; then
  echo "a llama-server is already running; stop it first (pkill llama-server)" >&2
  exit 1
fi

COMMON="-m $TARGET -ngl 99 -np 8 -c 8192 -fa on -ctk q8_0 -ctv q8_0 -lm dio -cram 0 --port 8080"
server_args() {
  case $1 in
    none)  echo "$COMMON" ;;
    draft) echo "$COMMON -md $DRAFT -ngld 99 -ctkd q8_0 -ctvd q8_0 --spec-type draft-simple" ;;
  esac
}

drop_caches() {
  sync
  echo 3 | sudo -n tee /proc/sys/vm/drop_caches >/dev/null 2>&1 || \
    echo "warning: could not drop caches" >&2
}

wait_ready() {
  for _ in $(seq 1 240); do
    curl -sf "http://127.0.0.1:$1/health" >/dev/null && return 0
    sleep 1
  done
  return 1
}

tegrastats --interval 100 --logfile "$OUT/tegrastats-switchtest-$STAMP.log" &
TEGRA=$!

for policy in $POLICIES; do
  if [ "$policy" = "switch" ]; then
    python3 bench/switch_proxy.py --threshold "$THRESHOLD" \
      --log "$OUT/switch-events-$STAMP.csv" --server-log "$OUT/server-switch-$STAMP" \
      > "$OUT/proxy-$STAMP.log" 2>&1 &
    SERVER=$!
    PORT=8081
  else
    drop_caches
    # shellcheck disable=SC2046
    $LLAMA $(server_args "$policy") > "$OUT/server-trace-$policy-$STAMP.log" 2>&1 &
    SERVER=$!
    PORT=8080
  fi
  if ! wait_ready $PORT; then
    echo "policy $policy did not start" | tee -a "$LOG" >&2
    kill $SERVER 2>/dev/null; pkill llama-server; wait $SERVER 2>/dev/null
    continue
  fi
  for rep in $(seq 1 "$REPS"); do
    echo "$(date +%T) policy=$policy rep=$rep start" >> "$LOG"
    python3 bench/trace.py --policy "$policy" --rep "$rep" --phases "$PHASES" \
      --url "http://127.0.0.1:$PORT/v1/chat/completions" --out "$CSV" | tee -a "$LOG"
    echo "$(date +%T) policy=$policy rep=$rep end" >> "$LOG"
  done
  kill $SERVER 2>/dev/null; wait $SERVER 2>/dev/null
  pkill llama-server 2>/dev/null
  sleep 5
done

kill $TEGRA 2>/dev/null
echo "done. results in $CSV"
