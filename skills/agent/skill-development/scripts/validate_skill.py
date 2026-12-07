#!/usr/bin/env python3
"""Validate an Agent Skill directory (L0 mechanical checks).

Checks:
  - SKILL.md exists and has closed YAML frontmatter
  - name is kebab-case, 1-64 chars, and matches the directory name
  - description exists and is 1-1024 characters
  - entry non-whitespace character count is within budget
  - referenced references/ assets/ scripts/ paths exist (any grouped subdirectory depth)
  - routing depth is not checked; review it manually against writing-guide
  - no CRLF line endings in text files
  - optional: type-specific required sections

Exit codes:
  0  no errors
  1  validation errors
  2  argument errors (argparse)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TYPE_SECTIONS = {
    "standards": ["适用范围", "规则", "例外", "校验", "Gotchas"],
    "tutorial": ["目标", "前置", "步骤", "失败", "输出", "Gotchas"],
    "reference": ["目录", "字段", "示例", "版本"],
    "pattern": ["识别信号", "核心判断", "操作化步骤", "反例"],
    "tool": ["能力边界", "用法", "契约", "依赖", "错误处理"],
    "template": ["槽位", "骨架", "固定", "缺省", "示例"],
    "orchestration": ["触发", "阶段", "门禁", "交接", "失败恢复"],
    "discipline": ["Iron Law", "红线", "合理化", "红旗", "例外", "修复"],
}

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FENCE_RE = re.compile(r"^\s*(`{3,})")
INLINE_RE = re.compile(r"`([^`\n]+)`")
PATH_RE = re.compile(r"(?:\{baseDir\}/)?(references|assets|scripts)/[^\s`]+")
FIRST_PERSON_ZH_RE = re.compile(r"(^|[\s，。；：])(我|我们|本助手)(?=[\s，。；：]|$)")
FIRST_PERSON_EN_RE = re.compile(r"\b(I|we)\b", re.IGNORECASE)
SECOND_PERSON_RE = re.compile(r"[你您]|\byou\b", re.IGNORECASE)
TRIGGER_RE = re.compile(r"当用户|Use when", re.IGNORECASE)
EXCLUSION_RE = re.compile(r"不适用|Do NOT use|do not use", re.IGNORECASE)
WORKFLOW_RE = re.compile(r"(先|然后|接着|最后|第一步|步骤)")
VAGUE_RE = re.compile(r"(高效|强大|全面|专业|最佳|优秀)")


def split_frontmatter(text):
    """Return (frontmatter_lines, body, error)."""
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, "SKILL.md must start with a '---' frontmatter block"
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return None, text, "frontmatter is not closed with a '---' line"
    return lines[1:end], "\n".join(lines[end + 1 :]), None


def parse_frontmatter(lines):
    """Parse a small YAML subset: top-level scalars and folded/literal blocks."""
    data = {}
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip() or line.lstrip().startswith("#"):
            index += 1
            continue
        match = re.match(r"^([A-Za-z0-9_.-]+):\s*(.*)$", line)
        if not match:
            index += 1
            continue
        key, value = match.group(1), match.group(2).strip()
        if value in (">", "|", ">-", "|-"):
            block = []
            index += 1
            while index < len(lines) and (
                lines[index].startswith(" ") or lines[index].startswith("\t") or not lines[index].strip()
            ):
                block.append(lines[index].strip())
                index += 1
            if value.startswith(">"):
                data[key] = " ".join(part for part in block if part)
            else:
                data[key] = "\n".join(block)
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        data[key] = value
        index += 1
    return data


def strip_fenced_blocks(text):
    """Remove fenced code blocks so example paths are not validated."""
    output = []
    in_fence = False
    fence_len = 0
    for line in text.splitlines():
        match = FENCE_RE.match(line)
        if match:
            length = len(match.group(1))
            if not in_fence:
                in_fence, fence_len = True, length
            elif length >= fence_len:
                in_fence = False
            continue
        if not in_fence:
            output.append(line)
    return "\n".join(output)


def check_paths(skill_dir, text, errors):
    text = strip_fenced_blocks(text)
    seen = set()
    for span in INLINE_RE.findall(text):
        for match in PATH_RE.finditer(span):
            raw = match.group(0).rstrip(".,;:，。；：)")
            if "<" in raw or ">" in raw or "..." in raw:
                continue
            if any(char in raw for char in "*?["):
                continue
            raw = raw.split("#", 1)[0]
            if raw.startswith("{baseDir}/"):
                raw = raw[len("{baseDir}/") :]
            if not raw or raw in seen:
                continue
            seen.add(raw)
            if not (skill_dir / raw).exists():
                errors.append("referenced path not found: {}".format(raw))


def normalize_heading(line):
    text = line.lstrip("#").strip()
    return re.sub(r"^\d+(?:\.\d+)*[.、)]?\s*", "", text)


def check_type_sections(text, type_key, strict, errors, warnings):
    expected = TYPE_SECTIONS.get(type_key)
    if not expected:
        return
    text = strip_fenced_blocks(text)
    headings = [normalize_heading(line) for line in text.splitlines() if line.startswith("#")]
    missing = [section for section in expected if not any(section in heading for heading in headings)]
    if missing:
        message = "type '{}' missing sections: {}".format(type_key, ", ".join(missing))
        if strict:
            errors.append(message)
        else:
            warnings.append(message)


def check_crlf(skill_dir, errors):
    suffixes = {".md", ".py", ".txt", ".yaml", ".yml", ".json"}
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        try:
            if b"\r\n" in path.read_bytes():
                errors.append("CRLF line endings: {}".format(path.relative_to(skill_dir)))
        except OSError as exc:
            errors.append("cannot read {}: {}".format(path, exc))


def validate(skill_dir, type_key=None, max_entry_chars=5000, strict_sections=False, strict_description=False):
    errors = []
    warnings = []
    metrics = {"type": type_key, "max_entry_chars": max_entry_chars}

    if not skill_dir.is_dir():
        return errors + ["not a directory: {}".format(skill_dir)], warnings, metrics

    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        return errors + ["SKILL.md not found in {}".format(skill_dir)], warnings, metrics

    raw = skill_file.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return errors + ["SKILL.md is not valid UTF-8: {}".format(exc)], warnings, metrics

    frontmatter_lines, body, frontmatter_error = split_frontmatter(text)
    if frontmatter_error:
        errors.append(frontmatter_error)
        frontmatter = {}
    else:
        frontmatter = parse_frontmatter(frontmatter_lines)

    name = frontmatter.get("name", "")
    description = frontmatter.get("description", "")
    metrics["name"] = name
    metrics["description_chars"] = len(description)

    if not name:
        errors.append("frontmatter field 'name' is missing")
    else:
        if not (1 <= len(name) <= 64):
            errors.append("name must be 1-64 characters, got {}".format(len(name)))
        if not NAME_RE.match(name):
            errors.append("name must be kebab-case (lowercase letters, digits, hyphens): {}".format(name))
        if name != skill_dir.name:
            errors.append("name '{}' does not match directory '{}'".format(name, skill_dir.name))

    if not description:
        errors.append("frontmatter field 'description' is missing")
    else:
        def add_description_issue(message):
            target = errors if strict_description else warnings
            target.append(message)

        if len(description) > 1024:
            errors.append("description is {} characters; maximum is 1024".format(len(description)))
        if not TRIGGER_RE.search(description):
            add_description_issue("description is missing a trigger phrase ('当用户' or 'Use when')")
        if not EXCLUSION_RE.search(description):
            add_description_issue("description is missing an exclusion ('不适用于' or 'Do NOT use')")
        if FIRST_PERSON_ZH_RE.search(description) or FIRST_PERSON_EN_RE.search(description):
            add_description_issue("description uses first person; write imperative actions and refer to the requester as '用户'")
        if SECOND_PERSON_RE.search(description):
            add_description_issue("description uses second person; write imperative actions and refer to the requester as '用户'")
        if WORKFLOW_RE.search(description):
            warnings.append("description may contain workflow steps; prefer triggers, capability, delivery, exclusions")
        if VAGUE_RE.search(description):
            warnings.append("description contains vague adjectives; prefer observable actions")

    entry_chars = len(re.sub(r"\s", "", text))
    metrics["entry_chars_no_ws"] = entry_chars
    if entry_chars > max_entry_chars:
        errors.append(
            "entry is {} non-whitespace characters; budget is {}".format(entry_chars, max_entry_chars)
        )

    check_paths(skill_dir, body, errors)
    if type_key:
        check_type_sections(body, type_key, strict_sections, errors, warnings)
    check_crlf(skill_dir, errors)

    metrics["lines"] = text.count("\n") + 1
    return errors, warnings, metrics


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Validate an Agent Skill directory (L0 mechanical checks).",
        epilog="Example: python validate_skill.py skills/agent/skill-development --type tool",
    )
    parser.add_argument("skill_dir", help="path to the skill directory that contains SKILL.md")
    parser.add_argument(
        "--type",
        dest="type_key",
        choices=sorted(TYPE_SECTIONS),
        help="optional skill type; checks its required sections",
    )
    parser.add_argument(
        "--max-entry-chars",
        type=int,
        default=5000,
        help="maximum non-whitespace characters in SKILL.md (default: 5000)",
    )
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    parser.add_argument(
        "--strict-sections",
        action="store_true",
        help="treat missing type sections as errors instead of warnings",
    )
    parser.add_argument(
        "--strict-description",
        action="store_true",
        help="treat missing trigger/exclusion and first/second person in description as errors",
    )
    args = parser.parse_args(argv)

    if args.max_entry_chars < 1:
        parser.error("--max-entry-chars must be a positive integer")

    skill_dir = Path(args.skill_dir).expanduser().resolve()
    errors, warnings, metrics = validate(
        skill_dir,
        type_key=args.type_key,
        max_entry_chars=args.max_entry_chars,
        strict_sections=args.strict_sections,
        strict_description=args.strict_description,
    )
    ok = not errors

    if args.json:
        print(json.dumps({"ok": ok, "errors": errors, "warnings": warnings, "metrics": metrics}, ensure_ascii=False, indent=2))
    else:
        print("Skill: {}".format(skill_dir))
        for key in ("name", "type", "entry_chars_no_ws", "max_entry_chars", "description_chars", "lines"):
            if key in metrics and metrics[key] is not None:
                print("  {}: {}".format(key, metrics[key]))
        for message in warnings:
            print("WARN: {}".format(message))
        for message in errors:
            print("ERROR: {}".format(message))
        print("RESULT: {}".format("PASS" if ok else "FAIL"))

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
