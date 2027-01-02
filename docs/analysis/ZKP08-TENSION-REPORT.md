# ZKP_08: the pinned catalogue and the AV Profile

1 January 2027 · Shared report for #67/#74, Story 8.1 (FR39).

## Pinned requirement

[ARF Annex 2, `ZKP_08`][arf], at the repository's public ARF pin
`6373eee10b6e80225c7ce706a5ff1775fb799b22`, states:

> A ZKP scheme SHALL rely solely on algorithms included in the [ECCG Agreed Cryptographic Mechanisms v2.0].

The reference names **v2.0 (April 2025)**. The [ACM v2.0 catalogue][ECCG Agreed Cryptographic Mechanisms v2.0]
(contents, pp. 3–4; mechanism listings, §§2–7) includes primitives, constructions and
protocols, but no ZKP scheme. Two textual readings follow; neither is presented here
as an authoritative interpretation.

## Two readings and their consequences

**Reading (a), components.** The requirement applies to the component algorithms on
which a proof system relies; the proof system need not itself be a catalogue entry.
Meeting `ZKP_08` **is conditional on** demonstrating that those components meet the
pinned catalogue condition. The AV Profile's choice of a named system does not itself
establish that condition. This report does not determine whether any scheme meets it.

**Reading (b), enumeration.** The proof system itself must be an enumerated mechanism.
The requirement is **unsatisfiable under reading (b) of the pinned v2.0 catalogue**:
no ZKP scheme is listed. A ZKP scheme absent from that catalogue **does not meet**
this reading, including the AV Profile's named system. A different implementation
cannot change what that fixed catalogue enumerates.

## The AV Profile tension

For ZKP support, [AV Annex A.8](../profiles/av/annex-a-normative.md#a8-zero-knowledge-proofs)
limits this profile version to `longfellow-libzk-v1` and requires that system. The
repository preserves the [public source pin](../profiles/av/source.json), revision
`014dc2fd0f9332eeabe1eef70d234ed2aef20fd7`, of the [upstream Annex A][av].
That naming rule does not resolve which reading of `ZKP_08` applies: reading (a)
remains conditional, while reading (b) cannot be satisfied against the pinned v2.0
catalogue.

**This finding concerns the specification, not this fork.** Unqualified satisfaction
of `ZKP_08` **is not asserted**. This report interprets specification wording and
publication status only; it makes no cryptographic security, strength or hardness
assessment of any scheme.

## Publication refresh: 1 January 2027

The [ENISA publication page][enisa] lists **ACM version 3 as the applicable version**
and v2 in its archive. Both the page and its v3 entry display **3 December 2026**.
The [standards tracker, issue #416][tracker], instead records **28 December 2026**
as the v3 publication date. These dates are recorded separately; their difference
is not reconciled here. The older corpus account that no final v3 text exists is
historical. This publication refresh does not assess v3's contents or replace the
v2.0 reference in the pinned `ZKP_08` clause.

The fetched [ARF discussion-topic table][topics] still marks Topic G's paper,
roadmap, discussion and integration fields **Open**. That table is not proof that
no output exists elsewhere. Whether a published Topic G output clarifies `ZKP_08`
remains **[UNVERIFIED]** in this report.

## Re-check triggers

- **ACM revisions:** publication of v3 has already triggered a re-check. Review the
  catalogue references when considering v3 or the next ACM revision, retaining the
  distinction between the applicable publication and the clause's explicit v2.0 pin.
- **ARF Topic G output after 18 November 2026:** seek the refinement round's published
  output and any resulting Annex 2 wording change or authoritative clarification.
- **Specification §23, items 6 and 34:** revisit the historical v3-status account in
  item 6 and the Topic G output status in item 34 of
  [EE-EUDIW-TS-1.0](../../spec/EE-EUDIW-TS-1.0.md#23-open-issues-and-unverified-claims)
  as that evidence becomes available. These older records are unchanged by this report.

[arf]: https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/blob/6373eee10b6e80225c7ce706a5ff1775fb799b22/docs/annexes/annex-2/annex-2.02-high-level-requirements-by-topic.md#L7277-L7285
[ECCG Agreed Cryptographic Mechanisms v2.0]: https://certification.enisa.europa.eu/document/download/a845662b-aee0-484e-9191-890c4cfa7aaa_en?filename=ECCG%20Agreed%20Cryptographic%20Mechanisms%20version%202.pdf
[av]: https://github.com/eu-digital-identity-wallet/av-doc-technical-specification/blob/014dc2fd0f9332eeabe1eef70d234ed2aef20fd7/docs/annexes/annex-A/annex-A-av-profile.md#a8-zero-knowledge-proofs
[enisa]: https://certification.enisa.europa.eu/publications/eucc-guidelines-cryptography_en
[tracker]: https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/issues/416
[topics]: https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/blob/main/docs/discussion-topics/README.md#iteration-6
