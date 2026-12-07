---
name: research-paper-writing
description: Use when developing or revising a research paper.
version: 2.0.0
---

# Research paper workflow

Triggers: research paper, manuscript, experiment-to-paper, rebuttal, camera-ready, survey, theory/benchmark/position paper, workshop submission.

## Shared evidence-to-manuscript procedure

1. Inspect the project, existing results and user goal. Establish the contribution, target audience/venue/year, claim-to-evidence table and requested work scope. Preserve existing files. Record tool/dependency versions, data/model revisions and a compute/time budget before experiments; optional collaborators or scheduling require an available authorized workflow.
2. Find and verify literature with `literature-review-pipeline` or `arxiv`; read actual source passages. Store citation identity, DOI/URL and page/section support. Search abstracts are discovery evidence, not proof of detailed methods or results.
3. Map each proposed claim to a controlled experiment, baseline, metric and uncertainty estimate. Pin seeds/configurations/data splits; checkpoint outputs and log failures/negative findings. Run a tiny fixture before a costly experiment. Analyze statistical assumptions and report effect sizes/limitations rather than treating significance as proof.
4. Draft from the verified claim table: problem/contribution, related work, methods, results, limitations and reproducibility. Keep methods sufficient to reproduce. Use `scientific-figures` for measured figures and `presentation-workflows` for talks; these are optional aids, not missing mandatory dependencies. Keep survey/theory/benchmark/position-paper variants in the detailed workflow map.
5. Review prose, source-backed claims, citations, calculations and every rendered page. `artifact-review` can structure the findings; independent/ensemble critique cannot replace evidence. Resolve either reviewer's factual concern and remove or clearly qualify unsupported precision. Keep a bounded revision log and rebuttal evidence table.
6. Read the **current official venue/year** template, page limit, anonymity/preprint, disclosure, ethics and submission policies. Old venue/model tables in references are historical checklists, unverified (2026-10-28), not current requirements. Record policy links/date; do not submit or post based on a generic preprint timing rule.
7. Build in an isolated generated directory: `latexmk -pdf -outdir=build main.tex`. If cleanup is needed, `latexmk -c -outdir=build main.tex` targets known auxiliary products; inspect the installed latexmk behavior/config first. Never wildcard-delete PDFs or source figures. Reopen `build/main.pdf`, extract text, check references/fonts/page count and render every page. File existence/size alone is insufficient.
8. Deliver source, bibliography, figures, dependency/run manifest, final PDF and limitations. Recompute hashes and read back the final deliverable after edits. Submission, public code/arXiv release and external messages occur only within the user's actual request.

## Detailed variants and references

The [workflow map](references/workflow-map.md) retains project setup, literature breadth/depth, experiment design/execution/analysis, drafting, ensemble review, rebuttal, submission conversion, camera-ready, posters/talks, short papers and non-empirical paper types. Original supporting references remain available. Hermes tool examples are optional platform adapters and unverified until that environment is inspected.

Preflight: project Python/environment lock; TeX distribution/latexmk/BibTeX or Biber versions; native fonts; Poppler tools for PDF extraction/rendering. Pin resolved versions in the project manifest. No venue compliance or experiment result is certified merely by this guide.
