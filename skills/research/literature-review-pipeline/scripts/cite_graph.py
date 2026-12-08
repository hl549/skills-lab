#!/usr/bin/env python3
"""Citation-graph search: BFS over OpenAlex citing/references edges from seed papers.

Finds related target literature through citation relationships:
  - cites direction : "who cited this paper" (forward snowball, recent work)
  - refs  direction : "what this paper references" (backward snowball),
                      and recursively depth>1 = "papers citing/being-cited-by
                      the chain" e.g. 引用引用文献的文献

Output is in the SAME candidate schema as fetch_papers.py (+via path fields),
so it plugs straight into filter_papers.py / make_digest.py:

  python3 cite_graph.py --seed 10.1017/jfm.2026.11893 --depth 2 \
      --directions cites,refs --since-year 2021 --out cite_candidates.json
  python3 filter_papers.py --candidates cite_candidates.json \
      --out cite_filtered.json --profile <topic>

Verified API facts (2026-08):
  - detail /works/{WID}         -> full record incl. abstract_inverted_index,
                                   referenced_works (list of bare URLs), cited_by_count
  - citing /works?filter=cites:{WID}&sort=publication_date:desc&per-page=N
                                  -> bulk records with abstracts
  - reference detail lookups use per-work GETs with task-local caching.
    Historical invalid batch attempts do not establish a current API limitation.
    Cache entries are dated observations; use a fresh workdir for fresh retrieval.
"""
import argparse, json, os, re, sys, time, urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 paper-digest/1.0"
BASE_DIR = os.environ.get("PAPER_WORKDIR", os.getcwd())
CACHE_DIR = os.path.join(BASE_DIR, "cite_cache")

def clean(s):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def reconstruct_abstract(inv):
    if not inv:
        return ""
    pos = []
    for word, idxs in inv.items():
        for i in idxs:
            pos.append((i, word))
    return " ".join(w for _, w in sorted(pos)) if pos else ""


def get_json(url, tries=3):
    from net import http_json
    return http_json(url,tries=tries)


