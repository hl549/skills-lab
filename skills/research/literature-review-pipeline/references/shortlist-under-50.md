# Shortlist size: user accepts <50 papers

## When to Use
When `lit-pool-triage`'s default target (50–100) is about to be exceeded or the user signals the pool can be smaller.

## The nuance (user-confirmed)
The standing preference is a 50–100 paper review pool, reranked by the user's central question with lineage classics force-retained. **However, the user explicitly accepts <50 papers** when the core/lineage papers are present. Verbatim acceptance (bubble-plume refocus, 2026-09-03):

> "没事少于五十篇也问题不大，直接按分数切没问题，只要核心论文在就行"

Translation: fewer than 50 is fine; just cut on the rerank score directly; it's OK as long as the core (lineage) papers are in the set.

## How to apply
- Don't pad the pool back up to 50 to hit the lower bound.
- Cut directly on the `focus_score` threshold (e.g. `>= 5`) and add the seed + core lineage classics.
- Accept the resulting count even if it lands ~30–40.
- The review is judged on coverage of the central question + lineage presence, not on hitting 50.

## Concrete instance (bubble-plume volume-change refocus)
- 281 screened → reranked by "volume-change impact" relevance → final shortlist = **36 papers**:
  - 26 with `focus_score >= 5`
  - + seed (Domingos & Cardoso 2013)
  - + 9 core lineage classics (force-retained even if low-scored)
- Downstream: field extraction, xlsx build, and dual-cloud audit all run on the 36-paper shortlist, not the full pool.

## Related pitfall
Old pre-2005 lineage classics often have **no abstract in OpenAlex/Crossref/Semantic Scholar** (3 sources all empty). Keep them in the shortlist by title/DOI, mark the abstract "not in indexed sources" — do NOT fabricate or drop them to force a cleaner pool. Pair with `abstract-backfill`.
