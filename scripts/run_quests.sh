#!/usr/bin/env bash
# Run several quest episodes in parallel with a spend watchdog.
#   [SUFFIX=-retry1] scripts/run_quests.sh CAP_USD OUT_PREFIX "SEED..." -- <h1 quest options without --seed/--output>
# OpenRouter runs are capped on the account balance; Anthropic runs on the cost
# computed in trials.jsonl (the balance is not readable). Stopping sends SIGINT,
# which h1 turns into a recorded abort.
set -u
cd "$(dirname "$0")/.."
CAP=$1; PREFIX=$2; SEEDS=$3; shift 3; [ "${1:-}" = "--" ] && shift
set -a; . ./.env >/dev/null 2>&1; set +a
openrouter=0; [[ " $* " == *" --backend openrouter "* ]] && openrouter=1
credit() { curl -s https://openrouter.ai/api/v1/credits -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  | python -c "import json,sys;d=json.load(sys.stdin)['data'];print(d['total_credits']-d['total_usage'])"; }
computed() { python - "$@" <<'PY'
import json, os, sys
print(round(sum(json.loads(l)["completion"].get("cost_usd") or 0 for d in sys.argv[1:]
                for l in (open(os.path.join(d, "trials.jsonl")) if os.path.exists(os.path.join(d, "trials.jsonl")) else [])), 4))
PY
}
[ $openrouter = 1 ] && START=$(credit) && echo "start credit $START"
pids=(); outs=()
for seed in $SEEDS; do
  out=results/${PREFIX}-s${seed}${SUFFIX:-}
  python -m maze_bench.h1 quest "$@" --seed "$seed" --output "$out" > /dev/null 2> "$out.log" &
  pids+=($!); outs+=("$out")
done
while true; do
  alive=0; for p in "${pids[@]}"; do kill -0 "$p" 2>/dev/null && alive=1; done
  [ $alive = 0 ] && break
  sleep 60
  if [ $openrouter = 1 ]; then SPENT=$(python -c "print(round($START-$(credit),4))"); else SPENT=$(computed "${outs[@]}"); fi
  echo "$(date +%T) spent $SPENT"
  if python -c "import sys; sys.exit(0 if $SPENT > $CAP else 1)"; then
    echo "CAP EXCEEDED, stopping"; for p in "${pids[@]}"; do kill -INT "$p" 2>/dev/null; done; break
  fi
done
wait
for out in "${outs[@]}"; do mv "$out.log" "$out/stderr.log" 2>/dev/null; done
echo "computed spend $(computed "${outs[@]}")"
[ $openrouter = 1 ] && echo "end credit $(credit)"
