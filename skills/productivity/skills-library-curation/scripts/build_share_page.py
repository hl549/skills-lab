#!/usr/bin/env python3
"""Build a self-contained shareable HTML page for the skills library (v4).

v4 changes over v3:
- bilingual UI (中文 / English): header toggle, default follows browser
  language, choice remembered in localStorage. Skill bodies stay as authored.
- dependency tags stored as keys, localized at render time
- all UI chrome strings in I18N_ZH / I18N_EN dicts (embedded in page JSON)

v3: curated display via scripts/share_select.json (non-generic custom skills;
agent-bundled excluded per .bundled_manifest); full library stays local.
v2: clickable cards -> modal with full rendered SKILL.md; dependency tags;
LLM-compat note; guide tab; recursive glob; per-skill GitHub links.

Reads:  skills/DOMAIN.md, **/SKILL.md, ~/skills_audit/skill_bench_*.json
Writes: ~/skills_audit/skills_library_share.html (single file, no deps).
Publish: bash ~/skills_site/publish.sh
"""
import html as H
import json
import re
from datetime import date, datetime
from pathlib import Path

ROOT = Path.home() / ".hermes/profiles/trade/skills"
AUDIT = Path.home() / "skills_audit"
OUT = AUDIT / "skills_library_share.html"
OUT_JSON = AUDIT / "skills_library_index.json"
REPO_BLOB = "https://github.com/hl549/skills-lab/blob/main/skills/"
REPO_RAW = "https://raw.githubusercontent.com/hl549/skills-lab/main/skills/"
ISSUES_NEW = "https://github.com/hl549/skills-lab/issues/new/choose"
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

def parse_skill_file(text):
    """Return (frontmatter dict, body markdown)."""
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if m:
        fm_text, body = m.group(1), text[m.end():]
    else:
        fm_text, body = "", text
    fm = {}
    name = re.search(r"^name:\s*(.+)$", fm_text, re.M)
    desc = re.search(r"^description:\s*(.+)$", fm_text, re.M)
    if name:
        fm["name"] = name.group(1).strip().strip("\"'")
    if desc:
        fm["description"] = desc.group(1).strip().strip("\"'")
    return fm, body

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

def _inline(s):
    """Inline markdown on already-HTML-escaped text."""
    codes = []

    def stash(m):
        codes.append(m.group(1))
        return f"\x00C{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, s)

    def link(m):
        text, url = m.group(1), H.unescape(m.group(2))
        if re.match(r"^(https?:|mailto:|/|#)", url) or re.match(r"^[\w.-]+\.[a-z]{2,}(/|$)", url):
            safe = (url.replace('"', "%22").replace("<", "%3C")
                     .replace(">", "%3E").replace(" ", "%20"))
            return f'<a href="{safe}" target="_blank" rel="noopener noreferrer">{text}</a>'
        return text

    s = re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", s)
    s = re.sub(r"\x00C(\d+)\x00",
               lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)
    return s

LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
PARA_STOP = re.compile(r"^(#{1,6}\s|```|\s*([-*+]|\d+[.)])\s|>|\s*\|)")

def _render_list(items):
    tag = "ol" if items[0][1] else "ul"
    lis = []
    for indent, ordered, num, text in items:
        cls = f' class="lv{min(indent, 3)}"' if indent else ""
        val = f' value="{num}"' if ordered else ""
        lis.append(f"<li{cls}{val}>{_inline(esc(text))}</li>")
    return f"<{tag}>{''.join(lis)}</{tag}>"
def md_to_html(md):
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
            out.append(f"<h{lvl}>{_inline(esc(m.group(2).strip()))}</h{lvl}>")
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
                t += [f"<th>{_inline(esc(c))}</th>" for c in head]
                t.append("</tr></thead><tbody>")
                for r in rows[2:]:
                    t.append("<tr>" + "".join(f"<td>{_inline(esc(c))}</td>"
                                             for c in cells(r)) + "</tr>")
                t.append("</tbody></table></div>")
                out.append("".join(t))
            continue
        if line.lstrip().startswith(">"):
            buf = []
            while i < n and lines[i].lstrip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>" + _inline(esc(" ".join(x for x in buf if x.strip()))) + "</blockquote>")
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
            out.append(_render_list(items))
            continue
        buf = []
        while i < n and lines[i].strip() and not PARA_STOP.match(lines[i]):
            buf.append(lines[i].strip())
            i += 1
        if buf:
            out.append(f"<p>{_inline(esc(' '.join(buf)))}</p>")
        else:
            i += 1  # safety valve: never loop forever
    return "\n".join(out).replace("\x00", "")
# ---------------------------------------------------------------- catalog

def load_catalog(domain_map):
    skills, seen = [], set()
    for p in sorted(ROOT.rglob("SKILL.md")):
        rel = p.relative_to(ROOT)
        parts = rel.parts
        if any(part.startswith(".") for part in parts):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        fm, body = parse_skill_file(text)
        name = fm.get("name") or parts[-2]
        if name in seen:
            continue
        seen.add(name)
        cat = parts[0]  # top-level category dir (works for depths 2-4)
        desc = fm.get("description", "")
        short, _trunc = cap_words(desc, 100)
        skills.append({
            "name": name,
            "description": desc,
            "desc_short": short,
            "category": cat,
            "domain": domain_map.get(name, "generic"),
            "tags": detect_tags(name, desc, body),
            "rel_path": str(rel),
            "blob": REPO_BLOB + str(rel),
            "mtime": datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d"),
            "words": len(body.split()),
            "body_html": md_to_html(body),
        })
    mapped_missing = sorted(set(domain_map) - seen)
    return skills, mapped_missing

def load_bench():
    files = sorted(AUDIT.glob("skill_bench_*.json"))
    if not files:
        return None, None
    latest = files[-1]
    cases = json.loads(latest.read_text(encoding="utf-8"))
    return latest.stem.replace("skill_bench_", ""), cases

def load_selected():
    """Curated name list for the share site (None = show everything)."""
    if not SELECT_FILE.exists():
        return None
    data = json.loads(SELECT_FILE.read_text(encoding="utf-8"))
    return [n.strip() for n in data.get("selected", []) if n.strip()]

def load_external():
    """Third-party external recommendations (link-only cards, no mirroring)."""
    if not SELECT_FILE.exists():
        return []
    data = json.loads(SELECT_FILE.read_text(encoding="utf-8"))
    return data.get("external", []) or []

def load_curation_meta():
    """(related map, use_case map) curated in share_select.json."""
    if not SELECT_FILE.exists():
        return {}, {}
    data = json.loads(SELECT_FILE.read_text(encoding="utf-8"))
    return data.get("related") or {}, data.get("use_case") or {}

