# Prompt skeletons — external audit rounds

Condensed from the working 2026-10-28 skills-library campaign
(117 files, gpt-6-astra xhigh, 4 rounds). Adapt names/paths to the corpus.
Always pass via `codex exec --sandbox danger-full-access "$(cat <prompt>.md)"`
in a background PTY with notify_on_complete.

## Round 1 — initial audit (read-only, one output)

```
# Task: audit <corpus description>
Scope: <dir> only. Read-only; write ONLY <output>.md (+ <data>.json).
For every item:
- Quality grade A/B/C: A = no known-wrong commands/claims, reproducible
  (pinned versions, self-contained scripts, honest failure paths),
  verifiable (read-back step), trigger-faithful (description first 57 chars
  match the real trigger). B = missing exactly one. C = materially wrong.
- Portability H/M/G: H = platform tool contract required, M = environment-
  specific, G = portable procedure.
- Per-file SHA-256. Every claim = file:line evidence.
Output sections: 1 overview (counts by category, from a deterministic script),
2 per-item grades, 3 merge/consolidation candidates (members/why/target/name),
4 prune or repair candidates with evidence quotes, 5 transferable best
practices, 6 migration plan (what to drop/keep, target count).
Be adversarial and specific. No praise, no hedging.
```

## Round 2 — independent re-audit (after restructure/fixes)

```
# Round-N audit: verify the restructured library
The corpus changed per <manifest>. Do NOT trust the manifest claims —
re-derive everything from the files. Read-only; write ONLY roundN_report.md
+ roundN_grades.json.
1. Re-rate EVERY active item against the same rubric (paste rubric).
   grades.json: [{name, quality, portability, rationale<=25 words}].
2. Merge integrity — per umbrella: do old triggers still work (frontmatter
   aliases + named variant covering the member's core procedure)? Flag any
   LOST procedure (a v1 member step with no counterpart in the umbrella,
   excluding content intentionally removed as wrong per round-1 §4).
   Pre-change files: `git show baseline:<path>`.
3. Spot-verify K fixes by reading the actual files: PASS/FAIL + file:line.
4. Catalog/INDEX accuracy: every route resolves; counts match filesystem;
   no duplicate entries; labels honest.
5. Regressions — was-A-now-worse items = hard fail; list all.
6. Remaining sub-A: name each with its single blocking defect.
7. Verdict — one line: <target-grade> YES/NO + limiting number.
Include minimal read-only reproductions (bash/python snippets) for every
silent-failure or crash claim.
```

## Round 3 — fix spec (execution, evidence-gated)

```
# Round-N fixes: bring the corpus to <target> (EXECUTION)
Round-(N-1) found <findings> (roundN-1_report.md). Fix ALL, exactly as
specified, with evidence. Do not restructure anything else. Work in <dir>.
For every FIX run the round-(N-1) reproduction BEFORE and AFTER and record
both outputs in fix_log.md.
### F1 — <skill/file>:<lines>
<one-paragraph defect from the audit + required behavior>. Repro command:
<copy from audit>. If the pre-change source is needed, recover with
`git show baseline:<path>`.
...
## Output
- fix_log.md: per FIX — what changed (file:line), before/after reproduction
  output for every code bug, verify one-liner results.
- git add -A && git commit at the end.
```

## Round 4 — final verification (adversarial, no-trust)

```
# Final verification: did round-N fixes actually land?
Round-(N-1) audit: <counts> sub-A + <n> regressions. Round-N claims all
fixed (fix_log.md, commit <sha>). Do NOT trust fix_log — re-run every
reproduction yourself. Read-only; write ONLY final_report.md.
1. Re-run the <n> code-bug reproductions exactly (quote snippets). Each
   must now behave per the fix spec.
2. Re-rate ONLY the round-(N-1) sub-A items + regression rows: new grade +
   the specific check that changed, file:line.
3. Lost-procedure re-check (list each explicitly).
4. Catalog final state: counts match filesystem; all routes resolve;
   exactly-once rule; portability corrections applied (spot-check n).
5. No-regressions sweep: git log diff since <baseline>; list any touched
   file outside the fix scope.
6. Final grade distribution for the whole corpus.
7. Verdict — one line.
Be adversarial. Evidence = file:line + observed output.
```

## Operating notes
- One workspace = one git repo; baseline commit = rollback + recovery source.
- Background PTY + notify_on_complete; check `tail` of the run log ~60-90s
  in to confirm normal startup (no sandbox hang).
- Counts always from deterministic scripts (find/AST), never reviewer prose.
- Statistical fixes: require analytic expectation + large-n simulation +
  pre-declared second seed.
- A fix is verified only by re-running its reproduction through an INDEPENDENT
  code path (your own script, not the reviewer's snippet verbatim).
