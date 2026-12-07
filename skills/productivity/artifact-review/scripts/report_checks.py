#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
report_qa.py — deterministic pre-send checks for a report deliverable.

Usage:
  python3 report_qa.py --report report.pdf [--report2 report.md] \
      [--urls urls.txt] [--arxiv ids.txt] [--quotes quotes.json] \
      [--tolerance 10] [--sample 20] [--out qa_report.json]

What it does (each is optional; only runs what you give it):
  duality : two copies of the SAME format/file may be byte-compared; compare canonical data across formats
  urls    : curl -I liveness for a list of URLs (200/301/302 ok; 403=ratelimit=unverified)
  arxiv   : arXiv export API existence check for a list of IDs
  stars   : optional — for GitHub repos, fetch live stargazers_count and
            compare to a report value (pass --stars star_pairs.json)
  quotes  : verify each cited phrase is a VERBATIM substring of a source file
            (the "conclusion quotes a cell" rule)
  cjk     : render PDF pages to PNG for the visual gate (you then run
            vision_analyze on them — this step only produces the PNGs)

Exit code 0 = all provided checks passed, 1 = at least one FAIL.
Prints a machine- + human-readable summary and writes --out JSON.
"""
import argparse, json, os, re, subprocess, sys, time, hashlib

UA = "Mozilla/5.0 (X11; Linux x86_64) report-qa"

def curl(url, timeout=20, head=False):
    cmd = ["curl", "-s", "-o", "/dev/null" if head else "-", "-w", "%{http_code}",
           "--max-time", str(timeout), "-A", UA, "-L" if not head else "-I", url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 10)
    try:
        return int(r.stdout.strip()[-3:])
    except ValueError:
        return -1

def check_duality(a, b):
    ha = hashlib.sha256(open(a, "rb").read()).hexdigest()
    hb = hashlib.sha256(open(b, "rb").read()).hexdigest()
    return ha == hb, f"sha256 {ha[:12]} vs {hb[:12]}"

def check_urls(urls, tolerance=10):
    res = []
    for u in urls:
        c = curl(u)
        if c in (200, 301, 302):
            st = "PASS"
        elif c == 404:
            st = "FAIL"
        elif c in (401,403,429):
            st = "UNVERIFIED(access/rate-limit)"
        else:
            st = f"UNVERIFIED(http {c})"
        res.append((u, c, st))
        time.sleep(0.4)
    return res

def check_arxiv(ids):
    res = []
    batch = list(ids)
    while batch:
        chunk = batch[:25]
        batch = batch[25:]
        url = "https://export.arxiv.org/api/query?id_list=" + ",".join(chunk) + f"&max_results={len(chunk)}"
        try:
            r = subprocess.run(["curl", "-s", "--max-time", "40", "-A", UA, url],
                               capture_output=True, text=True, timeout=50)
            titles = re.findall(r"<entry>.*?<id>http://arxiv.org/abs/([^<]+)", r.stdout, re.S)
            found = set(t.split("v")[0] for t in titles)
            found = set(re.sub(r"v\d+$", "", t) for t in titles)
        except Exception as e:
            found = set()
        for i in chunk:
            base = re.sub(r"v\d+$", "", i)
            res.append((i, "PASS" if base in found else "UNVERIFIED",
                        "exists" if base in found else "not found / fetch error"))
        time.sleep(2)
    return res

def load_json(p):
    return json.load(open(p)) if p else {}

def check_quotes(quotes):
    # quotes: { "cited phrase": "path/to/source", ... }
    res = []
    for phrase, src in quotes.items():
        ok = False
        note = "source missing"
        if os.path.exists(src):
            txt = open(src, encoding="utf-8", errors="replace").read()
            ok = phrase in txt
            note = "verbatim match" if ok else "NOT a substring"
        res.append((phrase, src, ok, note))
    return res

def check_stars(pairs, tolerance=10):
    # pairs: [ ["owner/repo", "1234"], ... ]  report value may be '—'
    res = []
    for repo, repval in pairs:
        url = f"https://api.github.com/repos/{repo}"
        c = subprocess.run(["curl", "-s", "--max-time", "15", "-A", UA, url],
                           capture_output=True, text=True)
        try:
            live = json.loads(c.stdout).get("stargazers_count")
            if not isinstance(live,int): raise ValueError("missing count")
        except Exception:
            res.append((repo, repval, None, "UNVERIFIED(api error)"))
            time.sleep(0.5)
            continue
        if repval in ("—", "", None):
            res.append((repo, repval, live, "no report value; live=%s" % live))
        else:
            rv = int(str(repval).replace(",", ""))
            d = abs(live - rv)
            st = "PASS" if d <= tolerance else f"FAIL(drift {d}>{tolerance})"
            res.append((repo, rv, live, f"drift={d} -> {st}"))
        time.sleep(0.5)
    return res

def render_pdf(pdf, outdir, dpi=150, right_margin_mm=12):
    """Render PNGs AND pixel-check every page for content beyond the right
    margin (an 80dpi/visual pass once missed a 70px table overflow — the
    pixel check is the gate, PNGs are for the visual/CJK pass).
    Returns (pngs, overflow_ok, overflow_note)."""
    os.makedirs(outdir, exist_ok=True)
    if os.listdir(outdir): raise ValueError("use a new empty render directory")
    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), pdf, outdir + "/pg"],
                   capture_output=True, check=True)
    pngs = [os.path.join(outdir, f) for f in sorted(os.listdir(outdir))
            if f.endswith(".png")]
    if not pngs: raise RuntimeError("no rendered pages")
    overflow = []
    try:
        from PIL import Image
        for f in pngs:
            im = Image.open(f).convert("L")
            w, h = im.size
            limit = w - int(dpi * right_margin_mm / 25.4)  # 12mm right margin
            px = im.load()
            for x in range(w - 1, limit, -1):
                if any(px[x, y] < 200 for y in range(40, h - 40, 2)):
                    overflow.append(f"{os.path.basename(f)}@x={x}")
                    break
    except ImportError:
        return pngs, None, f"{len(pngs)} PNGs (PIL missing; overflow check incomplete)"
    if overflow:
        return pngs, False, f"OVERFLOW beyond right margin: {'; '.join(overflow[:5])}"
    return pngs, True, f"{len(pngs)} PNGs, all pages within margins"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report")
    ap.add_argument("--report2")
    ap.add_argument("--md1", help="first md deliverable (for duality check)")
    ap.add_argument("--md2", help="second md deliverable (for duality check)")
    ap.add_argument("--urls", help="file with one URL per line")
    ap.add_argument("--arxiv", help="file with one arXiv ID per line")
    ap.add_argument("--quotes", help="JSON {phrase: source_file}")
    ap.add_argument("--stars", help="JSON [[owner/repo, report_value], ...]")
    ap.add_argument("--tolerance", type=int, default=10)
    ap.add_argument("--out", default="qa_report.json")
    args = ap.parse_args()

    results = {}
    failed = []

    if args.report2 and not (args.report and args.report.endswith(".pdf")):
        print("error: --report2 requires --report ending in .pdf "
              "(byte duality only compares two copies of the SAME file; "
              "use --md1/--md2 for cross-format equivalence)")
        sys.exit(2)

    if args.md1 and args.md2:
        ok, note = check_duality(args.md1, args.md2)
        results["duality"] = {"pass": ok, "note": note}
        if not ok: failed.append("duality")

    if args.urls:
        urls = [l.strip() for l in open(args.urls) if l.strip()]
        res = check_urls(urls)
        fails = [r for r in res if r[2] == "FAIL"]
        results["urls"] = {"pass": not fails, "total": len(res), "fails": fails,
                           "unverified": [r[0] for r in res if r[2].startswith("UNVERIFIED")]}
        if fails: failed.append("urls")

    if args.arxiv:
        ids = [l.strip() for l in open(args.arxiv) if l.strip()]
        res = check_arxiv(ids)
        fails = [r for r in res if r[1] == "FAIL"]
        unv = [r for r in res if r[1] == "UNVERIFIED"]
        results["arxiv"] = {"pass": not fails and not unv, "total": len(ids),
                            "fails": fails, "unverified": [r[0] for r in unv]}
        if fails: failed.append("arxiv")
        elif unv: failed.append("arxiv:UNVERIFIED")

    if args.quotes:
        q = load_json(args.quotes)
        res = check_quotes(q)
        fails = [r for r in res if not r[2]]
        results["quotes"] = {"pass": not fails, "total": len(res), "fails": fails}
        if fails: failed.append("quotes")

    if args.stars:
        pairs = load_json(args.stars)
        res = check_stars(pairs, args.tolerance)
        fails = [r for r in res if "FAIL" in r[3]]
        results["stars"] = {"pass": not fails, "total": len(res), "fails": fails,
                            "unverified": [r[0] for r in res if r[3].startswith("UNVERIFIED")]}
        if fails: failed.append("stars")

    if args.report and args.report.endswith(".pdf"):
        import tempfile
        with tempfile.TemporaryDirectory(prefix="qa_render_") as rd:
            cjk_pngs, ovf_ok, ovf_note = render_pdf(args.report, rd)
            results["cjk"] = {"pass": ovf_ok, "note": ovf_note,
                              "visual": "still run vision_analyze for CJK tofu / layout"}
        if not ovf_ok:
            failed.append("overflow")
        if args.report2:
            ok, note = check_duality(args.report, args.report2)
            results["pdf_duality"] = {"pass": ok, "note": note}
            if not ok: failed.append("pdf_duality")

    results["overall_pass"] = not failed
    results["failed_checks"] = failed
    json.dump(results, open(args.out, "w"), ensure_ascii=False, indent=2)

    print("=== report_checks ===")
    for k, v in results.items():
        if k in ("cjk",):
            print(f"  {k}: {v['note']}")
        elif isinstance(v, dict) and "pass" in v:
            print(f"  {k}: {'PASS' if v['pass'] else 'FAIL'}  ({v.get('total','')}"
                  + (f"  fails={v['fails']}" if v.get("fails") else ""))
    print("OVERALL:", "PASS" if not failed else f"FAIL {failed}")
    sys.exit(0 if not failed else 1)

if __name__ == "__main__":
    main()
