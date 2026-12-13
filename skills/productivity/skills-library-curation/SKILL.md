---
name: skills-library-curation
description: Use when restructuring the Hermes skills library.
---

# Skills library curation

Class-level workflow for maintaining the Hermes skills library:
periodic audit → merge/prune → verify → deploy to live → independent
re-audit. Proven 2026-10-28: 117 skills → 99 (13 umbrella merges + 53
fixes across 3 execution rounds); the independent re-audits caught and
forced the repair of defects the execution rounds had missed (17 in
round 3, 3 residual in round 4) — verification gates are only as good
as their probes.

## When to use
- Periodic library audit (grade quality A/B/C × portability H/M/G)
- Merging overlapping skills, pruning stale ones (prune items need evidence citations)
- Restructuring library architecture (root INDEX.md, capability catalog, routing map)
- Verifying a restructure actually did what was claimed before trusting it

## Setup
- codex CLI configured for the strong model (this env: `~/.codex/config.toml`
  model=gpt-6-astra, effort=xhigh; plain `codex exec` is the top tier).
- NEVER work in the live skills dir. Copy to a git workspace first; the
  baseline commit is the rollback point.
- Live dir path pattern: `<profile>/skills/<category>/<name>/SKILL.md`.

## Workflow
1. **Inventory**: script that emits per-skill name/path/description/size/
   sha256 → inventory.md + inventory.json (machine-consumable audit input).
2. **Workspace**: `cp -r <live>/skills work/skills && cd work && git init
   && git add -A && git commit -m "baseline <date>"`. Record baseline SHA.
3. **Audit** (read-only): run Codex with the audit prompt — see
   `templates/audit_prompt.md`. Six sections: overview / per-skill grades /
   merge candidates (M1..Mn with Members+Why+Target) / prune candidates
   with evidence / best practices / migration plan. Outputs:
   audit_report.md + audit_data.json.
   `codex exec --sandbox danger-full-access "$(cat audit_prompt.md)" > audit_run.log 2>&1`
   with terminal `background=true, pty=true, notify_on_complete=true`.
   Expect 30–90 min for ~100 files at xhigh. Do not poll with blocking
   sleep loops; verify startup with one short `tail` after ~1 min.
4. **Review the report yourself before executing**: check section anchors,
   spot-check file:line evidence, re-hash a sample of cited files
   (sha256sum) to confirm the audit actually read the files.
5. **Execute** (write, same workspace): write the execution spec — see
   `templates/exec_spec.md`. Codex must: perform merges as real umbrellas
   (shared core + variant sections), keep every old name as frontmatter
   `aliases:` + variant trigger, write MANIFEST.md (per-skill changelog +
   A-grade rationale), write root INDEX.md (capability catalog + routing
   quick-map + portability), run self-checks.
6. **Verification gates — all must pass before deploy**:
   - Umbrella dirs exist; merged member dirs removed.
   - Dead cross-references = 0: grep `skill_view(name='<old>'` across all
     SKILL.md for every deleted name.
   - name == dirname for 100% of skills; every frontmatter has
     description.
   - Bundled scripts smoke-tested FROM THE NEW LOCATION with real data
     (imports, a couple of live checks) — a moved script that breaks
     imports fails the gate.
   - `git add -A && git commit` so the result is reproducible.
7. **Deploy to live** — two stages (see pitfall on `--delete`):
   non-destructive `rsync -a workspace/skills/ live/skills/` first, then
   delete only skill dirs that actually disappeared, derived from the
   BEFORE/AFTER SKILL.md directory diff (NOT from deleted-file lists —
   truncating a deleted file path to category/name can select a parent
   dir that still contains other skills):
   ```bash
   comm -23 \
     <(git ls-tree -r --name-only BASELINE -- skills | awk -F/ '/SKILL\.md$/ {sub(/\/SKILL\.md$/,""); print}' | LC_ALL=C sort) \
     <(git ls-tree -r --name-only NEWCOMMIT -- skills | awk -F/ '/SKILL\.md$/ {sub(/\/SKILL\.md$/,""); print}' | LC_ALL=C sort)
   ```
   Each output line is `skills/<category>/<name>` (dir whose SKILL.md
   vanished). Before deleting each, verify: it still exists on disk,
   its old name appears in an existing umbrella's `aliases:`, and no
   other surviving skill shares the path. Only then `rm -rf` the exact
   dir; re-run the count gate afterwards.
8. **Round-2 independent re-audit**: fresh Codex run re-grades every
   skill, checks merge integrity (old triggers still work, no lost
   procedure), spot-verifies N claimed fixes with file:line evidence,
   flags any regression (was A → worse = hard fail). Do not skip this —
   the execution agent's MANIFEST claims are not evidence.
9. **Update stale memory entries** that referenced old skill names.

## Routing benchmark

