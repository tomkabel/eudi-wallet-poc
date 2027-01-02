# TS13 construct map — draft

**Evidence base:** public imported commit
`031fefa059e1e170e1ecb612b38c09f125b37cfc`, inspected **2027-01-01**.
All source `path:line` citations below refer to that commit; relative links may
move on later branches. Scope: Story 7.6 / FR35, six named constructs only.

## Meaning and limits

**Supported** means implementation presence for the representation described in
the row. **Partially supported** would mean only part of that representation is
present; **missing** means absent within the recorded search scope;
**not assessable** means the available evidence cannot settle the question.
These markings do not establish standard conformance, complete feature coverage,
successful runtime behaviour or security assurance. This inventory includes no
runtime testing, security-control assessment or cryptographic analysis.

No primary TS13 text was available or checked. The repository research identifies
EC TS13 as “ZKP based on arithmetic circuits”, v1.0 **[UNVERIFIED]**
([docs/research/2026-10-23-innovation-assessment.md:38](research/2026-10-23-innovation-assessment.md#L38)).
Its existing verification labels are not inherited here.

**[UNVERIFIED]** TS13 is provisional: it states that it is not intended to be a
final specification and hands its work over to **ETSI TS 119 476-2**. This is
recorded in the local story
([_bmad-output/planning-artifacts/epics.md:1336](../_bmad-output/planning-artifacts/epics.md#L1336)),
not verified against primary TS13 or ETSI text. The six construct names come from
that story
([_bmad-output/planning-artifacts/epics.md:1330](../_bmad-output/planning-artifacts/epics.md#L1330)).
Their normative definitions, clause numbers and conformance remain **not
assessable**; no clause identifiers or requirements are inferred here.

## Construct inventory

| Construct | Marking | Implementation presence and evidence at the base commit |
|---|---|---|
| `mso_mdoc_zk` | **supported** | Go declares the format at [verifier/go/oid4vp/dcql.go:34](../verifier/go/oid4vp/dcql.go#L34) and handles its DCQL format branch at [verifier/go/oid4vp/dcql.go:202](../verifier/go/oid4vp/dcql.go#L202); `zkAcceptedSystems` lists the system labels at [verifier/go/oid4vp/dcql.go:26](../verifier/go/oid4vp/dcql.go#L26). Kotlin selects this format at [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:498](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L498), reads `meta.zk_system_type` at [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:502](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L502), and declares the literal at [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:537](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L537). |
| `zk-jwt` | **missing** | No exact occurrence in `verifier/` or `app/src/main/`; see the [negative search record](#negative-search-record). The existing format declarations at [verifier/go/oid4vp/dcql.go:34](../verifier/go/oid4vp/dcql.go#L34) and [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:537](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L537) provide context only; the scoped search establishes the absence. |
| `ZkSystemSpec` | **supported** | Kotlin constructs the model from `id` and `system` at [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:205](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L205), copies `params` at [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:209](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L209), and constructs it from DCQL at [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:507](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L507). Go's `zkSystemSpec` encoder begins at [verifier/go/oid4vp/isodcapi.go:221](../verifier/go/oid4vp/isodcapi.go#L221); its map carries `zkSystemId`, `id`, `system` and `params` starting at [verifier/go/oid4vp/isodcapi.go:238](../verifier/go/oid4vp/isodcapi.go#L238). |
| `ZkDocument` | **supported** | Go declares a concrete model at [verifier/go/oid4vp/isodcapi.go:262](../verifier/go/oid4vp/isodcapi.go#L262) and `ParseZkDocument` at [verifier/go/oid4vp/isodcapi.go:274](../verifier/go/oid4vp/isodcapi.go#L274). The parser reads `proof` at [verifier/go/oid4vp/isodcapi.go:281](../verifier/go/oid4vp/isodcapi.go#L281), `documentData` at [verifier/go/oid4vp/isodcapi.go:291](../verifier/go/oid4vp/isodcapi.go#L291), and its `zkSystemId` at [verifier/go/oid4vp/isodcapi.go:311](../verifier/go/oid4vp/isodcapi.go#L311). This establishes the local data representation, not agreement with TS13's CDDL. |
| `longfellow-libzk-v1` | **supported** | The exact system label is declared as `SystemMultipaz` at [verifier/go/oid4vp/dcql.go:22](../verifier/go/oid4vp/dcql.go#L22), included in `zkAcceptedSystems` at [verifier/go/oid4vp/dcql.go:26](../verifier/go/oid4vp/dcql.go#L26), and serialized as the spec's `system` at [verifier/go/oid4vp/isodcapi.go:244](../verifier/go/oid4vp/isodcapi.go#L244). This marking concerns label registration and encoding only. |
| `circuit_hash` | **supported** | Go represents the JSON field as a string at [verifier/go/oid4vp/dcql.go:82](../verifier/go/oid4vp/dcql.go#L82) and writes it into CBOR parameters at [verifier/go/oid4vp/isodcapi.go:227](../verifier/go/oid4vp/isodcapi.go#L227). Kotlin reads the field and adds the parameter at [app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt:513](../app/src/main/kotlin/ee/cyber/wallet/util/DeviceRequestParser.kt#L513). This marking concerns field representation only. |

## Negative search record

The acceptance criterion names `grep -rn zk-jwt verifier app/src/main`. Using
`rg` for the same exact, case-sensitive literal and directory scope, the command
actually run from the repository root on 2027-01-01 was:

```sh
rg --no-config --hidden --no-ignore --text -n -F -- zk-jwt verifier app/src/main
```

**Result:** no output, exit status **1** (no matches). The worktree was clean at
the evidence base when searched. The flags include hidden and ignored files and
treat binary files as text; no configured ignore rules narrow the search.

This supports a missing exact identifier in those two directories only. It does
not establish absence under another spelling, in other repository directories,
or in external dependencies. Documentation mentions are outside this search
scope and would not establish an implementation.

## Review status

Draft for review against the fixed base above. Parent #113 and full CI remain
blocked as reported in the task handoff; neither was independently checked here.
This document records source presence only and does not clear those blockers.
