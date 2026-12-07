# Task: Audit the skills library (READ-ONLY)

Audit every skill under `skills/` (N skills total; inventory in
`inventory.md`/`inventory.json`). Read-only: you may ONLY create
`audit_report.md` and `audit_data.json` in the repo root. Do not modify
any skill file.

## Rating rubric
- **Quality**: A = correct, reproducible (pinned versions, self-contained
  scripts, honest failure paths), verifiable (read-back step),
  trigger-faithful (description matches what the skill actually does).
  B = mostly right but missing one of those. C = materially wrong or
  unverifiable.
- **Portability**: H = Hermes-only contract; M = environment-specific
  (OS/hardware/external project); G = portable procedure.

## Requirements
1. **Every skill**: grade + one-sentence rationale + file:line evidence
   for any claim. Verify file contents by reading them — do not trust
   the inventory description.
2. **Merge candidates** (numbered M01, M02, ...): for each — Members
   (exact skill names), Why (overlapping triggers/procedures), Merge into
   (target dir), Suggested umbrella name. Only merge when trigger
   overlap is real, not thematic.
3. **Prune candidates**: each MUST cite file:line evidence (dead script
   paths, wrong API claims, contradictory runbooks, fabricated examples).
   A prune without evidence is rejected.
4. **Best practices** extracted: 5–10 transferable lessons from the good
   skills.
5. **Migration plan**: what to strip (Hermes internals), what to keep,
   target skill count, and a portability tiering of the result.

## Output
- `audit_report.md`: 6 sections — 1 overview, 2 per-skill grades,
  3 merge candidates, 4 prune candidates with evidence, 5 best
  practices, 6 migration plan.
- `audit_data.json`: `[{"name","path","quality","portability",
  "rationale","evidence"}]` — machine-consumable, one entry per skill.

Be adversarial and specific. Evidence = file:line. No praise.
