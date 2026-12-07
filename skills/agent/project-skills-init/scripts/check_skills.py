#!/usr/bin/env python3
"""校验一个项目 Skill 集合的元数据、索引与本地链接。

读取 `<collection>/SKILLS-INDEX.md`，检查它是否覆盖每个待校验 Skill，
再逐个检查 SKILL.md 的元数据、预算、章节、链接与行尾。

只依赖 Python 标准库；frontmatter 只解析 name 与 description 两个顶层字段，
支持 `>`、`|` 块与行内标量。复杂 YAML 不在支持范围。
链接只检查 Markdown 行内链接；引用式链接、HTML 与代码块内的路径不检查。

加 `--strict-collection` 时，额外校验多 Skill 集合索引的「决定台账」「任务组合」，
以及每个 SKILL.md 正文是否自包含；集合有 2 个及以上 Skill 目录时这两节必填，
单 Skill 集合只提示。

用法：
  python check_skills.py .agents/skills
  python check_skills.py .agents/skills order-api order-tests --profile project
  python check_skills.py .agents/skills --profile project --strict-index --project-root .
  python check_skills.py .agents/skills --strict-collection
  python check_skills.py .agents/skills --json

退出码：
  0 通过（可能有警告）
  1 校验失败
  2 参数错误
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path, PureWindowsPath
from urllib.parse import unquote, urlsplit

NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HEADING_RE = re.compile(r"^#+\s*(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,})")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
TRIGGER_RE = re.compile(r"当用户|Use when", re.IGNORECASE)
EXCLUSION_RE = re.compile(r"不适用|Do NOT use|do not use", re.IGNORECASE)
TIME_WORD_RE = re.compile(r"目前|最近|即将|暂定")
PROJECT_SECTIONS = ("适用范围", "项目依据", "执行规则", "完成条件")
PROJECT_FLEX_SECTIONS = ("存量偏差", "待建立")
TEXT_SUFFIXES = {".md", ".py", ".txt", ".yaml", ".yml", ".json"}
DECISION_ID_RE = re.compile(r"D-[A-Z0-9]+-\d+")
RULE_ID_RE = re.compile(r"R\d+")
REPEAT_ITEM_RE = re.compile(r"([a-z0-9]+(?:-[a-z0-9]+)*)\s+(R\d+)")
REPEAT_SPLIT_RE = re.compile(r"[,，、]")
COLLECTION_PATH_RE = re.compile(r"\.agents[\\/]skills(?:[\\/]|$)")
DECISION_SECTION = "决定台账"
TASK_SECTION = "任务组合"
DECISION_COLUMNS = (
    "决定 ID",
    "决定",
    "主责 Skill",
    "规则",
    "复述位置",
    "关联决定",
    "状态",
)
TASK_COLUMNS = ("典型任务", "主入口", "伴随 Skill 与各自决定", "执行顺序")


def strip_fenced_blocks(text):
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


def split_frontmatter(text):
    text = text.lstrip("\ufeff")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, "缺少以 --- 开头的 frontmatter"
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return None, text, "frontmatter 缺少闭合的 ---"
    return lines[1:end], "\n".join(lines[end + 1 :]), None


def parse_frontmatter(lines):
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
                lines[index].startswith((" ", "\t")) or not lines[index].strip()
            ):
                block.append(lines[index].strip())
                index += 1
            data[key] = (
                " ".join(part for part in block if part)
                if value.startswith(">")
                else "\n".join(block)
            )
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        data[key] = value
        index += 1
    return data


def headings(body):
    return [
        match.group(1)
        for match in (HEADING_RE.match(line) for line in body.splitlines())
        if match
    ]


def section_range(lines, title):
    """返回二级标题 title 之后、下一个一/二级标题之前的 [start, end) 下标。"""
    pattern = re.compile(r"^##\s+" + re.escape(title) + r"\s*#*\s*$")
    start = None
    in_fence = False
    fence_len = 0
    for index, line in enumerate(lines):
        match = FENCE_RE.match(line)
        if match:
            length = len(match.group(1))
            if not in_fence:
                in_fence, fence_len = True, length
            elif length >= fence_len:
                in_fence = False
            continue
        if in_fence:
            continue
        if start is None:
            if pattern.match(line.strip()):
                start = index + 1
        elif re.match(r"^#{1,2}\s+", line.lstrip()):
            return start, index
    if start is None:
        return None
    return start, len(lines)


def split_table_row(line):
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    return [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", text)]


def is_separator_row(cells):
    cells = [cell.strip() for cell in cells if cell.strip()]
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def table_rows(lines, start, end):
    """读取 start–end 之间的第一张表，返回 (表头, 表头行号, [(行号, 行单元格)])。"""
    header = None
    header_line = None
    rows = []
    in_fence = False
    fence_len = 0
    for index in range(start, end):
        line = lines[index]
        match = FENCE_RE.match(line)
        if match:
            length = len(match.group(1))
            if not in_fence:
                in_fence, fence_len = True, length
            elif length >= fence_len:
                in_fence = False
            continue
        if in_fence or not line.lstrip().startswith("|"):
            continue
        cells = split_table_row(line)
        if header is None:
            header, header_line = cells, index + 1
            continue
        if is_separator_row(cells):
            continue
        rows.append((index + 1, cells))
    return header, header_line, rows


def normalize_column_name(value):
    value = value.strip().strip("`").strip()
    return re.sub(r"[（(][^）)]*[）)]\s*$", "", value).strip()


def column_positions(header, columns):
    names = [normalize_column_name(cell) for cell in header]
    positions = {}
    missing = []
    for column in columns:
        if column in names:
            positions[column] = names.index(column)
        else:
            missing.append(column)
    return positions, missing


def normalize_cell(value):
    value = value.strip()
    if (
        len(value) >= 2
        and value[0] == "`"
        and value[-1] == "`"
        and "`" not in value[1:-1]
    ):
        value = value[1:-1].strip()
    return value


def read_text(path, errors):
    try:
        raw = path.read_bytes()
    except OSError as error:
        errors.append("{}：无法读取（{}）".format(path, error))
        return None
    if b"\r\n" in raw:
        errors.append("{}：存在 CRLF 行尾".format(path))
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as error:
        errors.append("{}：不是 UTF-8（{}）".format(path, error))
        return None


def local_targets(text):
    """产出 Markdown 行内链接的 (原始链接, 路径)；跳过网络链接与页内锚点。"""
    text = INLINE_CODE_RE.sub("", strip_fenced_blocks(text))
    for match in LINK_RE.finditer(text):
        raw = match.group(1).strip()
        if raw.startswith("<") and ">" in raw:
            raw = raw[1 : raw.index(">")]
        else:
            raw = raw.split(' "', 1)[0].strip()
        parts = urlsplit(raw)
        if parts.scheme in ("http", "https", "mailto") or parts.netloc:
            continue
        path = unquote(parts.path)
        if not path:
            continue
        yield raw, path


def check_skill(skill_dir, collection, index_path, errors, warnings, profile, budget, project_root):
    entry = skill_dir / "SKILL.md"
    if not entry.is_file():
        errors.append("{}：缺少 SKILL.md".format(skill_dir))
        return
    text = read_text(entry, errors)
    if text is None:
        return
    lines, body, frontmatter_error = split_frontmatter(text)
    if frontmatter_error:
        errors.append("{}：{}".format(entry, frontmatter_error))
        return
    fields = parse_frontmatter(lines)
    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name:
        errors.append("{}：缺少 name".format(entry))
    else:
        if not NAME_RE.fullmatch(name) or len(name) > 64:
            errors.append("{}：name 需为 1–64 字符的 kebab-case".format(entry))
        if name != skill_dir.name:
            errors.append(
                "{}：name「{}」与目录「{}」不一致".format(entry, name, skill_dir.name)
            )
    if not description:
        errors.append("{}：缺少 description".format(entry))
    else:
        if len(description) > 1024:
            errors.append(
                "{}：description 为 {} 字符，上限 1024".format(entry, len(description))
            )
        if not TRIGGER_RE.search(description):
            warnings.append("{}：description 缺少触发句（当用户… / Use when）".format(entry))
        if not EXCLUSION_RE.search(description):
            warnings.append("{}：description 缺少排除句（不适用… / Do NOT use）".format(entry))

    body_text = body if body.strip() else ""
    entry_chars = len(re.sub(r"\s", "", text))
    if entry_chars > budget:
        errors.append(
            "{}：入口 {} 非空白字符，超出预算 {}".format(entry, entry_chars, budget)
        )
    if not body_text:
        errors.append("{}：缺少正文".format(entry))
        return

    if profile == "project":
        normalized = [re.sub(r"^\d+(?:\.\d+)*[.、)]?\s*", "", item) for item in headings(body)]
        missing = [item for item in PROJECT_SECTIONS if not any(item in h for h in normalized)]
        if not any(any(item in h for h in normalized) for item in PROJECT_FLEX_SECTIONS):
            missing.append("存量偏差或待建立")
        if missing:
            errors.append("{}：缺少项目 Skill 章节：{}".format(entry, "、".join(missing)))

    if "{{" in body or "}}" in body:
        errors.append("{}：正文残留模板占位符 {{ }}".format(entry))
    if "TODO" in body or "待补" in body:
        errors.append("{}：正文残留 TODO 或待补".format(entry))
    time_words = sorted({word for word in TIME_WORD_RE.findall(body)})
    if time_words:
        warnings.append("{}：出现时效词 {}".format(entry, "、".join(time_words)))

    for raw, path in local_targets(body):
        if PureWindowsPath(path).anchor or path.startswith("/"):
            errors.append("{}：本地引用须为相对路径（{}）".format(entry, raw))
            continue
        target = (entry.parent / path).resolve()
        if not target.exists():
            errors.append("{}：引用的文件不存在（{}）".format(entry, raw))
            continue
        if target == index_path:
            errors.append("{}：Skill 不得引用集合索引（{}）".format(entry, raw))
            continue
        try:
            target.relative_to(collection)
        except ValueError:
            if project_root is not None:
                try:
                    target.relative_to(project_root)
                    continue
                except ValueError:
                    pass
            errors.append("{}：引用指向集合外（{}）".format(entry, raw))
            continue
        try:
            first = target.relative_to(collection).parts[0]
        except ValueError:
            continue
        if (collection / first / "SKILL.md").is_file() and (collection / first) != skill_dir:
            errors.append("{}：引用了另一个 Skill 的资源（{}）".format(entry, raw))


def index_skills(index_path, collection, errors, warnings):
    """从索引链接中找出项目 Skill 目录，并检查链接有效性。"""
    text = read_text(index_path, errors)
    if text is None:
        return set()
    names = set()
    for raw, path in local_targets(text):
        if PureWindowsPath(path).anchor or path.startswith("/"):
            errors.append("{}：本地引用须为相对路径（{}）".format(index_path, raw))
            continue
        target = (index_path.parent / path).resolve()
        try:
            target.relative_to(collection)
        except ValueError:
            errors.append("{}：引用指向集合外（{}）".format(index_path, raw))
            continue
        if not target.exists():
            errors.append("{}：引用的文件不存在（{}）".format(index_path, raw))
            continue
        if target.name == "SKILL.md":
            names.add(target.parent.name)
    return names


def discover(collection):
    found = set()
    for child in sorted(collection.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if (child / "SKILL.md").is_file():
            found.add(child.name)
    return found


def read_quiet_text(path):
    """严格集合检查用；读取失败已由原有检查报告，这里不重复报错。"""
    try:
        return path.read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None


def body_lines_with_numbers(text):
    """去掉 frontmatter 与围栏代码块，保留正文行号。"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return None
    output = []
    in_fence = False
    fence_len = 0
    for index in range(end + 1, len(lines)):
        line = lines[index]
        match = FENCE_RE.match(line)
        if match:
            length = len(match.group(1))
            if not in_fence:
                in_fence, fence_len = True, length
            elif length >= fence_len:
                in_fence = False
            continue
        if not in_fence:
            output.append((index + 1, line))
    return output


