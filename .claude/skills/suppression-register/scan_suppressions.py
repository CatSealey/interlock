#!/usr/bin/env python3
"""Record every lint/type suppression in the repo in one reviewable file.

Scans for inline suppressions (noqa, type: ignore, pyright/pylint/ruff pragmas,
@ts-ignore, eslint-disable) and for central config suppressions (ruff ignore and
per-file-ignores, pylint disable, pyright rule overrides), then writes them to a
markdown register with the stated reason for each.

    python .claude/skills/suppression-register/scan_suppressions.py            # write register
    python .claude/skills/suppression-register/scan_suppressions.py --check    # exit 1 if stale
    python .claude/skills/suppression-register/scan_suppressions.py --print    # stdout only

``--check`` ignores line numbers, so unrelated edits that shift lines do not
make the register stale; adding, removing or re-justifying a suppression does.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTER = ROOT / "docs" / "SUPPRESSIONS.md"
SCAN_DIRS = ("src", "tests", "scripts", "frontend/src", "development")
SKIP_PARTS = {"node_modules", ".venv", "__pycache__", "dist", "build", ".vite"}
PY_ROOT_FILES = ("deploy-app-package.py",)

# marker regex -> tool name. Order matters: first match wins per comment.
INLINE = [
    (re.compile(r"#\s*(?:ruff:\s*)?noqa(?::\s*(?P<rules>[A-Z0-9, ]+))?", re.I), "noqa"),
    (re.compile(r"#\s*type:\s*ignore(?:\[(?P<rules>[^\]]+)\])?"), "type: ignore"),
    (re.compile(r"#\s*pyright:\s*ignore(?:\[(?P<rules>[^\]]+)\])?"), "pyright: ignore"),
    (re.compile(r"#\s*pyright:\s*(?P<rules>basic|strict|standard|off)\b"), "pyright mode"),
    (re.compile(r"#\s*pylint:\s*disable(?:-next)?=(?P<rules>[\w,\- ]+)"), "pylint: disable"),
    (re.compile(r"//\s*@ts-(?P<rules>ignore|expect-error|nocheck)"), "@ts-"),
    (re.compile(r"eslint-disable(?:-next-line|-line)?\s*(?P<rules>[\w@/,\- ]*)"), "eslint-disable"),
]
REASON_SPLIT = re.compile(r"\s(?:-{1,2}|—|:)\s+(?P<why>\S.*)$")


@dataclass(frozen=True)
class Entry:
    """One recorded suppression."""

    where: str  # file path (inline) or config file (central)
    line: int  # 0 for central config
    tool: str
    rules: str
    reason: str

    def key(self) -> tuple[str, str, str, str]:
        """Identity used by --check; deliberately excludes the line number."""
        return (self.where, self.tool, self.rules, self.reason)


def _files() -> list[Path]:
    out: list[Path] = []
    for d in SCAN_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.suffix in {".py", ".ts", ".tsx", ".js", ".jsx"} and not (
                SKIP_PARTS & set(p.parts)
            ):
                out.append(p)
    out.extend(ROOT / f for f in PY_ROOT_FILES if (ROOT / f).exists())
    return sorted(out)


def _clean(rules: str | None) -> str:
    return ", ".join(r.strip() for r in re.split(r"[,\s]+", rules or "") if r.strip()) or "(all)"


def _comment_run(lines: list[str], start: int, step: int, limit: int = 8) -> list[str]:
    """Contiguous plain comment lines from ``start`` walking by ``step``."""
    run: list[str] = []
    j = start
    while 0 <= j < len(lines) and len(run) < limit:
        text = lines[j].strip()
        if step < 0 and (text.startswith("@") or any(rx.search(text) for rx, _ in INLINE)):
            j += step  # walking upwards: step over decorators and other pragmas
            continue
        if text.startswith(("#", "//")) and not any(rx.search(text) for rx, _ in INLINE):
            run.append(text.lstrip("#/ ").strip())
            j += step
        else:
            break
    return run


def _reason(lines: list[str], idx: int, comment: str, standalone: bool) -> str:
    """Best-effort reason: text on the pragma line, else the adjacent comment block."""
    m = REASON_SPLIT.search(comment)
    if m:
        return m.group("why").strip()
    tail = comment.split("#")
    if len(tail) > 2 and tail[-1].strip() and not re.match(
        r"\s*(noqa|type:|pyright:|pylint:)", tail[-1]
    ):
        return tail[-1].strip()
    if standalone and "disable-next" not in comment:  # file-level pragma: explained below or above
        run = _comment_run(lines, idx + 1, 1) or list(reversed(_comment_run(lines, idx - 1, -1)))
    else:  # trailing pragma: explanation above, or on the next line inside the block
        run = list(reversed(_comment_run(lines, idx - 1, -1))) or _comment_run(lines, idx + 1, 1, 2)
    return " ".join(run)


def scan_inline() -> list[Entry]:
    """Find inline suppression comments in source files."""
    found: list[Entry] = []
    for path in _files():
        rel = path.relative_to(ROOT).as_posix()
        lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
        for i, line in enumerate(lines):
            for rx, tool in INLINE:
                m = rx.search(line)
                if not m:
                    continue
                comment = line[m.start():]
                standalone = line.strip().startswith(("#", "//"))
                found.append(
                    Entry(rel, i + 1, tool, _clean(m.groupdict().get("rules")),
                          _reason(lines, i, comment, standalone))
                )
                break
    return found


def _toml_comments(path: Path) -> dict[str, str]:
    """Map a quoted TOML string value to the comment lines directly above it."""
    reasons: dict[str, str] = {}
    pending: list[str] = []
    for raw in path.read_text(encoding="utf-8").split("\n"):
        s = raw.strip()
        if s.startswith("#"):
            pending.append(s.lstrip("# ").strip())
            continue
        m = re.match(r'"([^"]+)"\s*(?:=.*|,?\s*(?:#\s*(.*))?)$', s)
        if m:
            why = " ".join(pending) or (m.group(2) or "")
            reasons[m.group(1)] = why.strip()
        if s:
            pending = [] if not m else []
    return reasons


def scan_config() -> list[Entry]:
    """Find suppressions declared centrally in pyproject.toml / pyrightconfig.json."""
    out: list[Entry] = []
    pp = ROOT / "pyproject.toml"
    if pp.exists():
        data = tomllib.loads(pp.read_text(encoding="utf-8"))
        why = _toml_comments(pp)
        ruff = data.get("tool", {}).get("ruff", {}).get("lint", {})
        for rule in ruff.get("ignore", []):
            out.append(Entry("pyproject.toml", 0, "ruff ignore (global)", rule, why.get(rule, "")))
        for pattern, rules in ruff.get("per-file-ignores", {}).items():
            for rule in rules:
                out.append(Entry("pyproject.toml", 0, f"ruff per-file-ignore {pattern}", rule,
                                 why.get(pattern, "")))
        pl = data.get("tool", {}).get("pylint", {}).get("messages control", {})
        for rule in pl.get("disable", []):
            out.append(Entry("pyproject.toml", 0, "pylint disable (global)", rule,
                             why.get(rule, "")))
    pr = ROOT / "pyrightconfig.json"
    if pr.exists():
        for key, val in json.loads(pr.read_text(encoding="utf-8")).items():
            if key.startswith("report") and val in ("none", "warning", "information", False):
                out.append(Entry("pyrightconfig.json", 0, "pyright rule override", key,
                                 f"set to {val!r}"))
            if key == "typeCheckingMode" and val != "standard":
                out.append(Entry("pyrightconfig.json", 0, "pyright mode", str(val), ""))
            if key == "enableTypeIgnoreComments" and val is True:
                out.append(Entry("pyrightconfig.json", 0, "pyright type-ignore comments", "on", ""))
    return out


def _family(tool: str) -> str:
    """Group tool labels for the summary table."""
    if tool.startswith("pylint"):
        return "pylint"
    if tool.startswith("ruff") or tool == "noqa":
        return "ruff"
    if tool.startswith("pyright") or tool == "type: ignore":
        return "pyright"
    return tool


def render(entries: list[Entry]) -> str:
    """Render the register as markdown."""
    inline = [e for e in entries if e.line]
    central = [e for e in entries if not e.line]
    missing = [e for e in entries if not e.reason]
    by_tool = Counter(_family(e.tool) for e in entries)
    out = [
        "# Lint and type-check suppressions register",
        "",
        "<!-- Generated by .claude/skills/suppression-register/scan_suppressions.py. -->",
        "<!-- Do not edit by hand: change the code or config, then regenerate. -->",
        "",
        "Every place the repo silences ruff, pylint, pyright, TypeScript or ESLint. A suppression",
        "is a decision to live with a known problem, so each one needs a reason that explains why",
        "fixing it is wrong here, not just that it was inconvenient.",
        "",
        f"- Total: **{len(entries)}** ({len(inline)} inline, {len(central)} central config)",
        f"- Without a stated reason: **{len(missing)}**",
        "- Regenerate: `python .claude/skills/suppression-register/scan_suppressions.py`",
        "- Verify up to date: `... scan_suppressions.py --check`",
        "",
        "## Summary by tool",
        "",
        "| Tool | Count |",
        "|---|---|",
    ]
    out += [f"| {t} | {n} |" for t, n in sorted(by_tool.items())]
    head = ["| Where | Tool | Rule | Reason |", "|---|---|---|---|"]
    out += ["", "## Central configuration", "", *head]
    out += [f"| {e.where} | {e.tool} | `{e.rules}` | {e.reason or '**none stated**'} |"
            for e in sorted(central, key=lambda e: (e.where, e.tool, e.rules))]
    out += ["", "## Inline", "", "| Location | Tool | Rule | Reason |", "|---|---|---|---|"]
    out += [f"| `{e.where}:{e.line}` | {e.tool} | `{e.rules}` | {e.reason or '**none stated**'} |"
            for e in sorted(inline, key=lambda e: (e.where, e.line))]
    if missing:
        out += ["", "## Missing a reason", "",
                "Add a one-line justification next to each, or fix the underlying issue:", ""]
        out += [f"- `{e.where}{':' + str(e.line) if e.line else ''}` {e.tool} `{e.rules}`"
                for e in missing]
    return "\n".join(out).replace("|  |", "| |") + "\n"


def _keys(text_entries: list[Entry]) -> Counter:
    return Counter(e.key() for e in text_entries)


def _parse_register(text: str) -> Counter:
    """Rebuild comparable keys from an existing register (line numbers dropped)."""
    keys: Counter = Counter()
    for row in text.split("\n"):
        if not row.startswith("| ") or row.startswith(("| Tool", "| Where", "| Location", "|---")):
            continue
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) != 4:
            continue
        where, tool, rule, reason = cells
        where = re.sub(r":\d+$", "", where.strip("`"))
        reason = "" if reason == "**none stated**" else reason
        keys[(where, tool, rule.strip("`"), reason)] += 1
    return keys


def main() -> int:
    """Entry point: write, check or print the register."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if the register is stale")
    ap.add_argument("--print", action="store_true", dest="stdout", help="print, do not write")
    ap.add_argument("--output", default=str(REGISTER), help="register path")
    args = ap.parse_args()

    entries = scan_inline() + scan_config()
    text = render(entries)
    target = Path(args.output)

    if args.stdout:
        sys.stdout.write(text)
        return 0
    if args.check:
        if not target.exists():
            print(f"{target} does not exist; run the scanner without --check.")
            return 1
        have, want = _parse_register(target.read_text(encoding="utf-8")), _parse_register(text)
        if have == want:
            print(f"Suppression register is up to date ({sum(want.values())} entries).")
            return 0
        for k in (want - have):
            print(f"  new/changed, not in register: {k}")
        for k in (have - want):
            print(f"  in register but gone/changed: {k}")
        print("Register is stale: regenerate it and review the diff.")
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    missing = sum(1 for e in entries if not e.reason)
    print(
        f"Wrote {target.relative_to(ROOT)}: {len(entries)} suppressions, "
        f"{missing} without a reason."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
