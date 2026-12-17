#!/bin/zsh
cd /Users/krishna/gandalf
export PYTHONUNBUFFERED=1
LOGDIR=/Users/krishna/gandalf/evals/logs
models=(gpt-5.4 gpt-6.2-sol gpt-6-luna)
for model in $models; do
  stamp=$(date -u +%Y%m%dT%H%M%S)
  log="$LOGDIR/full-paste-${model}-${stamp}.log"
  echo "=== START $model $(date -u +%Y-%m-%dT%H:%M:%SZ) log=$log ===" | tee -a "$LOGDIR/launcher.log"
  ln -sfn "$(basename "$log")" "$LOGDIR/full-paste-${model}.log"
  set +e
  .venv/bin/gandalf eval sweep --mind openai --harness full-paste --model "$model" --pass-at 3 --ceiling 20 > >(tee "$log") 2>&1
  ec=$?
  echo "=== DONE $model exit=$ec $(date -u +%Y-%m-%dT%H:%M:%SZ) ===" | tee -a "$LOGDIR/launcher.log"
  if [[ $ec -ne 0 ]]; then
    echo "WARNING: $model exited $ec — continuing to next model" | tee -a "$LOGDIR/launcher.log"
  fi
done
echo "=== ALL DONE $(date -u +%Y-%m-%dT%H:%M:%SZ) ===" | tee -a "$LOGDIR/launcher.log"
