# Dual-cloud audit: OpenAI + DeepSeek chat/completions parameter quirks

## When to Use
Final "双审" stage of `lit-pool-triage` / `lit-search-pipeline`: a script (`audit_plume.py`
pattern) POSTs the kept-paper list + extracted fields to two cloud reviewers and expects a
JSON verdict back. One per provider. This reference is the **parameter contract** that cost
two full re-runs to discover — read it before wiring the audit so you don't repeat it.

## The two providers used
- gpt-5.6-sol → `https://api.openai.com/v1/chat/completions` (OpenAI-compatible)
- deepseek-v4-pro → `https://api.deepseek.com/chat/completions`
Keys come from `~/.hermes/.env` (`OPENAI_API_KEY`, `DEEPSEEK_API_KEY`).

## Provider-specific request body (2026-09 verified)
| gotcha | symptom | fix |
|---|---|---|
| gpt-5.6-sol does NOT accept `max_tokens` | `400 {"param":"max_tokens", "Unsupported parameter"}` | send `max_completion_tokens` instead |
| gpt-5.6-sol does NOT accept a non-default `temperature` | `400 {"param":"temperature", "Unsupported value ... Only the default (1) value is supported"}` | **omit `temperature` entirely** (don't send 0.1) |
| deepseek-v4-pro is a REASONING model | response `choices[0].message.content == ""` (all completion tokens went to `reasoning_content`) → your `json.loads(content)` throws `Expecting value: line 1 column 1 (char 0)` | raise `max_tokens` to ~**32000** so the budget survives the internal reasoning and the JSON `content` actually gets emitted (a small 8000 is eaten whole) |

So a working body looks like:
- gpt-5.6-sol:  `{"model","messages", "max_completion_tokens":16000}`  (NO temperature)
- deepseek-v4-pro: `{"model","messages", "temperature":0.1, "max_tokens":32000}`

`deepseek-v4-pro` DOES accept `temperature` (only gpt-5.6-sol rejects it) — keep 0.1 there.

## Diagnostic pattern (how to isolate a 400 fast)
When a raw `urllib` POST fails with HTTP 400 and no body, probe each suspect param with a
**tiny `{"content":"ping"}` payload** one at a time and read the returned error body — the
body names the exact offending `param`:
```python
def post(url, body, key):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return "OK", r.read().decode()[:200]
    except urllib.error.HTTPError as e: return f"HTTP {e.code}", e.read().decode()[:400]
```
Run `post(url, {"model":..., "messages":[{"role":"user","content":"ping"}], <one suspect param>}, key)`
per param. This is how temperature vs max_tokens vs empty-content got separated in one shot.

## Retry wrapper (both endpoints flake on long reasoning outputs)
Wrap each call in up to 3 attempts with `time.sleep(15*(attempt+1))`; only re-raise after 3.
A transient non-JSON / 429 on the reasoning model is normal on the first tick of a burst.

## After a verdict returns
- strip ```json fences, take the outermost `{...}`, `json.loads` (fallback: slice `find("{")..rfind("}")+1`).
- verdict keys: `verdict` (PASS/MINOR_ISSUES/FAIL), `off_topic_papers`, `low_relevance_to_focus`,
  `invented_or_unsupported`, `regime_conflicts`, `coverage_gaps`, `top_papers_for_review`, `summary`.
- Apply `invented_or_unsupported` + `off_topic_papers` to the table, re-save, then deliver.
- Both providers must be run; if one hard-fails after 3 retries, proceed with the other and say so.

## Related
- Pool/shortlist shape and forced-lineage rules: `lit-pool-triage` SKILL.md + `shortlist-under-50.md`.
- The audit table content (what to send) is built by the pipeline's extract + build steps, not here.
