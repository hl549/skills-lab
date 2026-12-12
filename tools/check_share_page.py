#!/usr/bin/env python3
"""Check both public artifacts and the local draft workflow without network access."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "_out"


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
    assert data["bench"] == bench and data["external"] == seed["external"]
    assert data["stats"]["bench_pass"] == sum(c["ok"] for c in bench)
    assert data["stats"]["bench_cases"] == len(bench)
    assert data["stats"]["domains"] == len({s["domain"] for s in data["skills"]})
    assert [s["name"] for s in data["skills"]] == [s["name"] for s in index["skills"]] == seed["selected"]
    assert data["stats"]["skills"] == len(seed["selected"])
    assert set(data["i18n"]) == {"en", "zh"}
    en, zh = data["i18n"]["en"], data["i18n"]["zh"]
    assert en.keys() == zh.keys() and all(en.values()) and all(zh.values())
    used = page.keys | set(re.findall(r"\b(?:t|tx)\('([\w.]+)'\s*[,)]", page.scripts["app"]))
    assert used <= en.keys(), used - en.keys()
    for key in en:
        assert set(re.findall(r"{\w+}", en[key])) == set(re.findall(r"{\w+}", zh[key])), key
    assert {"site", "generated", "license", "third_party", "skills"} <= index.keys()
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
    if shutil.which("node"):
        subprocess.run(["node", "--check", "-"], input=page.scripts["app"], text=True, check=True)
    print(f"Artifacts match. {len(index['skills'])} curated skills, {len(bench)} benchmark cases, "
          f"{len(en)} bilingual keys. Privacy pattern scan passed.")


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
    invalid = [example.removeprefix("---\n"), example.replace("name:", "nickname:"),
               example.replace("paper-evidence-ledger", "Bad_Name"), example.replace("description:", "purpose:"),
               re.sub(r"^description:.*$", "description: tiny", example, flags=re.M),
               example.replace("## Steps", "```md\n## Steps").replace("## Pitfalls", "```\n## Pitfalls"),
               example.split("## Verification")[0] + "## Verification\n<!-- add content -->"]
    for draft in invalid:
        result = run(draft)
        assert result.returncode and result.stderr and not result.stdout, "Invalid draft accepted"
    print("Submission helper accepted plain and folded bilingual drafts and rejected seven invalid drafts.")


if __name__ == "__main__":
    check_artifacts()
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".skills-lab-check-") as directory:
        check_draft(Path(directory))
