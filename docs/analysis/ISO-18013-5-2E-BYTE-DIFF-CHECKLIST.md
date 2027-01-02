# ISO/IEC 18013-5 2e watch: byte-level diff checklist for §10.2.7 (ZkDocument)

Short checklist note, 25 September 2026 (companion to
[`OPENID4VP-MSO-MDOC-ZK-CARRIER.md`](OPENID4VP-MSO-MDOC-ZK-CARRIER.md), which carries the
analysis; this file only lists what to diff). When the second edition publishes §10.2.7,
run every item below against the multipaz 0.99.0 serialization this repository pinned
(`verifier/go/oid4vp/isodcapi.go` `ParseZkDocument`, fixture
`verifier/go/zk/testdata/step2a-iso-annex-c/`). Each diff is one line in the carrier interface
(`verifier/go/oid4vp/carrier.go`): a new `ISOZkDocument` Carrier is ~100 lines + a fixture if — and
only if — the diffs say the encoding stayed compatible or cleanly versionable.

## The checklist

1. **zkDocument container.** Is the 2e zkDocument still exactly
   `{ proof: bstr, documentData: #6.24(bstr) }`? Any new mandatory member (version?
   algorithm suite?) breaks the two-key assumption `ParseZkDocument` enforces.
2. **Tag 24 wrapper.** Does `documentData` remain tag 24 over a bstr containing the
   ZkDocumentData map (not an inline map, not tag 24 over the map directly)?
3. **ZkDocumentData field set.** Is it still the six keys
   `zkSystemId, docType, timestamp, issuerSigned, deviceSigned, msoX5chain` — same names,
   same order-insensitivity? Watch for: `zkSystemId` renamed/moved to the zkDocument
   level, extra fields (circuit id split from system id?), `params` appearing.
