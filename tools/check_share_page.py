#!/usr/bin/env python3
"""Check both public artifacts and the local draft workflow without network access."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "_out"
sys.path.insert(0, str(HERE))
import build_share_page as B
from skill_frontmatter import parse_skill_file


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.keys = set()
        self.scripts = {}
        self.current_script = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, "Duplicate HTML id"
            self.ids.add(attrs["id"])
        for key in ("data-i18n", "data-i18n-label", "data-i18n-ph"):
            if key in attrs:
                self.keys.add(attrs[key])
        assert not (tag in ("script", "img", "iframe") and "src" in attrs), "Runtime asset dependency"
        assert not (tag == "link" and attrs.get("rel") == "stylesheet"), "External CSS dependency"
        if tag == "script":
            self.current_script = attrs.get("id", "app")
            assert self.current_script not in self.scripts
            self.scripts[self.current_script] = ""

    def handle_endtag(self, tag):
        if tag == "script":
            self.current_script = None

    def handle_data(self, text):
        if self.current_script is not None:
            self.scripts[self.current_script] += text


def check_public_text(text):
    patterns = {
        "personal absolute path": r"(?:/(?:home|Users)/[\w.-]+/|[A-Za-z]:\\+Users\\+[\w.-]+\\+)",
        "access token": r"(?:gh[pousr]_[\w]{20,}|github_pat_[\w]{50,}|sk-[\w-]{20,}|AKIA[A-Z0-9]{16}|xox[baprs]-[\w-]{20,})",
        "private key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
        "literal bearer credential": r"(?i)Bearer\s+[A-Za-z0-9._-]{24,}",
    }
    for label, pattern in patterns.items():
        assert not re.search(pattern, text), "Review generated output for " + label


def walk_strings(obj):
    """Yield every string inside nested JSON structures (P0: catch \\u-escaped
    leaks). R1: dict keys are yielded too — a secret hidden in a key is a leak."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(key, str):
                yield key
            yield from walk_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk_strings(value)


# P0: body_html must stay inside a strict structural allowlist — no event
# handlers, no script-bearing tags, no javascript:/data: hrefs, ever.
ALLOWED_TAGS = {"a", "blockquote", "code", "del", "div", "em", "h1", "h2", "h3",
                "h4", "h5", "h6", "hr", "li", "ol", "p", "pre", "strong",
                "table", "tbody", "td", "th", "thead", "tr", "ul"}
ALLOWED_ATTRS = {"a": {"href", "target", "rel"}, "code": {"class"}, "div": {"class"},
                 "li": {"class", "value"}, "pre": {"class"}, "table": {"class"}}


