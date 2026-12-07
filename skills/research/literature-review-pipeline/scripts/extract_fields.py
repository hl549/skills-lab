#!/usr/bin/env python3
"""Map phase: Qwen structured field extraction per paper (batches of 4)."""
import json, os, sys, urllib.request, argparse
from records import load_pool, record_key, checkpoint_guard

BASE = os.environ.get("LMSTUDIO_BASE", "http://127.0.0.1:1234/v1")
MODEL = os.environ.get("LMSTUDIO_MODEL", "")
OUT = os.path.join(os.environ.get("PAPER_WORKDIR", os.getcwd()), 'electro_fields.jsonl')

PROMPT_TOP = """You are a domain expert in water electrolysis and multiphase flow. For each paper record below (title + abstract), extract EXACTLY these JSON fields; use null when the abstract does not state it; NEVER invent numbers or formulas:
- cell_shape: list of electrode/electrolyzer geometries described, e.g. "vertical flat plate", "horizontal channel", "zero-gap porous electrode"
- measurements: what was measured experimentally (e.g. "bubble rise velocity by PIV")
- current_density: stated value/range in A/cm^2 as a string, or null
- empirical_relations: list of mathematical relations/formulas reported FROM EXPERIMENTS (keep symbols/units verbatim as printed)
- simulation_method: numerical method(s) + what was analyzed (e.g. "VOF CFD of bubble detachment"), or null if pure experiment/theory
- derived_equations: list of governing/closed-form equations the paper derives
- bubble_effects: concise statement of how bubble flow affects electrolysis performance (voltage, overpotential, mass transfer, efficiency)
Output a JSON array with one object per input record, in the same order. No commentary."""

PROMPT_TAIL = "\n\nPaper records:\n"


def call(payload):
    req = urllib.request.Request(
        BASE + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"]


def extract(recs):
    """Call model up to 2x; return parsed list of len>=1 or None."""
    for attempt in range(2):
        extra = "" if attempt == 0 else "\n\nIMPORTANT: output ONLY the JSON array, nothing else."
        payload = {"model": MODEL, "temperature": 0.1, "max_tokens": 12000,
                   "messages": [{"role": "user", "content": PROMPT_TOP + PROMPT_TAIL + recs + extra}]}
        raw = (call(payload) or "").strip()
        if "[" not in raw or "]" not in raw:
            continue
        s = raw[raw.index("["):raw.rindex("]") + 1]
        try:
            items = json.loads(s)
        except Exception:
            continue
        if isinstance(items, list):
            return items
    return None


def main():
    global OUT, PROMPT_TOP
    ap=argparse.ArgumentParser()
    ap.add_argument('--pool',required=True); ap.add_argument('--out',required=True)
    ap.add_argument('--prompt',required=True,help='field schema + evidence/unknown rules in UTF-8')
    args=ap.parse_args(); OUT=args.out
    if not MODEL: ap.error("set LMSTUDIO_MODEL to the inspected model ID")
    if os.path.abspath(args.pool)==os.path.abspath(OUT): ap.error("output must differ from pool")
    PROMPT_TOP=open(args.prompt,encoding='utf-8').read()+"\nReturn one object per record including its exact id. Use null for unsupported fields; no extra records."
    papers=load_pool(args.pool)
    checkpoint_guard(OUT,[papers,PROMPT_TOP,BASE,MODEL])
    for p in papers: p['id']=record_key(p)
    done_ids = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            try:
                done_ids.add(json.loads(line)["id"])
            except Exception as exc:
                raise ValueError("invalid checkpoint row") from exc
    expected={p["id"] for p in papers}
    if len(expected)!=len(papers): raise ValueError("duplicate paper IDs")
    if done_ids-expected: raise ValueError("stale checkpoint IDs")
    todo = [p for p in papers if p["id"] not in done_ids]
    print(f"total={len(papers)} already_done={len(done_ids)} todo={len(todo)}")

    batch, res = 4, []
    fh = open(OUT, "a", encoding="utf-8")
    for i in range(0, len(todo), batch):
        b = todo[i:i + batch]
        recs = "\n".join(
            f"[{j}] id={p['id']} title: {p.get('title','')[:200]} | abstract: {(p.get('abstract') or '')[:1500]}"
            for j, p in enumerate(b))
        items = extract(recs)
        if not items or len(items) != len(b):
            print(f"batch {i//batch+1}: MISMATCH (got {len(items) if items else 0}/{len(b)}), skipping", flush=True)
            continue
        for p, it in zip(b, items):
            if not isinstance(it,dict) or it.get("id") != p["id"]: raise ValueError("model identity/order mismatch")
            it["title"] = p.get("title"); it["year"] = p.get("year") or (p.get("date") or "")[:4]
            it["doi"]=p.get("doi"); it["evidence_base"]="abstract-only"
            it["coverage"]={"abstract_chars":[0,min(1500,len(p.get("abstract") or ""))]}
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        fh.flush()
        print(f"batch {i//batch+1}: done {min(i+batch,len(todo))}/{len(todo)}", flush=True)
    fh.close()
    actual_list=[json.loads(line)["id"] for line in open(OUT,encoding="utf-8") if line.strip()]
    if len(actual_list)!=len(set(actual_list)): raise ValueError("duplicate checkpoint IDs")
    actual=set(actual_list)
    missing={p["id"] for p in papers}-actual
    print(json.dumps({"status":"incomplete" if missing else "complete","missing":sorted(missing)}))
    if missing: raise SystemExit(2)


if __name__ == "__main__":
    main()
