# Age-attestation ordering

The programme policy is **EU AV first, with an Estonian PoA fallback**, subject to the
requested threshold and the relying party's accepted format. This is the normative
preference in **EE-POA-024**, not a claim that the current wallet automatically selects AV.
This statement covers [Story 7.9 / FR38](../_bmad-output/planning-artifacts/epics.md#L1377).
Source and test references below were inspected at
`031fefa059e1e170e1ecb612b38c09f125b37cfc`.

## Conditional programme policy

[EE-POA-024, `spec/EE-EUDIW-TS-1.0.md:602`](../spec/EE-EUDIW-TS-1.0.md#L602) designates
`eu.europa.ec.av.1` as the age-proof path and requires this ordering:

1. Prefer the EU AV attestation the wallet holds **when it carries the requested
   `age_over_NN` and negotiation confirms that the presentation request accepts
   `eu.europa.ec.av.1`**. This applies to every relying party (RP), domestic or foreign.
2. If the request does not accept AV, or the held AV attestation does not carry that
   threshold, continue with a supported credential carrying the requested predicate.
   The Estonian `ee.riik.poa.1` is the fallback **where the RP's registered intended use
   admits it**.
3. Never substitute the nearest held threshold for an unmet one. If no supported
   credential exists, surface the failure to the user.

The same requirement constrains issuance: the Provider SHALL put an optional
`age_over_NN` in the EE-PoA only for a threshold absent from the AV attestation issued
in the same transaction. `age_over_18` is mandatory in both data models and is the one
predicate both carry. EE-POA-024 ties the two attestations to the same issuance
transaction and authentic source through EE-POA-003; its rationale is that successful
negotiation adds no user cost at presentation time. These are specification requirements,
not findings that every issuance and selection condition is implemented.

## Current implementation evidence

Both representations remain implemented. Their identifiers and the demo request order
do not establish automatic AV-first selection.

| Representation or setting | Inspected source | What it establishes |
|---|---|---|
| EU AV: `eu.europa.ec.av.1` | [`verifier/go/oid4vp/dcql.go:41`](../verifier/go/oid4vp/dcql.go#L41), `AvDoctypeDemo`; [`verifier/go/present.go:189`](../verifier/go/present.go#L189) | The demo multi-credential path requests AV alongside the configured doctype. It requests two documents, not ranked alternatives from which the wallet chooses AV first. |
| Estonian PoA: `ee.riik.poa.1` | [`app/src/main/kotlin/ee/cyber/wallet/domain/presentation/EePoaConsumption.kt:16`](../app/src/main/kotlin/ee/cyber/wallet/domain/presentation/EePoaConsumption.kt#L16) and [`:53`](../app/src/main/kotlin/ee/cyber/wallet/domain/presentation/EePoaConsumption.kt#L53); [`AgePredicatePolicy.kt:26`](../app/src/main/kotlin/ee/cyber/wallet/domain/presentation/AgePredicatePolicy.kt#L26) | The wallet's post-presentation consumption helper handles EE-PoA and AV under shared age-attestation rules. It does not choose between them. |
| Verifier request defaults | [`verifier/go/main.go:380`](../verifier/go/main.go#L380) and [`:407`](../verifier/go/main.go#L407) | `-doctype` still defaults to `ee.riik.poa.1`; `-multi-credentials` defaults to one, with AV added by the demo switch when requesting at least two credentials. |

The [EE-POA-024 conformity entry](CONFORMITY.md#status) remains **Not met**: there is
no credential-preference logic between the two doctypes. Changing the configured
doctype or finding both identifiers in the code is not evidence of threshold-aware,
negotiated AV-first selection.

## Interoperability tradeoff and open programme decision

The [specification's rationale](../spec/EE-EUDIW-TS-1.0.md#L604) favours a shared EU
attestation that RPs can integrate across borders, instead of requiring a separate
national integration for the same predicate. It explicitly starts from the EE-PoA's
unresolved cross-border standing. This interoperability choice does not settle legal
recognition or paper-equivalence: [EE-POA-023](../spec/EE-EUDIW-TS-1.0.md#L600) keeps
those claims open.

**Programme risk:** an Estonian programme may prefer its own `ee.riik.poa.1`
credential first. That would conflict with the current conditional AV-first policy
when both the requested threshold and RP acceptance conditions are satisfied, and
could require RPs to support a separate national path. The backlog still asks
[whether RIA will adopt the EU AV Profile, the Estonian format, or both](../_bmad-output/planning-artifacts/epics.md#L2337).
It separately leaves [acceptance of foreign AV attestations before the Estonian
register exists](../_bmad-output/planning-artifacts/epics.md#L2339) to the external
regulatory decision. Neither question is answered here or independently reverified.

Changing the policy would need:

- An explicit programme-owner decision on AV, EE-PoA, or both, with the necessary RIA
  and regulator input, and an agreed revision of EE-POA-024 if national-first is chosen.
- A wallet/RP compatibility contract covering accepted doctypes, exact requested
  thresholds, registered intended use, fallback and user-visible failure; it must
  account for existing Estonian-default RPs and EU AV consumers while retaining both paths.
- A separately scoped implementation and compatibility checks for those choices.
  The current demo's two-document request must not be mistaken for preference negotiation.

This documentation change makes none of those policy or runtime changes.

## Existing checks and verification limits

The following test sources were inspected; **none of these tests was executed for
this documentation change**.

| Existing check | Coverage visible in the source |
|---|---|
| `EePoaConsumptionTest`, available through `./gradlew :app:testLocal_mocksUnitTest --tests 'ee.cyber.wallet.domain.presentation.EePoaConsumptionTest'` | [`a plain presentation consumes the attestation and its key`](../app/src/test/kotlin/ee/cyber/wallet/domain/presentation/EePoaConsumptionTest.kt#L145) exercises EE-PoA; [`the AV attestation is consumed under the same rules`](../app/src/test/kotlin/ee/cyber/wallet/domain/presentation/EePoaConsumptionTest.kt#L207) exercises AV and keeps the two batches separate. These are local consumption checks, not selection-policy or device evidence. |
| `TestValidateAcceptsMultiCredentialZkQuery` | [`verifier/go/oid4vp/dcql_multi_test.go:30`](../verifier/go/oid4vp/dcql_multi_test.go#L30) constructs both `ee.riik.poa.1` and `eu.europa.ec.av.1` queries and checks that validation preserves their input order. It tests query representation, not automatic AV preference. |
| `make test-estonian-acceptance` | [`Makefile:153`](../Makefile#L153) runs the report-integrity unit suite in `tests/test_estonian_acceptance.py`. Its [incomplete-report check](../tests/test_estonian_acceptance.py#L97) retains `NOT_EXECUTED` cases; naming this target is not evidence of a foreign AV session or an implemented ordering policy. |

Verification of this change is limited to local source/citation inspection, document
links, edit scope and whitespace. No runtime, device, foreign-programme or legal-status
validation is claimed.