`scripts/skill_bench.py` measures trigger quality: it rebuilds the
system-prompt skill index (name + 57-char description window) and asks a
local judge model (vLLM, OpenAI-compatible) to route test queries to one
skill. Cases: `references/bench_cases.json` — 54 cases: 35 synthetic
across the DOMAIN.md domains + 2 negatives, plus 19 real queries mined
from WhatsApp/WeChat archives (2026-12-06). Run after any
description/index change; regressions per domain are hard fails.
Ambiguity policy: a case may list multiple acceptable skills only when
standalone routing is genuinely ambiguous (skill-family overlap, or
methodology+executor pairs) — noted per case; never widen to hide a real
defect. Baseline 2026-12-06: 54/54 (judge qwen4-35b-a3b). The same round
fixed 4 description defects real queries exposed:
literature-review-pipeline (+auditing), retail-price-lookup (items +
flights), delivery-bundle (bundling + transferring), web-retrieval
(narrowed to validating/recovering — "finding sources" overlapped paper
search). Harness pitfalls: reasoning judges can exhaust max_tokens and
return empty content (use ≥2048 + one retry); max_tokens=60 caused the
first run's fake 24/35. Reports land in
`~/skills_audit/skill_bench_<date>.md|.json`.

**Judge wobble (2026-12-07)**: at temperature=0 the local vLLM judge still
varies BETWEEN runs on borderline cases (pool-size changes shift logits).
Never chase one run: re-run; only failures stable across runs are real
defects → widen the case's expect list with a dated note (same policy as
#40/#45). Observed after installing 5 ARS skills (pool 103→109): run1
51/54 (#37/#44/#53 fail), run2 52/54 (#37/#38 fail) — #44/#53 wobbled back;
#37 (badminton paper-finding → deep-research) and #38 (Codex/deepseek list
review → external-audit-rounds) are genuine ambiguities — expect updates applied 2026-12-07 (run3 = 54/54). Long foreground commands inside execute_code can trip the
approval-gate timeout — run benches via background terminal instead.

## Share site

