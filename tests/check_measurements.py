#!/usr/bin/env python3
"""Check Markdown measurement tables for explicit evidence metadata (stdlib only).

Tables use one line per row and are separated from prose by blank lines or
headings. Outer pipes are optional; literal pipes in cells must be escaped.
Table candidates have a leading pipe, an evidence header or a delimiter row;
ordinary paragraphs containing inline pipes are ignored.
Fenced code is ignored. This checks structure/presence, not evidence quality or
the coverage of figures in prose.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

DEFAULT_DOCUMENT = Path(__file__).resolve().parents[1] / "docs/MEASUREMENTS.md"
EVIDENCE_COLUMNS = ("Baseline", "Method", "Assumptions", "Confidence")
MAIN_COLUMNS = ("What", "Requirement or open item", "Result")
HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
DELIMITER = re.compile(r":?-{3,}:?")
DELIMITER_CANDIDATE = re.compile(r":?-+:?")


def _split_row(line: str) -> list[str] | None:
    """Split unescaped pipes, including those inside inline code (Markdown rules)."""
    cells = []
    start = 0
    escaped = False
    for index, char in enumerate(line):
        if char == "|" and not escaped:
            cells.append(line[start:index].strip())
            start = index + 1
        escaped = char == "\\" and not escaped
    if not cells:
        return None
    cells.append(line[start:].strip())
    if not cells[0]:
        cells.pop(0)
    if cells and not cells[-1]:
        cells.pop()
    return cells


def _is_table_start(lines: list[str], index: int) -> bool:
    """Recognize tables without requiring that their structure is already valid."""
    cells = _split_row(lines[index])
    if cells is None:
        return False
    if lines[index].lstrip().startswith("|"):
        return True
    names = {cell.casefold() for cell in cells}
    if all(column.casefold() in names for column in EVIDENCE_COLUMNS):
        return True
    # Short or partly broken delimiters still identify malformed tables, as do
    # orphan delimiters after header removal. Validation reports the defects.
    following = _split_row(lines[index + 1]) if index + 1 < len(lines) else None
    return any(
        DELIMITER_CANDIDATE.fullmatch(cell) for cell in cells + (following or [])
    )


def _unfenced(lines: list[str]) -> tuple[list[str], int | None]:
    """Mask code without changing line numbers; return any unclosed fence line."""
    visible = []
    marker = ""
    opening = None
    for number, line in enumerate(lines, 1):
        match = FENCE.match(line)
        if marker:
            visible.append("")
            if (
                match
                and match[1][0] == marker[0]
                and len(match[1]) >= len(marker)
                and not match[2].strip()
            ):
                marker = ""
                opening = None
        elif match and not (match[1][0] == "`" and "`" in match[2]):
            marker = match[1]
            opening = number
            visible.append("")
        else:
            visible.append(line)
    return visible, opening


def _check_table(path: Path, rows: list[tuple[int, str]], main: bool) -> list[str]:
    problems = []
    header = _split_row(rows[0][1]) or []
    names = [cell.casefold() for cell in header]
    location = f"{path}:{rows[0][0]}: table {header[0] if header else '<empty>'!r}"
    if not header or any(not name for name in names):
        problems.append(f"{location}: blank header cell")
    if len(names) != len(set(names)):
        problems.append(f"{location}: duplicate column names")
    for column in EVIDENCE_COLUMNS + (MAIN_COLUMNS if main else ()):
        if column.casefold() not in names:
            problems.append(f"{location}: missing required column {column!r}")

    delimiter = _split_row(rows[1][1]) if len(rows) > 1 else None
    if (
        delimiter is None
        or len(delimiter) != len(header)
        or any(not DELIMITER.fullmatch(cell) for cell in delimiter)
    ):
        number = rows[1][0] if len(rows) > 1 else rows[0][0]
        problems.append(
            f"{path}:{number}: malformed or missing table delimiter; "
            f"expected {len(header)} cells of --- (optional colon alignment)"
        )
    if len(rows) < 3:
        problems.append(f"{location}: measurement table has no data rows")
    for row_number, (line, text) in enumerate(rows[2:], 1):
        cells = _split_row(text)
        label = cells[0] if cells else text.strip()
        row_location = f"{path}:{line}: row {row_number} {label!r}"
        if cells is None or len(cells) != len(header):
            actual = len(cells) if cells is not None else 0
            problems.append(
                f"{row_location}: malformed row; expected {len(header)} cells, "
                f"found {actual}"
            )
            continue
        for column, cell in zip(header, cells, strict=True):
            if not cell.strip(" \t`*_"):
                problems.append(
                    f"{row_location}: missing {column}; supply evidence metadata "
                    "or an explicit unmeasured/[UNVERIFIED] description"
                )
    return problems


def validate_measurements(document: Path = DEFAULT_DOCUMENT) -> list[str]:
    """Return actionable diagnostics; an empty list means all table checks pass."""
    path = Path(document)
    try:
        lines, unclosed = _unfenced(path.read_text(encoding="utf-8").splitlines())
    except (OSError, UnicodeError) as exc:
        return [f"{path}: cannot read measurement document: {exc}"]

    problems = []
    if unclosed is not None:
        problems.append(f"{path}:{unclosed}: unclosed fenced code block")
    main_headings = []
    main_tables = 0
    in_main = False
    index = 0
    while index < len(lines):
        line = lines[index]
        heading = HEADING.match(line)
        if heading:
            if len(heading[1]) <= 2:
                in_main = heading[1] == "##" and heading[2] == "The table"
                if in_main:
                    main_headings.append(index + 1)
            index += 1
            continue
        if not _is_table_start(lines, index):
            index += 1
            continue

        rows = []
        while index < len(lines) and lines[index].strip():
            if HEADING.match(lines[index]):
                break
            rows.append((index + 1, lines[index]))
            index += 1
        if in_main:
            main_tables += 1
        problems.extend(_check_table(path, rows, in_main))

    if len(main_headings) != 1:
        problems.append(
            f"{path}:1: expected exactly one required '## The table' section; "
            f"found {len(main_headings)}"
        )
    if main_tables != 1:
        number = main_headings[0] if main_headings else 1
        problems.append(
            f"{path}:{number}: expected exactly one main measurement table "
            f"under '## The table'; found {main_tables}"
        )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", nargs="?", type=Path, default=DEFAULT_DOCUMENT)
    args = parser.parse_args()
    problems = validate_measurements(args.document)
    for problem in problems:
        print("ERROR:", problem)
    if not problems:
        print("Measurement evidence metadata OK: all table rows have required fields")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
