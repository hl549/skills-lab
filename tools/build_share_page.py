#!/usr/bin/env python3
"""Build the offline skills field guide and public catalog from the curated library."""
import argparse
import hashlib
import html as H
import json
import re
from datetime import date, datetime
from pathlib import Path

from skill_frontmatter import parse_skill_file

ROOT = Path.home() / ".hermes/profiles/trade/skills"
AUDIT = Path(__file__).resolve().parent / "_out"  # dev workspace
OUT = AUDIT / "skills_library_share.html"
OUT_JSON = AUDIT / "skills_library_index.json"
REPO_BLOB = "https://github.com/hl549/skills-lab/blob/main/skills/"
REPO_RAW = "https://raw.githubusercontent.com/hl549/skills-lab/main/skills/"
PAGE = Path(__file__).resolve().parent / "page"
REPO_URL = "https://github.com/hl549/skills-lab"
SELECT_FILE = Path(__file__).resolve().parent / "share_select.json"

DOMAIN_LABELS = {
    "lit": "文献", "sim": "模拟", "fig": "图表与数据", "write": "写作",
    "procure": "采购", "deliver": "交付", "platform": "平台与元能力",
    "games": "侧项目", "generic": "通用工具",
}
DOMAIN_LABELS_EN = {
    "lit": "Literature", "sim": "Simulation", "fig": "Figures & data",
    "write": "Writing", "procure": "Procurement", "deliver": "Delivery",
    "platform": "Platform & meta", "games": "Side projects",
    "generic": "Generic tools",
}
DOMAIN_ORDER = list(DOMAIN_LABELS)

# Category slugs shown in the catalog filter and skill modal (N8: bilingual labels).
CATEGORY_LABELS = {
    "autonomous-ai-agents": {"zh": "自主 AI 智能体", "en": "Autonomous AI agents"},
    "creative": {"zh": "创意", "en": "Creative"},
    "productivity": {"zh": "生产力", "en": "Productivity"},
    "research": {"zh": "研究", "en": "Research"},
    "social-media": {"zh": "社交媒体", "en": "Social media"},
}

# ---------------------------------------------------------------- domain map

def parse_domain_map():
    """Parse the '- **dom**: skill-a, skill-b, ...' mapping block in DOMAIN.md."""
    text = (ROOT / "DOMAIN.md").read_text(encoding="utf-8")
    mapping, current = {}, None
    for line in text.splitlines():
        m = re.match(r"^- \*\*(\w+)\*\*:\s*(.*)$", line)
        if m:
            current = m.group(1)
            mapping[current] = [m.group(2)]
        elif current and line.startswith("  "):
            mapping[current].append(line.strip())
    out = {}
    for dom, chunks in mapping.items():
        joined = " ".join(chunks)
        if dom == "generic":
            continue  # catch-all, resolved implicitly
        for name in re.split(r"[,，]", joined):
            name = name.strip().strip("`")
            if name and re.fullmatch(r"[A-Za-z0-9._-]+", name):
                out[name] = dom
    return out

# ------------------------------------------------------------ skill parsing

def cap_words(text, n=100):
    words = text.split()
    if len(words) <= n:
        return text, False
    return " ".join(words[:n]) + " …", True
# ------------------------------------------------------- dependency tags

