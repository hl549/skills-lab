# Review-mode details

For tables, send canonical rows and source passages with stable DOI/SKU IDs; for prose, send the whole section and its inline citations with the same evidence. Chunk only at section/claim boundaries and record omitted scope. Keep the same bytes across independent reviewers. Reviewer's citation corrections are also claims: check the primary paper, arXiv/Crossref metadata, or a seed paper's references before adopting them.

For missing lineage references, keep unverified leads in a separate appendix; do not fabricate a title or plausible DOI. Reconcile alternate legacy DOIs only with identity evidence. Literature evidence tiers/coverage come from literature-review-pipeline; a 30k-character excerpt is partial full text, never full coverage. Mechanism distinctions matter (dissolution, desorption/growth and plume collapse are not interchangeable).

For narrow rechecks, include the changed claim, expected behavior and primary evidence without an instruction to rubber-stamp it. Count structured records with JSON/AST, not regex row starts. Generate parallel formats from one canonical source, and copy updated evidence before rechecking. Record exact dated measurements instead of claiming a universal drift bound.

Fallback: select only available reviewers through an explicit adapter option; save unavailable/degraded status and do not retry indefinitely. A requested dual review remains incomplete with one response. Mechanical fixes still need deterministic affected checks; model reruns are useful when claim meaning/coverage changes. Keep fresh model/vendor contracts in run metadata, not timeless instructions. Save HTTP status and a redacted response excerpt for debugging without credentials.
