# National-wallet production comparison

This programme/procurement comparison covers this repository, the EU reference Android
wallet UI and the German national-wallet source mirror. It addresses
[Story 7.10](../_bmad-output/planning-artifacts/epics.md#L1394): what the available sources
establish about a production pathway, and what a buyer would still need documented.
It is a documentation comparison, not a certification assessment or a runtime evaluation.

## Evidence scope and dates

Prepared on **2027-01-01**, against local source revision
`031fefa059e1e170e1ecb612b38c09f125b37cfc`. Local configuration citations use
`path:line` labels and link to the corresponding line. They describe configuration,
not a successful build, signing operation or deployed service.

All upstream observations below are **historical research from 2026-10-23**, the
[date recorded in the shared appendices](research/2026-10-23-shared-appendices.md#L5).
They were **not independently revalidated as current status** for this comparison.
The source-date legend is:

- **[R3]**: A1.1 entry 3, `eu-digital-identity-wallet/eudi-app-android-wallet-ui`,
  at `docs/research/2026-10-23-shared-appendices.md:35` (2026-10-23).
- **[R10]**: A1.1 entry 10, `german-national-wallet/de-eudi-wallet-android`,
  at `docs/research/2026-10-23-shared-appendices.md:42` (2026-10-23).
- **[R60]**: A1.3 production-pathway row at
  `docs/research/2026-10-23-shared-appendices.md:60` (2026-10-23). Its two
  "no" values concern this fork and its **open-eid upstream**. The two comparator
  projects are named in a separate column; the row does not establish that their
  national production arrangements are absent.

`[UNVERIFIED]` means the cited evidence does not establish the stated arrangement
or result. It must not be read as proof that another organisation lacks it.

## Comparison

| Area | This repository | EU reference Android wallet UI | German national-wallet source mirror |
|---|---|---|---|
| Certification | The development guide describes the intended national production model as unimplemented ([DEVELOPMENT.md:195](DEVELOPMENT.md#L195)); the historical comparison records no production pathway ([R60]). A certification route or award is not evidenced by these sources. | Recorded as a prototype with dev/demo releases explicitly not production-ready ([R3]). A certification route or award is **[UNVERIFIED]** in that evidence. | Recorded as a source mirror of a production-bound app ([R10]). That description is not evidence of certification; a route or award is **[UNVERIFIED]**. |
| Provisioning | The default `local_mocks` build selects `LOCAL` and enables mocks ([app/build.gradle.kts:102](../app/build.gradle.kts#L102)). The intended wallet-provider backend, issuance plane and trust plane are described as unimplemented in the production model ([DEVELOPMENT.md:195](DEVELOPMENT.md#L195)); national provisioning is not established by these sources. | Reference UI/UX and flows consuming Wallet Core are recorded ([R3]); national production enrolment and provisioning arrangements are **[UNVERIFIED]**. | Public-mirror endpoints are recorded as placeholders ([R10]); actual production enrolment and provisioning arrangements are **[UNVERIFIED]**. |
| Support | The guide documents a deployable RP PoC profile with operator-supplied prerequisites ([DEVELOPMENT.md:185](DEVELOPMENT.md#L185)) and reports that the specification excludes operator practices ([DEVELOPMENT.md:198](DEVELOPMENT.md#L198)). A national-wallet support owner and service commitment are **[UNVERIFIED]** in these sources. | The recorded role is a reference app for programme integrators and Member States ([R3]); national-wallet support ownership and service commitments are **[UNVERIFIED]**. | One-way, read-only mirror, with contributions unavailable and issues disabled ([R10]). These are source-hosting constraints; end-user support arrangements and service commitments are **[UNVERIFIED]**. |
| Release signing | `release` selects a dedicated signing configuration ([app/build.gradle.kts:82](../app/build.gradle.kts#L82)); its `RELEASE_*` properties must be supplied outside the repository ([app/build.gradle.kts:64](../app/build.gradle.kts#L64)). Successful signing, a distributed signed artifact and production key-custody arrangements are **[UNVERIFIED]** here. | Dev/demo releases are recorded ([R3]); their signing details and any production release signer are **[UNVERIFIED]**. | Unsigned release builds are recorded for the mirror ([R10]); signing arrangements for the Play distribution are **[UNVERIFIED]**. |
| Reproducibility | Dependency locking is configured ([app/build.gradle.kts:177](../app/build.gradle.kts#L177)) and the Gradle wrapper archive has a checksum ([gradle/wrapper/gradle-wrapper.properties:3](../gradle/wrapper/gradle-wrapper.properties#L3)). Separately, the prover's local checksum is explicitly not cross-toolchain binary equality ([DEVELOPMENT.md:59](DEVELOPMENT.md#L59)). Byte-identical Android release reproduction is **[UNVERIFIED]** here. | Dev/demo releases are recorded, but an independent byte-for-byte rebuild or source-to-distributed-artifact match is **[UNVERIFIED]** in [R3]. | Explicitly recorded as **not a reproducible build of the Play distribution**, despite publishing source ([R10]). |
| Endpoints | `release` selects `PROD`, `debug` selects `TEST`, and `local`/`local_mocks` select `LOCAL` ([app/build.gradle.kts:81](../app/build.gradle.kts#L81)). Provider/issuer addresses use `*.example.com` in `PROD`/`TEST` and loopback addresses in `LOCAL` ([app/build.gradle.kts:426](../app/build.gradle.kts#L426)). The `PROD` LOTL URL is separately configured as `https://ec.europa.eu/tools/lotl/eu-lotl.xml` ([app/build.gradle.kts:475](../app/build.gradle.kts#L475)). Availability was not checked. | Endpoint values and availability are not specified by the cited row: **[UNVERIFIED]** ([R3]). | All endpoints in the public mirror were recorded as `.example.invalid` placeholders ([R10]); deployed production addresses and availability are **[UNVERIFIED]**. |

## Source mirror versus reproducible build

A one-way source mirror publishes source from another development process. It does
not, by itself, establish which source revision, dependencies, configuration and
toolchain produced a distributed application. The German mirror's historical
description explicitly separates its public source from reproduction of the Play
distribution ([R10]).

For a procurement to rely on reproducibility, it would need a named source revision
and target artifact, complete dependency and toolchain inputs, build instructions
and generated/configuration inputs, and an independent clean rebuild with recorded
comparison results. The comparison must say whether it covers an unsigned package,
a signed release or a store-delivered artifact, and account for signing or store
transformations. Source availability, dependency pins and a checksum from one local
build alone do not supply that evidence. No app was rebuilt or binary-compared for
this document, and no release-signing operation was performed.

## The missing documented production pathway

The development guide describes an intended wallet instance with a WSCD, a
wallet-provider backend, an issuance plane over X-tee and a trust plane, while stating
that this production model is not implemented here
([DEVELOPMENT.md:195](DEVELOPMENT.md#L195)). It also documents a deployable RP PoC
profile, with external operator responsibilities, and explicitly says that profile
does not imply production certification ([DEVELOPMENT.md:185](DEVELOPMENT.md#L185)).
The historical production-pathway gap ([R60]) should therefore not be expanded into
a claim that the repository has no local deployment documentation.

For a national-wallet procurement, the missing evidence would need to cover:

1. **Certification accountability:** an identified provider, defined product and
   assessment scope, and documented responsibility for obtaining and maintaining
   the required assessment evidence. A build named `release` supplies none of that.
2. **Provisioning and service ownership:** a documented production arrangement for
   the wallet instance, provider, issuance and trust services, including onboarding
   responsibilities and actual environment configuration. Mocks and placeholder
   provider/issuer addresses do not establish that arrangement.
3. **Support and maintenance:** an accountable service owner, user-support channels,
   service commitments, escalation arrangements and responsibility for updates
   throughout the wallet's supported life.
4. **Release evidence:** a documented relationship between source and distributed
   artifacts, signing responsibility and reproducibility evidence at a stated scope.
   The configured release-signing hook is only one input to that process.

These are programme evidence requirements, not an assessment procedure, an estimate
or a finding about the current services of either comparator. Within the local
source and dated research evidence scope above, **no certification path exists in
this repository** ([DEVELOPMENT.md:195](DEVELOPMENT.md#L195), [R60]).

[R3]: research/2026-10-23-shared-appendices.md#L35
[R10]: research/2026-10-23-shared-appendices.md#L42
[R60]: research/2026-10-23-shared-appendices.md#L60
