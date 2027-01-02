#!/usr/bin/env python3
"""Render the Maven manifest and catalog watch list without fetching any artefacts.

Python 3.11+; standard library only. --check compares bytes and never writes.
Licence declarations are retained assertions, not independent legal findings.
"""

import argparse
import hashlib
import html
import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path(".github/maven-mirror/manifest.json")
CATALOG = Path("gradle/libs.versions.toml")
OUTPUT = Path("docs/supply-chain/ARTEFACTS.md")
EVIDENCE_DATE = "2027-01-02"
COSE_DIR = "../../.github/maven-mirror/vendored/org/cose/cose-java"
COSE_SNAPSHOT = f"{COSE_DIR}/1.1.1-WALT-SNAPSHOT/cose-java-1.1.1-WALT-SNAPSHOT.pom"
COSE_TIMESTAMPED = (
    f"{COSE_DIR}/1.1.1-WALT-20250317.122639-2/"
    "cose-java-1.1.1-WALT-20250317.122639-2.pom"
)

# These are repository usage mappings, deliberately reviewed separately from
# the catalog's versions. A new unstable version reference needs a mapping.
WATCHES = {
    "multipaz": (
        "`app` and `zk-conformance`; `./gradlew :zk-conformance:test` "
        "(`AgeProofRoundTripTest`, fixture tests); `:app:testLocal_mocksUnitTest` "
        "(`MsoMdocZkParsingTest`)",
        "JVM proof/API and fixture compatibility; app parser compatibility. "
        "The JVM module does not exercise Android native ABIs or device transport.",
    ),
    "coseJava": (
        "`app`; `./gradlew :app:testLocal_mocksUnitTest` "
        "(`CredentialToDocumentMapperMdocVerificationTest`)",
        "Uses org.cose via the mdoc mapper and Walt.id provider; not every COSE API "
        "or Android provider configuration. Not a dependency of `zk-conformance`.",
    ),
    "eudi-sdjwt": (
        "`app`; `./gradlew :app:testLocal_mocksUnitTest` (`EudiSdJwtTest`)",
        "Exercises issuance/serialization/key-binding APIs. The test retains a "
        "TODO and a commented verifier call; not complete SD-JWT validation coverage.",
    ),
    "eudi-openid4vp": (
        "`app`; `./gradlew :app:testLocal_mocksUnitTest` "
        "(`ClientIdPrefixPolicyTest`, `HaipResponsePolicyTest`)",
        "Tests selected configuration and response-policy APIs, not a live "
        "OpenID4VP exchange or full protocol interoperability.",
    ),
    "eudi-prex": (
        "`app`; `./gradlew :app:testLocal_mocksUnitTest` "
        "(`EstonianViewModelAcceptanceTest`)",
        "Calls the real PresentationExchange matcher with local claims and a "
        "definition; does not cover every expression or remote verifier.",
    ),
    "eudi-openid4vci": (
        "`app`; `./gradlew :app:compileLocal_mocksKotlin` "
        "(`OpenId4VCIManager`, `OpenId4VPAndVCModule`)",
        "Compile-time API check only. No dedicated real issuer exchange test; "
        "local mock issuance is not coverage of this library's protocol behavior.",
    ),
    "eudi-iso18013-data-transfer": (
        "`app`; `./gradlew :app:testLocal_mocksUnitTest` "
        "(`EstonianViewModelAcceptanceTest`, `EstonianAcceptanceDispatchTest`)",
        "Local TransferEvent/RequestProcessor/DeviceRequest dispatch checks; "
        "no BLE/NFC radio or remote-device transfer coverage.",
    ),
    "eudi-document-manager": (
        "`app`; `./gradlew :app:compileLocal_mocksKotlin` (`ProximityModule`)",
        "Compiles DocumentManager.Builder and TransferManager wiring. No "
        "dedicated document persistence/lifecycle runtime test was identified.",
    ),
    "kotlinx-datetime": (
        "`app`; `./gradlew :app:testLocal_mocksUnitTest` (`AgeReckoningTest`)",
        "Selected calendar behavior; not every UI date conversion.",
    ),
    "sha2": (
        "`app`; `./gradlew :app:compileLocal_mocksKotlin` (`MDocUtils.kt`)",
        "Compile-time SHA256 API use only; no dedicated library behavior "
        "test identified.",
    ),
    "accompanist": (
        "`app`; `./gradlew :app:compileLocal_mocksKotlin` (`ui/util/Permissions.kt`)",
        "Compile-time permissions API use only; no device permission-dialog coverage.",
    ),
    "waltidMdocCredentials": (
        "`app`; `./gradlew :app:testLocal_mocksUnitTest` "
        "(`CredentialToDocumentMapperMdocVerificationTest`)",
        "Selected mdoc construction and mapper behavior through Walt.id; not "
        "the library's complete mdoc API.",
    ),
    "registry-digital-credentials": (
        "`app`; `./gradlew :app:compileLocal_mocksKotlin` "
        "(resolution of declared registry dependencies)",
        "All four catalog aliases sharing this pin are declared as `app` "
        "implementation dependencies in `app/build.gradle.kts`. Direct "
        "registry-library API and runtime coverage are not established. "
        "`DigitalCredentialsRegistrar` uses ordinary `androidx.credentials` "
        "and Google Play Services identitycredentials APIs; the manifest action "
        "string is not an API consumer. Changes to unused registry APIs may "
        "go undetected.",
    ),
    "play-services-identity-credentials": (
        "`app`; `./gradlew :app:compileLocal_mocksKotlin` "
        "(`DigitalCredentialsRegistrar`)",
        "Compile-time IdentityCredentialManager API check; no installed Google "
        "Play Services runtime coverage.",
    ),
    "protobufPlugin": (
        "`app`; `./gradlew :app:compileLocal_mocksKotlin` (protobuf generation)",
        "Build-plugin and generated-source compilation; no wire compatibility claim.",
    ),
}

