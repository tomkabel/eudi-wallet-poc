# ZKP scope decision

This project's ZKP work is limited to age-predicate proofs. The general ARF ZKP
vision is outside this scope, as required by
[Story 7.8](../_bmad-output/planning-artifacts/epics.md#story-78-narrow-scope-statement-for-the-zkp-work).
The requirement identifiers below refer to the functional descriptions in
[specification §10.2](../spec/EE-EUDIW-TS-1.0.md#102-derived-requirements-from-arf-topic-53).

## Covered behavior

Each proof covers one boolean age predicate asserted true on one attestation
(credential), as requested by
[`ZkAgeQuery`](../verifier/go/oid4vp/dcql.go#L117-L121) and
[`ZkCredentialQuery`](../verifier/go/oid4vp/dcql.go#L129-L150).
`ZkAgeQuery` builds a single-credential request; `ZkCredentialQuery` builds one
credential query containing one claim with the requested value `true`.

Requests may bundle multiple credentials, each with its own claim and separate
proof. The one-attestation limit applies per proof, not to the whole request;
bundling does not establish a relationship between the credentials. This
request shape is also described in
[`dcql.go`](../verifier/go/oid4vp/dcql.go#L153-L175).

## ZKP_01 — out of scope

Supporting the full set of generic attribute and attestation functions would
extend the work beyond the selected age predicate. An age-specific proof does
not establish support for that full set.

## ZKP_03 — out of scope

Proving that an attestation and a PID share an attribute value requires a
relation claim across both. The covered proof concerns one attestation and
does not make that relation claim.

## ZKP_04 — out of scope

Verifiable user pseudonyms require issuance, derivation and presentation
functions beyond the covered boolean age result. Those functions are excluded
from this work.

## ACP_03 — out of scope

ZKP-based binding in combined presentations requires a proof of a relationship
between credentials. Bundled requests carry separate per-credential age claims;
packaging them in one request does not supply that binding proof.

## Future scope

Generality requires additional schemes and specifications that are not yet
selected, specified or implemented for this project. Any expansion requires a
separate scope decision.

This narrow implementation is not a general ZKP system.
