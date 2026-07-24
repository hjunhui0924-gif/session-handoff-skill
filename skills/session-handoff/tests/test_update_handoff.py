from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "update_handoff.py"
HEADINGS = (
    "Goal And Acceptance Criteria",
    "Current Status",
    "Completed Work",
    "Blockers",
    "Unknowns",
    "Decisions Awaiting User",
    "Next Steps",
    "Decisions And Constraints",
    "Pitfalls",
    "Workspace State",
    "Verification",
    "Key Artifacts",
    "Resume Instruction",
)


def handoff(version: int, extra: str = "") -> str:
    sections = "\n\n".join(f"## {heading}\n\nVersion {version}." for heading in HEADINGS)
    return f"# Task Handoff: Test Task\n\n{sections}\n\n{extra}\n"


class UpdateHandoffTests(unittest.TestCase):
    def run_update(self, task_dir: Path, candidate: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--task-directory",
                str(task_dir),
                "--candidate-file",
                str(candidate),
            ],
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=False,
        )

    def test_four_updates_keep_two_archives(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            task_dir = root / "task"
            candidate = root / "candidate.md"
            for version in range(1, 5):
                candidate.write_text(handoff(version), encoding="utf-8")
                result = self.run_update(task_dir, candidate)
                self.assertEqual(result.returncode, 0, result.stderr)

            self.assertIn("Version 4.", (task_dir / "LATEST.md").read_text(encoding="utf-8"))
            archives = list((task_dir / "archive").glob("handoff-*.md"))
            self.assertEqual(len(archives), 2)
            archived_text = {path.read_text(encoding="utf-8") for path in archives}
            self.assertTrue(any("Version 2." in text for text in archived_text))
            self.assertTrue(any("Version 3." in text for text in archived_text))

    def test_unchanged_candidate_creates_no_archive(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            task_dir = root / "task"
            candidate = root / "candidate.md"
            candidate.write_text(handoff(1), encoding="utf-8")
            self.assertEqual(self.run_update(task_dir, candidate).returncode, 0)
            result = self.run_update(task_dir, candidate)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "unchanged")
            self.assertEqual(list((task_dir / "archive").glob("handoff-*.md")), [])

    def test_invalid_candidate_preserves_latest(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            task_dir = root / "task"
            candidate = root / "candidate.md"
            candidate.write_text(handoff(1), encoding="utf-8")
            self.assertEqual(self.run_update(task_dir, candidate).returncode, 0)
            original = (task_dir / "LATEST.md").read_text(encoding="utf-8")

            candidate.write_text("# Task Handoff: Broken\n\n## Current Status\n\nIncomplete.\n", encoding="utf-8")
            result = self.run_update(task_dir, candidate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((task_dir / "LATEST.md").read_text(encoding="utf-8"), original)
            self.assertEqual(list((task_dir / "archive").glob("handoff-*.md")), [])

    def test_large_candidate_is_not_truncated(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            task_dir = root / "task"
            candidate = root / "candidate.md"
            marker = "important-context-" * 100_000
            content = handoff(1, marker)
            candidate.write_text(content, encoding="utf-8")
            result = self.run_update(task_dir, candidate)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((task_dir / "LATEST.md").read_text(encoding="utf-8"), content)


if __name__ == "__main__":
    unittest.main()
