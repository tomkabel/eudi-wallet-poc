# Wallet integration is a parallel path

[ADR-004](../decisions/ADR-004-RP-KIT-DEPLOYMENT-PROFILE.md) places the
wallet-facing OpenID4VP presentation path alongside TARA authentication, not
inside a TARA flow. X-Road must not be assumed to supply the wallet transport
or registration interface.

## Historical evidence and its scope

The [Estonia alignment assessment](../research/2026-10-23-estonia-alignment-assessment.md)
(§2.2 and §6) records **zero occurrences of the string "OpenID"** on
**2026-10-23** across three consulted sources:

- RIA's X-tee page;
- `x-road.global` (the architecture page);
- the X-Road repository landing page.

Within those sources, the assessment found **no documented relationship
between X-Road and the EUDI Wallet, OpenID4VP or OpenID4VCI**. This is a
historical absence-of-evidence finding in those sources, not proof of a
universal protocol absence or incompatibility.

## Retrieved copies: 2027-01-01

Separately from the historical assessment, copies of these pages were
retrieved through the local Firecrawl v2 API on **2027-01-01**:

- RIA's X-tee page: <https://www.ria.ee/en/state-information-system/data-exchange-platforms/data-exchange-layer-x-tee>
- X-Road architecture: <https://x-road.global/architecture>
- X-Road repository landing page: <https://github.com/nordic-institute/X-Road>

Each returned Markdown copy contained **zero case-insensitive occurrences
of `OpenID`**. The API may serve cached content; an uncached live fetch is
not established. This observation covers only those retrieved copies,
not the full sites or repository. Broader support for the wallet protocols
and the proposed interfaces below remains **[UNVERIFIED]**.

## Proposed interfaces and separate constraints

The assessment (§6 and P4 in §5.1) and ADR-004 identify two **proposed
interfaces lacking verified support**:

- transporting `vp_token`s over X-Road;
- looking up relying-party registrations over X-Road.

Current support for either proposal is **[UNVERIFIED]**. Neither is
established here as a supported integration path.

The assessment also distinguishes two separate matters:

- **e-Residency / Digi-ID is a constraint.** The historical assessment
  found no documented EUDI relationship for this route. E-residents cannot
  be assumed to hold a wallet credential; EUDI support must be additive to
  the existing e-Residency / Digi-ID route. A current EUDI linkage remains
  **[UNVERIFIED]**.
- **Smart-ID / Mobile-ID is a second authentication route**, not an EUDI
  presentation route. The assessment describes these as authentication
  and signing services that can sit alongside wallet presentations;
  authentication through them does not establish EUDI presentation support.
  Current vendor capabilities remain **[UNVERIFIED]**.
