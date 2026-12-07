"""Tests for check_rules.py.

Run from the skill directory:
    python -m unittest discover -s scripts -p "test_*.py"

The checks are exercised on in-memory text; the JSON output test uses this test
file itself as the target, so no temp directory is needed.
"""

import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rules  # noqa: E402


CLEAN_AGENTS = """# demo

## Project Overview

A tiny demo repository.

## Commands

```bash
python demo.py
```

## Boundaries

- Never edit `generated/`; it is produced by `scripts/gen.py`.
"""

THIN_CLAUDE = """# demo

@AGENTS.md

## Workflow

- Keep commands in AGENTS.md.
"""


class CheckRulesTest(unittest.TestCase):
    def check(self, name: str, text: str, form: str = "delegated"):
        return check_rules.check_content(Path(name), text, form=form)[0]

    def relation(self, agents_text: str, claude_text: str, relation: str):
        paths = [Path("AGENTS.md"), Path("CLAUDE.md")]
        lines_by_path = {
            paths[0]: agents_text.splitlines(),
            paths[1]: claude_text.splitlines(),
        }
        report = check_rules.Report()
        resolved = check_rules.check_relation(paths, lines_by_path, relation, report)
        return resolved, report

    def test_clean_delegated_passes(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS)
        self.assertEqual(report.errors, [])

    def test_placeholder_fails(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS + "\n- Use `{{COMMAND}}`.\n")
        self.assertTrue(any(item["code"] == "PLACEHOLDER" for item in report.errors))

    def test_crlf_fails(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS.replace("\n", "\r\n"))
        self.assertTrue(any(item["code"] == "CRLF" for item in report.errors))

    def test_chinese_heading_fails(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS.replace("## Project Overview", "## 项目概览"))
        self.assertTrue(any(item["code"] == "CN_HEADING" for item in report.errors))

    def test_missing_core_sections_warn(self) -> None:
        report = self.check("AGENTS.md", "# demo\n\n## References\n\n- `docs/`\n")
        self.assertEqual(report.errors, [])
        core_warnings = [
            item
            for item in report.warnings
            if item["code"] == "SECTION" and "recommended core" in item["message"]
        ]
        self.assertGreaterEqual(len(core_warnings), 3)

    def test_budget_fails(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS + ("\n" * 30))
        self.assertTrue(any(item["code"] == "BUDGET" for item in report.errors))

    def test_monorepo_budget_matches_standard(self) -> None:
        ok = "# demo\n\n" + "\n".join(f"- rule {i}" for i in range(30)) + "\n"
        report = check_rules.check_content(Path("AGENTS.md"), ok, form="monorepo-root")[0]
        self.assertFalse(any(item["code"] == "BUDGET" for item in report.warnings))

        short = "# demo\n\n" + "\n".join(f"- rule {i}" for i in range(15)) + "\n"
        report = check_rules.check_content(Path("AGENTS.md"), short, form="monorepo-root")[0]
        self.assertTrue(any(item["code"] == "BUDGET" for item in report.warnings))

    def test_thin_claude_requires_import(self) -> None:
        _resolved, report = self.relation(
            CLEAN_AGENTS,
            "# demo\n\n## Workflow\n\n- Keep it short.\n",
            "thin-claude",
        )
        self.assertTrue(any("must import @AGENTS.md" in item["message"] for item in report.errors))

    def test_thin_claude_passes(self) -> None:
        resolved, report = self.relation(CLEAN_AGENTS, THIN_CLAUDE, "thin-claude")
        self.assertEqual(resolved, "thin-claude")
        self.assertEqual(report.errors, [])

    def test_broken_import_is_warning(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS + "\nSee @docs/missing.md for details.\n")
        self.assertTrue(any(item["code"] == "IMPORT" for item in report.warnings))

    def test_unsafe_command_warns(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS + "\nRun `git push --force` when needed.\n")
        self.assertTrue(any(item["code"] == "UNSAFE" for item in report.warnings))

    def test_negated_unsafe_command_is_not_warned(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS + "\nNever run `git push --force`.\n")
        self.assertFalse(any(item["code"] == "UNSAFE" for item in report.warnings))

    def test_frontmatter_fails(self) -> None:
        report = self.check("AGENTS.md", "---\nname: demo\n---\n" + CLEAN_AGENTS)
        self.assertTrue(any(item["code"] == "FRONTMATTER" for item in report.errors))

    def test_absolute_path_warns(self) -> None:
        report = self.check("AGENTS.md", CLEAN_AGENTS + "\nRead `C:\\Users\\me\\notes.md`.\n")
        self.assertTrue(any(item["code"] == "ABS_PATH" for item in report.warnings))

    def test_json_output(self) -> None:
        # Use this test file as a readable target; the point is the JSON shape,
        # not the fixture's rule-file quality.
        target = Path(__file__).resolve()
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            check_rules.main(
                [str(target), "--form", "delegated", "--format", "json"]
            )
        payload = json.loads(out.getvalue())
        self.assertEqual(payload[0]["path"], str(target))
        self.assertIsInstance(payload[0]["errors"], list)
        self.assertIsInstance(payload[0]["warnings"], list)


if __name__ == "__main__":
    unittest.main()
