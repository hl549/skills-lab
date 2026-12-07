#!/usr/bin/env python3
"""Build a self-contained shareable HTML page for the skills library (v3).

v3 changes over v2:
- curated display: only skills listed in scripts/share_select.json appear on
  the site and in the repo mirror (non-generic custom skills; agent-bundled
  ones excluded - see .bundled_manifest); the full library stays local
- header shows curated count + library total; bench tab notes full-library scope

v2 changes over v1:
- every skill card is clickable -> modal with the FULL rendered SKILL.md body
- per-skill dependency tags (detected from content) + LLM-compat note
- card description capped at 200 words (full description shown in modal)
- new "使用指南" tab: about / how to use / how to submit / LLM compat / rules
- recursive glob: catches all skills incl. nested categories (103, was 99)
- per-skill link to the raw file in the public mirror repo

Reads:  skills/DOMAIN.md (domain map), **/SKILL.md (catalog),
        ~/skills_audit/skill_bench_*.json (latest routing benchmark).
Writes: ~/skills_audit/skills_library_share.html (single file, no deps).

Regenerate + publish in one step:
    bash ~/skills_site/publish.sh
"""
import html as H
import json
import re
from datetime import date, datetime
from pathlib import Path

ROOT = Path.home() / ".hermes/profiles/trade/skills"
AUDIT = Path.home() / "skills_audit"
OUT = AUDIT / "skills_library_share.html"
REPO_BLOB = "https://github.com/hl549/skills-lab/blob/main/skills/"
ISSUES_NEW = "https://github.com/hl549/skills-lab/issues/new/choose"
REPO_URL = "https://github.com/hl549/skills-lab"
SELECT_FILE = Path(__file__).resolve().parent / "share_select.json"

