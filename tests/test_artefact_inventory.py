"""Offline behavior checks for the Maven inventory; no payloads or Gradle needed."""

import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import artefact_inventory as inventory  # noqa: E402


class ArtefactInventoryTest(unittest.TestCase):
    def setUp(self):
        self.catalog = (ROOT / inventory.CATALOG).read_bytes()
        self.entry = {
            "path": "com/example/widget/0.1.0/widget-0.1.0.jar",
            "sha256": "a" * 64,
            "sources": ["central", "gpr:example/packages", "vendored"],
            "licence": "Example licence [UNVERIFIED]",
        }

    def manifest(self, *entries):
        return json.dumps({"artifacts": list(entries or [self.entry])}).encode()

    def cli(self, root, *args):
        return subprocess.run(  # noqa: S603 - fixed repository script with this interpreter
            [
                sys.executable,
                str(ROOT / "tools/artefact_inventory.py"),
                "--root",
                str(root),
                *args,
            ],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )

    def fixture(self, root):
        for path, raw in (
            (inventory.MANIFEST, self.manifest()),
            (inventory.CATALOG, self.catalog),
        ):
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)

    def test_every_real_manifest_entry_has_exactly_one_row(self):
        raw = (ROOT / inventory.MANIFEST).read_bytes()
        entries = json.loads(raw)["artifacts"]
        text = inventory.render(raw, self.catalog)
        table = text.split("## File inventory\n", 1)[1].split("## Open licence", 1)[0]
        rows = [line for line in table.splitlines() if line.startswith("| ")][1:]
        self.assertEqual(len(entries), 118)
        self.assertEqual(len(rows), len(entries))
        self.assertEqual(
            [row.split(" | ")[3] for row in rows],
            sorted(entry["path"] for entry in entries),
        )
        for entry in entries:
            row = next(row for row in rows if f"| {entry['path']} |" in row)
            parts = entry["path"].split("/")
            for value in [
                ".".join(parts[:-3]),
                *parts[-3:-1],
                entry["sha256"],
                entry["licence"],
            ]:
                self.assertIn(inventory.cell(value), row)
            self.assertIn(" → ".join(entry["sources"]), row)
        self.assertEqual(table.count("[L](#licence-evidence)"), 84)
        self.assertEqual(table.count("[U](#licence-evidence)"), 3)
        self.assertEqual(table.count("[B](#licence-evidence)"), 4)

    def test_missing_or_blank_licence_is_rejected(self):
        for value in (None, "", " \t", 3, []):
            with self.subTest(value=value):
                entry = dict(self.entry, licence=value)
                if value is None:
                    del entry["licence"]
                with self.assertRaisesRegex(
                    inventory.InventoryError, r"artifacts\[0\].*widget.*licence"
                ):
                    inventory.render(self.manifest(entry), self.catalog)

    def test_bad_manifest_json_and_schema_are_rejected(self):
        for raw in (
            b"{",
            b"\xff",
            b"[]",
            b"{}",
            b'{"artifacts":{}}',
            b'{"artifacts":[null]}',
            b'{"artifacts":[],"artifacts":[]}',
            b'{"artifacts":[],"mirror_root":NaN}',
        ):
            with self.subTest(raw=raw), self.assertRaises(inventory.InventoryError):
                inventory.render(raw, self.catalog)

    def test_bad_paths_are_rejected(self):
        for path in (
            None,
            42,
            "widget.jar",
            "/com/example/widget/0.1.0/widget-0.1.0.jar",
            "com//widget/0.1.0/widget-0.1.0.jar",
            "com/../widget/0.1.0/widget-0.1.0.jar",
            "com/./widget/0.1.0/widget-0.1.0.jar",
            "com\\example/widget/0.1.0/widget-0.1.0.jar",
            "com/example/widget/0.1.0/unrelated.jar",
            "com/example/widget/0.1.0/widget-0.1.0.jar/",
        ):
            with (
                self.subTest(path=path),
                self.assertRaisesRegex(inventory.InventoryError, "path|filename"),
            ):
                inventory.render(
                    self.manifest(dict(self.entry, path=path)), self.catalog
                )

    def test_duplicate_paths_rejected_but_shared_coordinates_retained(self):
        with self.assertRaisesRegex(inventory.InventoryError, "duplicate path"):
            inventory.render(
                self.manifest(self.entry, copy.deepcopy(self.entry)), self.catalog
            )
        pom = dict(self.entry, path=self.entry["path"].replace(".jar", ".pom"))
        text = inventory.render(self.manifest(pom, self.entry), self.catalog)
        self.assertIn("**2 rows**", text)
        self.assertIn(f"| {pom['path']} |", text)
        self.assertIn(f"| {self.entry['path']} |", text)
        self.assertEqual(
            text,
            inventory.render(self.manifest(self.entry, pom), self.catalog).replace(
                # Raw input fingerprints intentionally change with input ordering.
                inventory.hashlib.sha256(self.manifest(self.entry, pom)).hexdigest(),
                inventory.hashlib.sha256(self.manifest(pom, self.entry)).hexdigest(),
            ),
        )

    def test_invalid_hashes_and_sources_are_rejected(self):
        for field, values in {
            "sha256": [None, 64, "abc", "z" * 64],
            "sources": [
                None,
                "central",
                [],
                [None],
                ["unknown"],
                ["gpr:../packages"],
                ["central", "central"],
            ],
        }.items():
            for value in values:
                with (
                    self.subTest(field=field, value=value),
                    self.assertRaises(inventory.InventoryError),
                ):
                    inventory.render(
                        self.manifest(dict(self.entry, **{field: value})), self.catalog
                    )

    def test_declarations_are_escaped_without_resolving_unknowns(self):
        licence = "UNKNOWN [UNVERIFIED]: no <licenses> | reason `as stated`\nnext line"
        text = inventory.render(
            self.manifest(dict(self.entry, licence=licence)), self.catalog
        )
        self.assertIn(
            "UNKNOWN [UNVERIFIED]: no &lt;licenses&gt; &#124; reason "
            "&#96;as stated&#96;<br>next line",
            text,
        )
        self.assertIn("OPEN [UNVERIFIED]", text)

    def test_catalog_pin_version_and_coordinate_come_from_input(self):
        catalog = self.catalog.replace(b'multipaz = "0.99.0"', b'multipaz = "0.99.1"')
        catalog = catalog.replace(
            b"org.multipaz:multipaz-longfellow", b"org.multipaz:renamed-longfellow"
        )
        text = inventory.render(self.manifest(), catalog)
        self.assertIn("| multipaz | 0.99.1 |", text)
        self.assertIn("org.multipaz:renamed-longfellow", text)
        self.assertNotIn("| multipaz | 0.99.0 |", text)
        for ref in inventory.WATCHES:
            self.assertRegex(
                text,
                re.escape(f"| {ref} |")
                + r"[^\n]*:app:|"
                + re.escape(f"| {ref} |")
                + r"[^\n]*:zk-conformance:",
            )

    def test_invalid_catalog_and_unmapped_unstable_pin_are_rejected(self):
        new_library = (
            b'\n[libraries.new-library]\nmodule="com.example:new"\n'
            b'version.ref="new-pin"\n'
        )
        catalogs = [
            b"[",
            b"[versions]\nmultipaz=99",
            self.catalog.replace(b"coseJava = ", b"renamedCose = "),
            self.catalog + new_library,
            self.catalog.replace(b"[versions]", b'[versions]\nnew-pin="0.1.0"')
            + new_library,
        ]
        for raw in catalogs:
            with (
                self.subTest(raw=raw[:60]),
                self.assertRaises(inventory.InventoryError),
            ):
                inventory.render(self.manifest(), raw)

    def test_cli_check_never_writes_missing_stale_or_valid_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture(root)
            output = root / "nested" / "inventory.md"
            result = self.cli(root, "--output", "nested/inventory.md", "--check")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse(output.parent.exists())
            self.assertEqual(self.cli(root, "--output", str(output)).returncode, 0)
            before = (output.read_bytes(), output.stat().st_mtime_ns)
            result = self.cli(root, "--output", "nested/inventory.md", "--check")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((output.read_bytes(), output.stat().st_mtime_ns), before)
            output.write_text("stale\n", encoding="utf-8")
            before = (output.read_bytes(), output.stat().st_mtime_ns)
            result = self.cli(root, "--output", str(output), "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("stale", result.stderr)
            self.assertEqual((output.read_bytes(), output.stat().st_mtime_ns), before)

    def test_cli_detects_changed_inputs_and_invalid_input_preserves_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture(root)
            self.assertEqual(self.cli(root).returncode, 0)
            output = root / inventory.OUTPUT
            original = output.read_bytes()
            for path, raw in (
                (inventory.MANIFEST, self.manifest(dict(self.entry, sha256="b" * 64))),
                (inventory.CATALOG, self.catalog.replace(b"0.99.0", b"0.99.1")),
            ):
                self.fixture(root)
                (root / path).write_bytes(raw)
                result = self.cli(root, "--check")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(output.read_bytes(), original)
            (root / inventory.MANIFEST).write_text("{", encoding="utf-8")
            result = self.cli(root)
            self.assertEqual(result.returncode, 2)
            self.assertIn("malformed manifest JSON", result.stderr)
            self.assertEqual(output.read_bytes(), original)

    def test_cli_reports_missing_input_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.cli(Path(tmp), "--check")
            self.assertEqual(result.returncode, 2)
            self.assertIn("manifest.json", result.stderr)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
