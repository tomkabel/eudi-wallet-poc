# ZKP_03, ZKP_04 and ACP_03: out-of-scope notes

These notes record three exclusions from this repository's proof-of-age scope.
The [requirements matrix][matrix] continues to mark A6, A7 and A16 **missing**.

The requirement quotations below are from the [public ARF Annex 2][arf] at commit
`6373eee10b6e80225c7ce706a5ff1775fb799b22`, the baseline cited by the
[specification §2.3](../../spec/EE-EUDIW-TS-1.0.md#23-the-arf-and-the-numbered-technical-specifications).
[Specification §10.2](../../spec/EE-EUDIW-TS-1.0.md#102-derived-requirements-from-arf-topic-53)
records the requirement context. For `ZKP_03` and `ZKP_04`, the source's level
field says SHALL while the opening body sentence says SHOULD and the listed
functions say SHALL. Those differences are preserved here without resolution.

[Specification §10.4](../../spec/EE-EUDIW-TS-1.0.md#104-two-tracks) records
`ZKP_03` and `ZKP_04` as not in the deployed circuit; `EE-ZKP-011` treats Track A
as insufficient for them. Range predicates are outside these notes.

**Citation limit — [UNVERIFIED]:** [Story 8.7](../../_bmad-output/planning-artifacts/epics.md#story-87-missing-zkp_03-zkp_04-acp_03-design-notes)
cites “A6 tradeoff 1”, but the underlying passage is unavailable. No quotation
or additional rationale is attributed to it; the reasons below use A6, A7 and A16.

## ZKP_03 — Binding an attestation to a PID

**Requirement — ARF Topic 53, ZKP_03:**

> A ZKP scheme SHOULD support the privacy-preserving binding of an attestation to a PID. In addition to the generic functions defined in ZKP_01, for this use case, a ZKP scheme SHALL provide support for the following functions: (i) generation of a proof that the Wallet Unit stores an attestation and a PID and that the attestation includes a specific attribute, having a specific value, which is also present in the PID.

**Required capability:** An attestation-to-PID binding scheme providing a proof
of possession of both and of the shared attribute value described above.

**Reason for exclusion:** [Research row A6][matrix] says the fork's age
attestations “are issued separately from the PID by design”. It records that
this requirement would need an ACP-style binding scheme, which is not implemented.

**Status: out of scope.** This is not planned work.

## ZKP_04 — Verifiable User pseudonym

**Requirement — ARF Topic 53, ZKP_04:**

> A ZKP scheme SHOULD support the derivation of a verifiable User pseudonym, by combining an attribute value that is unique for the User with Relying Party-specific context (e.g., the Relying Party identifier) In addition to the generic functions defined in ZKP_01, for this use case, a ZKP scheme SHALL provide support for the following functions: (i) generation of a request for the issuance of an attestation that includes a secret attribute unique to the User, without revealing this attribute to the Attestation Provider, (ii) generation of an attestation presentation that includes a verifiable pseudonym derived from the secret attribute, a Relying Party identifier, and context-related information.

**Required capability:** A verifiable User pseudonym scheme covering the issuance
request and attestation presentation functions quoted above.

**Reason for exclusion:** [Research row A7][matrix] records that a pseudonym
scheme is needed and that the fork's specification covers pseudonyms “only as a
label/policy question”. It does not implement the required scheme.

**Status: out of scope.** This is not planned work.

## ACP_03 — ZKP for binding attestations

**Requirement — ARF Topic 18, ACP_03 (SHOULD):**

> A Cryptographic Binding of Attestations scheme SHOULD be implemented using a Zero-Knowledge Proof mechanism that satisfies the requirements specified in [Topic 53][topic-53].

**Required capability:** A combined-attestation binding proof scheme using a ZKP
mechanism satisfying Topic 53, as recommended by this SHOULD-level requirement.

**Reason for exclusion:** [Research row A16][matrix] records that this is not
implemented and is “out of the proof-of-age scope”. The repository does not
implement a combined-attestation binding scheme for that broader use case.

**Status: out of scope.** This is not planned work.

[arf]: https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/blob/6373eee10b6e80225c7ce706a5ff1775fb799b22/docs/annexes/annex-2/annex-2.02-high-level-requirements-by-topic.md
[topic-53]: https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/blob/6373eee10b6e80225c7ce706a5ff1775fb799b22/docs/annexes/annex-2/annex-2.02-high-level-requirements-by-topic.md
[matrix]: ../research/2026-10-23-estonia-alignment-assessment.md#32-arf-v300-high-level-requirements-relevant-to-this-role