INTRO = """# Vendored and mirrored Maven artefacts

<!-- Generated by tools/artefact_inventory.py; edit the generator, then regenerate. -->

Evidence date: **{date}**. Scope: Story 11.8 / issue #103 (parent #113).
This inventory records the public checkout's manifest and catalog. It makes no
licence verdict and performs no downloads, registry access, SBOM or security scan.
Primary upstream licence rereview was unavailable on this date: upstream legal
status remains **[UNVERIFIED]**, including declarations without that marker in
the original manifest. The exact original declarations are retained below.

## Maintenance and scope

Run from the repository root with Python 3.11+ (CI uses 3.12):

```sh
python3 tools/artefact_inventory.py
python3 tools/artefact_inventory.py --check
python3 -m unittest discover -s tests -p 'test_artefact_inventory.py'
```

`--check` is read-only, exits 1 for missing/stale output and 2 for invalid input
or I/O errors. `--root PATH` selects an input checkout/fixture; relative
`--output PATH` is relative to that root, and absolute output paths are accepted.
All sections are generated; update the generator when reviewing evidence or
coverage mappings. The focused `artefact-inventory` CI job and `test-py` check
drift and run the inventory's ordinary standard-library tests. Local batch runs
must follow the repository's bounded-slice instructions.

Each inventory row is one **file**, sorted by the exact manifest path. POMs,
Gradle modules, metadata, source/javadoc jars and snapshot aliases remain separate
even when coordinates or sha256 values coincide. Group, artefact and version
come from the Maven path. The version is a release/snapshot label, not proof of
an upstream Git revision. SHA256 values are copied from the manifest; this
generator does not rehash payloads or establish a download's provenance.

## Licence evidence

All rows cite the [manifest](../../.github/maven-mirror/manifest.json).
The following evidence labels qualify its assertions:

- **M**: manifest declaration only; upstream text not reread, **[UNVERIFIED]**.
- **C**: manifest plus the checked-in COSE [snapshot POM]({cose_snapshot})
  and [timestamped POM]({cose_timestamped}).
  These declare `BSD3` and name a licence URL and SCM repository. They corroborate
  a local declaration only; the referenced upstream licence was not reread,
  **[UNVERIFIED]**. A javadoc jar's `legal/LICENSE` is not assumed to license all
  payloads. The snapshot metadata declares timestamp `20250317.122639`, build `2`.
  The binary jar's embedded `git.properties` reports commit
  `fc897fa9da31f35c5f2e3e092496ad1c57e10457` **and `git.dirty=true`**; this is
  producer metadata, not certification that the bytes match a clean revision.
- **L**: manifest attributes the licence to `signerry/dss-android LICENSE` and
  states that the fork POM omits `<licenses>`. That upstream text was not reread,
  **[UNVERIFIED]**; a licence reviewer must decide linking obligations.
- **B**: manifest's EDL inference for a BOM without `<licenses>` remains
  **[UNVERIFIED]**; the generator does not convert it to a verified declaration.
- **U**: unresolved manifest declaration, **OPEN [UNVERIFIED]**; see each file below.

There is no mirror-specific licence file in the checked-in mirror. The root
[LICENSE.txt](../../LICENSE.txt) remains unchanged; its MIT notice is not a
licence grant for every third-party artefact. No other upstream source revision
is established here beyond the manifest's version labels and digests.

## Source labels and provenance limits

These are the ordered **candidate sources** recorded by the manifest and mapped
in [fetch.py](../../.github/maven-mirror/fetch.py), read as text only. They do not
identify which source actually supplied any particular file. No fetch was run.

| Label | Mapping in fetch.py |
|---|---|
| `central` | `https://repo1.maven.org/maven2/<path>` |
| `waltid` | `https://maven.waltid.dev/snapshots/<path>` |
| `gpr:OWNER/REPOSITORY` | `https://maven.pkg.github.com/OWNER/REPOSITORY/<path>` |
| `vendored` | `.github/maven-mirror/vendored/<path>` in this checkout |

The nine COSE files are the checked-in vendored payloads; the other manifest
entries describe mirrored files and are not payloads added by this change.
This change imports **no private assets**: its inputs are existing public
checkout files, and it adds only inventory code, documentation, tests and CI
wiring. It neither accesses a private repository nor alters the mirror.
The historical origin of the existing mirror **cannot be conclusively certified
from this change alone**. The held-document acceptance criterion remains open
for a maintainer/reviewer with historical provenance evidence; source labels
and local metadata are insufficient to close it.

## Declaration counts

Counts describe manifest strings, not independently verified licences.

"""


