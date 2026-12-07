# Pipeline commands and limitations

Run from a task workdir with `PAPER_WORKDIR` set; below `S` is the absolute umbrella scripts directory. Copy examples/config.json, examples/profiles.json and examples/extraction-prompt.txt from the skill to that workdir before the commands. Models and endpoints must be configured/probed; service execution unverified (2026-10-28).

```bash
python "$S/resolve_issns.py" "Journal of Fluid Mechanics"
python "$S/cite_graph.py" --seed 10.1017/jfm.2012.522 --depth 2 --directions cites,refs --cites-per-seed 25 --refs-to-resolve 18 --out cite.json
python "$S/fetch_papers.py" --profile example --days 7 --out journal.json
python "$S/merge_candidates.py" --in cite_flat.json journal.json --tags cite,journal --out combined.json
python "$S/filter_papers.py" --profile example --candidates combined.json --out filtered.json
python "$S/abstract_backfill.py" filtered.json --out filled.json --local-dir .
python "$S/extract_fields.py" --pool filled.json --prompt extraction-prompt.txt --out fields.jsonl
python "$S/papers_to_excel.py" --filtered filled.json --out articles.xlsx
python "$S/make_digest.py" --topic "YOUR TOPIC" --filtered filtered.json --out digest.md
```

`cite_graph.py` caches source responses under the task workdir; caches are dated observations, not free/current API guarantees. Its traversal has explicit caps and reference depth 1 by default; JSON retains failed branches and bounded coverage. The flat output includes forced-keep seeds. Do not claim exhaustive search. `fetch_papers.py` caps journal pages and arXiv records; split a broad review into smaller date windows when capped. Errors return incomplete. Per-journal queries avoid one high-volume journal crowding out others; the recovered implementation does not provide an additional locations.source.issn query. Add an explicit secondary query only after contract verification.

`filter_papers.py` preserves rejected and unscored records; incomplete batches are not scored zero. Its scoring calls are not resumable; save separate bounded input batches if interruptions matter. `extract_fields.py` retains the original abstract extraction logic with an explicit prompt file, stable keys and coverage; it is not a full-text extractor. Adapt prompts/fields to the selected topic and inspect identity/order and every precise claim before use. Run new workdir/checkpoint for changed inputs or prompts. `make_digest.py --topic TOPIC --language LANGUAGE` generates a brief (default Simplified Chinese); audit each summary against supplied abstracts; do not infer absent results. Its output is a draft until this audit passes.

Provider contracts checked 2026-10-28: [Semantic Scholar Graph API](https://api.semanticscholar.org/api-docs/graphs), [OpenAlex filters](https://help.openalex.org/api/filtering/). S2 batch payload: `{"ids":["DOI:10.x/example"]}`, POST `/graph/v1/paper/batch?fields=abstract,externalIds,title`; null item means not found, HTTP failure means retrieval error. Chunk size 100 is a conservative client choice, not a claimed service maximum. OpenAlex source `issn` is an array; `issn_l` is the linking identifier, not an electronic-ISSN field.