DOMAIN_LABELS = {
    "lit": "文献", "sim": "模拟", "fig": "图表与数据", "write": "写作",
    "procure": "采购", "deliver": "交付", "platform": "平台与元能力",
    "games": "侧项目", "generic": "通用工具",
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

def cap_words(text, n=200):
    words = text.split()
    if len(words) <= n:
        return text, False
    return " ".join(words[:n]) + " …", True

# ------------------------------------------------------- dependency tags

DEP_RULES = [
    ("本地模型 vLLM", r"vllm|127\.0\.0\.1:8000|localhost:8000"),
    ("云端 LLM API", r"openai|gpt-4|gpt-5|chatgpt|claude|deepseek|gemini|qwen"),
    ("GitHub", r"github|gh (api|repo|pr|auth|issue|cli)|pull request"),
    ("Python", r"python3?|pip\b|venv|uv (run|pip)|pytest|conda"),
    ("科学计算", r"numpy|scipy|pandas|matplotlib"),
    ("图像/视频/PDF", r"opencv|pillow|ffmpeg|pdftoppm|img2pdf|imagemagick|pdftotext|pdf"),
    ("浏览器自动化", r"playwright|puppeteer|selenium|browser_navigate|browser_click"),
    ("终端/远程", r"\btmux\b|\bssh\b|\bscp\b|bash|shell"),
    ("Node.js", r"\bnpx\b|\bnpm\b|nodejs|node\.js"),
    ("学术检索", r"arxiv|openalex|semantic scholar|crossref|pubmed|\bdoi\b"),
    ("消息渠道", r"wechat|whatsapp|telegram|discord|slack|\bqq\b"),
    ("ComfyUI", r"comfyui"),
    ("MATLAB", r"matlab"),
    ("Excel/Office", r"openpyxl|xlsx|docx|pptx|excel"),
]

def detect_tags(name, desc, body):
    blob = f"{name} {desc} {body}".lower()
    tags = [label for label, pat in DEP_RULES if re.search(pat, blob)]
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
        short, _trunc = cap_words(desc, 200)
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

# ---------------------------------------------------------------- page

CSS = """
:root { --bg:#0f1420; --card:#1a2233; --ink:#e8edf7; --mut:#9aa7bd; --acc:#5b8def; --ok:#3fb97f; --bad:#e05c5c; --line:#2a3550; }
* { box-sizing:border-box; }
body { margin:0; font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--ink); }
header { padding:28px 20px 10px; max-width:1080px; margin:0 auto; }
h1 { font-size:22px; margin:0 0 6px; }
.tagline { font-size:14px; margin:2px 0 4px; }
.sub { color:var(--mut); font-size:13px; }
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
.guide-card { margin-bottom:14px; }
.guide-card h3 { margin-top:0; }
"""

JS = """
const D = JSON.parse(document.getElementById('data').textContent);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
D.skills.forEach((s, i) => s._i = i);
const byDomain = {};
D.skills.forEach(s => { (byDomain[s.domain] ||= []).push(s); });

function tagHtml(s) {
  return `<span class="tag">${esc(s.domain)} · ${esc(D.labels[s.domain] || '')}</span>` +
    `<span class="tag">${esc(s.category)}</span>` +
    s.tags.slice(0, 3).map(t => `<span class="tag dep">${esc(t)}</span>`).join('');
}
function cardHtml(s) {
  return `<div class="card clickable" onclick="openModal(${s._i})">
    <h3>${esc(s.name)}</h3>${tagHtml(s)}
    <p>${esc(s.desc_short || s.description)}</p>
    <div class="viewmore">点击查看全文 ▸</div></div>`;
}

document.getElementById('ovGrid').innerHTML = D.order.filter(d => (byDomain[d] || []).length).map(d => {
  const n = (byDomain[d] || []).length;
  return `<div class="card"><h3>${esc(d)} · ${esc(D.labels[d] || '')}</h3><p>${n} 个技能</p>
    <span class="tag">${esc((byDomain[d] || []).slice(0, 4).map(s => s.name).join(', '))}${n > 4 ? ' …' : ''}</span></div>`;
}).join('');

document.getElementById('domains').innerHTML = D.order.filter(d => byDomain[d]).map(d => `
  <div class="dom-sec"><h2>${esc(d)} · ${esc(D.labels[d] || '')}（${byDomain[d].length}）</h2>
  <div class="grid">${byDomain[d].map(cardHtml).join('')}</div></div>`).join('');

const fdom = document.getElementById('fdom'), fcat = document.getElementById('fcat'), q = document.getElementById('q');
[...new Set(D.skills.map(s => s.domain))].sort().forEach(d => fdom.add(new Option(`${d} · ${D.labels[d] || ''}`, d)));
[...new Set(D.skills.map(s => s.category))].sort().forEach(c => fcat.add(new Option(c, c)));
function renderCatalog() {
  const term = q.value.trim().toLowerCase();
  const list = D.skills.filter(s =>
    (!fdom.value || s.domain === fdom.value) &&
    (!fcat.value || s.category === fcat.value) &&
    (!term || s.name.toLowerCase().includes(term) ||
     (s.description || '').toLowerCase().includes(term) ||
     s.tags.join(' ').toLowerCase().includes(term)));
  document.getElementById('catGrid').innerHTML = list.map(cardHtml).join('');
  document.getElementById('catCount').textContent = `${list.length} / ${D.skills.length} 个技能`;
}
[q, fdom, fcat].forEach(el => el.addEventListener(el === q ? 'input' : 'change', renderCatalog));
renderCatalog();

document.getElementById('benchBody').innerHTML = D.bench.map(c => `
  <tr><td>${c.id}</td><td>${esc(c.domain)}</td><td>${esc(c.query)}</td>
  <td class="note">${esc((c.expect || []).join(' / '))} → ${esc(c.picked || '-')}${c.note ? `<br>注: ${esc(c.note)}` : ''}</td>
  <td class="${c.ok ? 'pass' : 'fail'}">${c.ok ? '✓' : '✗'}</td></tr>`).join('');

const overlay = document.getElementById('overlay');
function openModal(i) {
  const s = D.skills[i];
  document.getElementById('mTitle').textContent = s.name;
  document.getElementById('mTags').innerHTML = tagHtml(s);
  document.getElementById('mMeta').textContent =
    `${s.rel_path} · 更新于 ${s.mtime} · 正文约 ${s.words} 词`;
  document.getElementById('mBody').innerHTML =
    (s.description ? `<p class="mdesc"><b>描述：</b>${esc(s.description)}</p>` : '') + s.body_html;
  document.getElementById('mFoot').innerHTML =
    `本技能为指令/SOP 文档，不绑定特定 LLM，任何 Hermes 会话配置的模型均可加载执行，也可人工阅读后用于任何 AI 助手。 · ` +
    `<a href="${esc(s.blob)}" target="_blank" rel="noopener noreferrer">在 GitHub 查看原文件 ↗</a>`;
  overlay.hidden = false;
  document.body.style.overflow = 'hidden';
  overlay.scrollTop = 0;
}
function closeModal() { overlay.hidden = true; document.body.style.overflow = ''; }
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
"""

GUIDE = """
  <section id="guide">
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
      「按域浏览」按研究工作流分组查看。</p>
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
  </section>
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
  <h1>Skills 精选分享页</h1>
  <div class="tagline">大家共有的技能仓库——分享好用、好玩、可复现的 AI agent 技能</div>
  <div class="sub">实验室 Hermes 技能库精选 · 只收录非通用自研技能 · 点击任意技能卡片查看完整内容 · 生成于 __GEN__</div>
  <div class="chips">
    <span class="chip">精选技能 <b>__NSKILLS__</b></span>
    <span class="chip">全库 <b>__NTOTAL__</b></span>
    <span class="chip">覆盖域 <b>__NDOMAINS__</b></span>
    <span class="chip">基准用例 <b>__NBENCH__</b></span>
    <span class="chip">通过 <b>__NPASS__</b></span>
  </div>
  <nav>
    <button data-t="overview" class="on">总览</button>
    <button data-t="domains">按域浏览</button>
    <button data-t="catalog">全部技能</button>
    <button data-t="bench">Benchmark</button>
    <button data-t="guide">使用指南</button>
  </nav>
</header>
<main>
  <section id="overview" class="on">
    <p>实验室 Hermes 技能库（全库 __NTOTAL__ 个，agent 自带技能不收录）中的
    <b>精选 __NSKILLS__ 个非通用技能</b>：每个技能是一段可复用的操作规程
    （触发条件、步骤、坑、验证方法），覆盖 __NDOMAINS__ 个研究工作流域。
    <b>点击任意技能卡片即可查看完整内容</b>；路由质量由 __NBENCH__ 例 benchmark
    持续回归验证（含真实历史请求）。</p>
    <div class="grid" id="ovGrid"></div>
  </section>
  <section id="domains"></section>
  <section id="catalog">
    <div class="toolbar">
      <input type="search" id="q" placeholder="搜索技能名 / 描述 / 依赖标签…" style="flex:1;min-width:220px">
      <select id="fdom"><option value="">全部域</option></select>
      <select id="fcat"><option value="">全部类别</option></select>
    </div>
    <div class="grid" id="catGrid"></div>
    <p class="note" id="catCount"></p>
  </section>
  <section id="bench">
    __BENCHSUM__
    <div class="tblwrap">
    <table>
      <thead><tr><th>#</th><th>域</th><th>请求</th><th>期望 → 实际</th><th>结果</th></tr></thead>
      <tbody id="benchBody"></tbody>
    </table>
    </div>
  </section>
__GUIDE__
</main>
<div id="overlay" hidden>
  <div id="modal">
    <div id="mHead"><h2 id="mTitle"></h2><button id="mClose" aria-label="close">✕</button></div>
    <div id="mTags"></div>
    <div id="mMeta" class="note"></div>
    <div id="mBody" class="modal-body"></div>
    <div id="mFoot" class="note"></div>
  </div>
</div>
<footer>
  更新于 __GEN__ · 由 Hermes Agent 的 skills-library-curation 技能自动生成 ·
  <a href="__REPO__" target="_blank" rel="noopener noreferrer">源码仓库</a><br>
  提交新技能 / 改进建议：<a href="__ISSUES__" target="_blank" rel="noopener noreferrer">GitHub Issues「技能提案」表单</a>（维护者审核入库后更新本页）
  __MISSING__
</footer>
<script id="data" type="application/json">__DATA__</script>
<script>__JS__</script>
</body>
</html>
"""

def build_html(skills, bench_date, bench_cases, mapped_missing, total_library=None):
    n_pass = sum(1 for c in bench_cases if c.get("ok")) if bench_cases else 0
    stats = {
        "skills": len(skills),
        "total_library": total_library if total_library is not None else len(skills),
        "domains": len({s["domain"] for s in skills}),
        "bench_cases": len(bench_cases) if bench_cases else 0,
        "bench_pass": n_pass,
        "generated": str(date.today()),
    }
    payload = {
        "skills": skills,
        "bench": bench_cases or [],
        "stats": stats,
        "labels": DOMAIN_LABELS,
        "order": DOMAIN_ORDER,
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    if bench_cases:
        bench_summary = (
            f'<p class="note">最近一次路由基准（{bench_date}）：<b>{n_pass}/{len(bench_cases)}</b> 通过。'
            "用例含真实历史请求；个别用例为记录在案的 legitimately 歧义场景，接受合理替代。"
            "基准针对实验室完整技能库；本站展示精选集。</p>")
    else:
        bench_summary = ""

    guide = GUIDE.replace("__NBENCH__", str(stats["bench_cases"])).replace("__ISSUES__", ISSUES_NEW)
    missing = (" · 注意：映射中未命中目录的名字：" + ", ".join(mapped_missing)) if mapped_missing else ""

    html = (TEMPLATE
            .replace("__CSS__", CSS)
            .replace("__JS__", JS)
            .replace("__GUIDE__", guide)
            .replace("__BENCHSUM__", bench_summary)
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
    if selected:
        by_name = {s["name"]: s for s in skills}
        curated = [by_name[n] for n in selected if n in by_name]
        miss = [n for n in selected if n not in by_name]
        if miss:
            print(f"WARN selected names not in catalog: {miss}")
    else:
        curated = skills
    stats, mapped_missing = build_html(curated, bench_date, bench_cases,
                                       mapped_missing, total_library=len(skills))
    print(f"wrote {OUT} ({OUT.stat().st_size:,} bytes)")
    print(f"curated={stats['skills']}/{stats['total_library']} bench={stats['bench_pass']}/{stats['bench_cases']}")
    if mapped_missing:
        print(f"WARN mapped names not in catalog: {mapped_missing}")


if __name__ == "__main__":
    main()