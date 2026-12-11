#!/usr/bin/env python3
"""Run pylint and pyright on changed Python files and report only NEW findings.

The repo has a pre-existing backlog (pylint/pyright warnings in untouched code), so
gating on whole files would bury real problems. This keeps only findings on lines
added or changed relative to the base branch (or HEAD with --wip), which is what a
reviewer or the team's editors (Pylance + pylint) would flag in the diff.

Usage: lint_changed.py [--wip] [--no-types] [--no-pylint]
Exit code 1 if any finding remains. Standard library only.

Pylint is limited to the C/W/E/F message classes: the team's editors do not surface R
(refactor) messages, and ruff already enforces the complexity limits.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE_CANDIDATES = ("origin/dev-layer", "dev-layer", "origin/main", "main")
PYLINT_CLASSES = "CWEF"
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def git(*args: str) -> str:
    """Run a git command in the repo root and return stdout ('' on failure)."""
    proc = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=False
    )
    return proc.stdout if proc.returncode == 0 else ""


def diff_ref(wip: bool) -> str:
    """The commit to diff the working tree against."""
    if wip:
        return "HEAD"
    for cand in BASE_CANDIDATES:
        if git("rev-parse", "--verify", "-q", cand).strip():
            merge_base = git("merge-base", cand, "HEAD").strip()
            if merge_base:
                return merge_base
    return "HEAD"


def changed_files(ref: str) -> list[str]:
    """Changed and untracked .py files (existing on disk)."""
    names = set(git("diff", "--name-only", "--diff-filter=ACMR", ref).split())
    names |= set(git("ls-files", "--others", "--exclude-standard").split())
    return sorted(n for n in names if n.endswith(".py") and (ROOT / n).exists())


def added_lines(ref: str, path: str) -> set[int] | None:
    """Line numbers added/changed vs ref; None means the whole file is new."""
    if not git("ls-files", "--", path).strip():
        return None
    lines: set[int] = set()
    for row in git("diff", "-U0", ref, "--", path).splitlines():
        match = HUNK.match(row)
        if match:
            start = int(match.group(1))
            count = 1 if match.group(2) is None else int(match.group(2))
            lines.update(range(start, start + count))
    return lines


def keep(path: str, line: int, scope: dict[str, set[int] | None]) -> bool:
    """True when a finding falls on a changed line of a changed file."""
    lines = scope.get(path)
    return path in scope and (lines is None or line in lines)


def run_pylint(files: list[str], scope: dict[str, set[int] | None]) -> list[str]:
    """Pylint findings (C/W/E/F) on changed lines."""
    exe = shutil.which("pylint")
    if not exe:
        return ["pylint not found on PATH (activate .venv)"]
    proc = subprocess.run(
        [exe, "--output-format=json", *files],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    try:
        messages = json.loads(proc.stdout or "[]")
    except json.JSONDecodeError:
        return [f"pylint produced unreadable output: {proc.stderr[:200]}"]
    return [
        f"{m['path']}:{m['line']} pylint {m['message-id']} {m['message']}"
        for m in messages
        if m["message-id"][0] in PYLINT_CLASSES and keep(m["path"], m["line"], scope)
    ]


def run_pyright(files: list[str], scope: dict[str, set[int] | None]) -> list[str]:
    """Pyright errors on changed lines (uses `pyright`, else `npx pyright`)."""
    if shutil.which("pyright"):
        cmd = ["pyright"]
    elif shutil.which("npx"):
        cmd = ["npx", "--yes", "pyright"]
    else:
        return ["pyright unavailable (install pyright or Node/npx); type check skipped"]
    proc = subprocess.run(
        [*cmd, "--outputjson", *files], cwd=ROOT, capture_output=True, text=True, check=False
    )
    try:
        report = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return [f"pyright produced unreadable output: {proc.stderr[:200]}"]
    found = []
    for diag in report.get("generalDiagnostics", []):
        if diag.get("severity") != "error":
            continue
        rel = str(Path(diag["file"]).resolve().relative_to(ROOT))
        line = diag["range"]["start"]["line"] + 1
        if keep(rel, line, scope):
            first = diag["message"].splitlines()[0]
            found.append(f"{rel}:{line} pyright {diag.get('rule', '')} {first}")
    return found


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wip", action="store_true", help="only uncommitted/untracked changes")
    parser.add_argument("--no-types", action="store_true", help="skip pyright")
    parser.add_argument("--no-pylint", action="store_true", help="skip pylint")
    args = parser.parse_args()

    ref = diff_ref(args.wip)
    files = changed_files(ref)
    if not files:
        print("no changed .py files")
        return 0
    scope = {f: added_lines(ref, f) for f in files}

    findings: list[str] = []
    if not args.no_pylint:
        findings += run_pylint(files, scope)
    if not args.no_types:
        findings += run_pyright(files, scope)

    for line in sorted(set(findings)):
        print(line)
    print(f"{len(set(findings))} finding(s) on changed lines in {len(files)} file(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
