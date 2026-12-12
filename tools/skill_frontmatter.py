"""Read the scalar YAML fields used by Skills Lab, without external dependencies."""
import json
import re
import textwrap


def _scalar(value):
    """Handle plain and quoted YAML scalars used in skill metadata."""
    value = value.strip()
    if value.startswith('"'):
        try:
            result, end = json.JSONDecoder().raw_decode(value)
        except ValueError as error:
            raise ValueError("Invalid double-quoted field / 双引号字段无效") from error
        tail = value[end:].strip()
        if tail and not tail.startswith("#"):
            raise ValueError("Unexpected text after quote / 引号后有多余文本")
        return result
    if value.startswith("'"):
        match = re.fullmatch(r"'((?:[^']|'')*)'(?:\s+#.*)?", value)
        if not match:
            raise ValueError("Invalid single-quoted field / 单引号字段无效")
        return match[1].replace("''", "'")
    value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()
    if value.startswith(("#", "&", "*", "!", "[", "{", ">", "|")) or re.search(r":(?:\s|$)", value):
        raise ValueError("Use a quoted or block text field / 请使用带引号的文本或块文本")
    return value


def parse_skill_file(text):
    """Read top-level name and description. Ignore unrelated skill metadata."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip() != "---":
        raise ValueError("Start the frontmatter with --- / 文件须以 --- 开头")
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), None)
    if end is None:
        raise ValueError("Close the frontmatter with --- / 请用 --- 结束文件头")
    meta = {}
    i = 1
    while i < end:
        match = re.fullmatch(r"(name|description):(?:[ \t]+(.*))?", lines[i].rstrip("\r\n"))
        i += 1
        if not match:
            continue
        key, value = match[1], (match[2] or "").strip()
        if key in meta:
            raise ValueError(f"Duplicate field / 重复字段: {key}")
        block = re.fullmatch(r"([>|])[+-]?(?:\s+#.*)?", value)
        continuation = []
        while i < end and (lines[i].startswith(" ") or not lines[i].strip()):
            continuation.append(lines[i].rstrip("\r\n"))
            i += 1
        if block:
            # Preserve literal line breaks, fold the short description for '>'.
            value = textwrap.dedent("\n".join(continuation)).strip()
            if block[1] == ">":
                value = " ".join(value.split())
        else:
            if continuation and any(s.strip() for s in continuation):
                value += " " + " ".join(s.strip() for s in continuation if s.strip())
            value = _scalar(value)
        meta[key] = value
    return meta, "".join(lines[end + 1:])
