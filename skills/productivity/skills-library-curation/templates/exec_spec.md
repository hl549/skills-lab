# Task: Execute the restructure (WRITE, in this workspace only)

You previously audited this library (`audit_report.md`, `audit_data.json`
in this repo). Now EXECUTE the restructure in `skills/` in place.

## Phase 1 — Merges (M01..Mn from the audit)
For each merge group:
1. Create the umbrella skill dir with a single SKILL.md:
   - frontmatter: `name:` = umbrella (== dirname), `description:` =
     class-level trigger (one sentence), `metadata.aliases:` = every
     member name (so old triggers keep working).
   - body: one **shared core** section (the procedure all members share)
     + one **variant section per member** (its distinct steps, kept
     faithful to the original).
2. Copy all members' supporting files (scripts/references/templates)
   into the umbrella, de-duplicated; for scripts from outside the skills
   tree, copy them in AND add a `helper-provenance.json` with sha256
   hashes so the umbrella is self-contained.
3. **Delete the merged member directories.**
4. If members contradict each other on numbers/behavior, reconcile to
   the evidence-backed value and note the reconciliation in MANIFEST.md.

## Phase 2 — Standalone repairs
Apply the prune/fix list from the audit (P01..Pnn) to skills NOT in a
merge group: fix wrong commands/APIs, add missing bundled scripts,
remove fabricated claims, add verification/read-back steps.

## Phase 3 — Library architecture
- Root `skills/INDEX.md`: routing quick-map (request type → skill),
  capability catalog by category (skill | capability | primary
  triggers | portability G/M/H), and a note that old names are umbrella
  aliases.
- Keep Hermes-internal skills in a clearly-labeled category; mark them
  non-portable.

## Phase 4 — Self-checks (must all pass)
- `name == dirname` for every skill; every frontmatter has description.
- No dead cross-references: no `skill_view(name='<deleted>'` anywhere.
- INDEX.md links all resolve; no skill listed twice.
- MANIFEST.md: one line per changed skill — action (merged-into /
  upgraded / rewritten), what changed, A-grade rationale.

Do NOT touch files outside this workspace. Commit is done by the caller.