def enrich_curated(curated, bench_cases, selected):
    """Attach per-skill machine/human extras: raw URL + text, bench triggers,
    related links, use cases. raw_md is embedded only in curated mode (size)."""
    related_map, usecase_map = load_curation_meta()
    names = {s["name"] for s in curated}
    cases = bench_cases or []
    for s in curated:
        s["raw"] = REPO_RAW + s["rel_path"]
        if selected:
            try:
                s["raw_md"] = (ROOT / s["rel_path"]).read_text(
                    encoding="utf-8", errors="replace")
            except OSError:
                pass
        rel = related_map.get(s["name"]) or []
        s["related"] = [r for r in rel if r in names and r != s["name"]]
        uc = usecase_map.get(s["name"]) or {}
        if isinstance(uc, dict):
            s["use_case_zh"], s["use_case_en"] = uc.get("zh", ""), uc.get("en", "")
        else:
            s["use_case_zh"], s["use_case_en"] = str(uc), ""
        s["triggers"] = [c.get("query") for c in cases
                         if s["name"] in (c.get("expect") or []) and c.get("query")][:3]

def build_index(curated, stats):
    """Machine-readable skills.json index (publish.sh copies it to the site root)."""
    idx = {
        "site": "https://hl549.github.io/skills-lab/",
        "repo": REPO_URL,
        "generated": stats["generated"],
        "license": "CC-BY-4.0 (see LICENSE in the repo)",
        "note": ("Curated skills are mirrored at skills/<category>/<name>/ in the repo "
                 "(SKILL.md plus references/, scripts/, templates/)."),
        "third_party": ("External recommendation entries are link-only and never mirrored; "
                        "comply with their own licenses (CC BY-NC 4.0: attribution, "
                        "non-commercial). Do not scrape or redistribute their content."),
        "install": {
            "script": "./install.sh list | ./install.sh --dest <hermes-skills-dir> <name>...",
            "manual": ("git clone the repo, then copy skills/<category>/<name>/ into your "
                      "agent's skills root, preserving the category layout."),
        },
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

# ---------------------------------------------------------------- page

CSS = """
:root { --bg:#0f1420; --card:#1a2233; --ink:#e8edf7; --mut:#9aa7bd; --acc:#5b8def; --ok:#3fb97f; --bad:#e05c5c; --line:#2a3550; }
* { box-sizing:border-box; }
body { margin:0; font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--ink); }
header { position:relative; padding:28px 120px 10px 20px; max-width:1080px; margin:0 auto; }
h1 { font-size:22px; margin:0 0 6px; }
.tagline { font-size:14px; margin:2px 0 4px; }
.sub { color:var(--mut); font-size:13px; }
.langsw { position:absolute; top:28px; right:20px; display:flex; gap:6px; }
.langsw button { background:var(--card); color:var(--mut); border:1px solid var(--line); border-radius:8px; padding:4px 10px; font-size:12px; cursor:pointer; }
.langsw button.on { background:var(--acc); color:#fff; border-color:var(--acc); }
.chips { display:flex; flex-wrap:wrap; gap:8px; margin:14px 0; }
.chip { background:var(--card); border:1px solid var(--line); border-radius:20px; padding:6px 14px; font-size:13px; }
.chip b { color:var(--acc); }
nav { display:flex; gap:6px; flex-wrap:wrap; margin:10px 0 0; }
nav button { background:var(--card); color:var(--ink); border:1px solid var(--line); border-radius:8px; padding:8px 16px; font-size:14px; cursor:pointer; }
nav button.on { background:var(--acc); border-color:var(--acc); }
main { max-width:1080px; margin:0 auto; padding:16px 20px 60px; }
section { display:none; } section.on { display:block; }
.grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:12px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }
.card h3 { margin:0 0 6px; font-size:15px; }
.card p { margin:0; color:var(--mut); font-size:13px; line-height:1.5; word-break:break-word; }
.card.clickable { cursor:pointer; transition:border-color .15s; }
.card.clickable:hover { border-color:var(--acc); }
.viewmore { color:var(--acc); font-size:12px; margin-top:8px; }
.ovsec { margin:28px 0 12px; font-size:17px; }
.tag.ext { border-color:var(--ok); color:var(--ok); }
.extlist { margin:8px 0; padding-left:18px; font-size:12.5px; color:var(--mut); line-height:1.65; }
.ext-card .viewmore a { color:var(--acc); }
.tag { display:inline-block; font-size:11px; border-radius:6px; padding:2px 8px; margin:0 6px 6px 0; background:#243049; color:#a9c1ee; }
.tag.dep { background:#1d3329; color:#7fd6a5; }
.dom-sec { margin-bottom:26px; }
.dom-sec h2 { font-size:17px; border-left:4px solid var(--acc); padding-left:10px; }
input[type=search], select { background:var(--card); color:var(--ink); border:1px solid var(--line); border-radius:8px; padding:9px 12px; font-size:14px; }
.toolbar { display:flex; gap:10px; flex-wrap:wrap; margin-bottom:14px; }
table { width:100%; border-collapse:collapse; font-size:13px; }
th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--mut); font-weight:600; }
.pass { color:var(--ok); font-weight:700; } .fail { color:var(--bad); font-weight:700; }
.note { color:var(--mut); font-size:12px; }
footer { max-width:1080px; margin:0 auto; padding:0 20px 40px; color:var(--mut); font-size:12px; }
a { color:var(--acc); }
.btn { display:inline-block; background:var(--acc); color:#fff; border-radius:8px; padding:8px 16px; font-size:14px; text-decoration:none; margin:6px 0; }
#overlay { position:fixed; inset:0; background:rgba(5,8,15,.72); z-index:50; overflow-y:auto; padding:30px 14px; }
#overlay[hidden] { display:none; }
#modal { max-width:880px; margin:0 auto; background:var(--card); border:1px solid var(--line); border-radius:14px; padding:22px 24px; }
#mHead { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; }
#mTitle { margin:0; font-size:19px; word-break:break-all; }
#mClose { background:none; border:1px solid var(--line); color:var(--ink); border-radius:8px; font-size:16px; cursor:pointer; padding:2px 10px; }
#mMeta { margin:6px 0 10px; }
.modal-body { font-size:14px; line-height:1.65; border-top:1px solid var(--line); padding-top:6px; word-break:break-word; }
.modal-body h2, .modal-body h3, .modal-body h4, .modal-body h5, .modal-body h6 { margin:18px 0 8px; line-height:1.3; }
.modal-body h2 { font-size:17px; } .modal-body h3 { font-size:15px; } .modal-body h4 { font-size:14px; }
.modal-body p { margin:8px 0; }
.modal-body ul, .modal-body ol { margin:8px 0; padding-left:22px; }
.modal-body li { margin:3px 0; }
.modal-body li.lv1 { margin-left:18px; } .modal-body li.lv2 { margin-left:36px; } .modal-body li.lv3 { margin-left:54px; }
.modal-body pre { background:#0d1117; border:1px solid var(--line); border-radius:8px; padding:12px; overflow-x:auto; font-size:12.5px; }
.modal-body code { background:#0d1117; border-radius:4px; padding:1px 5px; font-size:12.5px; }
.modal-body pre code { background:none; padding:0; }
.modal-body table { font-size:12.5px; margin:10px 0; }
.modal-body blockquote { border-left:3px solid var(--acc); margin:10px 0; padding:2px 12px; color:var(--mut); }
.modal-body hr { border:none; border-top:1px solid var(--line); margin:16px 0; }
.modal-body a { word-break:break-all; }
.mdesc { color:var(--ink); background:#243049; border-radius:8px; padding:10px 12px; }
.tblwrap { overflow-x:auto; }
#mFoot { margin-top:14px; border-top:1px solid var(--line); padding-top:10px; }
.mcase { background:#1d2a3d; border-left:3px solid var(--ok); padding:8px 12px; border-radius:8px; font-size:13px; margin:10px 0; }
.mtrig { margin:10px 0; font-size:13px; }
.mtrig ul { margin:6px 0 0; padding-left:20px; color:var(--mut); line-height:1.6; }
.mrel { margin:10px 0; font-size:13px; }
.tag.rel { background:#2a2440; color:#c3b2f0; cursor:pointer; }
.tag.rel:hover { border-color:var(--acc); }
.tag.depclick { cursor:pointer; }
.tag.depclick:hover { border-color:var(--acc); }
.mrow { display:flex; gap:8px; flex-wrap:wrap; margin:12px 0 4px; }
.btn2 { background:var(--card); border:1px solid var(--acc); color:var(--acc); border-radius:8px; padding:6px 12px; font-size:13px; cursor:pointer; }
.btn2:hover { background:var(--acc); color:#fff; }
.minstall { margin-top:12px; border-top:1px solid var(--line); padding-top:10px; font-size:13px; }
.minstall pre { margin:6px 0; font-size:12px; }
.guide-card { margin-bottom:14px; }
.guide-card h3 { margin-top:0; }
"""
# ---------------------------------------------------------------- i18n

I18N_ZH = {
    "title": "Skills 精选分享",
    "h1": "Skills 精选分享页",
    "tagline": "大家共有的技能仓库——分享好用、好玩、可复现的 AI agent 技能",
    "sub": "实验室 Hermes 技能库精选 · 只收录非通用自研技能 · 点击任意技能卡片查看完整内容 · 生成于 {gen}",
    "chip_curated": "精选技能",
    "chip_total": "全库",
    "chip_domains": "覆盖域",
    "chip_bench": "基准用例",
    "chip_pass": "通过",
    "tab_overview": "总览",
    "tab_domains": "按域浏览",
    "tab_catalog": "全部技能",
    "tab_bench": "Benchmark",
    "tab_guide": "使用指南",
    "search_ph": "搜索技能名 / 描述 / 依赖标签…",
    "all_domains": "全部域",
    "all_categories": "全部类别",
    "ov_intro": "实验室 Hermes 技能库（全库 {total} 个，agent 自带技能不收录）中的 <b>精选 {n} 个非通用技能</b>：每个技能是一段可复用的操作规程（触发条件、步骤、坑、验证方法），覆盖 {d} 个研究工作流域。<b>点击任意技能卡片即可查看完整内容</b>；路由质量由 {b} 例 benchmark 持续回归验证（含真实历史请求）。",
    "ov_skills_title": "精选技能 · 点击卡片看全文",
    "ov_ext_title": "外部推荐 · 第三方开源项目",
    "ov_ext_note": "外部推荐为第三方作者的开源项目：本站仅作导流、不镜像其内容；使用与再分发请遵守各自许可（当前为 CC BY-NC 4.0：需署名、非商业）。",
    "ext_badge": "第三方",
    "ext_author": "作者",
    "ext_license": "许可",
    "ext_view": "访问原仓库",
    "n_skills": "{n} 个技能",
    "dom_head": "{d} · {label}（{n}）",
    "cat_count": "{a} / {b} 个技能",
    "view_full": "点击查看全文 ▸",
    "bench_h_domain": "域",
    "bench_h_query": "请求",
    "bench_h_expect": "期望 → 实际",
    "bench_h_result": "结果",
    "note_prefix": "注:",
    "bench_sum": "最近一次路由基准（{date}）：<b>{pass}/{total}</b> 通过。用例含真实历史请求；个别用例为记录在案的 legitimately 歧义场景，接受合理替代。基准针对实验室完整技能库；本站展示精选集。",
    "modal_meta": "{rel} · 更新于 {mtime} · 正文约 {words} 词",
    "modal_desc": "描述：",
    "modal_foot": "本技能为指令/SOP 文档，不绑定特定 LLM，任何 Hermes 会话配置的模型均可加载执行，也可人工阅读后用于任何 AI 助手。",
    "modal_github": "在 GitHub 查看原文件 ↗",
    "modal_raw_link": "Raw .md ↗",
    "modal_usecase": "真实用途：",
    "modal_triggers": "示例触发（摘自路由基准中的真实请求）：",
    "modal_related": "常搭配",
    "modal_install_title": "📦 安装到你的 agent",
    "modal_install_hermes": "Hermes Agent（完整版，含 scripts/references；把 ~/.hermes/skills 换成你的技能目录）：",
    "modal_install_md": "仅单文件（SKILL.md）：",
    "btn_copy_md": "复制 SKILL.md 全文",
    "btn_download_md": "下载 .md",
    "btn_copy": "复制命令",
    "btn_copied": "✓ 已复制",
    "recent_title": "🕒 最近更新",
    "foot_up": "更新于 {gen} · 由 Hermes Agent 的 skills-library-curation 技能自动生成 · ",
    "foot_repo": "源码仓库",
    "foot_submit": "提交新技能 / 改进建议：",
    "foot_form": "GitHub Issues「技能提案」表单",
    "foot_tail": "（维护者审核入库后更新本页）",
    "guide": """
  <div class="card guide-card">
    <h3>📖 关于本站</h3>
    <p>这是大家共有的技能仓库——把<b>好用、好玩、可复现</b>的 AI agent 技能收集起来互相分享。
    本站从实验室 Hermes 技能库（全库 __NTOTAL__ 个）中<b>精选 __NSKILLS__ 个非通用技能</b>；
    agent 自带的技能不收录（自带 agent，无需分享）。每个技能都是一段浓缩的可复用操作规程：
    什么时候触发、按什么步骤做、避开哪些坑、怎么验证结果。按研究工作流分为 __NDOMAINS__ 大域
    （文献 / 模拟 / 图表数据 / 写作 / 采购 / 交付 / 平台 / 侧项目），
    路由质量由 __NBENCH__ 个含真实历史请求的 benchmark 用例持续回归验证。</p>
  </div>
  <div class="card guide-card">
    <h3>🚀 如何使用技能</h3>
    <p>· <b>已用 Hermes Agent 的同学</b>：无需安装任何东西——直接用自然语言描述需求，
    agent 会自动匹配并调用相应技能。<br>
    · <b>不用 Hermes 的同学</b>：点击任意技能卡片即可阅读全文——它是一份自带上下文的
    SOP/参考文档，可以直接抄给任何 LLM 助手（ChatGPT / Claude / Codex 等）当提示词或工作流模板。<br>
    · <b>找技能</b>：「全部技能」页支持搜索（技能名 / 描述 / 依赖标签）和域、类别筛选；
    「按域浏览」按研究工作流分组查看。绿色依赖标签可点击，直接按标签过滤。<br>
    · <b>批量取用 / AI 工具</b>：站点根目录提供机器可读入口——
    <code>skills.json</code>（全部精选技能的索引：名称/域/描述/依赖/触发例句/raw 链接/更新日期）
    与 <code>llms.txt</code>（AI 抓取规则与许可边界）；仓库里的 <code>install.sh</code>
    可一键把技能装进 Hermes 技能目录（<code>./install.sh list</code> 查看可装清单）。</p>
  </div>
  <div class="card guide-card">
    <h3>📮 如何提交技能</h3>
    <p>1. 点击下方按钮打开 GitHub「技能提案」表单（需要一个免费 GitHub 账号）：<br>
    <a class="btn" href="__ISSUES__" target="_blank" rel="noopener noreferrer">提交新技能 / 改进建议 ↗</a><br>
    2. 按表单填写：技能名称、它解决什么问题、触发语句、步骤与易踩的坑。<br>
    3. 维护者审核并验证触发效果后合入技能库，重跑 benchmark，本页自动更新。<br>
    4. 希望把全库中某个技能收进精选集、或改进现有技能，也请在提案中说明理由。<br>
    熟悉 git 的同学也可以直接把技能文件以 PR 形式提交到仓库的 <code>skills/</code> 目录。</p>
  </div>
  <div class="card guide-card">
    <h3>🤖 LLM 适配说明</h3>
    <p>· 技能是纯指令/SOP 文档，<b>不绑定特定大模型</b>——Hermes 会话里配置的任何 LLM
    都能加载执行，也可以人工阅读后应用到任何 AI 助手。<br>
    · 每张技能卡片上的绿色标签是<b>依赖标签</b>，标注它可能用到的工具
    （如 Python、GitHub CLI、本地 vLLM、浏览器自动化）；缺工具时 agent 会提示安装或找替代方案。<br>
    · 库内 benchmark 与部分判断类技能使用实验室本地部署的 vLLM（qwen4-35b-a3b），可换成任何 OpenAI 兼容端点。</p>
  </div>
  <div class="card guide-card">
    <h3>🧭 管理规则（维护者）</h3>
    <p>1. 每个技能有且只有一个主域；未列出的一律归 generic。<br>
    2. 域按研究工作流阶段划分，不按工具类型。<br>
    3. 新建技能必须指定主域；改域 = 改映射一行，不动目录结构。<br>
    4. description 或索引变更后重跑 routing benchmark，任何域回退 = 硬失败。<br>
    5. 域视图用于按域审计覆盖缺口。<br>
    6. 库变更后运行 <code>~/skills_site/publish.sh</code>：一键重建页面 + 同步精选镜像 + 推送。<br>
    7. 本站只展示精选集（清单：<code>scripts/share_select.json</code>）；精选 ≠ 删库，全库留在实验室本地。</p>
  </div>
""",
}
I18N_EN = {
    "title": "Skills Lab — Curated Share",
    "h1": "Skills Lab — Curated Share",
    "tagline": "A shared skills repository — useful, fun, reproducible AI agent skills",
    "sub": "Curated from the lab Hermes skills library · non-generic custom skills only · click any card to read the full content · generated {gen}",
    "chip_curated": "Curated skills",
    "chip_total": "Full library",
    "chip_domains": "Domains",
    "chip_bench": "Bench cases",
    "chip_pass": "Passing",
    "tab_overview": "Overview",
    "tab_domains": "By domain",
    "tab_catalog": "All skills",
    "tab_bench": "Benchmark",
    "tab_guide": "Guide",
    "search_ph": "Search name / description / dependency tags…",
    "all_domains": "All domains",
    "all_categories": "All categories",
    "ov_intro": "<b>{n} curated non-generic skills</b> selected from the lab's Hermes skills library ({total} skills in total; agent-bundled skills excluded). Each skill is a reusable operating procedure — trigger conditions, steps, pitfalls, verification — covering {d} research-workflow domains. <b>Click any card to read the full content</b>; routing quality is regression-verified by {b} benchmark cases built from real historical requests.",
    "ov_skills_title": "Curated skills · click a card to read the full content",
    "ov_ext_title": "External recommendations · third-party open source",
    "ov_ext_note": "External entries are third-party open-source projects: this site links to them without mirroring content; comply with their licenses (currently CC BY-NC 4.0 — attribution required, non-commercial).",
    "ext_badge": "Third-party",
    "ext_author": "Author",
    "ext_license": "License",
    "ext_view": "View source repo",
    "n_skills": "{n} skills",
    "dom_head": "{d} · {label} ({n})",
    "cat_count": "{a} / {b} skills",
    "view_full": "Read full text ▸",
    "bench_h_domain": "Domain",
    "bench_h_query": "Request",
    "bench_h_expect": "Expected → actual",
    "bench_h_result": "Result",
    "note_prefix": "note:",
    "bench_sum": "Latest routing benchmark ({date}): <b>{pass}/{total}</b> passed. Cases include real historical requests; a few are documented legitimately-ambiguous scenarios where reasonable alternatives are accepted. The benchmark covers the full lab library; this site shows the curated subset.",
    "modal_meta": "{rel} · updated {mtime} · body ≈ {words} words",
    "modal_desc": "Description: ",
    "modal_foot": "This skill is an instruction/SOP document, not tied to any specific LLM. Any model configured in a Hermes session can load and run it; you can also read it and apply it manually to any AI assistant.",
    "modal_github": "View source on GitHub ↗",
    "modal_raw_link": "Raw .md ↗",
    "modal_usecase": "In practice:",
    "modal_triggers": "Example triggers (sampled from real benchmark requests):",
    "modal_related": "Pairs well with",
    "modal_install_title": "📦 Install into your agent",
    "modal_install_hermes": "Hermes Agent (full copy incl. scripts/references; replace ~/.hermes/skills with your skills dir):",
    "modal_install_md": "Single file (SKILL.md only):",
    "btn_copy_md": "Copy full SKILL.md",
    "btn_download_md": "Download .md",
    "btn_copy": "Copy command",
    "btn_copied": "✓ Copied",
    "recent_title": "🕒 Recently updated",
    "foot_up": "Updated {gen} · auto-generated by the skills-library-curation skill of Hermes Agent · ",
    "foot_repo": "Source repository",
    "foot_submit": "Submit a new skill or improvement: ",
    "foot_form": "GitHub Issues 'Skill proposal' form",
    "foot_tail": " (this page updates after maintainer review & merge)",
    "guide": """
  <div class="card guide-card">
    <h3>📖 About this site</h3>
    <p>A shared skills repository — collecting <b>useful, fun, reproducible</b> AI agent skills to share with each other.
    This site features <b>__NSKILLS__ curated non-generic skills</b> from the lab's Hermes skills library
    (__NTOTAL__ skills in total); agent-bundled skills are not listed (they ship with the agent — nothing to share).
    Each skill is a condensed, reusable operating procedure: when it triggers, what steps to follow,
    which pitfalls to avoid, and how to verify results. Skills are grouped into __NDOMAINS__ research-workflow domains
    (literature / simulation / figures &amp; data / writing / procurement / delivery / platform / side projects);
    routing quality is regression-verified by __NBENCH__ benchmark cases built from real historical requests.</p>
  </div>
  <div class="card guide-card">
    <h3>🚀 How to use skills</h3>
    <p>· <b>If you use Hermes Agent</b>: nothing to install — just describe your need in natural language
    and the agent matches and invokes the right skill automatically.<br>
    · <b>If you don't use Hermes</b>: click any skill card to read the full text — it is a self-contained
    SOP/reference document you can paste into any LLM assistant (ChatGPT / Claude / Codex …) as a prompt or workflow template.<br>
    · <b>Finding skills</b>: the "All skills" tab supports search (name / description / dependency tags) and
    domain &amp; category filters; "By domain" groups skills by research workflow. Green dependency tags are
    clickable — they filter the catalog directly.<br>
    · <b>Bulk access / AI tools</b>: the site root exposes machine-readable entry points —
    <code>skills.json</code> (full index of curated skills: name/domain/description/tags/trigger examples/raw URLs/updated dates)
    and <code>llms.txt</code> (fetching rules &amp; license boundaries for agents); the repo's <code>install.sh</code>
    installs skills into a Hermes skills directory in one command (<code>./install.sh list</code> shows what's available).</p>
  </div>
  <div class="card guide-card">
    <h3>📮 How to submit a skill</h3>
    <p>1. Click the button below to open the GitHub "skill proposal" form (a free GitHub account is needed):<br>
    <a class="btn" href="__ISSUES__" target="_blank" rel="noopener noreferrer">Submit a new skill / improvement ↗</a><br>
    2. Fill in the form: skill name, what problem it solves, trigger phrases, steps and common pitfalls.<br>
    3. The maintainer reviews and verifies routing, then merges it into the library, re-runs the benchmark, and this page updates automatically.<br>
    4. Want a skill from the full library promoted into the curated set, or an improvement to an existing skill? State your case in the proposal.<br>
    Git-savvy users can also submit skill files directly as PRs to the <code>skills/</code> directory.</p>
  </div>
  <div class="card guide-card">
    <h3>🤖 LLM compatibility</h3>
    <p>· Skills are plain instruction/SOP documents, <b>not tied to any specific LLM</b> — any LLM configured in a
    Hermes session can load and run them, and you can read them and apply them to any AI assistant manually.<br>
    · Green tags on each card are <b>dependency tags</b> marking tools it may use
    (e.g. Python, GitHub CLI, local vLLM, browser automation); when a tool is missing, the agent will suggest installing it or an alternative.<br>
    · The library benchmark and some judgment-based skills use the lab's local vLLM deployment (qwen4-35b-a3b); any OpenAI-compatible endpoint works.</p>
  </div>
  <div class="card guide-card">
    <h3>🧭 Management rules (maintainers)</h3>
    <p>1. Each skill has exactly one primary domain; anything unlisted falls to generic.<br>
    2. Domains follow research-workflow stages, not tool types.<br>
    3. New skills must declare a primary domain; changing domain = editing one mapping line, no directory moves.<br>
    4. After description or index changes, re-run the routing benchmark; any domain regression = hard failure.<br>
    5. Domain views are used to audit coverage gaps per domain.<br>
    6. After library changes run <code>~/skills_site/publish.sh</code>: one command rebuilds the page, syncs the curated mirror and pushes.<br>
    7. This site shows the curated set only (list: <code>scripts/share_select.json</code>); curating ≠ deleting — the full library stays local to the lab.</p>
  </div>
""",
}
JS = """
const D = JSON.parse(document.getElementById('data').textContent);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function fmt(t, o) { return String(t).replace(/\\{(\\w+)\\}/g, (m, k) => (o[k] !== undefined ? o[k] : m)); }
function getLS(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
function setLS(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
let LANG = getLS('skillsLabLang');
if (LANG !== 'zh' && LANG !== 'en') LANG = ((navigator.language || '').toLowerCase().indexOf('zh') === 0 ? 'zh' : 'en');
function L(k) {
  if (D.i18n[LANG] && D.i18n[LANG][k] !== undefined) return D.i18n[LANG][k];
  if (D.i18n.zh[k] !== undefined) return D.i18n.zh[k];
  return k;
}
function tagLabel(t) { return (D.tagLabels[LANG] && D.tagLabels[LANG][t]) || D.tagLabels.zh[t] || t; }
function domLabel(d) { return (LANG === 'en' ? (D.labelsEn[d] || d) : (D.labels[d] || d)); }
D.skills.forEach((s, i) => s._i = i);
const byDomain = {};
D.skills.forEach(s => { (byDomain[s.domain] ||= []).push(s); });

function tagHtml(s) {
  return `<span class="tag">${esc(s.domain)} · ${esc(domLabel(s.domain))}</span>` +
    `<span class="tag">${esc(s.category)}</span>` +
    s.tags.slice(0, 3).map(t => `<span class="tag dep depclick" title="click to filter" onclick="event.stopPropagation();setTagFilter('${esc(t)}')">${esc(tagLabel(t))}</span>`).join('');
}
function skillIndex(n) { return D.skills.findIndex(x => x.name === n); }
function fallbackCopy(text, done) {
  const ta = document.createElement('textarea');
  ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
  document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); } catch (e) {}
  ta.remove(); done();
}
function copyFrom(text, btn) {
  const done = () => { const t = btn.textContent; btn.textContent = L('btn_copied'); setTimeout(() => { btn.textContent = t; }, 1600); };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
  } else fallbackCopy(text, done);
}
function downloadSkillMd() {
  const s = D.skills[lastModal];
  if (!s || !s.raw_md) return;
  const blob = new Blob([s.raw_md], {type: 'text/markdown;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = s.name + '.SKILL.md';
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
function setTagFilter(t) {
  q.value = tagLabel(t);
  closeModal();
  document.querySelector('nav button[data-t="catalog"]').click();
  renderCatalog();
}
function cardHtml(s) {
  return `<div class="card clickable" onclick="openModal(${s._i})">
    <h3>${esc(s.name)}</h3>${tagHtml(s)}
    <p>${esc(s.desc_short || s.description)}</p>
    <div class="viewmore">${esc(L('view_full'))}</div></div>`;
}
let lastModal = -1;

function renderOverview() {
  document.getElementById('ovIntro').innerHTML = fmt(L('ov_intro'),
    {n: D.stats.skills, total: D.stats.total_library, d: D.stats.domains, b: D.stats.bench_cases});
  document.getElementById('ovGrid').innerHTML = D.order.filter(d => (byDomain[d] || []).length).map(d => {
    const n = (byDomain[d] || []).length;
    return `<div class="card"><h3>${esc(d)} · ${esc(domLabel(d))}</h3><p>${esc(fmt(L('n_skills'), {n}))}</p>
      <span class="tag">${esc((byDomain[d] || []).slice(0, 4).map(s => s.name).join(', '))}${n > 4 ? ' …' : ''}</span></div>`;
  }).join('');
  document.getElementById('ovSkills').innerHTML = D.skills.map(cardHtml).join('');
  renderRecent();
  renderExt();
}
function renderRecent() {
  const el = document.getElementById('ovRecent');
  if (!el) return;
  const rec = [...D.skills]
    .sort((a, b) => String(b.mtime || '').localeCompare(String(a.mtime || '')))
    .slice(0, 5);
  el.innerHTML = rec.map(s => `<div class="card clickable" onclick="openModal(${s._i})">
    <h3>${esc(s.name)}</h3>
    <p class="note">${esc(s.mtime)} · ${esc(s.category)}</p></div>`).join('');
}
function renderExt() {
  const el = document.getElementById('ovExt');
  if (!el) return;
  const list = D.external || [];
  el.innerHTML = list.map(x => `<div class="card ext-card">
    <h3>${esc(x.name)} <span class="tag ext">${esc(L('ext_badge'))}</span></h3>
    <p>${esc(LANG === 'en' ? (x.desc_en || '') : (x.desc_zh || ''))}</p>
    ${x.variant ? `<div style="margin-bottom:6px"><span class="tag">${esc(x.variant)}</span></div>` : ''}
    ${(x.skills || []).length ? `<ul class="extlist">${x.skills.map(s => `<li><b>${esc(s.name)}</b> — ${esc(LANG === 'en' ? (s.desc_en || '') : (s.desc_zh || ''))}</li>`).join('')}</ul>` : ''}
    <div class="note">${esc(L('ext_author'))}: ${esc(x.author || '')} · ${esc(L('ext_license'))}: <a href="${esc(x.license_url || '#')}" target="_blank" rel="noopener noreferrer">${esc(x.license || '')}</a></div>
    <div class="viewmore"><a href="${esc(x.repo)}" target="_blank" rel="noopener noreferrer">${esc(L('ext_view'))} ↗</a></div>
  </div>`).join('');
}
function renderDomains() {
  document.getElementById('domains').innerHTML = D.order.filter(d => byDomain[d]).map(d => `
  <div class="dom-sec"><h2>${esc(fmt(L('dom_head'), {d: d, label: domLabel(d), n: byDomain[d].length}))}</h2>
  <div class="grid">${byDomain[d].map(cardHtml).join('')}</div></div>`).join('');
}
const fdom = document.getElementById('fdom'), fcat = document.getElementById('fcat'), q = document.getElementById('q');
function renderFilters() {
  const keepD = fdom.value, keepC = fcat.value;
  fdom.innerHTML = ''; fcat.innerHTML = '';
  fdom.add(new Option(L('all_domains'), ''));
  fcat.add(new Option(L('all_categories'), ''));
  [...new Set(D.skills.map(s => s.domain))].sort().forEach(d => fdom.add(new Option(`${d} · ${domLabel(d)}`, d)));
  [...new Set(D.skills.map(s => s.category))].sort().forEach(c => fcat.add(new Option(c, c)));
  if ([...fdom.options].some(o => o.value === keepD)) fdom.value = keepD;
  if ([...fcat.options].some(o => o.value === keepC)) fcat.value = keepC;
}
function renderCatalog() {
  const term = q.value.trim().toLowerCase();
  const list = D.skills.filter(s =>
    (!fdom.value || s.domain === fdom.value) &&
    (!fcat.value || s.category === fcat.value) &&
    (!term || s.name.toLowerCase().includes(term) ||
     (s.description || '').toLowerCase().includes(term) ||
     s.tags.concat(s.tags.map(tagLabel)).join(' ').toLowerCase().includes(term)));
  document.getElementById('catGrid').innerHTML = list.map(cardHtml).join('');
  document.getElementById('catCount').textContent = fmt(L('cat_count'), {a: list.length, b: D.skills.length});
}
[q, fdom, fcat].forEach(el => el.addEventListener(el === q ? 'input' : 'change', renderCatalog));

function renderBench() {
  const sum = document.getElementById('benchSum');
  sum.innerHTML = D.bench.length
    ? fmt(L('bench_sum'), {date: D.stats.bench_date, pass: D.stats.bench_pass, total: D.stats.bench_cases})
    : '';
  document.getElementById('benchBody').innerHTML = D.bench.map(c => `
  <tr><td>${c.id}</td><td>${esc(c.domain)}</td><td>${esc(c.query)}</td>
  <td class="note">${esc((c.expect || []).join(' / '))} → ${esc(c.picked || '-')}${c.note ? `<br>${esc(L('note_prefix'))} ${esc(c.note)}` : ''}</td>
  <td class="${c.ok ? 'pass' : 'fail'}">${c.ok ? '✓' : '✗'}</td></tr>`).join('');
}
function renderGuide() {
  document.getElementById('guideWrap').innerHTML = D.i18n[LANG].guide || '';
}

const overlay = document.getElementById('overlay');
function openModal(i) {
  lastModal = i;
  const s = D.skills[i];
  document.getElementById('mTitle').textContent = s.name;
  document.getElementById('mTags').innerHTML = tagHtml(s);
  document.getElementById('mMeta').textContent =
    fmt(L('modal_meta'), {rel: s.rel_path, mtime: s.mtime, words: s.words});
  const uc = LANG === 'en' ? (s.use_case_en || s.use_case_zh) : (s.use_case_zh || s.use_case_en);
  let ex = '';
  if (uc) ex += `<p class="mcase">💡 <b>${esc(L('modal_usecase'))}</b> ${esc(uc)}</p>`;
  if ((s.triggers || []).length)
    ex += `<div class="mtrig"><b>${esc(L('modal_triggers'))}</b><ul>${s.triggers.map(t => `<li>${esc(t)}</li>`).join('')}</ul></div>`;
  const relHtml = (s.related || []).map(n => {
    const j = skillIndex(n);
    return j >= 0
      ? `<span class="tag rel" onclick="openModal(${j})">${esc(n)} ▸</span>`
      : `<span class="tag">${esc(n)}</span>`;
  }).join(' ');
  if (relHtml) ex += `<div class="mrel"><b>${esc(L('modal_related'))}:</b> ${relHtml}</div>`;
  document.getElementById('mExtras').innerHTML = ex;
  document.getElementById('mBody').innerHTML =
    (s.description ? `<p class="mdesc"><b>${esc(L('modal_desc'))}</b>${esc(s.description)}</p>` : '') + s.body_html;
  document.getElementById('mFoot').innerHTML =
    `${esc(L('modal_foot'))} · <a href="${esc(s.blob)}" target="_blank" rel="noopener noreferrer">${esc(L('modal_github'))}</a>` +
    (s.raw ? ` · <a href="${esc(s.raw)}" target="_blank" rel="noopener noreferrer">${esc(L('modal_raw_link'))}</a>` : '');
  let acts = '';
  if (s.raw_md)
    acts = `<div class="mrow">
      <button class="btn2" onclick="copyFrom(D.skills[lastModal].raw_md, this)">${esc(L('btn_copy_md'))}</button>
      <button class="btn2" onclick="downloadSkillMd()">${esc(L('btn_download_md'))}</button></div>`;
  document.getElementById('mActions').innerHTML = acts;
  const dir = s.rel_path.replace('/SKILL.md', '');
  const fullCmd = `git clone --depth 1 https://github.com/hl549/skills-lab.git /tmp/skills-lab && mkdir -p $HOME/.hermes/skills/${s.category} && cp -r /tmp/skills-lab/skills/${dir} $HOME/.hermes/skills/${s.category}/`;
  let inst = `<div class="minstall"><b>${esc(L('modal_install_title'))}</b>
    <div class="note" style="margin-top:6px">${esc(L('modal_install_hermes'))}</div>
    <pre id="mCmdFull">${esc(fullCmd)}</pre>
    <button class="btn2" onclick="copyFrom(document.getElementById('mCmdFull').textContent, this)">${esc(L('btn_copy'))}</button>`;
  if (s.raw) {
    const mdCmd = `mkdir -p $HOME/.hermes/skills/${dir} && curl -fsSL ${s.raw} -o $HOME/.hermes/skills/${dir}/SKILL.md`;
    inst += `<div class="note" style="margin-top:8px">${esc(L('modal_install_md'))}</div>
    <pre id="mCmdMd">${esc(mdCmd)}</pre>
    <button class="btn2" onclick="copyFrom(document.getElementById('mCmdMd').textContent, this)">${esc(L('btn_copy'))}</button>`;
  }
  inst += '</div>';
  document.getElementById('mInstall').innerHTML = inst;
  overlay.hidden = false;
  document.body.style.overflow = 'hidden';
  overlay.scrollTop = 0;
}
function closeModal() { overlay.hidden = true; document.body.style.overflow = ''; lastModal = -1; }
document.getElementById('mClose').addEventListener('click', closeModal);
overlay.addEventListener('click', e => { if (e.target === overlay) closeModal(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('nav button').forEach(x => x.classList.remove('on'));
  document.querySelectorAll('main section').forEach(x => x.classList.remove('on'));
  b.classList.add('on');
  document.getElementById(b.dataset.t).classList.add('on');
  window.scrollTo({ top: 0 });
}));

function applyLang() {
  document.documentElement.lang = LANG === 'zh' ? 'zh-CN' : 'en';
  document.title = L('title') + ' · ' + D.stats.generated;
  document.getElementById('langZh').classList.toggle('on', LANG === 'zh');
  document.getElementById('langEn').classList.toggle('on', LANG === 'en');
  const o = {gen: D.stats.generated, n: D.stats.skills, total: D.stats.total_library,
             d: D.stats.domains, b: D.stats.bench_cases, pass: D.stats.bench_pass};
  document.querySelectorAll('[data-i18n]').forEach(el => {
    el.textContent = fmt(L(el.getAttribute('data-i18n')), o);
  });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    el.placeholder = L(el.getAttribute('data-i18n-ph'));
  });
  renderOverview(); renderDomains(); renderFilters(); renderCatalog();
  renderBench(); renderGuide();
  if (lastModal >= 0) openModal(lastModal);
}
function setLang(l) { LANG = l; setLS('skillsLabLang', l); applyLang(); }
applyLang();
"""
TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Skills 精选分享 · __GEN__</title>
<style>__CSS__</style>
</head>
<body>
<header>
  <div class="langsw">
    <button id="langZh" onclick="setLang('zh')">中文</button>
    <button id="langEn" onclick="setLang('en')">EN</button>
  </div>
  <h1 data-i18n="h1">Skills 精选分享页</h1>
  <div class="tagline" data-i18n="tagline">大家共有的技能仓库——分享好用、好玩、可复现的 AI agent 技能</div>
  <div class="sub" data-i18n="sub">实验室 Hermes 技能库精选 · 只收录非通用自研技能 · 点击任意技能卡片查看完整内容 · 生成于 __GEN__</div>
  <div class="chips">
    <span class="chip"><span data-i18n="chip_curated">精选技能</span> <b>__NSKILLS__</b></span>
    <span class="chip"><span data-i18n="chip_total">全库</span> <b>__NTOTAL__</b></span>
    <span class="chip"><span data-i18n="chip_domains">覆盖域</span> <b>__NDOMAINS__</b></span>
    <span class="chip"><span data-i18n="chip_bench">基准用例</span> <b>__NBENCH__</b></span>
    <span class="chip"><span data-i18n="chip_pass">通过</span> <b>__NPASS__</b></span>
  </div>
  <nav>
    <button data-t="overview" class="on" data-i18n="tab_overview">总览</button>
    <button data-t="domains" data-i18n="tab_domains">按域浏览</button>
    <button data-t="catalog" data-i18n="tab_catalog">全部技能</button>
    <button data-t="bench" data-i18n="tab_bench">Benchmark</button>
    <button data-t="guide" data-i18n="tab_guide">使用指南</button>
  </nav>
</header>
<main>
  <section id="overview" class="on">
    <p id="ovIntro"></p>
    <div class="grid" id="ovGrid"></div>
    <h3 class="ovsec" data-i18n="recent_title">🕒 最近更新</h3>
    <div class="grid" id="ovRecent"></div>
    <h3 class="ovsec" data-i18n="ov_skills_title">精选技能 · 点击卡片看全文</h3>
    <div class="grid" id="ovSkills"></div>
    <h3 class="ovsec" data-i18n="ov_ext_title">外部推荐 · 第三方开源项目</h3>
    <div class="grid" id="ovExt"></div>
    <p class="note" data-i18n="ov_ext_note"></p>
  </section>
  <section id="domains"></section>
  <section id="catalog">
    <div class="toolbar">
      <input type="search" id="q" data-i18n-ph="search_ph" placeholder="搜索技能名 / 描述 / 依赖标签…" style="flex:1;min-width:220px">
      <select id="fdom"></select>
      <select id="fcat"></select>
    </div>
    <div class="grid" id="catGrid"></div>
    <p class="note" id="catCount"></p>
  </section>
  <section id="bench">
    <p class="note" id="benchSum"></p>
    <div class="tblwrap">
    <table>
      <thead><tr><th>#</th><th data-i18n="bench_h_domain">域</th><th data-i18n="bench_h_query">请求</th><th data-i18n="bench_h_expect">期望 → 实际</th><th data-i18n="bench_h_result">结果</th></tr></thead>
      <tbody id="benchBody"></tbody>
    </table>
    </div>
  </section>
  <section id="guide">
    <div id="guideWrap"></div>
  </section>
</main>
<div id="overlay" hidden>
  <div id="modal">
    <div id="mHead"><h2 id="mTitle"></h2><button id="mClose" aria-label="close">✕</button></div>
    <div id="mTags"></div>
    <div id="mMeta" class="note"></div>
    <div id="mExtras"></div>
    <div id="mBody" class="modal-body"></div>
    <div id="mFoot" class="note"></div>
    <div id="mActions"></div>
    <div id="mInstall"></div>
  </div>
</div>
<footer>
  <span data-i18n="foot_up">更新于 __GEN__ · 由 Hermes Agent 的 skills-library-curation 技能自动生成 · </span>
  <a href="__REPO__" target="_blank" rel="noopener noreferrer" data-i18n="foot_repo">源码仓库</a><br>
  <span data-i18n="foot_submit">提交新技能 / 改进建议：</span>
  <a href="__ISSUES__" target="_blank" rel="noopener noreferrer" data-i18n="foot_form">GitHub Issues「技能提案」表单</a>
  <span data-i18n="foot_tail">（维护者审核入库后更新本页）</span>
  __MISSING__
</footer>
<script id="data" type="application/json">__DATA__</script>
<script>__JS__</script>
</body>
</html>
"""

def _sub_guide(s, n_total, n_skills, n_domains, n_bench):
    return (s.replace("__NTOTAL__", str(n_total))
             .replace("__NSKILLS__", str(n_skills))
             .replace("__NDOMAINS__", str(n_domains))
             .replace("__NBENCH__", str(n_bench))
             .replace("__ISSUES__", ISSUES_NEW))

def build_html(skills, bench_date, bench_cases, mapped_missing, total_library=None, external=None):
    n_pass = sum(1 for c in bench_cases if c.get("ok")) if bench_cases else 0
    stats = {
        "skills": len(skills),
        "total_library": total_library if total_library is not None else len(skills),
        "domains": len({s["domain"] for s in skills}),
        "bench_cases": len(bench_cases) if bench_cases else 0,
        "bench_pass": n_pass,
        "bench_date": bench_date or "",
        "generated": str(date.today()),
    }
    ui = {}
    for lang, d in (("zh", I18N_ZH), ("en", I18N_EN)):
        ui[lang] = dict(d)
        ui[lang]["guide"] = _sub_guide(d["guide"], stats["total_library"],
                                       stats["skills"], stats["domains"],
                                       stats["bench_cases"])
    payload = {
        "skills": skills,
        "bench": bench_cases or [],
        "stats": stats,
        "labels": DOMAIN_LABELS,
        "labelsEn": DOMAIN_LABELS_EN,
        "tagLabels": TAG_LABELS,
        "order": DOMAIN_ORDER,
        "i18n": ui,
        "external": external or [],
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    missing = (" · 注意：映射中未命中目录的名字：" + ", ".join(mapped_missing)) if mapped_missing else ""

    html = (TEMPLATE
            .replace("__CSS__", CSS)
            .replace("__JS__", JS)
            .replace("__DATA__", data_json)
            .replace("__GEN__", stats["generated"])
            .replace("__NSKILLS__", str(stats["skills"]))
            .replace("__NTOTAL__", str(stats["total_library"]))
            .replace("__NDOMAINS__", str(stats["domains"]))
            .replace("__NBENCH__", str(stats["bench_cases"]))
            .replace("__NPASS__", str(stats["bench_pass"]))
            .replace("__ISSUES__", ISSUES_NEW)
            .replace("__REPO__", REPO_URL)
            .replace("__MISSING__", missing))
    OUT.write_text(html, encoding="utf-8")
    return stats, mapped_missing


def main():
    domain_map = parse_domain_map()
    skills, mapped_missing = load_catalog(domain_map)
    bench_date, bench_cases = load_bench()
    selected = load_selected()
    external = load_external()
    if selected:
        by_name = {s["name"]: s for s in skills}
        curated = [by_name[n] for n in selected if n in by_name]
        miss = [n for n in selected if n not in by_name]
        if miss:
            print(f"WARN selected names not in catalog: {miss}")
    else:
        curated = skills
    enrich_curated(curated, bench_cases, bool(selected))
    stats, mapped_missing = build_html(curated, bench_date, bench_cases,
                                       mapped_missing, total_library=len(skills),
                                       external=external)
    idx_path = build_index(curated, stats)
    print(f"wrote {OUT} ({OUT.stat().st_size:,} bytes)")
    print(f"wrote {idx_path} ({idx_path.stat().st_size:,} bytes)")
    print(f"curated={stats['skills']}/{stats['total_library']} bench={stats['bench_pass']}/{stats['bench_cases']}")
    if mapped_missing:
        print(f"WARN mapped names not in catalog: {mapped_missing}")


if __name__ == "__main__":
    main()
