#!/usr/bin/env python3
"""Validate the offline statutory age map and non-test source literal coverage."""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

MAP_PATH = Path("docs/age-thresholds.md")
REQUIRED_THRESHOLDS = {"13", "16", "18", "21", "63"}
COLUMNS = (
    "Threshold",
    "Legal citation",
    "Mapped duty",
    "Anonymous discharge",
    "Status",
    "Predicate relationship",
    "Evidence",
    "Verification date",
)
STATUSES = {"mapped", "identification-only", "unsupported"}
GO_SOURCE_TREE = Path("verifier/go")
SOURCE_TREES = (GO_SOURCE_TREE, Path("app/src/main"))
SOURCE_SUFFIXES = {
    ".go",
    ".kt",
    ".kts",
    ".java",
    ".xml",
    ".json",
    ".js",
    ".ts",
    ".c",
    ".cc",
    ".cpp",
    ".h",
    ".hpp",
    ".py",
}
LITERAL = re.compile(r"(?<![A-Za-z0-9_])age_over_([0-9]{2})(?![A-Za-z0-9_])")


def has_value(value: str) -> bool:
    return value.strip(" `*_").lower() not in {
        "",
        "-",
        "—",
        "n/a",
        "none",
        "tbd",
        "[unverified]",
    }


def cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def read_map(text: str) -> tuple[set[str], list[str]]:
    """Read the single authoritative table; return thresholds and diagnostics."""
    problems: list[str] = []
    declarations = re.findall(r"^[ \t]*map_version\b[^\n]*", text, re.MULTILINE)
    if len(declarations) != 1 or not re.fullmatch(
        r"map_version: [1-9][0-9]*", declarations[0].strip() if declarations else ""
    ):
        problems.append(
            "map_version: expected exactly one positive integer declaration"
        )

    lines = text.splitlines()
    headers = [i for i, line in enumerate(lines) if tuple(cells(line)) == COLUMNS]
    if len(headers) != 1:
        return set(), problems + [
            "map: expected exactly one threshold table with the documented columns"
        ]
    start = headers[0] + 1
    if (
        start >= len(lines)
        or len(cells(lines[start])) != len(COLUMNS)
        or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells(lines[start]))
    ):
        return set(), problems + ["map: missing/malformed table separator"]

    thresholds: set[str] = set()
    for index in range(start + 1, len(lines)):
        line = lines[index].strip()
        if not line.startswith("|"):
            break
        values = cells(line)
        if not line.endswith("|") or len(values) != len(COLUMNS):
            problems.append(f"map line {index + 1}: expected {len(COLUMNS)} cells")
            continue
        row = dict(zip(COLUMNS, values))
        threshold = row["Threshold"]
        prefix = f"map line {index + 1} (threshold {threshold or '?'})"
        if not re.fullmatch(r"[0-9]{2}", threshold):
            problems.append(f"{prefix}: threshold must be two decimal digits")
        elif threshold in thresholds:
            problems.append(f"{prefix}: duplicate threshold")
        else:
            thresholds.add(threshold)
        for column in ("Legal citation", "Mapped duty", "Predicate relationship"):
            if not has_value(row[column]):
                problems.append(f"{prefix}: missing {column.lower()}")
        if row["Status"] not in STATUSES:
            problems.append(f"{prefix}: missing/invalid status {row['Status']!r}")
        if row["Anonymous discharge"] not in {"yes", "no"}:
            problems.append(f"{prefix}: anonymous discharge must be yes or no")
        evidence = row["Evidence"]
        unverified = evidence.startswith("[UNVERIFIED]")
        verified = evidence.startswith("[VERIFIED]")
        if not (unverified or verified) or (
            "[VERIFIED]" in evidence and "[UNVERIFIED]" in evidence
        ):
            problems.append(
                f"{prefix}: evidence must start with [UNVERIFIED] or [VERIFIED], without conflicting states"
            )
        verification_date = row["Verification date"]
        if verified and not has_value(verification_date):
            problems.append(f"{prefix}: verified claim requires a verification date")
        elif has_value(verification_date):
            try:
                if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", verification_date):
                    raise ValueError("expected YYYY-MM-DD")
                date.fromisoformat(verification_date)
            except ValueError:
                problems.append(
                    f"{prefix}: invalid verification date; expected real YYYY-MM-DD"
                )
    for threshold in sorted(REQUIRED_THRESHOLDS - thresholds):
        problems.append(f"map: missing required threshold {threshold}")
    return thresholds, problems


def is_test_file(relative: Path) -> bool:
    """Only Go's test suffix and fixture directories exclude scanned files.

    Android test source sets are outside app/src/main, so names beneath main
    must never be used to infer that a production input is a test.
    """
    if not relative.is_relative_to(GO_SOURCE_TREE):
        return False
    go_relative = relative.relative_to(GO_SOURCE_TREE)
    return relative.name.endswith("_test.go") or "testdata" in go_relative.parts[:-1]


def validate_age_threshold_map(root: Path, map_path: Path = MAP_PATH) -> list[str]:
    """Check local text only; do not import or execute wallet/verifier code."""
    path = root / map_path
    try:
        thresholds, problems = read_map(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        return [f"map {path}: cannot read: {exc}"]
    for tree in SOURCE_TREES:
        directory = root / tree
        if not directory.is_dir():
            problems.append(f"source tree {tree}: missing directory under {root}")
            continue
        for source in sorted(directory.rglob("*")):
            relative = source.relative_to(root)
            if (
                not source.is_file()
                or source.suffix not in SOURCE_SUFFIXES
                or is_test_file(relative)
            ):
                continue
            try:
                content = source.read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                problems.append(f"source {relative}: cannot read: {exc}")
                continue
            for number, line in enumerate(content.splitlines(), start=1):
                for threshold in sorted(set(LITERAL.findall(line)) - thresholds):
                    problems.append(
                        f"{relative}:{number}: age_over_{threshold} has no map row"
                    )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root (default: this script's repository)",
    )
    parser.add_argument(
        "--map",
        type=Path,
        default=MAP_PATH,
        help="map path, absolute or relative to --root",
    )
    args = parser.parse_args()
    problems = validate_age_threshold_map(args.root.resolve(), args.map)
    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)
    if not problems:
        print(
            "Age-threshold map OK: version, rows, evidence dates and non-test literal coverage"
        )
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
