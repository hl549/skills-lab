#!/usr/bin/env python3
"""Template: re-rank a kept paper pool by relevance to a USER-CENTRAL QUESTION.
Usage:
  LMSTUDIO_BASE=http://127.0.0.1:8000/v1 LMSTUDIO_MODEL=qwen3.8-27b \
  LMSTUDIO_REASONING_EFFORT=low python3 rerank_template.py \
      kept_pool.json out_reranked.jsonl
Adapt PROMPT_TOP's central question + rubric bands to the user's focus.
Resume uses stable IDs plus an input/prompt/model fingerprint. Keep this template inside the skill to resolve the shared scripts/ module; copy only task parameters or use the original with a task-specific output.
"""
import json, os, sys, urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from records import load_pool as shared_load_pool, record_key, checkpoint_guard, norm_doi, atomic_json

BASE = os.environ.get("LMSTUDIO_BASE", "http://127.0.0.1:8000/v1")
MODEL = os.environ.get("LMSTUDIO_MODEL", "")
IN = sys.argv[1] if len(sys.argv) > 1 else "kept_pool.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "out_reranked.jsonl"

# EDIT THESE two blocks per task: the central question and the rubric bands.
CENTRAL_QUESTION = (
    "What are the physical consequences of a changing bubble volume/size on plume "
    "behavior — buoyancy decay, entrainment coupling, penetration, regime transitions?"
)
RUBRIC = """- 0-2: no relevant mechanism considered at all
- 3-5: mechanism present but consequences for the flow are not central
- 6-8: mechanism + its effect on the flow discussed in substance
- 9-10: the consequences ARE the main contribution (quantitative or theoretical)
Bonus +1 if a widely-cited classic (cited_by_count >= 300)."""

PROMPT_TOP = f"""You are selecting papers for a review whose CENTRAL QUESTION is:
"{CENTRAL_QUESTION}"

Score each paper 0-10 on relevance to that central question:
{RUBRIC}

For each record output: {{"id": ..., "focus_score": <int 0-10 after bonus>, "reason": "<max 12 words>"}}
Output a JSON array, one object per record, same order. No commentary."""

PROMPT_TAIL = "\n\nPaper records:\n"


def load_pool(path):
    return shared_load_pool(path)