def skill_rule_ids(collection, name):
    text = read_quiet_text(collection / name / "SKILL.md")
    if text is None:
        return None
    _, body, error = split_frontmatter(text)
    if error:
        return None
    return {
        match.group(1)
        for match in re.finditer(
            r"^###\s+(R\d+)\b", strip_fenced_blocks(body), re.MULTILINE
        )
    }


def check_decision_ledger(index_path, lines, collection, skill_names, errors):
    section = section_range(lines, DECISION_SECTION)
    if section is None:
        return
    header, header_line, rows = table_rows(lines, *section)
    if header is None:
        errors.append(
            "{}:{}：{}未找到表格".format(index_path, section[0], DECISION_SECTION)
        )
        return
    positions, missing = column_positions(header, DECISION_COLUMNS)
    if missing:
        errors.append(
            "{}:{}：{}表头缺少列：{}".format(
                index_path, header_line, DECISION_SECTION, "、".join(missing)
            )
        )
        return
    if not rows:
        errors.append(
            "{}:{}：{}没有数据行".format(index_path, header_line, DECISION_SECTION)
        )
        return

    required_cells = max(positions.values()) + 1
    rule_cache = {name: skill_rule_ids(collection, name) for name in skill_names}
    seen = {}
    for line_number, row in rows:
        if len(row) < required_cells:
            errors.append(
                "{}:{}：{}列数不足（需 {} 列）".format(
                    index_path, line_number, DECISION_SECTION, required_cells
                )
            )
            continue
        decision_id = normalize_cell(row[positions["决定 ID"]])
        owner = normalize_cell(row[positions["主责 Skill"]])
        rule = normalize_cell(row[positions["规则"]])
        repeat = normalize_cell(row[positions["复述位置"]])

        if not decision_id:
            errors.append(
                "{}:{}：{}的决定 ID 为空".format(
                    index_path, line_number, DECISION_SECTION
                )
            )
        elif not DECISION_ID_RE.fullmatch(decision_id):
            errors.append(
                "{}:{}：决定 ID「{}」须匹配 D-[A-Z0-9]+-\\d+".format(
                    index_path, line_number, decision_id
                )
            )
        elif decision_id in seen:
            errors.append(
                "{}:{}：决定 ID「{}」重复（首次见第 {} 行）".format(
                    index_path, line_number, decision_id, seen[decision_id]
                )
            )
        else:
            seen[decision_id] = line_number

        if not owner:
            errors.append(
                "{}:{}：决定 {} 的主责 Skill 为空".format(
                    index_path, line_number, decision_id or "行"
                )
            )
        elif owner not in skill_names:
            errors.append(
                "{}:{}：主责 Skill「{}」不是集合中的 Skill".format(
                    index_path, line_number, owner
                )
            )

        if not RULE_ID_RE.fullmatch(rule):
            errors.append(
                "{}:{}：规则「{}」须为 R\\d+".format(index_path, line_number, rule)
            )
        elif owner in skill_names:
            rule_ids = rule_cache.get(owner)
            if rule_ids is None:
                errors.append(
                    "{}:{}：无法读取 {} 的 SKILL.md，无法校验规则 {}".format(
                        index_path, line_number, owner, rule
                    )
                )
            elif rule not in rule_ids:
                errors.append(
                    "{}:{}：{} 的 SKILL.md 缺少「### {}」章节".format(
                        index_path, line_number, owner, rule
                    )
                )

        if repeat == "—":
            continue
        if not repeat:
            errors.append(
                "{}:{}：复述位置为空（无复述写 —）".format(index_path, line_number)
            )
            continue
        for item in REPEAT_SPLIT_RE.split(repeat):
            item = normalize_cell(item)
            if not item:
                errors.append(
                    "{}:{}：复述位置含空项".format(index_path, line_number)
                )
                continue
            match = REPEAT_ITEM_RE.fullmatch(item)
            if not match:
                errors.append(
                    "{}:{}：复述位置「{}」须为「skill-name R\\d+」或 —".format(
                        index_path, line_number, item
                    )
                )
                continue
            repeat_skill, repeat_rule = match.group(1), match.group(2)
            if repeat_skill not in skill_names:
                errors.append(
                    "{}:{}：复述位置引用未知 Skill「{}」".format(
                        index_path, line_number, repeat_skill
                    )
                )
                continue
            rule_ids = rule_cache.get(repeat_skill)
            if rule_ids is None:
                errors.append(
                    "{}:{}：无法读取 {} 的 SKILL.md，无法校验复述规则 {}".format(
                        index_path, line_number, repeat_skill, repeat_rule
                    )
                )
            elif repeat_rule not in rule_ids:
                errors.append(
                    "{}:{}：复述位置 {} 的 SKILL.md 缺少「### {}」章节".format(
                        index_path, line_number, repeat_skill, repeat_rule
                    )
                )