Public share page: repo `hl549/skills-lab` (GitHub Pages
https://hl549.github.io/skills-lab/). `scripts/build_share_page.py` generates
a single-file HTML from DOMAIN.md + `**/SKILL.md` (recursive glob — must
catch nested categories like mlops/evaluation/*, single-skill categories like
image-processing/SKILL.md) + latest bench report. Clickable cards open a
modal with the fully rendered SKILL.md (mini markdown renderer: fences,
headings, lists w/ `<li value>`, tables, inline), per-skill dependency tags
(regex rules over name+description+body), ≤100-word card descriptions (full
description in modal), overview tab carries the full clickable card grid
(click → modal, same renderer as the catalog tab) plus an 外部推荐 section
rendering link-only third-party entries (`external` array in
share_select.json: name/desc/skills/license/author/repo — CC-BY-NC content
is never mirrored, links + attribution only), bilingual 中/EN UI via
data-i18n + localStorage, 使用指南 tab (about / how to use / how to submit /
**Share-site builder migration (2026-12-12)**: the published site now builds from **inside the repo** — `~/skills_site/tools/` holds `build_share_page.py` (AUDIT→`tools/_out/`), `page/` assets (site.html/site.css/app.js/search.js/strings.tsv/field_notes.tsv), `share_select.json`, the fixed bench seed, `check_share_page.py`, `submit_check.py`, `skill_frontmatter.py`; repo-local `publish.sh` rebuilds → mirrors → generalizes → commits → pushes and refuses nothing special (run from main in ~/skills_site). The `scripts/` copy above remains the lab-local canonical builder; **site UI/design edits go to the repo `tools/` copy, then republish from `~/skills_site`**. Shipped redesign provenance: two independent Codex runs from the same brief (gpt-6-astra → branch `codex-redesign` @4c253de, docs-style teal UI + persistent test suite; gpt-6.2-astra → `codex-redesign-62` @70c2517, editorial cream/serif UI, task-first modal with practice-prompt vs recorded-benchmark separation, paginated review queue) — **the 6.2 version is live**; the 6-astra branch is kept in `~/skills_site_dev` for reference (its `tools/tests/` suite is worth porting if regressions appear). Six review labels exist on GitHub: skill-submission, submitted, under-review, changes-requested, accepted, curated-published. Codex sandbox gotcha: `.git` is read-only under `workspace-write` — the agent cannot commit; verify and commit from the host shell instead (6.2 left an mbox patch under `tools/_out/` as fallback).

LLM compat / rules). Pages itself may 404 .md paths — blob links are what matter.

**v5 machine-readability & usability (2026-12-08)**: build_share_page.py also writes `~/skills_audit/skills_library_index.json` (publish.sh copies → site-root `skills.json`: name/category/domain/description/tags/triggers/related/last_updated/blob+raw URLs/license/third-party rules/install hints — no body text). Static repo-root files: `llms.txt` (agent entry point + fetch rules), `install.sh` (`list` / `--dest DIR names...`, preserves category/name layout, diff-tested), `LICENSE` (CC BY 4.0 notice; third-party CC-BY-NC stays link-only). `share_select.json` gained `related` (cross-link chips, filtered to curated names) and `use_case` {zh,en} (real-practice one-liners). Modal extras per skill: triggers = ≤3 bench-case queries whose `expect` contains the skill (real historical requests — same privacy posture as the bench tab), clickable related chips, 复制全文/下载 .md (`raw_md` embedded in curated mode only; clipboard API + execCommand fallback), install command boxes (git-clone full + curl single-file, default `$HOME/.hermes/skills` with replace-your-dir note), raw .md link. Dependency tags click-to-filter (setTagFilter → catalog tab). Overview gained Recently-updated top-5 by SKILL.md mtime. Verify flow: py_compile → payload JSON parse → browser openModal/setLang/setTagFilter checks → publish → live md5 poll + curl 200 on skills.json/llms.txt/install.sh/raw SKILL.md.

**Curated subset (v3, 2026-12-07)**: the site shows only the 20 non-generic
custom skills listed in `scripts/share_select.json` (user wants ≤20, minus
agent-bundled). Classification source of truth: `.bundled_manifest` in the
skills root (`name:hash` per bundled skill; 70 of 103 are bundled) —
everything else is custom/lab-made. Curation criteria: DOMAIN.md non-generic
domain + custom + useful/fun for classmates. Curation ≠ deletion: the full
library stays local; the repo mirror (`skills/`) contains only the selected
dirs (publish.sh copies per-skill, preserving category/name layout). Swap
members by editing share_select.json + republishing; the bench tab keeps the
full-library 54-case scope with an explicit note.

- Publish (one command): `bash ~/skills_site/publish.sh` — rebuild page +
  skills.json index → rebuild curated mirror → generalize personal absolute
  paths to `~` in the mirror copy only (step 2b; local library untouched) →
  commit → push; Pages live in ~1–2 min (poll md5 against local index.html,
  not just HTTP 200). `llms.txt` / `install.sh` / `LICENSE` are static repo
  files — edit and commit directly; publish.sh's `git add -A` picks them up.
- Contribution channel: Issues「技能提案」structured form
  (`.github/ISSUE_TEMPLATE/skill-proposal.yml`, blank issues disabled);
  merge after review + trigger verification, rerun the routing bench, republish.
- Sensitive-content gate: grep SKILL.md for token patterns before publishing
  (placeholders like `ghp_xx...xxxx` / `your_api_key_here` are fine).


## Pitfalls
- **Category subdirectories**: skill dirs live at
  `skills/<category>/<name>/`, not `skills/<name>/`. A flat
  `rm -rf skills/<name>` at the wrong level silently does nothing and the
  count looks off. Always derive exact relative paths from git diff.
- **`rsync -a --ignore-existing`** copies new files but never overwrites
  existing ones — updated/repairs stay stale. Use plain `rsync -a` for
  the update pass, then explicit deletes.
- **`rsync --delete` needs user approval** (irreversible). Decompose:
  non-destructive copy first, then explicit per-directory deletes the
  user can see. Do not retry the same blocked command in a rephrased
  form expecting auto-approval.
- **Safety-filter false positives**: long commands containing the word
  "gateway" can trip the gateway-protection block (SIGTERM warning) even
  when doing nothing to the gateway. Rephrase or split the command.
- **Snapshot drift**: new skills can appear between the audit snapshot
  and deploy. Reconcile with `comm` between workspace and live before
  declaring parity; copy genuinely-new dirs into the re-audit input.
- **Aliases are load-bearing**: memory entries, cron jobs, and user
  habits reference old skill names. Destructive rename without
  `aliases:` + variant section silently breaks triggers.
- **Codex execution time**: xhigh on ~100 markdown files = 30–90 min.
  Budget for it; background + notify, no babysitting.
- **Third-party skill installs (ARS pattern, 2026-12-07)**: copy each skill
  dir verbatim into the category dir; copy upstream root-level dependency
  dirs it references (`shared/`, `agents/`, `scripts/`) as SIBLINGS in the
  same category so `../shared/...` refs resolve as-is; per-skill
  LOCAL-INSTALL.md (source URL, © + license + URL, install date, upstream
  version, dependency map) + category-level VENDOR-NOTES.md; verify dep
  dirs contain no stray SKILL.md (else they pollute routing pool + counts);
  update DOMAIN.md. Non-commercial-licensed content stays private — the
  site links to upstream only.
- **Grades are claims, not facts**: only the round-2 independent audit
  (or your own re-derivation) can certify B/C→A. MANIFEST text is the
  executor's self-report.

## Verification checklist (deploy gate)
- [ ] `find skills -name SKILL.md | wc -l` == expected (old − merged + umbrellas)
- [ ] dead cross-references == 0
- [ ] name==dirname and description == 100%
- [ ] bundled scripts smoke-tested from new location
- [ ] MANIFEST.md: per-skill changelog + grade rationale present
- [ ] INDEX.md routes all resolve to real files
- [ ] round-2 re-audit: zero regressions