def call(payload):
    effort = os.environ.get("LMSTUDIO_REASONING_EFFORT", "low")
    if effort:
        payload["reasoning_effort"] = effort
    req = urllib.request.Request(
        BASE + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"]


def rec_line(j, p):
    return (f"[{j}] id={p['id']} cited_by_count={p.get('cited_by_count', 0)} "
            f"title: {p.get('title', '')[:150]} | abstract: {(p.get('abstract') or '(none)')[:700]}")


def parse_items(raw):
    raw = (raw or "").strip()
    if "[" not in raw or "]" not in raw:
        return None
    s = raw[raw.index("["):raw.rindex("]") + 1]  # strip ```json fences
    try:
        items = json.loads(s)
    except Exception:
        return None
    return items if isinstance(items, list) else None


def valid_item(it, valid_ids):
    # 0..11 allows the rubric's classic bonus (+1) to exceed the 0-10 band
    return (isinstance(it, dict) and it.get("id") in valid_ids
            and type(it.get("focus_score")) is int and 0 <= it["focus_score"] <= 11
            and isinstance(it.get("reason"), str))


def score_batch(recs, b):
    """Score a batch of records; salvage by ID; retry missing records singly.

    Pitfall (2026-12, dumpling rerank): the model sometimes returns 14 or 16
    objects for a 15-record batch (±1 drift, ~1/3 of batches on local models).
    Positional zip matching discarded the WHOLE batch and forced repeated
    resume passes. ID salvage keeps every valid returned object; only true
    gaps get single-record retries. Returns dict id->item; whatever is still
    missing simply stays absent and is retried on the next resume pass.
    """
    valid_ids = {p["id"] for p in b}
    got = {}

    def harvest(items):
        for it in items or []:
            if valid_item(it, valid_ids) and it["id"] not in got:
                got[it["id"]] = it

    for attempt in range(2):
        extra = "" if attempt == 0 else "\n\nIMPORTANT: output ONLY the JSON array."
        payload = {"model": MODEL, "temperature": 0.1, "max_tokens": 6000,
                   "messages": [{"role": "user", "content": PROMPT_TOP + PROMPT_TAIL + recs + extra}]}
        try:
            harvest(parse_items(call(payload)))
        except Exception:
            pass
        if len(got) == len(valid_ids):
            break
    for p in b:  # single-record retries for whatever is still missing
        if p["id"] in got:
            continue
        payload = {"model": MODEL, "temperature": 0.1, "max_tokens": 3000,
                   "messages": [{"role": "user",
                                 "content": PROMPT_TOP + PROMPT_TAIL + rec_line(0, p)}]}
        try:
            harvest(parse_items(call(payload)))
        except Exception:
            pass
    return got


def main():
    if not MODEL: raise ValueError("set LMSTUDIO_MODEL to the inspected model ID")
    papers = load_pool(IN)
    for paper in papers: paper["id"]=record_key(paper)
    if len({p["id"] for p in papers})!=len(papers): raise ValueError("duplicate IDs")
    checkpoint_guard(OUT,[papers,PROMPT_TOP,BASE,MODEL])
    done = {}
    if os.path.exists(OUT):
        for line in open(OUT):
            try:
                r = json.loads(line)
                done[r["id"]] = r
            except Exception as exc:
                raise ValueError("invalid checkpoint record") from exc
    todo = [p for p in papers if p.get("id") not in done]
    print(f"total={len(papers)} done={len(done)} todo={len(todo)}", flush=True)

    batch, fh = 15, open(OUT, "a", encoding="utf-8")
    nb = (len(todo) + batch - 1) // batch
    for i in range(0, len(todo), batch):
        b = todo[i:i + batch]
        recs = "\n".join(rec_line(j, p) for j, p in enumerate(b))
        got = score_batch(recs, b)
        missing = [p["id"] for p in b if p["id"] not in got]
        written = 0
        for p in b:
            it = got.get(p["id"])
            if not it or p["id"] in done:  # never append duplicate IDs
                continue
            it = dict(it)
            it["title"] = p.get("title")
            it["doi"] = p.get("doi")
            it["cited_by_count"] = p.get("cited_by_count", 0)
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
            done[p["id"]] = it
            written += 1
        fh.flush()
        status = "OK" if not missing else f"MISSING {missing}"
        print(f"batch {i // batch + 1}/{nb}: +{written}/{len(b)} {status}", flush=True)
    fh.close()

    # Top-N cut: threshold 6, floor 50, cap 100 (adjust to user's band), forced keeps by DOI
    FORCED_DOIS = {  # seed papers + lineage classics, keep even if scored low
        # "10.1017/jfm.2012.522", "10.1017/S0022112056000733",
    }
    rows = list({r["id"]:r for r in (json.loads(l) for l in open(OUT) if l.strip())}.values())
    expected={p["id"] for p in papers}
    if {r["id"] for r in rows} != expected: raise RuntimeError("incomplete or stale rerank checkpoint")
    rows.sort(key=lambda r: (-(r.get("focus_score") or 0), -(r.get("cited_by_count") or 0)))
    picked = [r for r in rows if (r.get("focus_score") or 0) >= 6][:80]
    for r in rows:
        doi = norm_doi(r.get("doi"))
        if not any(r["id"] == p["id"] for p in picked) and doi in {norm_doi(d) for d in FORCED_DOIS}:
            picked.append(r)
    short = [p for p in papers if any(p["id"] == r["id"] for r in picked)]
    shortlist = f"{IN}.shortlist.json"
    atomic_json(shortlist,short)
    print(f"SHORTLIST {shortlist}: {len(short)} papers (forced-keep DOIs in FORCED_DOIS)")


if __name__ == "__main__":
    main()
