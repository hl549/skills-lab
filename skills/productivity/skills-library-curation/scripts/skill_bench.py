#!/usr/bin/env python3
"""skill_bench.py — routing benchmark for the Hermes skills library.

Mimics the system-prompt skill index (name + description truncated to the
57-char window) and asks a local judge model to route each test query to
exactly one skill. This measures the part that actually decides routing:
trigger/description quality inside the index window.

Judge model: local vLLM (OpenAI-compatible /v1/chat/completions).

Usage:
  python3 skill_bench.py [--cases PATH] [--report PATH] [--limit N]
                          [--base-url URL]

Default cases: ../references/bench_cases.json (next to scripts/).
Default report: ~/skills_audit/skill_bench_<date>.md (+ .json).
Exit code 0 = ran; failures are reported, not fatal.
"""
import argparse
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

SKILLS_DIR = Path.home() / ".hermes/profiles/trade/skills"
HERE = Path(__file__).resolve().parent
DEFAULT_CASES = HERE.parent / "references" / "bench_cases.json"
DEFAULT_BASE = "http://127.0.0.1:8000"
INDEX_WINDOW = 57  # system-prompt truncation: first 57 chars + "..."


def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None
    m = re.search(r"\n---\s*\n", text[3:])
    if not m:
        return None
    fm = text[3 : m.start() + 3]
    name_m = re.search(r"^name:\s*(.+?)\s*$", fm, re.M)
    desc_m = re.search(r"^description:\s*(.+?)\s*$", fm, re.M)
    if not (name_m and desc_m):
        return None
    desc = desc_m.group(1).strip()
    if len(desc) >= 2 and desc[0] == desc[-1] and desc[0] in "\"'":
        desc = desc[1:-1]
    return name_m.group(1).strip(), desc


def load_catalog(skills_dir: Path):
    """category -> list of (name, truncated_description)."""
    catalog = {}
    for p in sorted(skills_dir.rglob("SKILL.md")):
        rel = p.relative_to(skills_dir)
        category = rel.parts[0] if len(rel.parts) > 1 else "(root)"
        parsed = parse_frontmatter(p.read_text(errors="ignore"))
        if not parsed:
            continue
        name, desc = parsed
        trunc = desc[:INDEX_WINDOW] + ("..." if len(desc) > INDEX_WINDOW else "")
        catalog.setdefault(category, []).append((name, trunc))
    return catalog


def catalog_text(catalog) -> str:
    lines = []
    for cat in sorted(catalog):
        lines.append(f"## {cat}")
        for name, desc in catalog[cat]:
            lines.append(f"- {name}: {desc}")
    return "\n".join(lines)


def resolve_model(base_url: str) -> str:
    with urllib.request.urlopen(f"{base_url}/v1/models", timeout=5) as r:
        data = json.load(r)
    return data["data"][0]["id"]


def route_one(base_url: str, model: str, catalog_str: str, query: str,
              known_names) -> str | None:
    system = (
        "You are a skill router for an AI assistant. You are given a catalog of "
        "skills (name + truncated description) and a user request. Pick the ONE "
        "skill whose description best matches the request. If nothing fits, "
        "reply null. Respond with JSON only: {\"skill\": \"<name>\"} or "
        "{\"skill\": null}."
    )
    body = {
        "model": model,
        "temperature": 0,
        "max_tokens": 2048,
        "messages": [
            {"role": "system", "content": system + "\n\n# Catalog\n" + catalog_str},
            {"role": "user", "content": query},
        ],
    }
    text = ""
    for _attempt in range(2):  # reasoning models can exhaust tokens → empty content; retry once
        req = urllib.request.Request(
            f"{base_url}/v1/chat/completions",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as r:
            out = json.load(r)
        text = out["choices"][0]["message"].get("content") or ""
        if text.strip():
            break
    if not text.strip():
        return "<empty-response>"
    m = re.search(r'"skill"\s*:\s*"([^"]+)"', text)
    if m:
        return m.group(1)
    if re.search(r'"skill"\s*:\s*null', text) or "null" in text.lower():
        return None
    # fallback: truncation or prose — match any known catalog name in the text
    for name in sorted(known_names, key=len, reverse=True):
        if name in text:
            return name
    return text.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(DEFAULT_CASES))
    ap.add_argument("--report", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--base-url", default=DEFAULT_BASE)
    args = ap.parse_args()

    catalog = load_catalog(SKILLS_DIR)
    n_skills = sum(len(v) for v in catalog.values())
    catalog_str = catalog_text(catalog)
    known_names = {n for v in catalog.values() for n, _ in v}
    model = resolve_model(args.base_url)
    cases = json.loads(Path(args.cases).read_text())
    if args.limit:
        cases = cases[: args.limit]

    print(f"catalog: {n_skills} skills | judge: {model} | cases: {len(cases)}")
    results = []
    for c in cases:
        try:
            picked = route_one(args.base_url, model, catalog_str, c["query"], known_names)
        except Exception as e:  # judge failure — record, keep going
            picked = f"<judge-error: {e}>"
        expect = set(c["expect"])
        ok = (picked in expect) if picked else ("none" in expect)
        results.append(
            {
                "id": c["id"],
                "domain": c["domain"],
                "query": c["query"],
                "picked": picked,
                "expect": sorted(expect),
                "ok": ok,
                "note": c.get("note", ""),
            }
        )
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] #{c['id']:02d} ({c['domain']}) -> {picked} | expect {sorted(expect)}")

    # per-domain summary
    domains = {}
    for r in results:
        d = domains.setdefault(r["domain"], {"n": 0, "ok": 0})
        d["n"] += 1
        d["ok"] += int(r["ok"])
    total_ok = sum(1 for r in results if r["ok"])

    report_path = args.report or str(
        Path.home() / "skills_audit" / f"skill_bench_{date.today():%Y-%m-%d}.md"
    )
    rp = Path(report_path)
    rp.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Skill routing benchmark — {date.today():%Y-%m-%d}",
        "",
        f"- judge: {model} @ {args.base_url}",
        f"- catalog: {n_skills} skills (57-char description window)",
        f"- cases: {len(results)} | overall: {total_ok}/{len(results)} "
        f"({100*total_ok/max(1,len(results)):.0f}%)",
        "",
        "| domain | hit/total |",
        "|---|---|",
    ]
    for dname in sorted(domains):
        d = domains[dname]
        lines.append(f"| {dname} | {d['ok']}/{d['n']} |")
    fails = [r for r in results if not r["ok"]]
    if fails:
        lines += ["", "## Failures", ""]
        for r in fails:
            lines.append(
                f"- #{r['id']:02d} [{r['domain']}] \"{r['query']}\" -> "
                f"picked `{r['picked']}`, expected {r['expect']}"
                + (f" ({r['note']})" if r["note"] else "")
            )
    rp.write_text("\n".join(lines) + "\n")
    json_path = rp.with_suffix(".json")
    json_path.write_text(json.dumps(results, ensure_ascii=False, indent=1))
    print(f"\nreport: {rp}\njson:   {json_path}")
    print(f"OVERALL: {total_ok}/{len(results)}")


if __name__ == "__main__":
    sys.exit(main())