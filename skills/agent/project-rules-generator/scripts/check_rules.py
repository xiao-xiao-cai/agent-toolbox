#!/usr/bin/env python3
"""Mechanical checks for AGENTS.md and CLAUDE.md.

This is a guard, not a full linter. It catches the failures that are cheap to
detect: placeholders, CRLF, frontmatter, Chinese section headings, missing
recommended core sections, line budgets, broken imports/links, absolute local
paths, and unsafe commands that are not written as prohibitions.

Exit codes:
  0  no errors (warnings are allowed unless --strict)
  1  errors found
  2  usage or I/O error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.1.0"

CJK_RE = re.compile(r"[\u3400-\u9fff]")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
PLACEHOLDER_RE = re.compile(r"\{\{[^{}\n]+\}\}")
IMPORT_RE = re.compile(r"(?:^|\s)@([^\s`'\"]+)")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ABSOLUTE_PATH_RE = re.compile(r"(?:[A-Za-z]:\\|/Users/|/home/)")

NEGATION_RE = re.compile(
    r"(不要|禁止|不得|不许|不能|避免|never|don't|do not|avoid|not allowed)",
    re.IGNORECASE,
)
UNSAFE_PATTERNS = [
    ("git push --force", re.compile(r"git\s+push\s+(?:--force|-f)\b", re.IGNORECASE)),
    ("git reset --hard", re.compile(r"git\s+reset\s+--hard\b", re.IGNORECASE)),
    ("git clean -fd", re.compile(r"git\s+clean\s+-[a-z]*f", re.IGNORECASE)),
    ("--no-verify", re.compile(r"--no-verify\b", re.IGNORECASE)),
    ("rm -rf /", re.compile(r"rm\s+-rf\s+/(?:\s|$)", re.IGNORECASE)),
    ("chmod 777", re.compile(r"chmod\s+777\b", re.IGNORECASE)),
    ("curl | sh", re.compile(r"curl\b[^\n|]*\|\s*(?:ba)?sh\b", re.IGNORECASE)),
    ("DROP TABLE", re.compile(r"\bDROP\s+TABLE\b", re.IGNORECASE)),
]

BUDGETS = {
    "delegated": (8, 40),
    "single": (25, 60),
    "bearer": (130, 250),
    "monorepo-root": (25, 40),
    "subpackage": (0, 60),
}

RELATIONS = ("auto", "agents-only", "claude-only", "thin-claude", "independent")
FORMS = ("auto", "delegated", "single", "bearer", "monorepo-root", "subpackage")


class Report:
    def __init__(self) -> None:
        self.errors: List[dict] = []
        self.warnings: List[dict] = []

    def error(self, code: str, message: str, line: Optional[int] = None) -> None:
        self.errors.append({"code": code, "message": message, "line": line})

    def warning(self, code: str, message: str, line: Optional[int] = None) -> None:
        self.warnings.append({"code": code, "message": message, "line": line})

    @property
    def failed(self) -> bool:
        return bool(self.errors)


def visible_lines(lines: Sequence[str]) -> Iterable[Tuple[int, str]]:
    """Yield (1-based line number, line) outside fenced code blocks."""
    in_fence = False
    fence_marker = ""
    for number, line in enumerate(lines, start=1):
        match = FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue
        if not in_fence:
            yield number, line


def read_target(path: Path, report: Report) -> Optional[str]:
    try:
        data = path.read_bytes()
    except OSError as exc:
        report.error("IO", f"cannot read {path}: {exc}")
        return None
    if data.startswith(b"\xef\xbb\xbf"):
        report.error("BOM", "file starts with a UTF-8 BOM; remove it")
        data = data[3:]
    if b"\x00" in data:
        report.error("NUL", "file contains a NUL byte; it is not a text file")
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        report.error("UTF8", f"file is not valid UTF-8: {exc}")
        return None


def check_text(path: Path, text: str, report: Report) -> Tuple[List[str], List[Tuple[int, int, str]]]:
    lines = text.splitlines()
    if "\r\n" in text or "\r" in text:
        report.error("CRLF", "file uses CRLF or CR line endings; convert to LF")
    if not text.endswith("\n"):
        report.warning("EOF", "file does not end with a newline")

    for number, line in enumerate(lines, start=1):
        if line.startswith("---") and number == 1:
            report.error("FRONTMATTER", "AGENTS.md/CLAUDE.md must not start with YAML frontmatter")
        for match in PLACEHOLDER_RE.finditer(line):
            report.error("PLACEHOLDER", f"unfilled placeholder {match.group(0)!r}", number)
        if ABSOLUTE_PATH_RE.search(line) and "http://" not in line and "https://" not in line:
            report.warning("ABS_PATH", "line contains an absolute local path; prefer a repo-relative path", number)

    headings: List[Tuple[int, int, str]] = []
    for number, line in visible_lines(lines):
        match = HEADING_RE.match(line)
        if not match:
            continue
        level = len(match.group(1))
        title = match.group(2).strip()
        headings.append((number, level, title))
        if CJK_RE.search(title):
            report.error(
                "CN_HEADING",
                f"section heading {title!r} contains Chinese; use an English section name",
                number,
            )
        if title.endswith("."):
            report.warning("HEADING_DOT", "section heading ends with a period", number)

    h1 = [h for h in headings if h[1] == 1]
    if len(h1) != 1:
        report.warning("H1", f"expected exactly one H1, found {len(h1)}")

    seen: Dict[str, int] = {}
    for number, _level, title in headings:
        key = title.casefold()
        if key in seen:
            report.warning(
                "DUP_HEADING",
                f"duplicate heading {title!r}; first seen on line {seen[key]}",
                number,
            )
        else:
            seen[key] = number

    return lines, headings


def check_sections(path: Path, headings: Sequence[Tuple[int, int, str]], report: Report) -> None:
    titles = {title.casefold() for _number, _level, title in headings}
    name = path.name.lower()
    if name == "agents.md":
        recommended = {
            "project overview": "Project Overview",
            "commands": "Commands",
            "boundaries": "Boundaries",
        }
        for key, display in recommended.items():
            if key not in titles:
                report.warning(
                    "SECTION",
                    f"recommended core section '## {display}' is missing; record the reason in Rules Plan",
                )
        optional = {
            "human review gates": "Human Review Gates",
            "ai policy": "AI Policy",
        }
        for key, display in optional.items():
            if key not in titles:
                report.warning("SECTION", f"consider adding '## {display}' if applicable")
    elif name == "claude.md":
        # Thin CLAUDE.md intentionally delegates commands and boundaries.
        if "commands" not in titles and "workflow" not in titles:
            report.warning("SECTION", "missing '## Commands' or '## Workflow'")


def check_line_budget(
    path: Path,
    line_count: int,
    form: str,
    report: Report,
    relation: str = "auto",
) -> str:
    if path.name.lower() == "claude.md" and relation == "thin-claude":
        if line_count > 60:
            report.error("BUDGET", f"thin CLAUDE.md has {line_count} lines; keep it under 40, hard limit 60")
        elif line_count > 40:
            report.warning("BUDGET", f"thin CLAUDE.md has {line_count} lines; aim for 20-40")
        return "thin"

    if form == "auto":
        if line_count > 300:
            report.error("BUDGET", f"{line_count} lines exceeds the absolute limit of 300")
        elif line_count > 250:
            report.warning("BUDGET", f"{line_count} lines is above the usual bearer range (130-250)")
        return "auto"

    low, high = BUDGETS[form]
    if line_count > high:
        report.error("BUDGET", f"{line_count} lines exceeds the {form} budget of {low}-{high}")
    elif line_count < low:
        report.warning("BUDGET", f"{line_count} lines is below the {form} budget of {low}-{high}")
    return form


def check_relation(paths: Sequence[Path], lines_by_path: Dict[Path, List[str]], relation: str, report: Report) -> str:
    names = {path.name.lower(): path for path in paths}
    if relation == "auto":
        if len(paths) == 1:
            relation = "agents-only" if "agents.md" in names else "claude-only"
        elif "claude.md" in names and "agents.md" in names:
            claude_lines = lines_by_path[names["claude.md"]]
            head = [line.strip() for line in claude_lines if line.strip()][:8]
            relation = "thin-claude" if any("@AGENTS.md" in line for line in head) else "independent"
        else:
            relation = "independent"

    if relation == "agents-only":
        if "claude.md" in names:
            report.error("RELATION", "relation agents-only was given but a CLAUDE.md target was supplied")
        local = paths[0].parent / "CLAUDE.local.md"
        if local.exists():
            report.warning("RELATION", "CLAUDE.local.md exists and will suppress AGENTS.md fallback")
    elif relation == "claude-only":
        if "agents.md" in names:
            report.error("RELATION", "relation claude-only was given but an AGENTS.md target was supplied")
    elif relation == "thin-claude":
        if "agents.md" not in names or "claude.md" not in names:
            report.error("RELATION", "thin-claude requires both AGENTS.md and CLAUDE.md targets")
            return relation
        claude_lines = lines_by_path[names["claude.md"]]
        head = [line.strip() for line in claude_lines if line.strip()][:8]
        if not any("@AGENTS.md" in line for line in head):
            report.error("RELATION", "thin CLAUDE.md must import @AGENTS.md near the top")
    elif relation == "independent":
        if "agents.md" not in names or "claude.md" not in names:
            report.error("RELATION", "independent requires both AGENTS.md and CLAUDE.md targets")
        claude_lines = lines_by_path[names.get("claude.md", paths[0])]
        head = [line.strip() for line in claude_lines if line.strip()][:8]
        if any("@AGENTS.md" in line for line in head):
            report.warning("RELATION", "independent CLAUDE.md imports @AGENTS.md; this looks like thin-claude")
    return relation


def check_imports_and_links(path: Path, lines: Sequence[str], report: Report) -> None:
    seen = set()
    for number, raw in enumerate(lines, start=1):
        for match in IMPORT_RE.finditer(raw):
            target = match.group(1).rstrip(".,;:)")
            if target.startswith(("~", "/", "http://", "https://", "#")):
                continue
            if not target.endswith(".md") and "/" not in target:
                continue
            key = ("import", target)
            if key in seen:
                continue
            seen.add(key)
            if not (path.parent / target).exists():
                report.warning("IMPORT", f"@ import not found: {target}", number)

        for match in LINK_RE.finditer(raw):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.strip("<>").split("#", 1)[0]
            if not target or target.startswith("/") or "*" in target or "{" in target:
                continue
            key = ("link", target)
            if key in seen:
                continue
            seen.add(key)
            if not (path.parent / target).exists():
                report.warning("LINK", f"relative link not found: {target}", number)


def check_unsafe_commands(lines: Sequence[str], report: Report) -> None:
    for number, line in enumerate(lines, start=1):
        if NEGATION_RE.search(line):
            continue
        for label, pattern in UNSAFE_PATTERNS:
            if pattern.search(line):
                report.warning(
                    "UNSAFE",
                    f"line mentions {label!r} without a prohibition; confirm it is intentional",
                    number,
                )


def check_content(
    path: Path,
    text: str,
    form: str = "auto",
    relation: str = "auto",
    report: Optional[Report] = None,
) -> Tuple[Report, int, str]:
    """Check already-read text. Kept separate so tests need no temp files."""
    report = report or Report()
    lines, headings = check_text(path, text, report)
    check_sections(path, headings, report)
    resolved_form = check_line_budget(path, len(lines), form, report, relation)
    check_imports_and_links(path, lines, report)
    check_unsafe_commands(lines, report)
    return report, len(lines), resolved_form


def check_file(path: Path, relation: str, form: str) -> Tuple[Report, Dict[str, object]]:
    report = Report()
    text = read_target(path, report)
    if text is None:
        return report, {"path": str(path), "lines": 0}
    report, line_count, resolved_form = check_content(path, text, form, relation, report)
    return report, {"path": str(path), "lines": line_count, "form": resolved_form, "relation": relation}


def render_text(results: Sequence[Tuple[Path, Report, Dict[str, object]]], relation: str, strict: bool) -> str:
    out: List[str] = [f"check_rules.py {VERSION}", f"relation: {relation}"]
    total_errors = 0
    total_warnings = 0
    for path, report, meta in results:
        out.append("")
        out.append(f"== {path} ==")
        out.append(
            f"lines: {meta.get('lines', 0)}  form: {meta.get('form', 'auto')}  "
            f"errors: {len(report.errors)}  warnings: {len(report.warnings)}"
        )
        for item in report.errors:
            total_errors += 1
            location = f" line {item['line']}" if item["line"] else ""
            out.append(f"[ERROR] {item['code']}{location}: {item['message']}")
        for item in report.warnings:
            total_warnings += 1
            location = f" line {item['line']}" if item["line"] else ""
            out.append(f"[WARN]  {item['code']}{location}: {item['message']}")
    out.append("")
    out.append(f"summary: {total_errors} error(s), {total_warnings} warning(s)")
    if strict and total_warnings:
        out.append("strict mode: warnings count as failure")
    return "\n".join(out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check AGENTS.md / CLAUDE.md for common, mechanically detectable problems."
    )
    parser.add_argument("targets", nargs="+", help="one or two rule files")
    parser.add_argument("--relation", choices=RELATIONS, default="auto")
    parser.add_argument("--form", choices=FORMS, default="auto")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failure")
    parser.add_argument("--version", action="version", version=VERSION)
    args = parser.parse_args(argv)

    paths = [Path(target) for target in args.targets]
    if len(paths) > 2:
        parser.error("at most two targets are supported")
    for path in paths:
        if not path.exists():
            print(f"check_rules.py: target not found: {path}", file=sys.stderr)
            return 2
        if not path.is_file():
            print(f"check_rules.py: target is not a file: {path}", file=sys.stderr)
            return 2

    # First pass: read line counts for relation inference.
    lines_by_path: Dict[Path, List[str]] = {}
    for path in paths:
        try:
            lines_by_path[path] = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"check_rules.py: cannot read {path}: {exc}", file=sys.stderr)
            return 2

    relation_report = Report()
    relation = check_relation(paths, lines_by_path, args.relation, relation_report)

    results: List[Tuple[Path, Report, Dict[str, object]]] = []
    for index, path in enumerate(paths):
        report, meta = check_file(path, relation, args.form)
        if index == 0:
            report.errors.extend(relation_report.errors)
            report.warnings.extend(relation_report.warnings)
        results.append((path, report, meta))

    if args.format == "json":
        payload = []
        for path, report, meta in results:
            payload.append(
                {
                    "path": str(path),
                    "lines": meta.get("lines", 0),
                    "form": meta.get("form", "auto"),
                    "relation": relation,
                    "errors": report.errors,
                    "warnings": report.warnings,
                }
            )
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(render_text(results, relation, args.strict))

    has_errors = any(report.errors for _path, report, _meta in results)
    has_warnings = any(report.warnings for _path, report, _meta in results)
    if has_errors or (args.strict and has_warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