class BodyCheck(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.problems = []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED_TAGS:
            self.problems.append(f"tag <{tag}>")
        allowed = ALLOWED_ATTRS.get(tag, set())
        for key, value in attrs:
            if key.startswith("on") or key not in allowed:
                self.problems.append(f"attr {tag}@{key}")
            elif key == "href" and value and not re.match(r"^(?:https?:|mailto:|/|#)", value):
                self.problems.append(f"href {value[:48]!r}")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def check_body_html(name, body):
    parser = BodyCheck()
    parser.feed(body)
    parser.close()
    assert not parser.problems, f"{name}: unsafe body_html: {parser.problems[:6]}"


def check_builder_regressions():
    """N1/N6 regression PoCs: injection attempts must stay inert text or safe hrefs."""
    base = "https://github.com/hl549/skills-lab/blob/main/skills/x/y/"
    evil = [
        '[link](https://example.test/`" onmouseover="alert(1)//`)',
        '[link](https://example.test/"onmouseover="alert(1))',
        "[link](https://example.test/\x00C0\x00)",
        "[x](javascript:alert(1))",
        "[x](data:text/html,<script>alert(1)</script>)",
        "[x](https://e.com/a**b**c)",
        "[ref](../../etc/passwd)",
        "[ref](references/../../secret.md)",
    ]

    class Attrs(HTMLParser):
        def __init__(self):
            super().__init__()
            self.found = []

        def handle_starttag(self, tag, attrs):
            if tag == "a":
                self.found.extend(attrs)

    for md in evil:
        out = B.md_to_html(md, base=base)
        assert "\x00" not in out, "placeholder leaked into output"
        parser = Attrs()
        parser.feed(out)
        parser.close()
        for key, value in parser.found:
            assert not key.startswith("on"), f"event attribute injected: {key}"
            if key == "href":
                assert re.match(r"^https://", value or ""), f"unsafe href: {value!r}"
    # emphasis inside a URL must not corrupt the href (anchors are stashed)
    out = B.md_to_html("[x](https://e.com/a**b**c)")
    assert 'href="https://e.com/a**b**c"' in out, "bold markup corrupted href"
    # N6 positive: a relative attachment link resolves under the skill's blob dir
    out = B.md_to_html("[ref](references/guide.md)", base=base)
    parser = Attrs()
    parser.feed(out)
    parser.close()
    assert any(k == "href" and v == base + "references/guide.md" for k, v in parser.found), \
        "relative attachment not resolved"
    print("Builder regressions: injection PoCs neutralized, attachment links resolved.")


def check_artifacts():
    for public, generated in [("index.html", "skills_library_share.html"), ("skills.json", "skills_library_index.json")]:
        assert (ROOT / public).read_bytes() == (OUT / generated).read_bytes(), public + " needs rebuilding"
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    index_text = (ROOT / "skills.json").read_text(encoding="utf-8")
    for text in (html, index_text):
        assert str(Path.home()) not in text, "Personal home directory in public artifact"
        check_public_text(text)
    page = Page()
    page.feed(html)
    assert page.scripts.keys() == {"data", "app"}
    assert {"q", "fdom", "fcat", "langZh", "langEn", "modal", "overview", "catalog", "domains", "bench", "guide", "review"} <= page.ids
    data = json.loads(page.scripts["data"])
    index = json.loads(index_text)
    seed = json.loads((HERE / "share_select.json").read_text(encoding="utf-8"))
    bench = json.loads(sorted(OUT.glob("skill_bench_*.json"))[-1].read_text(encoding="utf-8"))
    # P0: privacy scan over decoded strings too (\u-escaped paths cannot hide)
    for text in walk_strings(data):
        check_public_text(text)
    for text in walk_strings(index):
        check_public_text(text)
    # P1: the bench digest must match the bench file actually inlined
    digest = hashlib.sha256(json.dumps(bench, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    assert data["stats"]["bench_digest"] == digest, "stale bench digest"
    assert data["bench"] == bench and data["external"] == seed["external"]
    assert data["stats"]["bench_pass"] == sum(c["ok"] for c in bench)
    assert data["stats"]["bench_cases"] == len(bench)
    assert data["stats"]["domains"] == len({s["domain"] for s in data["skills"]})
    assert [s["name"] for s in data["skills"]] == [s["name"] for s in index["skills"]] == seed["selected"]
    assert data["stats"]["skills"] == len(seed["selected"])
    assert set(data["i18n"]) == {"en", "zh"}
    en, zh = data["i18n"]["en"], data["i18n"]["zh"]
    assert en.keys() == zh.keys() and all(en.values()) and all(zh.values())
    # P0: enumerate dynamically composed i18n keys (concatenation hides them
    # from the static regex below), so a missing translation fails the gate.
    dyn = set()
    for kind in ("name", "title", "domain", "tag", "desc", "trigger", "use", "related", "category"):
        dyn.add("match_" + kind)
    for tab in ("overview", "domains", "catalog", "bench", "guide", "review"):
        dyn.add("tour_" + tab)
    for key in ("agent", "model", "safe", "update", "manual"):
        dyn.add(f"faq_{key}_q")
        dyn.add(f"faq_{key}_a")
    for key in ("skill", "agent", "trigger", "domain", "bench", "dep"):
        dyn.add("def_" + key)
    for stage in ("submitted", "under", "changes", "accepted", "published"):
        dyn.add(stage)
        dyn.add("stage_" + stage)
    for key in ("trigger", "repeat", "privacy", "license", "value", "domain"):
        dyn.add("check_" + key)
    for group in ("fluids", "math", "research", "kg", "eco"):
        dyn.add("ext_group_" + group)
    assert dyn <= en.keys(), "dynamic keys missing: " + ", ".join(sorted(dyn - en.keys()))
    # N8: every catalog category needs bilingual labels (P2: both values non-empty)
    assert {s["category"] for s in data["skills"]} <= set(data.get("categoryLabels", {})), \
        "missing category labels"
    for cat, label in data.get("categoryLabels", {}).items():
        assert label.get("zh") and label.get("en"), "category label missing a translation: " + cat
    used = page.keys | set(re.findall(r"\b(?:t|tx)\('([\w.]+)'\s*[,)]", page.scripts["app"]))
    assert used <= en.keys(), used - en.keys()
    for key in en:
        assert set(re.findall(r"{\w+}", en[key])) == set(re.findall(r"{\w+}", zh[key])), key
    assert {"site", "generated", "license", "third_party", "skills", "install", "external"} <= index.keys()
    assert {"list_command", "command_template", "manual"} <= index["install"].keys()
    assert len(index["external"]) == len(seed["external"])
    assert {e["name"]: e["repo"] for e in index["external"]} == {x["name"]: x["repo"] for x in seed["external"]}
    # N5/R1: external URLs are https-only; project names must not collide with
    # curated slugs after normalization (runtime dedup guard for search).
    for entry in index["external"]:
        assert entry["repo"].startswith("https://github.com/"), entry["name"] + ": non-https repo URL"
    normalize = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    assert {normalize(e["name"]) for e in index["external"]}.isdisjoint(
        {normalize(n) for n in seed["selected"]}), "external project name collides with a curated slug"
    fields = {"name", "category", "domain", "description", "tags", "triggers", "related", "last_updated", "blob_url", "raw_url"}
    external_names = {n["name"] for project in seed["external"] for n in project["skills"]}
    assert external_names.isdisjoint(seed["selected"])
    for s, entry in zip(data["skills"], index["skills"]):
        assert fields <= entry.keys() and s["raw_md"] and s["body_html"]
        assert s["raw"] == entry["raw_url"] == "https://raw.githubusercontent.com/hl549/skills-lab/main/skills/" + s["rel_path"]
        assert s["blob"] == entry["blob_url"] == "https://github.com/hl549/skills-lab/blob/main/skills/" + s["rel_path"]
        assert entry["triggers"] == s["triggers"] == [c["query"] for c in bench if s["name"] in c["expect"]][:3]
        assert set(s["related"]) <= set(seed["selected"])
        for locale in ("en", "zh"):
            assert s["use_case_" + locale] == seed["use_case"][s["name"]][locale]
            assert all(s["name"] + "." + key in en for key in ("title", "run", "prompt", "pitfall"))
        # P0: structural allowlist on every rendered body
        check_body_html(s["name"], s["body_html"])
        # P1: body_html must equal a fresh md_to_html render of the stored body
        body = parse_skill_file(s["raw_md"])[1]
        base = B.REPO_BLOB + str(Path(s["rel_path"]).parent) + "/"
        assert B.md_to_html(body, base=base) == s["body_html"], s["name"] + ": body_html drift"
        # P1: the published mirror text must equal the stored raw markdown
        mirror = ROOT / "skills" / s["rel_path"]
        assert mirror.exists() and mirror.read_text(encoding="utf-8") == s["raw_md"], \
            s["rel_path"] + ": mirror text drift"
        # R8: every resolved attachment link must point at a real mirrored file
        for link in re.finditer(r'href="https://github\.com/hl549/skills-lab/blob/main/skills/([^"]+)"',
                                s["body_html"]):
            target = urllib.parse.unquote(link.group(1))
            if re.search(r"/(?:references|scripts|templates|assets)/", "/" + target):
                assert (ROOT / "skills" / target).exists(), s["name"] + ": dead attachment link: " + target
    # R1: mirror attachments ride along to Pages — scan their text for secrets too
    text_exts = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".sh", ".mjs", ".js", ".html", ".csv"}
    scanned = 0
    for mirror_file in sorted((ROOT / "skills").rglob("*")):
        if mirror_file.is_file() and mirror_file.suffix.lower() in text_exts:
            content = mirror_file.read_text(encoding="utf-8", errors="replace")
            assert str(Path.home()) not in content, \
                "personal home path in mirror attachment: " + str(mirror_file)
            check_public_text(content)
            scanned += 1
    print(f"Attachment privacy scan: {scanned} mirrored text files clean.")
    assert shutil.which("node"), "node is required for the JS syntax check"
    subprocess.run(["node", "--check", "-"], input=page.scripts["app"], text=True, check=True)
    print(f"Artifacts match. {len(index['skills'])} curated skills, {len(bench)} benchmark cases, "
          f"{len(en)} bilingual keys. Privacy/body/mirror/digest checks passed.")


def check_search_regressions():
    """R6/F1/F7: relaxed-search quality matrix against the real payload, run
    in a node vm (no network, no writes)."""
    harness = r"""
const fs = require('fs');
const vm = require('vm');
const html = fs.readFileSync('index.html', 'utf8');
const D = JSON.parse(html.match(/<script id="data"[^>]*>([\s\S]*?)<\/script>/)[1]);
const src = fs.readFileSync('tools/page/search.js', 'utf8');
const ctx = { console, D };
vm.createContext(ctx);
console.log(JSON.stringify(vm.runInContext(src + `
;(function () {
  const index = D.skills.map(skill => ({ skill, fields: searchFields(skill, D) }));
  const ext = buildExtIndex(D.external, D);
  const run = q => searchSkills(index, q, '', '', '').map(r => r.skill.name);
  const partial = q => { searchSkills(index, q, '', '', ''); return lastSearchPartial; };
  return {
    helpMe: run('help me read a paper'),
    partialHelp: partial('help me read a paper'),
    paperXyz: run('paper xyz123'),
    lit: run('lit'),
    bangWo: run('帮我精读这篇论文'),
    zhJingdu: run('我想要精读论文'),
    partialZh: partial('我想要精读论文'),
    kanWenxian: run('看文献综述'),
    qingqiu: run('请求签名'),
    typo: run('literture'),
    openfoamExt: searchExternal(ext, 'openfoam').map(r => r.x.name),
    junkExt: searchExternal(ext, 'xyzzy-nothing-here').length
  };
})()`, ctx)));
"""
    result = subprocess.run(["node", "-"], input=harness, capture_output=True, text=True, cwd=str(ROOT))
    assert result.returncode == 0, "search harness failed: " + result.stderr[-400:]
    r = json.loads(result.stdout)
    # R6: an unknown token can no longer be silently ignored by the fallback.
    assert r["paperXyz"] == [], "relaxed search ignored the unknown token 'xyz123'"
    # R6: fuzzy-only matches no longer drag in unrelated skills.
    assert "lab-equipment-procurement" not in r["helpMe"], "procurement leaked into paper-reading results"
    assert "paper-close-reading" in r["helpMe"], "relaxed search lost its primary target"
    assert r["partialHelp"] is True
    # F1: CJK relaxed fallback still works and stays flagged as partial.
    assert "paper-close-reading" in r["bangWo"] and "paper-close-reading" in r["zhJingdu"]
    assert r["partialZh"] is True
    assert "literature-review-pipeline" in r["kanWenxian"]
    # R6: a bare 请 is no longer stripped from real words; junk stays empty.
    assert r["qingqiu"] == []
    # Typo tolerance for single-token queries survives the stricter coverage.
    assert r["typo"], "single-token typo tolerance was lost"
    # F7: short-token precision is preserved.
    assert r["lit"] and "lab-equipment-procurement" not in r["lit"]
    # F4: external search still finds entries; junk external queries stay empty.
    assert len(r["openfoamExt"]) == 3 and r["junkExt"] == 0
    print("Search regressions: relaxed fallback, prefix stripping, short tokens, externals all behave.")


def check_draft(directory):
    example = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8").split("```markdown\n", 1)[1].split("\n```", 1)[0]
    path = directory / "SKILL.md"

    def run(content, *args):
        path.write_text(content, encoding="utf-8")
        return subprocess.run([sys.executable, str(HERE / "submit_check.py"), str(path), *args],
                              capture_output=True, text=True)

    good = run(example, "--domain", "lit", "--dependencies", "PDF", "--license", "CC BY 4.0, example author")
    assert good.returncode == 0 and not good.stderr and good.stdout.count("### ") == 10
    assert "paper-evidence-ledger" in good.stdout and "CC BY 4.0, example author" in good.stdout
    bilingual = example.replace("## When to use", "## 触发条件").replace("## Steps", "## 操作步骤").replace(
        "## Pitfalls", "## 常见易错点").replace("## Verification", "## 验证")
    assert run(bilingual.replace("description: ", "description: >-\n  ")).returncode == 0
    m = re.match(r"^---\n.*?\n---\n", example, re.S)
    head, body = example[:m.end()], example[m.end():]
    invalid = [example.removeprefix("---\n"), example.replace("name:", "nickname:"),
               example.replace("paper-evidence-ledger", "Bad_Name"), example.replace("description:", "purpose:"),
               re.sub(r"^description:.*$", "description: tiny", example, flags=re.M),
               example.replace("## Steps", "```md\n## Steps").replace("## Pitfalls", "```\n## Pitfalls"),
               example.split("## Verification")[0] + "## Verification\n<!-- add content -->",
               example.replace("## Steps", "## Steps\n<!-- unterminated comment", 1),
               # R3/N7: whole-body and nested comment wraps must not pass just
               # because sections() loses the opening marker before heading one.
               head + "<!--\n" + body + "-->\n",
               head + "<!--\n" + body,
               head + "<!--\n<!-- " + body + " -->\n-->\n"]
    for draft in invalid:
        result = run(draft)
        assert result.returncode and result.stderr and not result.stdout, "Invalid draft accepted"
    # R3: a comment inside a fenced code block is literal text — the draft stays valid.
    fenced = example.replace("## Steps", "## Steps\n\n```md\n<!-- not a comment here -->\n```", 1)
    assert run(fenced, "--domain", "lit", "--dependencies", "PDF",
                "--license", "CC BY 4.0, example author").returncode == 0
    print("Submission helper accepted plain, folded and fenced-comment drafts "
          "and rejected eleven invalid drafts.")


if __name__ == "__main__":
    # P0: asserts are the gate — running under -O would silently strip them.
    if sys.flags.optimize:
        raise SystemExit("check_share_page must not run under python -O (asserts stripped)")
    check_artifacts()
    check_builder_regressions()
    check_search_regressions()
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".skills-lab-check-") as directory:
        check_draft(Path(directory))
