---
name: codebase-inspection
description: Use when measuring repository code composition.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms:
- linux
- macos
- windows
metadata:
  hermes:
    tags:
    - LOC
    - Code Analysis
    - pygount
    - Codebase
    - Metrics
    - Repository
    related_skills:
    - github-repo-management
prerequisites:
  commands:
  - python3
---


## Preflight and acceptance

Run all commands from the same repository root; preflight the exact `.venv-metrics/bin/pygount` executable after installation. Install pygount in an isolated environment, pin its validated version and record exclusions plus the exact repository revision. Reopen machine-readable results, reconcile included file counts with the selected file list, and manually check a representative code/comment/blank fixture. Distinguish physical lines from logical statements; generated/duplicate classification is heuristic. Record skipped/binary files and tool errors; do not suppress failures or equate LOC with quality.

Unless a dated check is stated, service/CLI examples below are **unverified (2026-10-28)** on this host. Discover the installed help/schema, pin the validated release/environment, and record skipped checks instead of reporting success.

# Codebase Inspection with pygount

Analyze repositories for lines of code, language breakdown, file counts, and code-vs-comment ratios using `pygount`.

## When to Use

- User asks for LOC (lines of code) count
- User wants a language breakdown of a repo
- User asks about codebase size or composition
- User wants code-vs-comment ratios
- General "how big is this repo" questions

## Prerequisites

```bash
cd /path/to/repo
python3 -m venv .venv-metrics
.venv-metrics/bin/python -m pip install pygount==2.0.0
test -x .venv-metrics/bin/pygount || { echo "Missing .venv-metrics/bin/pygount" >&2; exit 1; }
.venv-metrics/bin/pygount --version
```

## 1. Basic Summary (Most Common)

Get a full language breakdown with file counts, code lines, and comment lines:

```bash
cd /path/to/repo
.venv-metrics/bin/pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,.venv-metrics,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

**IMPORTANT:** Always use `--folders-to-skip` to exclude dependency/build directories, otherwise pygount will crawl them and take a very long time or hang.

## 2. Common Folder Exclusions

Adjust based on the project type:

```bash
# Python projects
--folders-to-skip=".git,venv,.venv,.venv-metrics,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"

# JavaScript/TypeScript projects
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"

# General catch-all
--folders-to-skip=".git,node_modules,venv,.venv,.venv-metrics,__pycache__,.cache,dist,build,.next,.tox,vendor,third_party"
```

## 3. Filter by Specific Language

```bash
# Only count Python files
.venv-metrics/bin/pygount --suffix=py --format=summary .

# Only count Python and YAML
.venv-metrics/bin/pygount --suffix=py,yaml,yml --format=summary .
```

## 4. Detailed File-by-File Output

```bash
# Default format shows per-file breakdown
.venv-metrics/bin/pygount --folders-to-skip=".git,node_modules,venv,.venv-metrics" .

# Sort by code lines (pipe through sort)
.venv-metrics/bin/pygount --folders-to-skip=".git,node_modules,venv,.venv-metrics" . | sort -t$'\t' -k1 -nr | head -20
```

## 5. Output Formats

```bash
# Summary table (default recommendation)
.venv-metrics/bin/pygount --format=summary .

# JSON output for programmatic use
.venv-metrics/bin/pygount --format=json .

# Pipe-friendly: Language, file count, code, docs, empty, string
.venv-metrics/bin/pygount --format=summary . 2>/dev/null
```

## 6. Interpreting Results

The summary table columns:
- **Language** — detected programming language
- **Files** — number of files of that language
- **Code** — lines of actual code (executable/declarative)
- **Comment** — lines that are comments or documentation
- **%** — percentage of total

Special pseudo-languages:
- `__empty__` — empty files
- `__binary__` — binary files (images, compiled, etc.)
- `__generated__` — auto-generated files (detected heuristically)
- `__duplicate__` — files with identical content
- `__unknown__` — unrecognized file types

## Pitfalls

1. **Always exclude .git, node_modules, venv** — without `--folders-to-skip`, pygount will crawl everything and may take minutes or hang on large dependency trees.
2. **Markdown shows 0 code lines** — pygount classifies all Markdown content as comments, not code. This is expected behavior.
3. **JSON files show low code counts** — pygount may count JSON lines conservatively. For accurate JSON line counts, use `wc -l` directly.
4. **Large monorepos** — for very large repos, consider using `--suffix` to target specific languages rather than scanning everything.