def check_task_combinations(index_path, lines, skill_names, errors):
    section = section_range(lines, TASK_SECTION)
    if section is None:
        return
    header, header_line, rows = table_rows(lines, *section)
    if header is None:
        errors.append(
            "{}:{}：{}未找到表格".format(index_path, section[0], TASK_SECTION)
        )
        return
    positions, missing = column_positions(header, TASK_COLUMNS)
    if missing:
        errors.append(
            "{}:{}：{}表头缺少列：{}".format(
                index_path, header_line, TASK_SECTION, "、".join(missing)
            )
        )
        return
    if not rows:
        errors.append(
            "{}:{}：{}没有数据行".format(index_path, header_line, TASK_SECTION)
        )
        return
    required_cells = max(positions.values()) + 1
    for line_number, row in rows:
        if len(row) < required_cells:
            errors.append(
                "{}:{}：{}列数不足（需 {} 列）".format(
                    index_path, line_number, TASK_SECTION, required_cells
                )
            )
            continue
        main = normalize_cell(row[positions["主入口"]])
        if not main:
            errors.append(
                "{}:{}：{}的主入口为空".format(
                    index_path, line_number, TASK_SECTION
                )
            )
        elif main not in skill_names:
            errors.append(
                "{}:{}：主入口「{}」不是集合中的 Skill".format(
                    index_path, line_number, main
                )
            )
        # 伴随列是自由文本，不按固定格式校验，避免把说明文字误判为错误。


