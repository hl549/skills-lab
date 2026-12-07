---
name: repo-selfserve-english
description: Use when making a repository usable in English.
version: 2.0.0
---


# Repository Englishization

Triggers: Englishize repo, translate all outputs, English self-serve README, non-Chinese collaborators.

1. Inspect the actual repository, revision/status and user scope. Choose documentation/comments only, or all user-visible output including CLI help, logs, prompts and generated reports. Changing an LLM output-language instruction is a behavior change; include it when the user requested all outputs, preserve it for a docs-only task. Record intentional language exceptions and schema/field-name compatibility.
2. Read the implemented workflow and entry points before drafting a brief; do not import steps from another repository. List selected files, expected language, unchanged interfaces and acceptance commands. A coding worker is optional; `external-coding-agents` can supply one when requested. Do not mandate delegation, commits or pushing.
3. Translate in place, preserving technical meaning, data, identifiers and source quotations. Keep README commands aligned with real argument parsers, environment variables and available files. A simple flowchart plus runnable steps can help, without forcing an existing README into one fixed layout.
4. Scan selected files for CJK with `rg`, classify matches, and execute representative CLI/help/output fixtures using the repository's pinned environment. Check JSON/config syntax and Python compilation where relevant. Read generated outputs to verify language as well as schema/behavior; compare both code and documentation diff.
5. Correct omissions and report the checked scope. A worker's completion message is not evidence of a commit/push. If delivery includes those actions, stage only intended files, inspect the commit and compare local/remote SHA; git ls-remote proves read connectivity, not write authorization. Otherwise leave a reviewable working-tree diff.

Historical run observations (2026-10) are examples, not host credentials or current repository state. Any external-worker/repository runtime not inspected is unverified (2026-10-28).
