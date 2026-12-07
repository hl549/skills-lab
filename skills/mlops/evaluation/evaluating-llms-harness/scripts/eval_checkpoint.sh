#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
  echo "usage: eval_checkpoint.sh COMPLETE_HF_DIRECTORY NEW_OUTPUT_DIR [TASK]" >&2
  exit 2
fi
checkpoint=$(realpath "$1")
output=$2
task=${3:-hellaswag}
[ -f "$checkpoint/config.json" ] || { echo "missing HF config.json" >&2; exit 2; }
case "$checkpoint" in *,*) echo "checkpoint path cannot contain comma (model_args delimiter)" >&2; exit 2;; esac
[ ! -e "$output" ] || { echo "output already exists; choose a new run directory" >&2; exit 2; }
exec lm-eval run --model hf --model_args "pretrained=$checkpoint"   --tasks "$task" --num_fewshot 0 --batch_size 1   --seed 17 --output_path "$output" --log_samples
