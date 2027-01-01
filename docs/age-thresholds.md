# Statutory age-threshold map

map_version: 1

This is the project's versioned threshold inventory for Story 9.1 (FR49),
derived from the public [specification's Annex A](../spec/EE-EUDIW-TS-1.0.md#annex-a--estonian-statutory-age-thresholds)
and [§9.2](../spec/EE-EUDIW-TS-1.0.md#92-identifiers-and-data-model).
**Every legal citation and legal-duty description below is [UNVERIFIED].**
They are inherited from that specification; no primary law was supplied or
checked for this map. Dates and verification claims elsewhere in the spec are
not verification of this map. No legal verification date is asserted here.
Map status is project metadata, not legal opinion or validated permission to
rely on a predicate.

## Reading the map

- `mapped` relates a threshold to an age fact in the predicate vocabulary. It
  does not establish that presenting that fact satisfies the whole legal duty.
- `identification-only` records a limit whose described enforcement requires
  identification; an anonymous age predicate does not serve that duty.
- `unsupported` records a threshold without a supported predicate use here,
  including a threshold outside the predicate set or an unresolved legal basis.
- **Anonymous discharge** answers whether an anonymous predicate alone
  discharges the **entire mapped duty**, including any identity-document,
  registration or screening obligation. All current rows say `no`.
- **Evidence** records the inherited source and verification state.
  `—` in **Verification date** means no primary-law verification date is known.

The table is the machine-readable inventory. Each threshold has exactly one
row, even where several duties share it. Legal citations must retain the
instrument and section where the spec supplies them. The pension row cites
the spec's open issue because the underlying instrument/section is unknown;
it must not be filled in by guessing.

| Threshold | Legal citation | Mapped duty | Anonymous discharge | Status | Predicate relationship | Evidence | Verification date |
|---|---|---|---|---|---|---|---|
| 13 | GDPR Art. 8 as applied in Estonia; national provision not identified in the spec | Service provider: data-processing consent for information society services, as described in Annex A; not a general access gate | no | unsupported | Outside the predicate set in §9.2; this map does not introduce `age_over_13` | [UNVERIFIED] — inherited [Annex A](../spec/EE-EUDIW-TS-1.0.md#annex-a--estonian-statutory-age-thresholds) | — |
| 16 | Hasartmänguseadus (HasMS) § 83(1), read with § 34(3) | Apparent unconformed lottery penalty reference to under 16; the spec places the current toto/lottery limit at 18, so this is not an active 16 gate | no | unsupported | `age_over_16` is an optional model name retained for the mismatch and possible sectoral/cross-border use; no current Estonian gate is supported here | [UNVERIFIED] — inherited [§9.2](../spec/EE-EUDIW-TS-1.0.md#92-identifiers-and-data-model) and [Annex A](../spec/EE-EUDIW-TS-1.0.md#annex-a--estonian-statutory-age-thresholds) | — |
| 18 | Alkoholiseadus § 46, § 47(1)–(3); Tubakaseadus § 27, § 28(2)–(3); Hasartmänguseadus § 34(3) | Alcohol transferor and tobacco seller: establish age on an identity-document basis, subject to the spec's obviously-adult/personally-known exceptions; tobacco also has a document-demand duty. Toto/lottery operator: enforce the age limit and applicable gambling identification/screening duties described below | no | mapped | `age_over_18` represents the age fact only; neither the document duties nor gambling identification/screening is discharged by that fact alone | [UNVERIFIED] — inherited [Annex A](../spec/EE-EUDIW-TS-1.0.md#annex-a--estonian-statutory-age-thresholds) and [§9.2](../spec/EE-EUDIW-TS-1.0.md#92-identifiers-and-data-model) | — |
| 21 | Hasartmänguseadus § 34(2), § 37(8)–(10), § 39(8), § 53(1) | Operator: enforce the games-of-chance/remote-games-of-skill and venue-presence limit, including the spec's narrow passenger-ship exception; perform applicable identification, registration and self-exclusion screening | no | identification-only | `age_over_21` is an optional model name; an anonymous predicate cannot serve the described Estonian enforcement duty. Possible sectoral/cross-border uses are not established here | [UNVERIFIED] — inherited [Annex A](../spec/EE-EUDIW-TS-1.0.md#annex-a--estonian-statutory-age-thresholds) and [§9.2](../spec/EE-EUDIW-TS-1.0.md#92-identifiers-and-data-model) | — |
| 63 | Pension-age instrument/section unknown: [spec §9.2 note](../spec/EE-EUDIW-TS-1.0.md#92-identifiers-and-data-model) and [§23 item 11](../spec/EE-EUDIW-TS-1.0.md#23-open-issues-and-unverified-claims) | Proposed pension-age discounts; current and scheduled pension ages and the applicable discount duty are unresolved | no | unsupported | `age_over_63` remains unsupported: a fixed 63 must not be equated with a pension age on an unverified rising/indexed schedule | [UNVERIFIED] — inherited pension-age uncertainty in §9.2 and §23 item 11; no primary-law citation established | — |

## Age facts and complete duties

The spec's Annex A lists identity-document wording for alcohol and tobacco,
then describes anonymous predicates as serving age duties in its following
prose. This map preserves the narrower distinction: a boolean can express an
age fact, but that does not demonstrate compliance with a requirement to
establish age **on the basis of an identity document**. The scope of the
exceptions and the legal acceptability of a predicate need primary-law and
legal review. The `mapped` status for 18 does not resolve those questions.

The following **non-age duties** are inherited from
[Annex A](../spec/EE-EUDIW-TS-1.0.md#annex-a--estonian-statutory-age-thresholds)
and [§9.3](../spec/EE-EUDIW-TS-1.0.md#93-the-gambling-carve-out), and are all
**[UNVERIFIED]**, with no primary-law verification date:

- **HasMS § 37(8)–(10), entry to a gaming location:** establish every entrant's
  identity; register name, personal code (or date of birth), identity-document
  name/number/place and date of issue, and arrival time/date; copy the document's
  personal-data page into an electronic database and check the database against
  the presented document before admission. An anonymous predicate cannot supply
  those identity, document, copying or registration elements.
- **HasMS § 39(8), self-exclusion screening:** take measures to prevent listed
  persons from playing games of chance, toto and classical lottery. The spec
  describes a name-keyed list, which cannot be screened with an anonymous age
  predicate. This is independent of reaching the game's age threshold.
- **HasMS § 53(1), remote player registration:** verify each player's identity
  and register their name, personal code (or date of birth where absent), and
  entry/exit time and date. An anonymous predicate does not discharge this duty.
  The spec distinguishes this from § 55 (player information) and § 56 (blocking
  illegal remote gambling), neither of which is its registration-duty citation.

These are not extra numeric thresholds and do not create additional predicate
rows. They apply alongside the applicable gambling age limit; none is replaced
by `age_over_18` or `age_over_21`.

## Present implementation and scope

The current mock issues **only `age_over_18`** into the signed age document,
as documented in
[`AgeVerificationProviderServiceMock.kt`](../app/src/local_mocks/kotlin/ee/cyber/wallet/domain/provider/ageverification/AgeVerificationProviderServiceMock.kt).
The [credential model](../app/src/main/kotlin/ee/cyber/wallet/domain/credentials/Models.kt)
still names `age_over_16` and `age_over_21`, and has other mock age fields.
Model names and optional spec attributes are not evidence of issuance or of a
supported legal use. The current non-test literal inventory in `verifier/go`
and `app/src/main` contains 16, 18 and 21; the map also records the Annex A
consent threshold 13 and the §9.2 pension proposal 63.

This inventory is an input to later accepted-set and negotiation work. It
selects no circuits, alters no issuer/verifier/wallet behavior, and grants no
runtime acceptance of any threshold.

## Changing the map

Any change to a table row (including citations, duties, status, evidence or
verification date), addition or removal **must bump `map_version`** to a larger
positive integer. Review the diff against the previous version; the validator
checks the current version's shape, not historical version increments.

Keep the column names and one-line Markdown rows. Use `[UNVERIFIED]` for
inherited/unconfirmed legal evidence. A future `[VERIFIED]` claim needs primary
source evidence and a real verification date in `YYYY-MM-DD` form; do not copy
a document publication date or invent a review date. Primary-law review remains
open for every row, including the 16 mismatch and the pension schedule.

Run `python3 tests/check_age_threshold_map.py` and
`python3 -m unittest discover -s tests -p 'test_age_threshold_map.py'` within the
required batch scope. Both are included in `make test-py`, which is a prerequisite
of `make check`. The validator checks row structure and literal coverage, not
legal correctness, runtime behavior or dynamically constructed predicate names.
It reads text in the two source roots regardless of extension, excludes and
counts recognized binary formats, and fails on unknown encodings or read errors.
The [test guide](../tests/README.md#statutory-age-threshold-map-python-standard-library-offline)
defines the text encodings, binary boundary and Go test exclusions.