DEP_RULES = [
    ("vllm", r"vllm|127\.0\.0\.1:8000|localhost:8000"),
    ("cloudllm", r"openai|gpt-4|gpt-5|chatgpt|claude|deepseek|gemini|qwen"),
    ("github", r"github|gh (api|repo|pr|auth|issue|cli)|pull request"),
    ("python", r"python3?|pip\b|venv|uv (run|pip)|pytest|conda"),
    ("sci", r"numpy|scipy|pandas|matplotlib"),
    ("media", r"opencv|pillow|ffmpeg|pdftoppm|img2pdf|imagemagick|pdftotext|pdf"),
    ("browser", r"playwright|puppeteer|selenium|browser_navigate|browser_click"),
    ("terminal", r"\btmux\b|\bssh\b|\bscp\b|bash|shell"),
    ("node", r"\bnpx\b|\bnpm\b|nodejs|node\.js"),
    ("academic", r"arxiv|openalex|semantic scholar|crossref|pubmed|\bdoi\b"),
    ("messaging", r"wechat|whatsapp|telegram|discord|slack|\bqq\b"),
    ("comfyui", r"comfyui"),
    ("matlab", r"matlab"),
    ("office", r"openpyxl|xlsx|docx|pptx|excel"),
]
TAG_LABELS = {
    "zh": {"vllm": "本地模型 vLLM", "cloudllm": "云端 LLM API", "github": "GitHub",
           "python": "Python", "sci": "科学计算", "media": "图像/视频/PDF",
           "browser": "浏览器自动化", "terminal": "终端/远程", "node": "Node.js",
           "academic": "学术检索", "messaging": "消息渠道", "comfyui": "ComfyUI",
           "matlab": "MATLAB", "office": "Excel/Office"},
    "en": {"vllm": "Local vLLM", "cloudllm": "Cloud LLM API", "github": "GitHub",
           "python": "Python", "sci": "Scientific computing", "media": "Image/video/PDF",
           "browser": "Browser automation", "terminal": "Terminal/remote", "node": "Node.js",
           "academic": "Academic search", "messaging": "Messaging", "comfyui": "ComfyUI",
           "matlab": "MATLAB", "office": "Excel/Office"},
}

def detect_tags(name, desc, body):
    blob = f"{name} {desc} {body}".lower()
    tags = [key for key, pat in DEP_RULES if re.search(pat, blob)]
    return tags[:6]

# ------------------------------------------------------- markdown renderer

def esc(s):
    return H.escape(str(s), quote=False)

def _pct(seg):
    """R8: percent-encode non-ASCII path segments (CJK etc.) so resolved
    attachment URLs stay valid; the whitelist already excludes spaces,
    '%' and parentheses, so ASCII passes through byte-identical."""
    return "".join(ch if ord(ch) < 128
                   else "".join(f"%{b:02X}" for b in ch.encode("utf-8"))
                   for ch in seg)

def _inline(s, base=None):
    """Inline markdown on already-HTML-escaped text.

    `base` (optional) is the skill's repo blob directory URL; relative
    attachment links (references/…, scripts/…) resolve against it (N6).
    """
    if "\x00" in s:  # N1: raw NUL must never collide with internal placeholders
        s = s.replace("\x00", "")
    codes = []
    links = []

    def stash(m):
        codes.append(m.group(1))
        return f"\x00C{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, s)

    def anchor(url, text):
        # N1: generated anchors are stashed so later markdown substitutions
        # never run inside attribute values; href is escaped with quotes.
        links.append(f'<a href="{H.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{text}</a>')
        return f"\x00L{len(links) - 1}\x00"

    def link(m):
        text, url = m.group(1), H.unescape(m.group(2))
        # N1: placeholders or control chars in a URL must never reach an anchor.
        if "\x00" in url or any(ord(ch) < 32 for ch in url):
            return text
        if re.match(r"^(https?:|mailto:|/|#)", url):
            return anchor(url, text)
        if re.match(r"^[\w.-]+\.[a-z]{2,}(/|$)", url):
            return anchor("https://" + url, text)
        if base and re.fullmatch(r"[\w./-]+", url) and ".." not in url.split("/"):
            # '..' is rejected above, so a manual join is safe — and unlike
            # posixpath.normpath it preserves the '//' of 'https://'.
            # R8: percent-encode each segment (CJK etc.) for valid blob URLs.
            parts = [_pct(p) for p in url.split("/") if p not in ("", ".")]
            resolved = base.rstrip("/") + "/" + "/".join(parts)
            if resolved.startswith(base.rstrip("/") + "/"):
                return anchor(resolved, text)
        return text

    s = re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", s)
    s = re.sub(r"\x00L(\d+)\x00", lambda m: links[int(m.group(1))], s)
    s = re.sub(r"\x00C(\d+)\x00",
               lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)
    return s

LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
PARA_STOP = re.compile(r"^(#{1,6}\s|```|\s*([-*+]|\d+[.)])\s|>|\s*\|)")

def _render_list(items, base=None):
    tag = "ol" if items[0][1] else "ul"
    lis = []
    for indent, ordered, num, text in items:
        cls = f' class="lv{min(indent, 3)}"' if indent else ""
        val = f' value="{num}"' if ordered else ""
        lis.append(f"<li{cls}{val}>{_inline(esc(text), base)}</li>")
    return f"<{tag}>{''.join(lis)}</{tag}>"

def md_to_html(md, base=None):
    lines = md.splitlines()
    out = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        m = re.match(r"^\s*```(\w*)\s*$", line)
        if m:
            lang, buf = m.group(1), []
            i += 1
            while i < n and not re.match(r"^\s*```\s*$", lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{esc(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{esc(chr(10).join(buf))}</code></pre>")
            continue
        if not line.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            lvl = min(len(m.group(1)) + 1, 6)
            out.append(f"<h{lvl}>{_inline(esc(m.group(2).strip()), base)}</h{lvl}>")
            i += 1
            continue
        if re.match(r"^\s*([-*_])(\s*\1){2,}\s*$", line):
            out.append("<hr>")
            i += 1
            continue
        if (line.lstrip().startswith("|") and i + 1 < n
                and re.match(r"^\s*\|?[\s:|-]*-[\s:|-]*$", lines[i + 1])):
            rows = []
            while i < n and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1

            def cells(r):
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                return [c.strip() for c in r.split("|")]

            if len(rows) >= 2:
                head = cells(rows[0])
                t = ['<div class="tblwrap"><table><thead><tr>']
                t += [f"<th>{_inline(esc(c), base)}</th>" for c in head]
                t.append("</tr></thead><tbody>")
                for r in rows[2:]:
                    t.append("<tr>" + "".join(f"<td>{_inline(esc(c), base)}</td>"
                                             for c in cells(r)) + "</tr>")
                t.append("</tbody></table></div>")
                out.append("".join(t))
            continue
        if line.lstrip().startswith(">"):
            buf = []
            while i < n and lines[i].lstrip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>" + _inline(esc(" ".join(x for x in buf if x.strip())), base) + "</blockquote>")
            continue
        if LIST_RE.match(line):
            items = []
            while i < n:
                mm = LIST_RE.match(lines[i])
                if mm:
                    marker = mm.group(2)
                    ordered = marker[0].isdigit()
                    mnum = re.match(r"\d+", marker)
                    num = int(mnum.group(0)) if (ordered and mnum) else 0
                    items.append((len(mm.group(1)) // 2, ordered, num, mm.group(3)))
                    i += 1
                elif not lines[i].strip():
                    j = i
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and LIST_RE.match(lines[j]):
                        i = j
                        continue
                    break
                else:
                    break
            out.append(_render_list(items, base))
            continue
        buf = []
        while i < n and lines[i].strip() and not PARA_STOP.match(lines[i]):
            buf.append(lines[i].strip())
            i += 1
        if buf:
            out.append(f"<p>{_inline(esc(' '.join(buf)), base)}</p>")
        else:
            i += 1  # safety valve: never loop forever
    return "\n".join(out).replace("\x00", "")
# ---------------------------------------------------------------- catalog

def load_catalog(domain_map, selected):
    # Count library directories, but open only first-party curated documents.
    dirs = {}
    for p in sorted(ROOT.rglob("SKILL.md")):
        if not any(part.startswith(".") for part in p.relative_to(ROOT).parts):
            # P1: a duplicated basename must never silently pick one source.
            if p.parent.name in dirs and dirs[p.parent.name] != p:
                raise ValueError(f"Duplicate skill basename: {p.parent.name} "
                                 f"({dirs[p.parent.name].relative_to(ROOT)} vs {p.relative_to(ROOT)})")
            dirs.setdefault(p.parent.name, p)
    skills = []
    for name in selected:
        p = dirs[name]
        rel = p.relative_to(ROOT).as_posix()
        raw = p.read_text(encoding="utf-8").replace(str(Path.home()) + "/", "~/")
        fm, body = parse_skill_file(raw)
        if fm.get("name") != name:
            raise ValueError(f"Directory and frontmatter disagree for {name}")
        desc = fm.get("description", "")
        # N6: relative attachment links resolve against the skill's repo folder.
        blob_dir = REPO_BLOB + str(Path(rel).parent) + "/"
        skills.append({
            "name": name, "description": desc, "desc_short": cap_words(desc)[0],
            "category": p.relative_to(ROOT).parts[0],
            "domain": domain_map.get(name, "generic"),
            "tags": detect_tags(name, desc, body), "rel_path": rel,
            "blob": REPO_BLOB + rel, "raw": REPO_RAW + rel, "raw_md": raw,
            "mtime": datetime.fromtimestamp(p.stat().st_mtime).date().isoformat(),
            "words": len(body.split()), "body_html": md_to_html(body, base=blob_dir),
        })
    return skills, len(dirs)


def load_bench():
    files = sorted(AUDIT.glob("skill_bench_*.json"))
    if not files:
        return None, None
    latest = files[-1]
    cases = json.loads(latest.read_text(encoding="utf-8"))
    return latest.stem.replace("skill_bench_", ""), cases

def enrich_curated(curated, cases, selection):
    names = {s["name"] for s in curated}
    for s in curated:
        related = selection["related"].get(s["name"], [])
        s["related"] = [r for r in related if r in names and r != s["name"]]
        use = selection["use_case"].get(s["name"], {})
        s["use_case_zh"], s["use_case_en"] = use.get("zh", ""), use.get("en", "")
        s["triggers"] = [c["query"] for c in cases if s["name"] in c["expect"]][:3]


def build_index(curated, stats, external):
    """Machine-readable skills.json index (publish.sh copies it to the site root)."""
    idx = {
        "site": "https://hl549.github.io/skills-lab/",
        "repo": REPO_URL,
        "generated": stats["generated"],
        "license": "CC-BY-4.0 (see LICENSE in the repo)",
        "note": ("Curated skills are mirrored at skills/<category>/<name>/ in the repo "
                 "(SKILL.md plus references/, scripts/, templates/)."),
        "third_party": ("External recommendation entries are link-only and never mirrored; "
                        "comply with their own licenses (e.g. CC BY-NC 4.0: attribution, "
                        "non-commercial). Do not scrape or redistribute their content."),
        "install": {
            "list_command": "./install.sh list",
            "command_template": "./install.sh --dest <hermes-skills-dir> <name>...",
            "manual": ("git clone the repo, then copy skills/<category>/<name>/ into your "
                      "agent's skills root, preserving the category layout."),
        },
        "external": [{
            "name": x["name"], "group": x["group"], "repo": x["repo"],
            "license": x["license"], "license_url": x["license_url"],
            "author": x["author"], "variant": x["variant"],
            "description_zh": x["desc_zh"], "description_en": x["desc_en"],
            "skills": [{"name": e["name"],
                        "description_zh": e.get("desc_zh", ""),
                        "description_en": e.get("desc_en", "")}
                       for e in x.get("skills", [])],
        } for x in external],
        "skills": [{
            "name": s["name"],
            "category": s["category"],
            "domain": s["domain"],
            "description": s["description"],
            "tags": s.get("tags") or [],
            "last_updated": s.get("mtime"),
            "words": s.get("words"),
            "rel_path": s["rel_path"],
            "blob_url": s["blob"],
            "raw_url": s.get("raw"),
            "triggers": s.get("triggers") or [],
            "related": s.get("related") or [],
            "use_case_zh": s.get("use_case_zh", ""),
            "use_case_en": s.get("use_case_en", ""),
        } for s in curated],
    }
    OUT_JSON.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    return OUT_JSON

def load_ui(curated):
    ui = {"zh": {}, "en": {}}
    for key, en, zh in (
        ("task_example", "Try “read a paper”", "试试「精读一篇论文」"),
        ("task_hint", "Describe your task, then open a skill for step-by-step instructions.", "输入研究任务，打开匹配的技能查看操作步骤。"),
        ("task_submit", "Search", "搜索"),
        ("matched_fields", "Why this skill matched", "匹配依据"),
        ("more_below", "↓ More below", "↓ 向下滚动查看更多"),
    ):
        ui["en"][key], ui["zh"][key] = en, zh
    for name in ("strings", "field_notes"):
        for row in (PAGE / f"{name}.tsv").read_text(encoding="utf-8").splitlines():
            if not row.strip() or row.startswith("#"):
                continue
            key, en, zh = row.split("\t")
            if key in ui["en"] or not en.strip() or not zh.strip():
                raise ValueError(f"Duplicate or incomplete translation: {key}")
            ui["zh"][key], ui["en"][key] = zh, en
    for skill in curated:
        for field in ("title", "run", "pitfall", "prompt"):
            if f"{skill['name']}.{field}" not in ui["en"]:
                raise ValueError(f"Missing {field} for {skill['name']}")
    return ui


def library_payload():
    selection = json.loads(SELECT_FILE.read_text(encoding="utf-8"))
    curated, total = load_catalog(parse_domain_map(), selection["selected"])
    bench_date, cases = load_bench()
    if cases is None:
        raise ValueError("Missing routing benchmark in tools/_out")
    enrich_curated(curated, cases, selection)
    stats = {
        "skills": len(curated), "total_library": total,
        "domains": len({s["domain"] for s in curated}),
        "bench_cases": len(cases), "bench_pass": sum(bool(c["ok"]) for c in cases),
        "bench_date": bench_date, "generated": date.today().isoformat(),
        # P1: digest of the bench input, so a stale benchmark cannot pass as fresh.
        "bench_digest": hashlib.sha256(
            json.dumps(cases, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()[:16],
    }
    return {
        "skills": curated, "bench": cases, "stats": stats,
        "labels": DOMAIN_LABELS, "labelsEn": DOMAIN_LABELS_EN,
        "tagLabels": TAG_LABELS, "order": DOMAIN_ORDER,
        "categoryLabels": CATEGORY_LABELS,
        "external": selection.get("external", []),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-published", action="store_true",
                        help="Rebuild the interface using the library snapshot in the published index.html")
    if parser.parse_args().from_published:
        published = (PAGE.parents[1] / "index.html").read_text(encoding="utf-8")
        snapshot = re.search(r'<script id="data" type="application/json">(.*?)</script>', published, re.S)
        if not snapshot:
            raise ValueError("Missing published library snapshot")
        payload = json.loads(snapshot[1])
    else:
        payload = library_payload()
    curated, stats = payload["skills"], payload["stats"]
    payload["i18n"] = load_ui(curated)
    # P2: separate the interface build date from the content snapshot date.
    stats["built"] = date.today().isoformat()
    page = (PAGE / "site.html").read_text(encoding="utf-8")
    # Give the first paint and HTML readers the default language before JS starts.
    page = re.sub(r'(<([a-z][a-z0-9]*)\b[^<>]*? data-i18n="([^"]+)"[^<>]*>)(?=</\2>)',
                  lambda m: m[1] + H.escape(payload["i18n"]["zh"][m[3]]), page)
    for marker, filename in (("__CSS__", "site.css"), ("__SEARCH__", "search.js"),
                             ("__APP__", "app.js")):
        page = page.replace(marker, (PAGE / filename).read_text(encoding="utf-8"))
    # Escape every less-than so authored text cannot change the script parsing state.
    page = page.replace("__DATA__", json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c"))
    OUT.write_text(page, encoding="utf-8")
    build_index(curated, stats, payload.get("external", []))
    print(f"Built {OUT.name} and {OUT_JSON.name}: {len(curated)}/{stats['total_library']} skills, "
          f"{stats['bench_pass']}/{stats['bench_cases']} routing cases passed.")


if __name__ == "__main__":
    main()
