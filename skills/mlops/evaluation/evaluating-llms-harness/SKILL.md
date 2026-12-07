---
name: evaluating-llms-harness
description: Use when benchmarking language models.
version: 2.0.0
---


# Reproducible LM evaluation

Triggers: lm-eval, evaluation harness, MMLU, GSM8K, checkpoint evaluation, compare model quality.

## Shared procedure

1. Create an isolated Python environment; install `lm_eval==0.4.13` with the required backend extras. Pin the resolved dependency lock and model/tokenizer/dataset revisions. Record GPU/driver, task config, template, few-shot count, seed and precision. Do not install GPU stacks into a shared environment.
2. Check `lm-eval --help`, `lm-eval run --help`, `lm-eval ls tasks`. This release's two CLI entry points route to the same parser; use the canonical `lm-eval run` form consistently. Wheel source verified 2026-10-28; SHA256 `5daaa1973bf874005f64f28d3834b875f6886f0d6475878e6a6c821994a5286a`. Full model execution is unverified (2026-10-28) on this host without Torch/datasets/model assets.
3. First run the bundled two-record fixture with the dummy backend. Copy `scripts/tiny_task.yaml` and `fixture.jsonl` to a new run directory, set YAML data_files.test to the absolute fixture path, then use the command below. This tests plumbing, not model quality. Reopen the emitted results and sample logs; confirm two examples, finite acc in [0,1], seed and task version. Repeat with the same lock/seed and compare metrics. A model smoke run should then use the intended backend with a small `--limit`; never report that subset as a full benchmark.
4. Use a fresh output directory per full run. Run the exact task protocol without the smoke limit; inspect actual metric keys (often include filter suffixes), sample counts, answer extraction and stderr. An exit code or plausible score alone is insufficient.
5. For periodic evaluation, export model AND tokenizer to `checkpoints/step-100`, then call `bash "$SKILL_ROOT/scripts/eval_checkpoint.sh" checkpoints/step-100 results/step-100 hellaswag`. Pass a complete path once; no added step/checkpoint prefix. Capture process failure; do not use unchecked os.system.

```bash
lm-eval run --model dummy --include_path ./smoke-task \
  --tasks library_smoke --num_fewshot 0 --seed 17 \
  --limit 2 --output_path ./smoke-results --log_samples
```

`SKILL_ROOT` is this skill's absolute directory. The smoke-task directory contains the edited YAML and fixture only. For HF use `--model hf --model_args pretrained=EXACT_CHECKPOINT_DIRECTORY`; download remote models at pinned revisions first. Select the model's actual compatible hardware, not a universal CUDA/dtype recipe.

See [workflow variants](references/workflows.md) for tracking, comparison, vLLM, APIs, code evaluation and troubleshooting. [Upstream CLI](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/interface.md) is moving documentation; the pinned installed help/source is the release contract.