class InventoryError(ValueError):
    """Invalid inventory input with a user-facing explanation."""


def cell(value: str) -> str:
    """Keep exact text readable without allowing it to reshape a Markdown table."""
    return (
        html.escape(value, quote=False)
        .replace("|", "&#124;")
        .replace("`", "&#96;")
        .replace("\r", "&#13;")
        .replace("\n", "<br>")
    )


def unique_object(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InventoryError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def reject_constant(value: str):
    raise InventoryError(f"malformed manifest JSON: invalid constant {value}")


def load_manifest(raw: bytes) -> list[dict]:
    try:
        manifest = json.loads(
            raw, object_pairs_hook=unique_object, parse_constant=reject_constant
        )
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise InventoryError(f"malformed manifest JSON: {exc}") from exc
    if not isinstance(manifest, dict) or not isinstance(
        manifest.get("artifacts"), list
    ):
        raise InventoryError("manifest must be an object with an artifacts array")
    if "mirror_root" in manifest and (
        not isinstance(manifest["mirror_root"], str)
        or not manifest["mirror_root"].strip()
    ):
        raise InventoryError("manifest mirror_root must be a nonempty string")
    paths = set()
    for index, entry in enumerate(manifest["artifacts"]):
        where = f"manifest artifacts[{index}]"
        if not isinstance(entry, dict):
            raise InventoryError(f"{where}: expected an object")
        path = entry.get("path")
        if not isinstance(path, str):
            raise InventoryError(f"{where}: path must be a Maven relative path")
        parts = path.split("/")
        if len(parts) < 4 or any(
            part in (".", "..") or not re.fullmatch(r"[A-Za-z0-9_.+-]+", part)
            for part in parts
        ):
            raise InventoryError(f"{where}: malformed Maven relative path {path!r}")
        where += f" ({path})"
        artefact, version, filename = parts[-3:]
        if filename != "maven-metadata.xml" and not filename.startswith(
            (f"{artefact}-{version}.", f"{artefact}-{version}-")
        ):
            raise InventoryError(f"{where}: filename does not match artefact/version")
        if path in paths:
            raise InventoryError(f"{where}: duplicate path")
        paths.add(path)
        if not isinstance(entry.get("licence"), str) or not entry["licence"].strip():
            raise InventoryError(f"{where}: missing or empty licence declaration")
        if not isinstance(entry.get("sha256"), str) or not re.fullmatch(
            r"[0-9a-f]{64}", entry["sha256"]
        ):
            raise InventoryError(f"{where}: sha256 must be 64 lowercase hex characters")
        sources = entry.get("sources")
        if not isinstance(sources, list) or not sources:
            raise InventoryError(f"{where}: sources must be a nonempty array")
        for source in sources:
            if not isinstance(source, str) or (
                source not in {"central", "waltid", "vendored"}
                and (
                    not re.fullmatch(r"gpr:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", source)
                    or any(part in {".", ".."} for part in source[4:].split("/"))
                )
            ):
                raise InventoryError(f"{where}: unsupported source {source!r}")
        if len(sources) != len(set(sources)):
            raise InventoryError(f"{where}: duplicate source label")
    return sorted(manifest["artifacts"], key=lambda entry: entry["path"])


def load_pins(raw: bytes) -> dict[str, tuple[str, list[str]]]:
    try:
        catalog = tomllib.loads(raw.decode("utf-8"))
    except (UnicodeError, tomllib.TOMLDecodeError) as exc:
        raise InventoryError(f"malformed catalog TOML: {exc}") from exc
    versions = catalog.get("versions")
    if not isinstance(versions, dict) or any(
        not isinstance(version, str) or not version.strip()
        for version in versions.values()
    ):
        raise InventoryError("catalog versions must be a table of nonempty strings")
    pins = {}
    for section in ("libraries", "plugins"):
        entries = catalog.get(section, {})
        if not isinstance(entries, dict):
            raise InventoryError(f"catalog {section} must be a table")
        for alias, entry in entries.items():
            if not isinstance(entry, dict):
                raise InventoryError(f"catalog {section}.{alias}: expected a table")
            version = entry.get("version", {})
            if not isinstance(version, dict) or "ref" not in version:
                # Unversioned/BOM-managed or inline pins are outside this set.
                continue
            ref = version["ref"]
            if not isinstance(ref, str) or ref not in versions:
                raise InventoryError(
                    f"catalog {section}.{alias}: unknown version.ref {ref!r}"
                )
            pinned = versions[ref]
            unstable = pinned.startswith("0.") or re.search(
                r"snapshot|pre-release|alpha|beta|(?:^|[.-])rc", pinned, re.IGNORECASE
            )
            if ref not in WATCHES:
                if unstable:
                    raise InventoryError(
                        f"catalog {alias}: add a coverage mapping for {ref!r}"
                    )
                continue
            coordinate = (
                entry.get("id") if section == "plugins" else entry.get("module")
            )
            if coordinate is None and section == "libraries":
                group, name = entry.get("group"), entry.get("name")
                if isinstance(group, str) and isinstance(name, str):
                    coordinate = f"{group}:{name}"
            if not isinstance(coordinate, str) or not coordinate.strip():
                raise InventoryError(f"catalog {section}.{alias}: missing coordinate")
            pins.setdefault(ref, (pinned, []))[1].append(coordinate)
    missing = WATCHES.keys() - pins.keys()
    if missing:
        raise InventoryError(
            f"catalog missing watched pins: {', '.join(sorted(missing))}"
        )
    return pins


def evidence(entry: dict) -> str:
    licence = entry["licence"]
    if "UNKNOWN" in licence:
        label = "U"
    elif licence.startswith("LGPL-") and entry["path"].startswith(
        "com/signerry/dss-android/"
    ):
        label = "L"
    elif "BOM POM omits" in licence:
        label = "B"
    elif licence == "BSD3" and any(
        entry["path"].startswith(f"org/cose/cose-java/{version}/")
        for version in ("1.1.1-WALT-SNAPSHOT", "1.1.1-WALT-20250317.122639-2")
    ):
        label = "C"
    else:
        label = "M"
    return f"[{label}](#licence-evidence); upstream [UNVERIFIED]"


def render(manifest_raw: bytes, catalog_raw: bytes) -> str:
    entries = load_manifest(manifest_raw)
    pins = load_pins(catalog_raw)
    lines = [
        INTRO.format(
            date=EVIDENCE_DATE,
            cose_snapshot=COSE_SNAPSHOT,
            cose_timestamped=COSE_TIMESTAMPED,
        ).rstrip(),
        "",
        "| Exact declaration | Files |",
        "|---|---:|",
    ]
    for licence, count in sorted(
        Counter(entry["licence"] for entry in entries).items()
    ):
        lines.append(f"| {cell(licence)} | {count} |")
    lines.extend(
        [
            "",
            "## File inventory",
            "",
            f"**{len(entries)} rows**, one per manifest entry. "
            "Sources retain candidate order.",
            "",
            "| Group | Artefact | Version | File / Maven path | Sources "
            "| sha256 (manifest) | Exact licence declaration "
            "| Licence evidence / provenance |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for entry in entries:
        parts = entry["path"].split("/")
        values = [".".join(parts[:-3]), parts[-3], parts[-2], entry["path"]]
        values += [" → ".join(entry["sources"]), entry["sha256"], entry["licence"]]
        lines.append(
            "| "
            + " | ".join(cell(value) for value in values)
            + f" | {evidence(entry)} |"
        )
    lines.extend(["", "## Open licence items and linking decision", ""])
    unknown = [entry for entry in entries if "UNKNOWN" in entry["licence"]]
    lines.extend(
        [
            "| File | Status | Manifest's stated reason (verbatim declaration) |",
            "|---|---|---|",
        ]
    )
    for entry in unknown:
        lines.append(
            f"| {cell(entry['path'])} | OPEN [UNVERIFIED] | {cell(entry['licence'])} |"
        )
    lgpl = sum(entry["licence"].startswith("LGPL-") for entry in entries)
    lines.extend(
        [
            "",
            f"The **{lgpl} LGPL-declared dss-android files** are flagged for a licence",
            "reviewer's linking decision, including the application's distribution and",
            "notice obligations. That decision is OPEN; no compatibility conclusion or",
            "licence resolution is implied. The UNKNOWN files likewise remain "
            "OPEN until",
            "a reviewer records attributable upstream evidence. "
            "`LICENSE.txt` is unchanged.",
            "",
            "## Pre-1.0 and unstable pin watch",
            "",
            "Versions and coordinates below are read from the "
            "[catalog](../../gradle/libs.versions.toml).",
            "The first eight rows are the Story 11.8 watch set; "
            "the remainder retain other",
            "pre-1.0/prerelease catalog references "
            "(including the protobuf build plugin).",
            "Mappings were checked against "
            "[app/build.gradle.kts](../../app/build.gradle.kts),",
            "[zk-conformance/build.gradle.kts](../../zk-conformance/build.gradle.kts),",
            "the named source/test files and the [test index](../../tests/README.md).",
            "Commands are future breakage detectors, "
            "**not results executed by this inventory**.",
            "The inventory does not resolve dependencies or assess "
            "cryptographic properties.",
            "`zk-conformance` exercises Multipaz only; it does not cover "
            "the six EUDI libraries",
            "or the COSE Java snapshot. Compile checks detect removed/changed "
            "APIs but cannot",
            "establish runtime behavior. The existing "
            "[Android workflow](../../.github/workflows/app.yml)",
            "runs the two test tasks and compiles the release variant; "
            "it is unchanged here.",
            "",
            "| Catalog version reference | Version | Coordinates / plugin ID "
            "| Module and breakage detector | Coverage limits |",
            "|---|---|---|---|---|",
        ]
    )
    for ref, (detector, limits) in WATCHES.items():
        version, coordinates = pins[ref]
        coordinates_cell = "<br>".join(cell(c) for c in sorted(coordinates))
        lines.append(
            f"| {cell(ref)} | {cell(version)} | {coordinates_cell} "
            f"| {detector} | {limits} |"
        )
    lines.extend(
        [
            "",
            "## Input fingerprints",
            "",
            "These fingerprint the inventory inputs, "
            "not independent upstream evidence.",
            "",
            f"- `{MANIFEST.as_posix()}` sha256: "
            f"`{hashlib.sha256(manifest_raw).hexdigest()}`",
            f"- `{CATALOG.as_posix()}` sha256: "
            f"`{hashlib.sha256(catalog_raw).hexdigest()}`",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=ROOT, help="input checkout or fixture root"
    )
    parser.add_argument(
        "--output", type=Path, default=OUTPUT, help="output path (relative to root)"
    )
    parser.add_argument(
        "--check", action="store_true", help="compare only; never write"
    )
    args = parser.parse_args(argv)
    output = args.output if args.output.is_absolute() else args.root / args.output
    try:
        expected = render(
            (args.root / MANIFEST).read_bytes(), (args.root / CATALOG).read_bytes()
        ).encode("utf-8")
        if args.check:
            actual = output.read_bytes() if output.exists() else None
            if actual != expected:
                print(
                    f"artefact inventory: missing or stale output: {output}; "
                    "rerun tools/artefact_inventory.py with the same "
                    "--root/--output without --check",
                    file=sys.stderr,
                )
                return 1
            print(f"artefact inventory: {output} is current")
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(expected)
            print(f"artefact inventory: wrote {output}")
    except (InventoryError, OSError, UnicodeError) as exc:
        print(f"artefact inventory: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
