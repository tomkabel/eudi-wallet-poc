"""Offline metadata controls; never execute the measurement commands in the docs."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check_measurements import DEFAULT_DOCUMENT, validate_measurements

MAIN_HEADER = (
    "| What | Requirement or open item | Baseline | Method | Assumptions "
    "| Confidence | Result |"
)
DEVICE_ROW = (
    "| Device time | Budget | No observed baseline | Planned timer "
    "| Physical device | Unmeasured | PENDING-DEVICE |"
)
SAMPLE = (
    "# Measurements\n\n## The table\n\n"
    f"{MAIN_HEADER}\n"
    "|---|---|---|---|---|---|---|\n"
    f"{DEVICE_ROW}\n\n"
    "## Supplemental estimates\n\n"
    "| phase | mean | Baseline | Method | Assumptions | Confidence |\n"
    "|---|---|---|---|---|---|\n"
    "| capacity | estimate | Recorded host | Arithmetic | Ideal distribution "
    "| [UNVERIFIED] deployment |\n"
)


class MeasurementTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "measurements.md"
        self.committed = DEFAULT_DOCUMENT.read_text(encoding="utf-8")

    def check(self, text):
        self.path.write_text(text, encoding="utf-8")
        return validate_measurements(self.path)

    def assert_rejected(self, text, diagnostic):
        problems = self.check(text)
        self.assertTrue(any(diagnostic in item for item in problems), problems)
        self.assertTrue(all(str(self.path) in item for item in problems), problems)
        return problems

    def cli(self, *args):
        return subprocess.run(  # noqa: S603 -- Fixed checker, local input, no shell.
            [
                sys.executable,
                str(Path(__file__).resolve().with_name("check_measurements.py")),
                *args,
            ],
            cwd=self.path.parent,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_committed_document_passes_without_modification(self):
        before = DEFAULT_DOCUMENT.read_bytes()
        self.assertEqual(validate_measurements(), [])
        self.assertEqual(DEFAULT_DOCUMENT.read_bytes(), before)
        self.assertEqual(self.check(self.committed), [])

    def test_missing_evidence_cells_in_every_committed_table(self):
        lines = self.committed.splitlines()
        headers = [
            i
            for i, line in enumerate(lines)
            if line.startswith(("| What |", "| phase |", "| round |"))
        ]
        self.assertEqual(len(headers), 4)
        for start in headers:
            names = [cell.strip() for cell in lines[start].split("|")[1:-1]]
            for field in ("Baseline", "Method", "Assumptions", "Confidence"):
                with self.subTest(table=start, field=field):
                    changed = lines.copy()
                    cells = changed[start + 2].split("|")
                    cells[names.index(field) + 1] = "   "
                    changed[start + 2] = "|".join(cells)
                    problems = self.assert_rejected(
                        "\n".join(changed), f"missing {field}"
                    )
                    self.assertTrue(
                        any(f":{start + 3}: row 1 " in item for item in problems),
                        problems,
                    )

    def test_removing_each_evidence_column_cannot_bypass_validation(self):
        for header in ("| What |", "| phase |"):
            for field in ("Baseline", "Method", "Assumptions", "Confidence"):
                with self.subTest(table=header, field=field):
                    lines = SAMPLE.splitlines()
                    start = next(
                        i for i, line in enumerate(lines) if line.startswith(header)
                    )
                    column = [cell.strip() for cell in lines[start].split("|")].index(
                        field
                    )
                    for i in range(start, start + 3):
                        cells = lines[i].split("|")
                        cells.pop(column)
                        lines[i] = "|".join(cells)
                    self.assert_rejected(
                        "\n".join(lines), f"missing required column '{field}'"
                    )

    def test_new_row_requires_evidence_even_when_unmeasured(self):
        self.assert_rejected(
            SAMPLE.replace(
                "\n\n## Supplemental",
                "\n| New device | Budget | Unmeasured | | Device | Unmeasured "
                "| PENDING-DEVICE |"
                "\n\n## Supplemental",
            ),
            "row 2 'New device': missing Method",
        )

    def test_main_table_or_heading_cannot_be_removed(self):
        for text, diagnostic in (
            (
                SAMPLE.split("## Supplemental")[0].split("| What")[0],
                "main measurement table",
            ),
            (
                SAMPLE.replace("## The table", "## Renamed"),
                "required '## The table' section",
            ),
            (SAMPLE[SAMPLE.index("## Supplemental") :], "main measurement table"),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.assert_rejected(text, diagnostic)

    def test_main_header_cannot_be_removed_or_renamed(self):
        lines = SAMPLE.splitlines(keepends=True)
        header = next(line for line in lines if line.startswith("| What |"))
        for text in (
            SAMPLE.replace(header, ""),
            SAMPLE.replace(header + lines[5], ""),
            SAMPLE.replace("| Result |", "| Outcome |"),
            SAMPLE.replace("| What |", "| Item |"),
            SAMPLE.replace("| Requirement or open item |", "| Requirement |"),
        ):
            with self.subTest(text=text):
                self.assert_rejected(text, "missing required column")

    def test_malformed_or_missing_delimiters_fail(self):
        separator = "|---|---|---|---|---|---|---|\n"
        for replacement in (
            "",
            "|---|---|\n",
            "|--|---|---|---|---|---|---|\n",
            "broken\n",
        ):
            with self.subTest(replacement=replacement):
                self.assert_rejected(
                    SAMPLE.replace(separator, replacement, 1),
                    "malformed or missing table delimiter",
                )

    def test_short_wide_and_pipeless_rows_fail(self):
        for replacement in (
            "| Device time |",
            DEVICE_ROW + " extra |",
            "Device time without cell separators",
        ):
            with self.subTest(replacement=replacement):
                problems = self.assert_rejected(
                    SAMPLE.replace(DEVICE_ROW, replacement), "malformed row"
                )
                self.assertTrue(any("row 1" in item for item in problems), problems)

    def test_empty_tables_duplicate_and_blank_headers_fail(self):
        for text, diagnostic in (
            (
                "\n".join(
                    line
                    for line in SAMPLE.splitlines()
                    if not line.startswith("| Device time")
                ),
                "no data rows",
            ),
            (SAMPLE.replace("| Result |", "| Baseline |"), "duplicate column names"),
            (SAMPLE.replace("| Result |", "|  |"), "blank header cell"),
            (
                SAMPLE.replace(
                    "## Supplemental",
                    SAMPLE[SAMPLE.index("| What |") : SAMPLE.index("## Supplemental")]
                    + "\n## Supplemental",
                ),
                "exactly one main measurement table",
            ),
            (
                SAMPLE + "\n## The table\n",
                "exactly one required '## The table' section",
            ),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.assert_rejected(text, diagnostic)

    def test_blank_identity_result_and_formatting_only_cells_fail(self):
        for old, new, diagnostic in (
            ("| Device time |", "|  |", "missing What"),
            ("| PENDING-DEVICE |", "|  |", "missing Result"),
            ("| Planned timer |", "| ** ** |", "missing Method"),
            ("| Unmeasured |", "| ` ` |", "missing Confidence"),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.assert_rejected(SAMPLE.replace(old, new, 1), diagnostic)

    def test_new_supplemental_table_also_requires_metadata(self):
        self.assert_rejected(
            SAMPLE + "\n| Cost | Range |\n|---|---|\n| CPU | estimate |\n",
            "missing required column 'Method'",
        )

    def test_ordinary_paragraphs_with_pipes_are_not_tables(self):
        for paragraph in (
            "The field separator is written as `|` in this format.",
            "The separator | appears literally in this sentence.",
            r"An escaped separator \| is also ordinary prose.",
            "The header example is `Baseline | Method | Assumptions | Confidence`.",
            "Examples use `a | b` on one line\nand `c | d` on another line.",
        ):
            with self.subTest(paragraph=paragraph):
                self.assertEqual(self.check(paragraph + "\n\n" + SAMPLE), [])
                self.assertEqual(self.check(SAMPLE + "\n" + paragraph + "\n"), [])
                self.assertEqual(
                    self.check(
                        SAMPLE.replace(
                            "## The table\n\n", f"## The table\n\n{paragraph}\n\n"
                        )
                    ),
                    [],
                )

    def test_prose_with_pipes_cannot_replace_the_required_main_table(self):
        without_main = (
            "# Measurements\n\n## The table\n\n"
            "The field separator is written as `|` in this format.\n\n"
            + SAMPLE[SAMPLE.index("## Supplemental") :]
        )
        self.assert_rejected(without_main, "main measurement table")

    def test_optional_outer_pipes_retain_supplemental_table_validation(self):
        text = "\n".join(
            line[1:-1] if line.startswith("|") else line for line in SAMPLE.splitlines()
        )
        header = " phase | mean | Baseline | Method | Assumptions | Confidence "
        delimiter = "---|---|---|---|---|---"
        row = (
            " capacity | estimate | Recorded host | Arithmetic | Ideal distribution "
            "| [UNVERIFIED] deployment "
        )
        self.assertEqual(self.check(text), [])
        main, heading, supplemental = text.partition("## Supplemental estimates")
        for changed, diagnostic in (
            (
                supplemental.replace("| Arithmetic |", "| |"),
                "row 1 'capacity': missing Method",
            ),
            (
                supplemental.replace(delimiter + "\n", ""),
                "malformed or missing table delimiter",
            ),
            (
                supplemental.replace(delimiter, "broken delimiter"),
                "malformed or missing table delimiter",
            ),
            (supplemental.replace(row, "capacity | estimate"), "malformed row"),
            (
                supplemental.replace(header + "\n", ""),
                "missing required column 'Method'",
            ),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.assert_rejected(main + heading + changed, diagnostic)

    def test_optional_outer_pipes_do_not_hide_tables_without_metadata(self):
        for delimiter in ("--- | ---", "-- | ---", "--- | invalid"):
            with self.subTest(delimiter=delimiter):
                problems = self.assert_rejected(
                    SAMPLE + f"\nCost | Range\n{delimiter}\nCPU | estimate\n",
                    "missing required column 'Method'",
                )
                if delimiter != "--- | ---":
                    self.assertTrue(
                        any(
                            "malformed or missing table delimiter" in p
                            for p in problems
                        ),
                        problems,
                    )

    def test_escaped_pipes_optional_outer_pipes_and_alignment_are_supported(self):
        text = SAMPLE.replace("Device time", r"Device \| time `a\|b`")
        text = text.replace("|---|", "|:---:|")
        text = "\n".join(
            line[1:-1] if line.startswith("|") else line for line in text.splitlines()
        )
        self.assertEqual(self.check(text), [])

    def test_fenced_tables_are_ignored_with_matching_closers(self):
        for marker in ("```", "````", "~~~", "~~~~"):
            for indent in ("", "   "):
                with self.subTest(marker=marker, indent=indent):
                    other = "~~~" if marker.startswith("`") else "```"
                    example = (
                        f"\n{indent}{marker}markdown\n"
                        "## The table\n| Bad | Missing |\n|---|---|\n"
                        "| value | value |\n"
                        f"{other}\n{marker[:2]}\n{marker}not-a-closer\n"
                        f"{indent}{marker}{marker[0]}\n"
                    )
                    self.assertEqual(self.check(example + SAMPLE + example), [])

    def test_main_table_inside_fence_does_not_satisfy_requirement(self):
        self.assert_rejected(
            "```markdown\n" + SAMPLE + "\n```\n", "main measurement table"
        )

    def test_unclosed_fence_fails_even_after_valid_tables(self):
        self.assert_rejected(
            SAMPLE + "\n~~~markdown\nexample\n", "unclosed fenced code block"
        )

    def test_read_failures_are_diagnostics(self):
        self.assertIn(
            "cannot read measurement document", validate_measurements(self.path)[0]
        )
        self.path.write_bytes(b"\xff")
        self.assertIn(
            "cannot read measurement document", validate_measurements(self.path)[0]
        )

    def test_cli_defaults_and_explicit_paths_work_from_another_directory(self):
        self.assertEqual(self.check(SAMPLE), [])
        for args in ((), (str(self.path),)):
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("Measurement evidence metadata OK", result.stdout)

    def test_cli_missing_metadata_reports_file_line_row_and_field(self):
        for field, value in (
            ("Baseline", "No observed baseline"),
            ("Method", "Planned timer"),
            ("Assumptions", "Physical device"),
            ("Confidence", "Unmeasured"),
        ):
            with self.subTest(field=field):
                self.check(SAMPLE.replace(f"| {value} |", "| |", 1))
                result = self.cli(str(self.path))
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(
                    f"{self.path}:7: row 1 'Device time': missing {field}",
                    result.stdout,
                )
                self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_cli_missing_file_exits_nonzero_without_traceback(self):
        result = self.cli(str(self.path))
        self.assertEqual(result.returncode, 1)
        self.assertIn("cannot read measurement document", result.stdout)
        self.assertNotIn("Traceback", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