def check_self_containment(collection, skill_names, errors):
    names = sorted(skill_names)
    token_patterns = {
        name: re.compile(
            r"(?<![A-Za-z0-9_-])" + re.escape(name) + r"(?![A-Za-z0-9_-])"
        )
        for name in names
    }
    path_patterns = {
        name: re.compile(
            r"(?<![A-Za-z0-9_.-])(?:(?:\.{1,2}[\\/])+"
            + re.escape(name)
            + r"|"
            + re.escape(name)
            + r"[\\/])"
        )
        for name in names
    }
    for name in names:
        entry = collection / name / "SKILL.md"
        text = read_quiet_text(entry)
        if text is None:
            continue
        body_lines = body_lines_with_numbers(text)
        if body_lines is None:
            continue
        for line_number, line in body_lines:
            siblings = [
                other
                for other in names
                if other != name and token_patterns[other].search(line)
            ]
            relative_paths = [
                other
                for other in names
                if other != name and path_patterns[other].search(line)
            ]
            has_collection_path = bool(COLLECTION_PATH_RE.search(line))
            if not siblings and not relative_paths and not has_collection_path:
                continue
            details = []
            if siblings:
                details.append(
                    "引用了同级 Skill："
                    + "、".join("「{}」".format(item) for item in siblings)
                )
            if relative_paths:
                details.append(
                    "出现指向同级 Skill 的路径："
                    + "、".join("「{}」".format(item) for item in relative_paths)
                )
            if has_collection_path:
                details.append("出现集合路径 .agents/skills/")
            errors.append(
                "{}:{}：正文未通过自包含检查（{}）".format(
                    entry, line_number, "；".join(details)
                )
            )


