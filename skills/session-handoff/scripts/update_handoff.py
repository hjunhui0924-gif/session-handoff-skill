#!/usr/bin/env python3
"""Validate and atomically install a task handoff with bounded retention."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


REQUIRED_HEADINGS = (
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-directory", required=True, type=Path)
    parser.add_argument("--candidate-file", required=True, type=Path)
    parser.add_argument("--retain", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def read_valid_handoff(path: Path) -> str:
    if not path.is_file():
        raise ValueError(f"Candidate file does not exist: {path}")
    text = path.read_text(encoding="utf-8-sig")
    if not re.search(r"(?m)^# Task Handoff:\s+\S", text):
        raise ValueError("Candidate must start with a non-empty '# Task Handoff:' title")
    headings = set(re.findall(r"(?m)^##\s+(.+?)\s*$", text))
    missing = [heading for heading in REQUIRED_HEADINGS if heading not in headings]
    if missing:
        raise ValueError("Candidate is missing required headings: " + ", ".join(missing))
    return text


def digest(text: str) -> str:
    normalized = text.replace("\r\n", "\n").strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def main() -> int:
    args = parse_args()
    if args.retain < 0:
        raise ValueError("--retain must be zero or greater")

    task_dir = args.task_directory.expanduser().resolve()
    candidate = args.candidate_file.expanduser().resolve()
    latest = task_dir / "LATEST.md"
    archive_dir = task_dir / "archive"
    candidate_text = read_valid_handoff(candidate)

    if latest.exists() and digest(latest.read_text(encoding="utf-8-sig")) == digest(candidate_text):
        print(json.dumps({"status": "unchanged", "latest": str(latest)}, ensure_ascii=False))
        return 0

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    archive_path = archive_dir / f"handoff-{stamp}.md" if latest.exists() else None

    if args.dry_run:
        print(json.dumps({
            "status": "dry-run",
            "latest": str(latest),
            "would_archive": str(archive_path) if archive_path else None,
            "retain": args.retain,
        }, ensure_ascii=False))
        return 0

    task_dir.mkdir(parents=True, exist_ok=True)
    archive_dir.mkdir(parents=True, exist_ok=True)

    if archive_path:
        shutil.copy2(latest, archive_path)
        if digest(archive_path.read_text(encoding="utf-8-sig")) != digest(latest.read_text(encoding="utf-8-sig")):
            archive_path.unlink(missing_ok=True)
            raise RuntimeError("Archive verification failed; LATEST.md was not changed")

    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", delete=False, dir=task_dir, prefix="LATEST.", suffix=".tmp"
        ) as handle:
            handle.write(candidate_text.replace("\r\n", "\n"))
            handle.flush()
            os.fsync(handle.fileno())
            temp_path = Path(handle.name)
        os.replace(temp_path, latest)
        temp_path = None
        if digest(latest.read_text(encoding="utf-8-sig")) != digest(candidate_text):
            raise RuntimeError("LATEST.md verification failed after replacement")
    except Exception:
        if temp_path:
            temp_path.unlink(missing_ok=True)
        if archive_path and archive_path.exists():
            shutil.copy2(archive_path, latest)
        raise

    archives = sorted(archive_dir.glob("handoff-*.md"), key=lambda path: path.stat().st_mtime, reverse=True)
    removed = []
    for old_archive in archives[args.retain:]:
        old_archive.unlink()
        removed.append(str(old_archive))

    print(json.dumps({
        "status": "updated",
        "latest": str(latest),
        "archived": str(archive_path) if archive_path else None,
        "removed": removed,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)

