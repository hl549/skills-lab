# fulltext_txt slug naming (verified cost, 2026-11)

The recheck step locates extracted text by `fulltext_txt/<slug>.txt` where
slug = `re.sub(r'[^A-Za-z0-9]', '_', doi)`, e.g. DOI `10.1063/1.1566754` →
`10_1063_1_1566754.txt`. **No `doi_` prefix.**

Failure mode: a PDF is extracted under a prefixed name (e.g.
`doi_10_1063_1_1566754.txt`); the recheck's `has_txt()` check finds no file,
silently skips the paper (and any resume re-run skips it again), and the
deliverable ships that paper at the wrong evidence tier with no error.

Verified cost in the bubbly-flow run: one misnamed local seed PDF cost an
extra full LLM round-trip plus a manual re-dedup of the recheck JSONL.

Rule: whenever extracting text (OA download or local reference PDF), name the
output file from the raw DOI with no prefix; `mv` any pre-existing prefixed
names before launching the recheck.