4. **`zkSystemId` vs `system` label.** Does 2e name the proving system
   `org.iso.mdoc.zk` (the draft label this repo's `SystemName` holds) or something new,
   and does the id label format stay
   `<system>_<version>_<num_attributes>_<block_enc_hash>_<block_enc_sig>_<circuit_hash>`?
   The allowlist keys on id+circuit_hash+params, so a label change is an audit-line change,
   not a trust change — but the sniff order in `zkSystemForSpecID` must learn the new
   prefix.
5. **Timestamp encoding.** Still tag 0 over RFC 3339 UTC, seconds precision, exactly 20
   bytes (`CheckTimestampWindow` refuses anything else)? A numeric-offset or
   fractional-seconds allowance in 2e must NOT be copied into the window check without a
   circuit-slot re-check (the Longfellow timestamp input is a fixed 20-byte slot).
6. **issuerSigned / deviceSigned shape.** Still maps of namespace → array of
   `{elementIdentifier, elementValue}`? `elementValue` still raw CBOR booleans for
   predicates (EE-ZKP-021(b) reads them on the OpenID4VP carrier via
   `checkDisclosedValue`)?
7. **msoX5chain.** Still bare bstr for one certificate / array of bstrs for a chain, leaf
   first? `LeafCertificate` unwraps exactly the one-element form.
8. **DeviceResponse placement.** Where do zkDocuments live in a 2e DeviceResponse: still
   the top-level `zkDocuments` key multipaz uses (plus the older
   `documents[].zkDocument` form both are accepted in)? Does `status: 0` remain the
   success value?
9. **Transcript binding.** Does 2e §10.2.7 say (or imply) which SessionTranscript the
   proof binds — and does it stay the dcapi handover for 18013-7 Annex C, with the
   OpenID4VP handover (B.2.6.1) for the redirect carrier? The two flows are never
   interchangeable (`oid4vp.TranscriptForFlow`); a 2e statement either way is a fixture
   to generate, not an assumption to make.
10. **Proof format.** Any change to the Longfellow proof serialization itself (version
    byte, block encoding) belongs to `draft-google-cfrg-libzk`, not 2e — but diff the
    proof bstr of a 2e-generated vector against `step0-multipaz/proof.bin` anyway and
    record which revision produced it.

## On arrival

- Generate a 2e vector (wallet side), commit it next to the step 2a fixture with a
  `GENERATED-BY` naming the edition/revision.
- Implement `ISOZkDocument` as a third `Carrier` (name it, e.g. `iso-18013-5-2e`), reuse
  `CheckedPresentation`, and add it to the carrier table test (both carriers × valid /
  tampered / wrong-query / wrong zk_system becomes three).
- If the diffs show 2e is byte-compatible with the multipaz shape: the existing
  `MsoMdocZkCBOR` carrier may accept it under an alias — record that as a profile v1.x
  note, not a silent fallthrough.

## Watch log

**Date checked: 2027-01-01.** This entry uses the supplied public-source captures
`issue-75-iso.json` (successful ISO page scrape) and `issue-75-tracker.json` (EC
tracker issue #84, last updated 2026-12-30 at 07:28:47 UTC).
Both metadata sources were retrieved on 2027-01-01; this log was checked against
those captures. These are project metadata, not the normative second-edition
text; that text has not been obtained. `[UNVERIFIED]` below marks a forecast or
claim not confirmed by ISO, rather than the date this log was checked.

| Source | Status recorded | Date checked | What would change the plan |
| --- | --- | --- | --- |
| [ISO project 91081](https://www.iso.org/standard/91081.html), primary project metadata | **ISO/IEC DIS 18013-5, Edition 2: Under development; stage 40.60, Close of voting.** The lifecycle dates that stage to 2026-03-27. No confirmed second-edition publication date is supplied. The displayed **© ISO 2027** and page `pubdate` metadata do not establish publication. | 2027-01-01 | A changed ISO lifecycle status prompts a new dated entry. Confirmed publication and access to the normative text trigger the byte comparison and vector rerun below; metadata alone cannot settle names or encodings. |
| [EC standards tracker, issue #84](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/issues/84), planning source | Planned publication **2027-03-31 [UNVERIFIED]** (EC forecast, not ISO confirmation). Its 2026-12-14 update expects **Q1 2027, possibly Q2 (April) 2027 [UNVERIFIED]**, and reports submission for an FDIS ballot. That FDIS progress is a tracker report, **[UNVERIFIED] against ISO's captured stage 40.60**, not confirmed ISO approval. | 2027-01-01 | A revised forecast updates the watch, not the implementation. Verify any reported ballot, approval or publication change against ISO before treating it as an ISO milestone. |
| [Research source table and S6/R1](../research/2026-10-23-shared-appendices.md) and [research limitations, §6](../research/2026-10-23-innovation-assessment.md#6-how-this-assessment-could-be-wrong), historical attribution | The historic **Q3 2026 → Q1 2027** schedule is attributed to the **EC tracker**, including its 2026-09-22 update; it remains **[UNVERIFIED] as an ISO schedule**. The corpus explicitly records that the ISO second-edition text could not be read. Story 8.2's attribution of that schedule to the ISO project page is not substantiated by these captures. | 2027-01-01 | Normative text can resolve the format questions. Preserve the historical attribution; do not turn an old forecast into a publication fact. |

**Arrival trigger:** when ISO confirms publication and the normative text is
available, record the edition/revision and source, perform the checklist above,
generate the labelled vector described under "On arrival", and rerun the carrier
vectors with `make test-carrier-conformance`. Revisit the existing tests listed
below against the observed differences. Record the actual results and any gaps;
a local pass is not an interoperability claim. A forecast date passing, or a
copyright-year change, does not activate implementation work by itself.

## Rename and adapt plan

**Baseline: 2027-01-01, Story 8.2 / issue #75.** All four final 2e names and wire
shapes remain unknown until the normative text is available. The draft usage
below describes current repository declarations and the observed Multipaz
0.99.0 shape, not confirmed second-edition requirements. The original one-line
and ~100-line estimates above are historical; this conditional plan supersedes
them and makes no one-file or size guarantee.

Keep [`carrier.go`](../../verifier/go/oid4vp/carrier.go)'s `Carrier.Parse` →
`CheckedPresentation` boundary as the intended response normalization point for
a future `ISOZkDocument`. Map confirmed external spellings there where feasible.
The request encoder is outside that response boundary: any required change to
it, a shared parser/helper, a library, or the normalized output contract requires
an **explicit separate scope decision before implementation**. Listing those
touchpoints here does not authorize such changes or establish that `carrier.go`
alone will suffice.

Paths in the table are relative to
[`verifier/go/oid4vp/`](../../verifier/go/oid4vp/).

| Draft element | Current usage / location | Confirmed 2e name | Conditional adapter touchpoint | Existing test to revisit on arrival |
| --- | --- | --- | --- | --- |
| `ZkRequest` | `isodcapi.go`: `DeviceRequest` emits `ItemsRequest.requestInfo.zkRequest` with `version`, `systemSpecs` and `zkRequired`; `zkSystemSpec` supplies each entry. This is a wire map, not a Go type named `ZkRequest`. | **Unknown [UNVERIFIED]** until normative text is available. | Check the final request shape against `DeviceRequest` / `zkSystemSpec`; any encoder adaptation needs the separate scope decision above, since `Carrier.Parse` handles responses. | [`isodcapi_test.go`](../../verifier/go/oid4vp/isodcapi_test.go): `TestDeviceRequestBuild` pins request keys and fixture bytes. |
| `ZkDocument` | `isodcapi.go`: `ZkDocument`, `ParseZkDocument` and `ParseZkDocumentsBytes` represent/read the observed `DeviceResponse.zkDocuments` entries with `proof` and `documentData`. | **Unknown [UNVERIFIED]** until normative text is available. | A future `ISOZkDocument` in `carrier.go` should normalize confirmed container differences to `CheckedPresentation`; parser/helper changes need separate scope. | [`carrier_test.go`](../../verifier/go/oid4vp/carrier_test.go): `TestCarrierTableBothCarriers` and `TestVPTokenParseCarrierDispatch`; extend their cases for a new carrier if required. |
| `zkSystemId` | `isodcapi.go`: request `systemSpecs` entries carry `zkSystemId` and the current `id` alias; response `documentData.zkSystemId` becomes `ZkDocument.ZkSystemSpecID`. | **Unknown [UNVERIFIED]** until normative text is available. | `carrier.go`: review the external-name mapping through `zkSystemForSpecID` and `CheckedPresentation.CircuitSpecID`. Request/helper changes require separate scope; do not infer a new label from the publication year. | `TestDeviceRequestBuild` in `isodcapi_test.go` for request names; `TestCarrierTableBothCarriers` in `carrier_test.go` for response system selection. |
| `msoX5chain` | `isodcapi.go`: `documentData.msoX5chain` becomes `ZkDocument.MSOX5Chain`; `zkdocument.go` contains the `LeafCertificate` helper. | **Unknown [UNVERIFIED]** until normative text is available. | `carrier.go`: map any confirmed field relocation or representation to `CheckedPresentation.MSOX5Chain`; changes to parsing or `LeafCertificate` require separate scope. | `carrier_test.go`: `TestCarrierVectorsMatchTheBuilder` pins whole response bytes. Revisit that fixture and add explicit chain-field cases once the final shape is known; it does not currently assert final 2e semantics. |

`ZKPresentation` in [`vptoken.go`](../../verifier/go/oid4vp/vptoken.go), returned by
`parseInterimJSON` in `carrier.go`, remains an **interim versioned encoding**. A
new edition does not silently relabel existing interim bytes as ISO 2e.
Fixture/profile version labels remain Story 2.3's responsibility through
[`carrier-versions.json`](../profiles/carrier-versions.json) and the existing
`test_current_inventory_passes_without_writes` in
[`tests/test_carrier_versions.py`](../../tests/test_carrier_versions.py).

This update changes documentation only. Runtime acceptance checks
`make test-go-fast` and `make test-carrier-conformance` remain outstanding as of
this entry; no protocol/security tests were run for it. The table identifies
tests to revisit, not evidence of compatibility with an unavailable edition.
