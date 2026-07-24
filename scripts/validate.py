#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "session-handoff"
REQUIRED = (
    SKILL / "SKILL.md",
    SKILL / "assets" / "handoff-template.md",
    SKILL / "scripts" / "update_handoff.py",
    SKILL / "scripts" / "update_handoff.ps1",
    SKILL / "evals" / "evals.json",
    SKILL / "tests" / "test_update_handoff.py",
    ROOT / "README.md",
    ROOT / "LICENSE",
    ROOT / "VERSION",
    ROOT / "CHANGELOG.md",
)


def fail(message: str) -> None:
    raise SystemExit(f"validation failed: {message}")


for path in REQUIRED:
    if not path.is_file():
        fail(f"missing required file: {path.relative_to(ROOT)}")

skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
frontmatter = re.match(r"\A---\s*\n(.*?)\n---\s*\n", skill_text, re.DOTALL)
if not frontmatter:
    fail("SKILL.md has no valid YAML frontmatter block")
metadata = frontmatter.group(1)
if not re.search(r"(?m)^name:\s*session-handoff\s*$", metadata):
    fail("SKILL.md name must be session-handoff")
if not re.search(r"(?m)^description:\s*\S", metadata):
    fail("SKILL.md description is missing")

version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    fail(f"invalid VERSION: {version!r}")
if f"## [{version}]" not in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
    fail("CHANGELOG.md does not contain the current version")

evals = json.loads((SKILL / "evals" / "evals.json").read_text(encoding="utf-8"))
if evals.get("skill_name") != "session-handoff":
    fail("evals.json skill_name does not match")
if len(evals.get("evals", [])) < 3:
    fail("evals.json must contain at least three scenarios")

for python_file in (SKILL / "scripts" / "update_handoff.py", SKILL / "tests" / "test_update_handoff.py"):
    compile(python_file.read_text(encoding="utf-8"), str(python_file), "exec")

result = subprocess.run(
    [sys.executable, "-m", "unittest", "discover", "-s", str(SKILL / "tests"), "-v"],
    cwd=ROOT,
    check=False,
)
if result.returncode != 0:
    fail("unit tests failed")

print(f"validation passed: session-handoff {version}")

