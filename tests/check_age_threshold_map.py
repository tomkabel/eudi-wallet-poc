#!/usr/bin/env python3
"""Validate the offline statutory age map and non-test source literal coverage."""

from __future__ import annotations

import argparse
import codecs
import os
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
# Content signatures, not filename extensions. Unknown binary data is an error.
BINARY_SIGNATURES = (
    b"\x89PNG\r\n\x1a\n",
    b"\xff\xd8\xff",
    b"GIF87a",
    b"GIF89a",
    b"\x00\x00\x01\x00",
    b"\x00\x00\x02\x00",  # ICO/CUR
    b"OTTO",
    b"wOFF",
    b"wOF2",
    b"\x00\x01\x00\x00",  # fonts
    b"%PDF-",
    b"PK\x03\x04",
    b"PK\x05\x06",
    b"PK\x07\x08",
    b"\x1f\x8b",
    b"BZh",
    b"\xfd7zXZ\x00",
    b"7z\xbc\xaf\x27\x1c",
    b"Rar!\x1a\x07",
    b"\x7fELF",
    b"\x00asm",
)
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
        return set(), [
            *problems,
            "map: expected exactly one threshold table with the documented columns",
        ]
    start = headers[0] + 1
    if (
        start >= len(lines)
        or len(cells(lines[start])) != len(COLUMNS)
        or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells(lines[start]))
    ):
        return set(), [*problems, "map: missing/malformed table separator"]

    thresholds: set[str] = set()
    for index in range(start + 1, len(lines)):
        line = lines[index].strip()
        if not line.startswith("|"):
            break
        values = cells(line)
        if not line.endswith("|") or len(values) != len(COLUMNS):
            problems.append(f"map line {index + 1}: expected {len(COLUMNS)} cells")
            continue
        row = dict(zip(COLUMNS, values, strict=False))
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
                f"{prefix}: evidence must start with [UNVERIFIED] or [VERIFIED], "
                "without conflicting states"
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


def is_binary_format(data: bytes) -> bool:
    """Recognize binary containers by header only; never inspect their contents."""
    if data.startswith(BINARY_SIGNATURES) or (
        data.startswith(b"RIFF") and data[8:12] in (b"WEBP", b"WAVE", b"AVI ")
    ):
        return True
    # A long-form DER SEQUENCE has an explicit container length. This recognizes
    # the binary asset format without loading or interpreting anything inside it.
    if len(data) >= 3 and data[0] == 0x30 and 0x81 <= data[1] <= 0x84:
        header_size = 2 + (data[1] & 0x7F)
        if len(data) >= header_size:
            size = int.from_bytes(data[2:header_size], "big")
            return size >= 128 and header_size + size == len(data)
    return False


def decode_text(data: bytes) -> str | None:
    """Decode Unicode text, return None for recognized binary format headers.

    A BOM is authoritative. Without one, UTF-8 is the default; NUL-interleaved
    UTF-16/32 is accepted only when it decodes to printable text/whitespace with
    ASCII content. Prefer the candidate with the most ASCII characters so the
    wrong byte order does not turn ASCII source into unrelated Unicode text.
    Unknown binary data and unsupported/malformed encodings are errors.
    """
    for bom, encoding in (
        (codecs.BOM_UTF32_LE, "utf-32"),
        (codecs.BOM_UTF32_BE, "utf-32"),
        (codecs.BOM_UTF16_LE, "utf-16"),
        (codecs.BOM_UTF16_BE, "utf-16"),
        (codecs.BOM_UTF8, "utf-8-sig"),
    ):
        if data.startswith(bom):
            text = data.decode(encoding)
            if "\x00" in text:
                raise ValueError("NUL character in Unicode text")
            return text
    try:
        utf8 = data.decode("utf-8")
    except UnicodeError:
        utf8 = None
    # Text takes precedence over short magic strings such as "wOFF" or "GIF89a".
    if utf8 is not None and all(char.isprintable() or char.isspace() for char in utf8):
        return utf8
    if is_binary_format(data):
        return None

    candidates: list[tuple[int, str]] = []
    if b"\x00" in data:
        for encoding in ("utf-32-le", "utf-32-be", "utf-16-le", "utf-16-be"):
            try:
                text = data.decode(encoding)
            except UnicodeError:
                continue
            if all(char.isprintable() or char.isspace() for char in text):
                ascii_count = sum(char.isascii() for char in text)
                if ascii_count:
                    candidates.append((ascii_count, text))
    if candidates:
        return max(candidates, key=lambda candidate: candidate[0])[1]
    if utf8 is not None and "\x00" not in utf8:
        return utf8
    raise ValueError(
        "unrecognized binary data or malformed text; expected UTF-8 or UTF-16/32 "
        "(use a BOM for UTF-16/32)"
    )


def validate_age_threshold_map(
    root: Path, map_path: Path = MAP_PATH, *, binary_files: list[Path] | None = None
) -> list[str]:
    """Check text without executing code; optionally report excluded binary paths."""
    path = root / map_path
    try:
        map_text = decode_text(path.read_bytes())
        if map_text is None:
            raise ValueError("expected a text map, found a binary format header")
        thresholds, problems = read_map(map_text)
    except (OSError, ValueError) as exc:
        return [f"map {path}: cannot read: {exc}"]

    def walk_error(error: OSError) -> None:
        problems.append(f"source directory {error.filename}: cannot read: {error}")

    for tree in SOURCE_TREES:
        directory = root / tree
        if not directory.is_dir():
            problems.append(f"source tree {tree}: missing directory under {root}")
            continue
        for parent, directories, names in os.walk(directory, onerror=walk_error):
            directories.sort()
            for name in sorted(names):
                source = Path(parent) / name
                relative = source.relative_to(root)
                if not source.is_file() or is_test_file(relative):
                    continue
                try:
                    content = decode_text(source.read_bytes())
                except (OSError, ValueError) as exc:
                    problems.append(f"source {relative}: cannot read: {exc}")
                    continue
                if content is None:
                    if binary_files is not None:
                        binary_files.append(relative)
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
    binary_files: list[Path] = []
    problems = validate_age_threshold_map(
        args.root.resolve(), args.map, binary_files=binary_files
    )
    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)
    if not problems:
        print(
            "Age-threshold map OK: version, rows, evidence dates and "
            "non-test literal coverage; "
            f"{len(binary_files)} binary files excluded"
        )
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