def check_collection_contract(collection, index_path, skill_names, errors, warnings):
    text = read_quiet_text(index_path)
    if text is None:
        return
    lines = text.splitlines()
    multi_skill = len(skill_names) >= 2
    for title in (DECISION_SECTION, TASK_SECTION):
        if section_range(lines, title) is None:
            message = "{}：缺少「## {}」章节{}".format(
                index_path,
                title,
                "（多 Skill 集合必填）" if multi_skill else "（单 Skill 集合仅提示）",
            )
            if multi_skill:
                errors.append(message)
            else:
                warnings.append(message)
    check_decision_ledger(index_path, lines, collection, skill_names, errors)
    check_task_combinations(index_path, lines, skill_names, errors)
    check_self_containment(collection, skill_names, errors)


def check_collection(
    collection,
    index_path,
    skills,
    profile,
    budget,
    strict,
    strict_index,
    project_root=None,
    strict_collection=False,
):
    errors, warnings = [], []
    if not collection.is_dir():
        return ["集合目录不存在：{}".format(collection)], warnings
    if not index_path.is_file():
        return ["索引不存在：{}".format(index_path)], warnings

    indexed = index_skills(index_path, collection, errors, warnings)
    found = discover(collection)
    selected = sorted(set(skills) if skills else indexed)
    if not selected:
        errors.append("索引没有指向任何 Skill，且未指定 Skill 名称")
    for name in selected:
        if not NAME_RE.fullmatch(name):
            errors.append("无效的 Skill 名称：{}".format(name))
            continue
        skill_dir = collection / name
        if not (skill_dir / "SKILL.md").is_file():
            errors.append("找不到 Skill：{}".format(skill_dir))
            continue
        if name not in indexed:
            errors.append("索引缺少指向 {} 的链接".format(name))
        check_skill(
            skill_dir,
            collection,
            index_path,
            errors,
            warnings,
            profile,
            budget,
            project_root,
        )
    for name in sorted(found - indexed):
        message = "索引未收录 {}（可能是外部安装的 Skill）".format(name)
        if strict_index:
            errors.append(message)
        else:
            warnings.append(message)
    if strict_collection:
        check_collection_contract(collection, index_path, found, errors, warnings)
    if strict:
        errors.extend("严格模式：{}".format(item) for item in warnings)
        warnings = []
    return errors, warnings


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="校验项目 Skill 集合的元数据、索引、章节与本地链接。",
        epilog="示例：python check_skills.py .agents/skills --profile project",
    )
    parser.add_argument("collection", help="集合目录，例如 .agents/skills")
    parser.add_argument("skills", nargs="*", help="要校验的 Skill 目录名；缺省取索引中的全部")
    parser.add_argument(
        "--index",
        default="SKILLS-INDEX.md",
        help="索引文件名或路径，相对集合目录（默认：SKILLS-INDEX.md）",
    )
    parser.add_argument(
        "--profile",
        choices=("project", "plain"),
        default="plain",
        help="project 检查项目 Skill 必填章节；plain 只查通用结构",
    )
    parser.add_argument(
        "--max-entry-chars",
        type=int,
        default=5000,
        help="入口非空白字符上限（默认 5000）",
    )
    parser.add_argument("--json", action="store_true", help="输出 JSON 报告")
    parser.add_argument(
        "--strict", action="store_true", help="把警告视为错误"
    )
    parser.add_argument(
        "--strict-index",
        action="store_true",
        help="把索引未收录的 Skill 视为错误（集合全部由本项目维护时使用）",
    )
    parser.add_argument(
        "--strict-collection",
        action="store_true",
        help="严格校验多 Skill 集合：决定台账、任务组合与正文自包含",
    )
    parser.add_argument(
        "--project-root",
        default=None,
        help="项目根；允许 Skill 链接到集合外但在项目内的证据文件",
    )
    args = parser.parse_args(argv)
    if args.max_entry_chars < 1:
        parser.error("--max-entry-chars 必须为正整数")

    collection = Path(args.collection).expanduser().resolve()
    project_root = Path(args.project_root).expanduser().resolve() if args.project_root else None
    if project_root is not None and not project_root.is_dir():
        parser.error("--project-root 必须是已存在的目录")
    index_path = Path(args.index).expanduser()
    index_path = index_path if index_path.is_absolute() else collection / index_path
    errors, warnings = check_collection(
        collection,
        index_path.resolve(),
        args.skills,
        args.profile,
        args.max_entry_chars,
        args.strict,
        args.strict_index,
        project_root,
        args.strict_collection,
    )
    ok = not errors
    if args.json:
        print(
            json.dumps(
                {
                    "ok": ok,
                    "collection": str(collection),
                    "errors": errors,
                    "warnings": warnings,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print("集合：{}".format(collection))
        for message in warnings:
            print("WARN：{}".format(message))
        for message in errors:
            print("ERROR：{}".format(message))
        print("结果：{}".format("通过" if ok else "失败"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