def work_detail(wid):
    """Full record for a W-id, disk-cached."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    f = os.path.join(CACHE_DIR, wid + ".json")
    if os.path.exists(f):
        with open(f) as fh:
            return json.load(fh)
    d = get_json(f"https://api.openalex.org/works/{wid}")
    try:
        with open(f, "w") as fh:
            json.dump(d, fh)
    except OSError:
        pass
    return d


def resolve_seed(s):
    """Accept DOI / arXiv id / W-id / openalex URL -> (W-id, title)."""
    s = s.strip()
    if re.fullmatch(r"W\d+", s):
        d = work_detail(s)
        return s, clean(d.get("display_name")) or "(untitled)"
    if s.lower().startswith(("http://", "https://")):
        m = re.search(r"/(W\d+)$", s.rstrip("/"))
        if m:
            d = work_detail(m.group(1))
            return m.group(1), clean(d.get("display_name")) or "(untitled)"
    # DOI (with or without scheme) or arXiv id -> resolve via doi filter / search.
    # Transient API failures (429/5xx/transport) must NOT be reported as
    # "cannot resolve seed": the seed may be fine, the API is just busy.
    from records import norm_doi
    cand = norm_doi(s)

    def _transient(e):
        m = str(e)
        return any(k in m for k in ("429", "Rate limited", "transport error",
                                    "HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504"))

    # direct single-work endpoint first (cheapest); filter-search as fallback
    for url in ("https://api.openalex.org/works/doi:" + urllib.parse.quote(cand, safe=""),
                "https://api.openalex.org/works?filter=doi:" + urllib.parse.quote(cand, safe="")
                + "&per-page=1"):
        try:
            d = get_json(url)
        except RuntimeError as e:
            if _transient(e):
                raise SystemExit(f"OpenAlex unavailable ({e}); seed NOT rejected, "
                                 f"retry later: {s!r}") from None
            continue  # e.g. HTTP 404: no record via this endpoint; try the next one
        if "results" in d:
            if not d["results"]:
                continue
            r0 = d["results"][0]
        else:
            r0 = d  # direct work endpoint returns the record itself
        if norm_doi(r0.get("doi")) != cand:
            raise ValueError(f"seed DOI mismatch: {r0.get('doi')!r} != {cand!r}")
        return r0["id"].split("/")[-1], clean(r0.get("display_name") or r0.get("title")) or "(untitled)"
    if re.fullmatch(r"\d{4}\.\d{4,5}(v\d+)?", cand):
        q = ("https://api.openalex.org/works?filter=locations.landing_page_url:"
             + urllib.parse.quote(f"https://arxiv.org/abs/{cand.split('v')[0]}", safe="")
             + "&per-page=1")
        d = get_json(q)
        if d["results"]:
            r0 = d["results"][0]
            return r0["id"].split("/")[-1], clean(r0.get("display_name")) or "(untitled)"
    raise SystemExit(f"cannot resolve seed to an OpenAlex work: {s!r}")


import urllib.parse  # noqa: E402 (used in resolve_seed)


def work_to_candidate(w, via, depth):
    locs = w.get("locations") or []
    src_name = ""
    for l in locs:
        s = (l.get("source") or {})
        if s.get("display_name"):
            src_name = s["display_name"]
            break
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    return {
        "source": f"cite-graph:{src_name}" if src_name else "cite-graph",
        "journal": src_name,
        "title": clean(w.get("display_name")),
        "abstract": clean(reconstruct_abstract(w.get("abstract_inverted_index"))),
        "authors": [a["author"]["display_name"] for a in (w.get("authorships") or [])[:8]],
        "date": (w.get("publication_date") or "")[:10],
        "doi": doi,
        "url": f"https://doi.org/{doi}" if doi else "",
        "id": doi or w["id"],
        "cited_by_count": w.get("cited_by_count", 0),
        "depth": depth,
        "via": via,          # list of hops: ["W-seed", "cites", "W-mid", "refs"]
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", action="append", required=True,
                    help="DOI / arXiv id / W-id; repeatable")
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--directions", default="cites,refs",
                    help="comma list: cites and/or refs (default both)")
    ap.add_argument("--since-year", type=int, default=None,
                    help="only keep hops published this year or later "
                         "(default: current-3 for cites, none for refs)")
    ap.add_argument("--cites-per-seed", type=int, default=25,
                    help="max citing works fetched per seed (most recent first)")
    ap.add_argument("--refs-to-resolve", type=int, default=18,
                    help="max reference ids resolved per hop (detail calls)")
    ap.add_argument("--refs-max-depth", type=int, default=1,
                    help="refs direction expands only up to this depth "
                         "(default 1; each extra level = many detail API calls)")
    ap.add_argument("--out", default=os.path.join(BASE_DIR, "cite_candidates.json"))
    args = ap.parse_args()
    if args.depth < 0 or not 1 <= args.cites_per_seed <= 200 or args.refs_to_resolve < 0: ap.error("invalid traversal bounds")
    errors=[]

    dirs = [d.strip() for d in args.directions.split(",") if d.strip() in ("cites", "refs")]
    import datetime as _dt
    cur_year = _dt.date.today().year
    cites_since = args.since_year or (cur_year - 3)
    refs_since = args.since_year

    # frontier: list of (wid, via_list); seeds first
    seen = set()
    found = {}          # wid -> candidate
    frontier = []
    for s in args.seed:
        wid = title = None
        msg = ""
        for attempt in range(3):   # transient 429s: per-seed backoff, then skip
            try:
                wid, title = resolve_seed(s)
                break
            except (SystemExit, ValueError) as e:
                msg = str(e)
                if "retry later" in msg and attempt < 2:
                    time.sleep(90 * (attempt + 1))  # 90s -> 180s backoff
                    continue
                break
        if wid is None:
            # keep the seed visible in errors (exit 2) instead of dropping it silently
            errors.append({"stage": "resolve_seed", "seed": s, "error": msg})
            print(f"SEED-FAIL {s}: {msg}", file=sys.stderr)
            continue
        print(f"SEED  {wid}  {title[:70]}")
        w = work_detail(wid)
        seen.add(wid)
        found[wid] = work_to_candidate(w, ["seed"], 0)
        found[wid]["forced_keep"] = True
    # rebuild frontier properly (seeds, depth 0 -> expand to depth 1)
    seeds = list(found.keys())
    level_results = {0: list(seeds)}
    next_frontier = [(wid, ["seed"]) for wid in seeds]

    for depth in range(1, args.depth + 1):
        print(f"\n=== LEVEL {depth} (expanding {len(next_frontier)} frontier nodes) ===")
        new_frontier = []
        for parent_wid, parent_via in next_frontier:
            if "cites" in dirs:
                # bulk citing query, most recent first
                url = ("https://api.openalex.org/works?filter=cites:" + parent_wid
                       + f"&sort=publication_date:desc&per-page={args.cites_per_seed}")
                d = None
                try:
                    d = get_json(url)
                except Exception as e:  # noqa: BLE001
                    errors.append({"stage":"cites","id":parent_wid,"error":str(e)})
                    print(f"  cites query failed for {parent_wid}: {e}", file=sys.stderr)
                # NOTE: no `continue` here - a failed cites query must still
                # fall through to the refs branch below (backward snowball).
                if d is not None:
                    n = 0
                    for x in d["results"]:
                        yr = (x.get("publication_date") or "")[:4]
                        if yr and int(yr) < cites_since:
                            break                      # sorted desc -> can stop early
                        w2 = x["id"].split("/")[-1]
                        via = parent_via + ["cites", w2]
                        if w2 not in seen:
                            seen.add(w2)
                            found[w2] = work_to_candidate(x, [parent_wid, "cites"] if depth == 1 else via, depth)
                            new_frontier.append((w2, via))
                            n += 1
                    print(f"  cites<- {parent_wid}: fetched, +{n} new (since {cites_since})")
            if "refs" in dirs and depth <= args.refs_max_depth:
                # detail gives referenced_works as bare URLs; resolve individually
                try:
                    w = work_detail(parent_wid)
                except Exception as e:  # noqa: BLE001
                    errors.append({"stage":"detail","id":parent_wid,"error":str(e)})
                    print(f"  detail failed for {parent_wid}: {e}", file=sys.stderr)
                    continue
                refs = (w.get("referenced_works") or [])[: args.refs_to_resolve]
                n = 0
                for ru in refs:
                    rwid = ru.split("/")[-1] if isinstance(ru, str) else None
                    if not rwid or rwid in seen:
                        continue
                    try:
                        rx = work_detail(rwid)
                    except Exception as e:  # noqa: BLE001
                        errors.append({"stage":"reference","id":rwid,"error":str(e)})
                        print(f"    ref resolve failed {rwid}: {e}", file=sys.stderr)
                        continue
                    yr = (rx.get("publication_date") or "")[:4]
                    if refs_since and yr and int(yr) < refs_since:
                        continue
                    seen.add(rwid)
                    via = parent_via + ["refs", rwid]
                    found[rwid] = work_to_candidate(rx, [parent_wid, "refs"] if depth == 1 else via, depth)
                    new_frontier.append((rwid, via))
                    n += 1
                print(f"  refs-> {parent_wid}: resolved, +{n} new")

        level_results[depth] = [c["id"] for c in found.values() if c["depth"] == depth]
        next_frontier = new_frontier
        if not next_frontier:
            print("frontier empty -> stop")
            break

    # drop seeds from output? keep them flagged with depth 0 (useful context) but mark
    out = list(found.values())
    payload = {
        "status": "incomplete" if errors else "complete-within-bounds",
        "errors": errors,
        "coverage": {"depth":args.depth,"cites_per_seed":args.cites_per_seed,"refs_per_hop":args.refs_to_resolve,"refs_max_depth":args.refs_max_depth,"exhaustive":False},
        "seeds": [found[w] for w in seeds],
        "directions": dirs,
        "levels": {str(k):v for k,v in level_results.items()},
        "candidates": sorted(out, key=lambda c: (c["date"], -c.get("cited_by_count", 0)), reverse=True),
    }
    from records import atomic_json
    atomic_json(args.out,payload)

    # filter_papers.py expects a flat list -> also write the flat file
    flat_path = args.out.replace(".json", "_flat.json") if ".json" in args.out else args.out + "_flat"
    atomic_json(flat_path,payload["candidates"])

    print(f"\nDONE: {len(out)} unique papers found via citation graph")
    for lv in sorted(k for k in level_results if k > 0):
        print(f"  depth {lv}: {len(level_results[lv])}")
    print(f"flat candidates -> {flat_path}   (feed to filter_papers.py --candidates)")
    if errors: raise SystemExit(2)


if __name__ == "__main__":
    main()
