#!/usr/bin/env python3
"""Check one skill draft locally and print an editable GitHub issue body."""
import argparse
import re
import sys
from pathlib import Path

from skill_frontmatter import parse_skill_file

DOMAINS = ("lit", "sim", "fig", "write", "procure", "deliver", "platform", "games")
SECTIONS = {
    "Trigger phrases / 触发例句": ("triggers", "trigger phrases", "when to use", "触发例句", "触发条件", "适用场景"),
    "Steps / 操作步骤": ("steps", "workflow", "procedure", "步骤", "操作步骤", "工作流程"),
    "Common pitfalls / 常见易错点": ("pitfalls", "common pitfalls", "常见易错点", "易错点", "常见坑", "注意事项"),
    "Verification / 验证": ("verification", "validation", "how to verify", "验证", "验证方法", "核验"),
}


def sections(body):
    """Find populated ATX Markdown sections outside backtick and tilde fences."""
    aliases = {alias: key for key, names in SECTIONS.items() for alias in names}
    collected = {key: [] for key in SECTIONS}
    current, depth, fence = None, 0, ""
    for line in body.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = ""
        elif marker:
            fence = marker[1]
        else:
            heading = re.match(r"^ {0,3}(#{1,6})[ \t]+(.+)$", line)
            if heading:
                name = re.sub(r"\s+#+$", "", heading[2]).strip().strip(":：").casefold()
                key = next((aliases[part.strip()] for part in re.split(r"\s*/\s*", name)
                            if part.strip() in aliases), None)
                if key:
                    current, depth = key, len(heading[1])
                    continue
                if len(heading[1]) <= depth:
                    current = None
        if current:
            collected[current].append(line)
    return {key: "\n".join(lines).strip() for key, lines in collected.items()}


def strip_hidden(content):
    """What GitHub would actually render (N7/R3 regression).

    Closed `<!-- ... -->` spans vanish, including across lines; an
    unterminated `<!--` hides the rest of the document. Comment markers
    inside fenced code blocks are literal text and never trigger hiding.
    """
    out = []
    fence = ""
    in_comment = False
    for line in content.splitlines(keepends=True):
        if in_comment:
            end = line.find("-->")
            if end < 0:
                continue
            in_comment = False
            line = line[end + 3:]
            if not line:
                continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = ""
            out.append(line)
            continue
        if marker:
            fence = marker[1]
            out.append(line)
            continue
        pos = 0
        buf = []
        while True:
            start = line.find("<!--", pos)
            if start < 0:
                buf.append(line[pos:])
                break
            buf.append(line[pos:start])
            end = line.find("-->", start + 4)
            if end >= 0:
                pos = end + 3
            else:
                in_comment = True
                break
        out.append("".join(buf))
    return "".join(out)


def validate(text):
    meta, body = parse_skill_file(text)
    errors = []
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", meta.get("name", "")):
        errors.append("Use a lowercase name, e.g. paper-evidence-ledger / 名称须使用小写字母、数字与单连字符")
    if not 12 <= len(meta.get("description", "").strip()) <= 400:
        errors.append("description needs 12–400 characters / 描述须为 12–400 个字符")
    parts = sections(strip_hidden(body))
    for heading, content in parts.items():
        if not content or not re.search(r"\w", content):
            errors.append("Missing or empty section / 缺少章节或正文: " + heading)
    if errors:
        raise ValueError("\n".join(errors))
    return meta, parts


def main():
    parser = argparse.ArgumentParser(description=__doc__ + " / 本地校验草稿并生成议题正文。")
    parser.add_argument("draft", type=Path, help="Path to SKILL.md / 草稿路径")
    parser.add_argument("--domain", choices=DOMAINS, help="One primary research domain / 唯一主域")
    parser.add_argument("--dependencies", help="Required tools, inputs or permissions / 所需工具、输入或权限")
    parser.add_argument("--license", dest="license_note", help="License permission and credit / 许可与署名")
    parser.add_argument("--contact", default="Reply in this issue / 本议题回复",
                        help="A public handle or reply in the issue / 公开用户名或本议题回复")
    args = parser.parse_args()
    try:
        meta, parts = validate(args.draft.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    fields = {
        "Skill name / 技能名": meta["name"],
        "Primary domain / 唯一主域": args.domain or "[Choose one / 选一项: " + ", ".join(DOMAINS) + "]",
        "Problem and intended output / 问题与预期产出": meta["description"],
        **parts,
        "Dependencies / 依赖": args.dependencies or "[List tools, files, permissions, or none / 列出所需工具、文件、权限或填写无]",
        "License and attribution / 许可与署名": args.license_note or "[Confirm CC BY 4.0 permission and credit sources / 确认 CC BY 4.0 授权并注明来源]",
        "Author contact / 作者联系": args.contact,
    }
    print("\n\n".join(f"### {heading}\n\n{value}" for heading, value in fields.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
