"""Behavior checks using independent fixtures and isolated copies of the real map."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_age_threshold_map as checker

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tests/check_age_threshold_map.py"
REAL_MAP = ROOT / "docs/age-thresholds.md"
# Synthetic legal labels below are test data, not claims about any real law.
FIXTURE = (
    "# Synthetic map\n"
    "map_version: 1\n"
    "\n"
    "| Threshold | Legal citation | Mapped duty | Anonymous discharge | Status | "
    "Predicate relationship | Evidence | Verification date |\n"
    "|---|---|---|---|---|---|---|---|\n"
    "| 13 | Fixture law § 13 | Consent | no | unsupported | Outside set | "
    "[UNVERIFIED] synthetic source | — |\n"
    "| 16 | Fixture law § 16 | Unresolved limit | no | unsupported | "
    "Optional name only | [UNVERIFIED] synthetic source | — |\n"
    "| 18 | Fixture law § 18 | Establish age | no | mapped | age_over_18 | "
    "[UNVERIFIED] synthetic source | — |\n"
    "| 21 | Fixture law § 21 | Identify entrant | no | identification-only | "
    "age_over_21 | [UNVERIFIED] synthetic source | — |\n"
    "| 63 | Fixture note § 63 | Unresolved schedule | no | unsupported | "
    "age_over_63 | [UNVERIFIED] synthetic source | — |\n"
)


class AgeThresholdMapTests(unittest.TestCase):
    def setUp(self):
        # Keep all temporary trees within this worktree and the enclosing batch scope.
        temporary = tempfile.TemporaryDirectory(prefix="age-map-", dir=ROOT / "tests")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.map = self.write("docs/age-thresholds.md", FIXTURE)
        (self.root / "verifier/go").mkdir(parents=True)
        (self.root / "app/src/main").mkdir(parents=True)

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def edit_cell(self, threshold, column, value):
        lines = self.map.read_text(encoding="utf-8").splitlines()
        matches = [
            i for i, line in enumerate(lines) if line.startswith(f"| {threshold} |")
        ]
        self.assertEqual(len(matches), 1)
        index = matches[0]
        row = [cell.strip() for cell in lines[index].strip("|").split("|")]
        row[column] = value
        lines[index] = "| " + " | ".join(row) + " |"
        self.map.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def cli(self, *arguments):
        return subprocess.run(  # noqa: S603 - fixed repository script with this interpreter
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root), *arguments],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=False,
        )

    def rejects(self, message):
        problems = checker.validate_age_threshold_map(self.root)
        self.assertTrue(any(message in problem for problem in problems), problems)

    def test_independent_fixture_passes_without_writes(self):
        self.write("verifier/go/example.go", 'var claim = "age_over_18"\n')
        self.write("app/src/main/Example.kt", 'val claim = "age_over_21"\n')
        self.write("app/src/main/assets/claim", '"age_over_18"\n')
        self.write("app/src/main/assets/wide.txt", "").write_bytes(
            '"age_over_18"\n'.encode("utf-16")
        )
        self.write("app/src/main/assets/icon.png", "").write_bytes(
            b"\x89PNG\r\n\x1a\n\x00binary asset"
        )

        def snapshot():
            return {
                path.relative_to(self.root): (
                    path.read_bytes(),
                    path.stat().st_mtime_ns,
                )
                for path in self.root.rglob("*")
                if path.is_file()
            }

        before = snapshot()
        self.assertEqual(checker.validate_age_threshold_map(self.root), [])
        self.assertEqual(snapshot(), before)

    def test_current_repository_map_passes(self):
        self.assertEqual(checker.validate_age_threshold_map(ROOT), [])

    def test_published_map_keeps_unverified_dispositions(self):
        # Protect the issue's policy distinctions independently of the parser.
        expected = {
            "13": "unsupported",
            "16": "unsupported",
            "18": "mapped",
            "21": "identification-only",
            "63": "unsupported",
        }
        rows = {}
        for line in REAL_MAP.read_text(encoding="utf-8").splitlines():
            if line.startswith("| "):
                row = [cell.strip() for cell in line.strip("|").split("|")]
                if row[0] in expected:
                    rows[row[0]] = row
        self.assertEqual(set(rows), set(expected))
        for threshold, status in expected.items():
            with self.subTest(threshold=threshold):
                self.assertEqual(rows[threshold][3], "no")
                self.assertEqual(rows[threshold][4], status)
                self.assertTrue(rows[threshold][6].startswith("[UNVERIFIED]"))
                self.assertEqual(rows[threshold][7], "—")

    def test_seeded_missing_citation_on_copy_exits_one(self):
        self.map.write_bytes(REAL_MAP.read_bytes())
        self.edit_cell("18", 1, "")
        result = self.cli()
        self.assertEqual(result.returncode, 1, result)
        self.assertIn("threshold 18): missing legal citation", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)

    def test_seeded_new_non_test_go_literal_on_copy_exits_one(self):
        self.map.write_bytes(REAL_MAP.read_bytes())
        self.write(
            "verifier/go/new_gate.go", 'package example\nvar claim = "age_over_17"\n'
        )
        result = self.cli()
        self.assertEqual(result.returncode, 1, result)
        self.assertIn(
            "verifier/go/new_gate.go:2: age_over_17 has no map row", result.stderr
        )
        self.assertEqual(result.stdout, "")

    def test_source_literals_in_android_code_and_resources(self):
        for name in (
            "Example.kt",
            "Example.java",
            "res/values/claims.xml",
            "assets/claims.json",
        ):
            with self.subTest(name=name):
                source = self.write(f"app/src/main/{name}", '"age_over_17"\n')
                self.rejects(f"app/src/main/{name}:1: age_over_17 has no map row")
                source.unlink()

    def test_reviewed_source_extensions_are_checked_by_cli(self):
        for name in (
            "app/src/main/assets/age-check.html",
            "app/src/main/aidl/example/Claim.aidl",
            "verifier/go/iso.html",
        ):
            with self.subTest(name=name):
                source = self.write(name, 'first line\n"age_over_17"\n')
                try:
                    result = self.cli()
                    self.assertEqual(result.returncode, 1, result)
                    self.assertIn(
                        f"{name}:2: age_over_17 has no map row", result.stderr
                    )
                finally:
                    source.unlink()

    def test_unknown_extension_and_extensionless_text_are_checked_by_cli(self):
        for name in (
            "app/src/main/assets/claim.unfamiliar",
            "app/src/main/assets/claim",
            "verifier/go/claim.unfamiliar",
            "verifier/go/claim",
            "app/src/main/assets/text-named-binary.png",
        ):
            with self.subTest(name=name):
                source = self.write(name, 'first line\n"age_over_17"\n')
                try:
                    result = self.cli()
                    self.assertEqual(result.returncode, 1, result)
                    self.assertIn(
                        f"{name}:2: age_over_17 has no map row", result.stderr
                    )
                finally:
                    source.unlink()

    def test_common_unicode_encodings_keep_literal_line_numbers(self):
        text = '// Päev\r\n"age_over_17"\r\n'
        for encoding in (
            "utf-8",
            "utf-8-sig",
            "utf-16",
            "utf-16-le",
            "utf-16-be",
            "utf-32",
            "utf-32-le",
            "utf-32-be",
        ):
            for name in ("verifier/go/wide", "app/src/main/assets/wide.unfamiliar"):
                with self.subTest(encoding=encoding, name=name):
                    source = self.write(name, "")
                    source.write_bytes(text.encode(encoding))
                    try:
                        result = self.cli()
                        self.assertEqual(result.returncode, 1, result)
                        self.assertIn(
                            f"{name}:2: age_over_17 has no map row", result.stderr
                        )
                    finally:
                        source.unlink()

    def test_mapped_literals_pass_in_common_unicode_encodings(self):
        for encoding in (
            "utf-8",
            "utf-8-sig",
            "utf-16",
            "utf-16-le",
            "utf-16-be",
            "utf-32",
            "utf-32-le",
            "utf-32-be",
        ):
            with self.subTest(encoding=encoding):
                self.write("verifier/go/wide", "").write_bytes(
                    '// Päev\n"age_over_18"\n'.encode(encoding)
                )
                self.assertEqual(checker.validate_age_threshold_map(self.root), [])

    def test_big_endian_bom_text_keeps_literal_line_numbers(self):
        for bom, encoding in (
            (b"\xfe\xff", "utf-16-be"),
            (b"\x00\x00\xfe\xff", "utf-32-be"),
        ):
            with self.subTest(encoding=encoding):
                self.write("verifier/go/big-endian.unknown", "").write_bytes(
                    bom + 'first line\n"age_over_17"\n'.encode(encoding)
                )
                result = self.cli()
                self.assertEqual(result.returncode, 1, result)
                self.assertIn(
                    "big-endian.unknown:2: age_over_17 has no map row", result.stderr
                )

    def test_binary_assets_are_reported_and_not_treated_as_source(self):
        assets = {
            "app/src/main/assets/picture.png": b"\x89PNG\r\n\x1a\n\x00",
            "app/src/main/assets/photo.jpg": b"\xff\xd8\xff",
            "app/src/main/assets/picture.unknown": b"GIF89a\x00\xff",
            "app/src/main/assets/picture": b"RIFF\x00\x00\x00\x00WEBP",
            "verifier/go/fixture.zip": b"PK\x03\x04\x00",
        }
        for name, signature in assets.items():
            # A binary payload may coincidentally contain an age-like byte string.
            self.write(name, "").write_bytes(signature + b"age_over_17")
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("5 binary files excluded", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_binary_like_headers_do_not_hide_printable_text(self):
        for prefix in ("wOFF", "OTTO", "GIF89a", "%PDF-1.7"):
            with self.subTest(prefix=prefix):
                self.write("verifier/go/header.unknown", prefix + '\n"age_over_17"\n')
                result = self.cli()
                self.assertEqual(result.returncode, 1, result)
                self.assertIn(
                    "header.unknown:2: age_over_17 has no map row", result.stderr
                )

    def test_invalid_text_and_unrecognized_binary_are_errors(self):
        for data in (
            b"\xff",
            b"\xef\xbb\xbf\xff",
            b"\xff\xfea",
            b"\x00\x00\xfe\xff\x00",
            b"\x00\x01\x02\x03\x04",
            "Päev".encode("latin-1"),
        ):
            with self.subTest(data=data):
                self.write("app/src/main/assets/bad.unknown", "").write_bytes(data)
                result = self.cli()
                self.assertEqual(result.returncode, 1, result)
                self.assertIn(
                    "source app/src/main/assets/bad.unknown: cannot read", result.stderr
                )
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_der_container_is_excluded_only_with_matching_length(self):
        body = b"\x00" * 117 + b"age_over_17"
        self.assertEqual(len(body), 128)
        source = self.write("app/src/main/assets/container.unknown", "")
        source.write_bytes(b"\x30\x81\x80" + body)
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 binary files excluded", result.stdout)
        source.write_bytes(b"\x30\x81\x81" + body)
        result = self.cli()
        self.assertEqual(result.returncode, 1, result)
        self.assertIn("container.unknown: cannot read", result.stderr)

    def test_source_io_errors_are_not_treated_as_binary(self):
        source = self.write("verifier/go/claim.unknown", '"age_over_18"\n')
        original = Path.read_bytes

        def denied(path):
            if path == source:
                raise PermissionError("synthetic unreadable source")
            return original(path)

        with patch.object(Path, "read_bytes", denied):
            self.rejects(
                "source verifier/go/claim.unknown: cannot read: "
                "synthetic unreadable source"
            )

    def test_directory_read_errors_are_reported(self):
        original = checker.os.walk

        def denied(path, *, onerror):
            onerror(
                PermissionError(13, "synthetic denied directory", str(path / "blocked"))
            )
            yield from original(path, onerror=onerror)

        with patch.object(checker.os, "walk", denied):
            self.rejects("synthetic denied directory")

    def test_go_tests_fixtures_and_other_android_source_sets_are_excluded(self):
        for name in (
            "verifier/go/example_test.go",
            "verifier/go/testdata/example.go",
            "verifier/go/nested/testdata/example.json",
            "app/src/test/Example.kt",
            "app/src/androidTest/Example.kt",
            "app/src/local_mocks/Example.kt",
        ):
            self.write(name, '"age_over_17"\n')
        self.assertEqual(checker.validate_age_threshold_map(self.root), [])

    def test_production_go_files_with_test_names_are_checked(self):
        for name in (
            "verifier/go/test_policy.go",
            "verifier/go/tests/helper.go",
            "verifier/go/test/helper.go",
            "verifier/go/ExampleTest.go",
        ):
            with self.subTest(name=name):
                source = self.write(name, '"age_over_17"\n')
                result = self.cli()
                self.assertEqual(result.returncode, 1, result)
                self.assertIn(f"{name}:1: age_over_17 has no map row", result.stderr)
                source.unlink()

    def test_android_main_test_names_are_still_production_input(self):
        for name in (
            "app/src/main/DeviceSelfTest.kt",
            "app/src/main/ExampleTests.java",
            "app/src/main/test/Example.kt",
            "app/src/main/testdata/Example.kt",
            "app/src/main/androidTest/Example.kt",
            "app/src/main/androidUnitTest/Example.kt",
            "app/src/main/test_policy.kt",
        ):
            with self.subTest(name=name):
                source = self.write(name, '"age_over_17"\n')
                result = self.cli()
                self.assertEqual(result.returncode, 1, result)
                self.assertIn(f"{name}:1: age_over_17 has no map row", result.stderr)
                source.unlink()

    def test_test_substrings_do_not_exclude_production_files(self):
        self.write("verifier/go/contest/latest.go", '"age_over_17"\n')
        self.write("app/src/main/Contest.kt", '"age_over_17"\n')
        self.rejects("verifier/go/contest/latest.go:1: age_over_17")
        self.rejects("app/src/main/Contest.kt:1: age_over_17")

    def test_exact_two_digit_names_only(self):
        self.write(
            "verifier/go/example.go",
            '"age_over_NN age_over_170 age_over_7 '
            'prefix_age_over_17 age_over_17_suffix"\n',
        )
        self.assertEqual(checker.validate_age_threshold_map(self.root), [])

    def test_comments_are_checked_as_literal_occurrences(self):
        self.write("verifier/go/example.go", "// planned age_over_17\n")
        self.rejects("age_over_17 has no map row")

    def test_new_row_covers_new_literal_after_version_bump(self):
        self.map.write_text(
            FIXTURE.replace("map_version: 1", "map_version: 2")
            + "| 17 | Fixture § 17 | Age fact | no | mapped | age_over_17 | "
            "[UNVERIFIED] synthetic | — |\n",
            encoding="utf-8",
        )
        self.write("verifier/go/example.go", '"age_over_17"\n')
        self.assertEqual(checker.validate_age_threshold_map(self.root), [])

    def test_missing_and_placeholder_citations(self):
        for value in ("", "—", "-", "TBD", "[UNVERIFIED]"):
            with self.subTest(value=value):
                self.edit_cell("18", 1, value)
                self.rejects("missing legal citation")

    def test_all_required_thresholds_must_remain(self):
        for threshold in ("13", "16", "18", "21", "63"):
            with self.subTest(threshold=threshold):
                self.map.write_text(
                    "\n".join(
                        line
                        for line in FIXTURE.splitlines()
                        if not line.startswith(f"| {threshold} |")
                    ),
                    encoding="utf-8",
                )
                self.rejects(f"missing required threshold {threshold}")

    def test_missing_or_invalid_status(self):
        for value in ("", "—", "pending", "Mapped"):
            with self.subTest(value=value):
                self.edit_cell("18", 4, value)
                self.rejects("missing/invalid status")

    def test_version_must_be_one_positive_integer(self):
        for value in ("", "0", "-1", "1.5", "true", "01", '"1"', "NaN", "1 # note"):
            with self.subTest(value=value):
                self.map.write_text(
                    FIXTURE.replace("map_version: 1", f"map_version: {value}"),
                    encoding="utf-8",
                )
                self.rejects("map_version:")
        self.map.write_text(FIXTURE.replace("map_version: 1", ""), encoding="utf-8")
        self.rejects("map_version:")

    def test_duplicate_version_declarations_rejected(self):
        for extra in ("map_version: 2", "map_version: invalid"):
            with self.subTest(extra=extra):
                self.map.write_text(FIXTURE + "\n" + extra + "\n", encoding="utf-8")
                self.rejects("map_version:")

    def test_version_not_pinned_to_initial_value(self):
        self.map.write_text(
            FIXTURE.replace("map_version: 1", "map_version: 42"), encoding="utf-8"
        )
        self.assertEqual(checker.validate_age_threshold_map(self.root), [])

    def test_verified_claim_requires_date(self):
        self.edit_cell("18", 6, "[VERIFIED] synthetic primary-source evidence")
        self.rejects("verified claim requires a verification date")

    def test_verified_claim_with_valid_date(self):
        self.edit_cell("18", 6, "[VERIFIED] synthetic primary-source evidence")
        self.edit_cell("18", 7, "2024-02-29")
        self.assertEqual(checker.validate_age_threshold_map(self.root), [])

    def test_verification_date_must_be_real_iso_date(self):
        self.edit_cell("18", 6, "[VERIFIED] synthetic primary-source evidence")
        for value in (
            "2026-02-29",
            "2026-13-01",
            "2026-01-32",
            "20260101",
            "2026-1-1",
            "yesterday",
        ):
            with self.subTest(value=value):
                self.edit_cell("18", 7, value)
                self.rejects("invalid verification date")

    def test_evidence_state_required_and_unambiguous(self):
        for value in ("", "unknown", "inherited spec", "[VERIFIED] [UNVERIFIED]"):
            with self.subTest(value=value):
                self.edit_cell("18", 6, value)
                self.rejects("evidence must start")

    def test_duty_predicate_and_anonymous_discharge_are_required(self):
        for column, message in (
            (2, "missing mapped duty"),
            (3, "anonymous discharge must"),
            (5, "missing predicate relationship"),
        ):
            with self.subTest(column=column):
                self.map.write_text(FIXTURE, encoding="utf-8")
                self.edit_cell("18", column, "")
                self.rejects(message)

    def test_duplicate_and_malformed_thresholds_rejected(self):
        row = next(line for line in FIXTURE.splitlines() if line.startswith("| 18 |"))
        self.map.write_text(FIXTURE + row + "\n", encoding="utf-8")
        self.rejects("duplicate threshold")
        self.map.write_text(FIXTURE, encoding="utf-8")
        self.edit_cell("18", 0, "018")
        self.rejects("threshold must be two decimal digits")

    def test_table_shape_errors_are_actionable(self):
        for text, message in (
            (FIXTURE.replace("| Status |", "| State |"), "documented columns"),
            (FIXTURE.replace("|---|---|", "|--|---|", 1), "table separator"),
            (
                FIXTURE.replace("| 18 | Fixture law § 18 |", "| 18 |"),
                "expected 8 cells",
            ),
            (FIXTURE + FIXTURE, "exactly one threshold table"),
        ):
            with self.subTest(message=message):
                self.map.write_text(text, encoding="utf-8")
                self.rejects(message)

    def test_missing_source_tree_is_not_silent_success(self):
        (self.root / "verifier/go").rmdir()
        result = self.cli()
        self.assertEqual(result.returncode, 1, result)
        self.assertIn("source tree verifier/go: missing directory", result.stderr)

    def test_missing_and_invalid_map_return_errors_without_tracebacks(self):
        self.map.unlink()
        result = self.cli()
        self.assertEqual(result.returncode, 1, result)
        self.assertIn("cannot read", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.map.write_bytes(b"\xff")
        result = self.cli()
        self.assertEqual(result.returncode, 1, result)
        self.assertIn("cannot read", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_unreadable_source_is_reported(self):
        self.write("verifier/go/example.go", "placeholder").write_bytes(b"\xff")
        self.rejects("source verifier/go/example.go: cannot read")

    def test_cli_root_and_relative_or_absolute_map_override(self):
        custom = self.write("alternative.md", FIXTURE)
        self.map.unlink()
        for value in ("alternative.md", str(custom)):
            with self.subTest(value=value):
                result = self.cli("--map", value)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Age-threshold map OK", result.stdout)
                self.assertEqual(result.stderr, "")

    def test_cli_default_root_is_independent_of_working_directory(self):
        result = subprocess.run(  # noqa: S603 - fixed repository script with this interpreter
            [sys.executable, "-B", str(SCRIPT)],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_cli_invalid_option_has_usage_error(self):
        result = self.cli("--not-an-option")
        self.assertEqual(result.returncode, 2, result)
        self.assertIn("usage:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
