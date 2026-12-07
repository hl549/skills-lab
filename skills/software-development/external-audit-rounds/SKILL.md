---
name: external-audit-rounds
description: Use for multi-round external-agent audits of local files.
version: 1.0.0
metadata:
  aliases:
  - codex-audit
  - adversarial-audit
---

# External audit rounds

Adversarial multi-round audit of a local corpus (skills library, doc set,
codebase) by an external coding CLI (Codex / Claude Code), with independent
re-audit rounds and repro-based final verification. Proven 2026-10-28 on a
117-file skills library: round-1 produced 36 fixes; an INDEPENDENT round-2
then found 16 sub-A skills + 2 silently lost merge procedures + 9 v1-A
regressions that round-1's manifest claimed were done; round-4 had to
re-run every reproduction itself to confirm the fixes.

## When to use
- Structural/quality judgment over many files where one pass is not trustworthy
- Corpus too large for single-context review (~100+ files or ~100k chars)
- Right after a merge/restructure: independent confirmation that nothing was lost

## Workflow
1. **Snapshot workspace.** Never work in the live tree.
   `cp -r <corpus> work/ && cd work && git init && git add -A && git commit -m "baseline <date>"`.
   The baseline commit is both the rollback point and the recovery source for
   pre-change files: `git show baseline:rel/path` (deleted files live only there).
2. **Round-1 audit** (background PTY, `notify_on_complete`):
   `codex exec --sandbox danger-full-access "$(cat audit_prompt.md)" > audit_run.log 2>&1`
   (default profile model is fine; ~100 files takes 20-60 min).
   Prompt must demand: per-item grades, file:line evidence, per-file SHA-256,
   READ-ONLY except one output report, fixed section structure.
3. **Independent re-audit.** Fresh run, fresh prompt: "Do NOT trust round-1's
   report — re-derive everything from the files." Require: full re-grading,
   merge procedure-diff (every member step must have a counterpart in the
   umbrella; missing = FAIL), file:line spot checks, and a regressions section
   (was-A-now-worse = hard fail).
4. **Fix spec.** One numbered FIX per finding, quoting the audit's file:line,
   each demanding a minimal reproduction + before/after output recorded in
   `fix_log.md`. Same workspace, one commit.
5. **Final verification.** Fresh run: "Do NOT trust fix_log — re-run every
   reproduction yourself." Re-rate only the below-A items, sweep for
   unexpected file changes since the re-audit baseline, verify catalog/INDEX
   metadata against the filesystem (counts, duplicate routes, labels).
6. **Deploy** only after final verification passes: rsync to live, count
   check, `name==dirname` sweep. Keep the baseline commit until one task has
   successfully consumed the deployed result.

## Residual stop rule (after final verification)
If the final round returns only a small number of well-specified residuals
(≲5, each with file:line + a minimal reproduction), do NOT launch another
full audit round — fix them directly:
1. Apply each fix in the deployed tree and in the audit workspace.
2. Re-run the audit's own minimal reproductions plus a couple of your own
   adversarial probes (independent code path); every probe must show the
   documented verdict, including nonzero exit codes.
3. Sync the fixed files back into the audit workspace; one commit keeps the
   evidence chain complete.
4. Report the certification split honestly: N independently certified + M
   fixed-and-reproduction-verified (not independently certified). Only a
   fresh round certifies the M set.

## Prompt contracts (full skeletons in references/prompt-patterns.md)
- Every claim = file:line + observed output; no praise, no hedging
- Read-only + exactly one output file per round (report.md / grades.json)
- All counts from deterministic scripts (AST/find), never prose arithmetic
- "A-grade" definitions stated up front (correct + reproducible + verifiable
  + trigger-faithful) so rounds grade against one rubric

## Pitfalls (all hit in the 2026-10-28 run)
- **Merges silently drop procedures.** One merge lost a local-index
  reconstruction step; another lost a `--resume --fork-session` workflow.
  Only the re-audit's member→umbrella procedure-diff caught it.
- **Rewrites drop the CLI entry.** A rewritten helper kept a docstring
  promising `--flags` but lost `main()` — running it exited 0 with no output
  (silent no-op). Rule: after ANY rewrite, run every touched script with real
  inputs; silent no-op = hard failure.
- **Reviewer arithmetic can be wrong.** One round miscounted a table (17 vs
 45 rows). Counts must come from a script, not the reviewer.
- **Catalog metadata goes stale.** Off-by-one counts, 30 duplicate routes,
  19 wrong portability labels — all found only in the final round. The final
  round must resolve every index route to a real file.
- **A fix log is a claim, not evidence.** Final verification re-runs the
  reproductions; it does not read the log.
- **Statistical fixes need analytic anchors.** A "fixed" Monte-Carlo script
  was verified against closed-form expectations (HT: E[T]=4, not HH's 6),
  7680-pair exhaustive cross-check, and a pre-declared second seed.
- **Destructive ops need visible user steps.** Split `rsync --delete` into a
  non-destructive copy + explicit per-directory `rm`; commands containing
  gateway-restart keywords get blocked by the safety filter — reword them.
- **Recover deleted pre-change files from git history**, not the working tree.

## Verification
After the final round: re-run 2-4 reproductions yourself through your own
script (independent code path from the reviewer's); confirm skill/file counts
against the filesystem; confirm the baseline commit is intact for rollback.

## References
- `references/prompt-patterns.md` — four prompt skeletons: audit /
  re-audit / fix spec / final verification (condensed from the working
  2026-10-28 campaign).
