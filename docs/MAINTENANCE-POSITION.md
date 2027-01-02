# Maintenance position and succession

Recorded **2027-01-01** against repository revision
`031fefa059e1e170e1ecb612b38c09f125b37cfc` (issue #82, Story 8.9 / FR47).

The fork plans to carry its own maintenance load while upstream activity remains
limited. “Upstream is dormant” is a maintenance judgement, not a published policy
or a promise that upstream will remain inactive. Dependency reviews and a
documented handover remain necessary even when the fork contains upstream's
commit history.

## Historical judgement and refreshed facts

[R10 in the 2026-10-23 research](research/2026-10-23-shared-appendices.md#a4)
described upstream as “one commit in 12 months, 0 open issues/PRs, 1 contributor”,
concluded that the fork “carries the whole maintenance load”, and recorded “the
fork has no second maintainer `[JUDGEMENT]`”. Preserve those figures as the
**2026-10-23 historical observation** and the maintenance conclusion as
`[JUDGEMENT]`; they are not upstream policy or a current contributor census.

| Claim | Source and status as of 2027-01-01 |
|---|---|
| One upstream commit in 12 months; one contributor | Historical R10 figures, not recounted for a new twelve-month window or refreshed contributor list: **current claim `[UNVERIFIED]`**. |
| Zero open upstream issues/PRs | Historical R10 figure. The supplied public GitHub repository response reports `open_issues_count: 0` (the aggregate includes pull requests); separate issue/PR lists were not inspected. Treat any more detailed current activity claim as `[UNVERIFIED]`. |
| Upstream is dormant; the fork carries the whole maintenance load | R10's historical `[JUDGEMENT]`, retained as a planning assumption. Latest commit and repository metadata do not establish an official maintenance or abandonment policy. |
| True upstream master | `open-eid/eudi-wallet-poc`, commit `0866e946874f666caa40e85acf8fc8fb22d71fc0`, committed **2026-05-26**, “Release v0.6.6”. |
| Fork master relative to true upstream | `tomkabel/eudi-wallet-poc`, commit `c292ae6413fcd19368741a21036144987650a5c9`: **0 behind, 191 ahead**. |
| Fork import branch relative to true upstream | `ee-eudiw-zk-import`, commit `031fefa059e1e170e1ecb612b38c09f125b37cfc`: **0 behind, 268 ahead**. |

The refreshed evidence was supplied on 2027-01-01 as
`issue-82-git-evidence.json`, `issue-82-upstream.json` and `issue-82-fork.json`
(task evidence outside this repository). The public repository responses identify
[open-eid as upstream](https://api.github.com/repos/open-eid/eudi-wallet-poc) and
[tomkabel as its fork](https://api.github.com/repos/tomkabel/eudi-wallet-poc).
The recorded SHAs, dates, aliases and ancestry counts were also checked against
the already-fetched local refs while writing this note. No new fetch was made.
These are dated observations, not continuously refreshed claims.

## Reproducing the ancestry comparison

In this checkout, **both `origin` and `fork` point to
`git@github.com:tomkabel/eudi-wallet-poc.git`**. Neither alias identifies the real
`open-eid` upstream. The general `AGENTS.md` description of `origin` does not match
this checkout; never push to `origin`. No remote configuration changes are needed.

The existing ref mapping used for the dated counts is:

| Local ref | Public source |
|---|---|
| `refs/backlog-run/20270101/upstream-master` | `open-eid/eudi-wallet-poc`, `refs/heads/master` |
| `refs/remotes/fork/master` | `tomkabel/eudi-wallet-poc`, `refs/heads/master` |
| `refs/remotes/fork/ee-eudiw-zk-import` | `tomkabel/eudi-wallet-poc`, `refs/heads/ee-eudiw-zk-import` |

From the repository root, these read-only commands reproduce the local check:

```sh
git remote -v
git show -s --format='%H %cI %s' refs/backlog-run/20270101/upstream-master refs/remotes/fork/master refs/remotes/fork/ee-eudiw-zk-import
git rev-list --left-right --count refs/backlog-run/20270101/upstream-master...refs/remotes/fork/master
git rev-list --left-right --count refs/backlog-run/20270101/upstream-master...refs/remotes/fork/ee-eudiw-zk-import
```

The last two results were `0 191` and `0 268`. The left column counts commits only
in upstream; the right counts commits only in the fork branch. A zero left count
and positive right count establish a **strict superset of commit history** for
each named fork branch at those SHAs. They do not show that every upstream feature
is unchanged, or establish compatibility or quality.

For a future network-enabled refresh, fetch the two **explicit public URLs** into
dedicated local refs. This leaves configured remotes and checked-out branches
alone; the `refs/maintenance-position/` namespace is local bookkeeping, not a
private repository. Use a complete, non-shallow history for the count.

```sh
git fetch --no-tags --no-recurse-submodules --no-write-fetch-head https://github.com/open-eid/eudi-wallet-poc.git refs/heads/master:refs/maintenance-position/upstream-master
git fetch --no-tags --no-recurse-submodules --no-write-fetch-head https://github.com/tomkabel/eudi-wallet-poc.git refs/heads/master:refs/maintenance-position/fork-master refs/heads/ee-eudiw-zk-import:refs/maintenance-position/fork-import
git show -s --format='%H %cI %s' refs/maintenance-position/upstream-master refs/maintenance-position/fork-master refs/maintenance-position/fork-import
git rev-list --left-right --count refs/maintenance-position/upstream-master...refs/maintenance-position/fork-master
git rev-list --left-right --count refs/maintenance-position/upstream-master...refs/maintenance-position/fork-import
```

If fetching multiple configured aliases elsewhere, Git's syntax is
`git fetch --multiple origin fork`. Here that would fetch the same fork twice;
comparing those aliases cannot establish the upstream relationship. Record the
refresh date, source URLs, SHAs and counts together, and revise the superset claim
if the left count becomes nonzero.

## Dependency handling

R10's shorthand “vendors what it needs” does not describe all dependencies.
The following describes the checked-in configuration at the revision above.

| Component | Pin and handling |
|---|---|
| Go module | [`verifier/go/go.mod`](../verifier/go/go.mod) declares Go 1.26 and has no third-party requirements. Its Go dependencies are standard-library-only; there are no vendored external Go modules. The verifier's native Rust/Longfellow dependency is separate. |
| Longfellow prover and native verifier | [`verifier/zkverify-ffi/longfellow-rev.txt`](../verifier/zkverify-ffi/longfellow-rev.txt) pins `61a8a735964d1b22bccf79bf14ef6767249cdf92`. `make deps` calls [`scripts/bootstrap-longfellow.sh`](../scripts/bootstrap-longfellow.sh) to fetch `google/longfellow-zk` into the sibling **`../longfellow-zk`** and check out that revision. It is fetched, not vendored or a submodule. The FFI uses a relative path dependency; retain the sibling directory name. |
| Rust crate dependencies | [`zk-age-poc/prover.Cargo.lock`](../zk-age-poc/prover.Cargo.lock) is copied into the sibling by `scripts/prover-examples-install.sh` for the prover's `--locked` build. [`verifier/zkverify-ffi/Cargo.lock`](../verifier/zkverify-ffi/Cargo.lock) records the FFI crate resolution. These lockfiles do not replace the separate Longfellow revision pin. |
| Android libraries and plugins | [`gradle/libs.versions.toml`](../gradle/libs.versions.toml) records versions, including Multipaz **0.99.0**. [`app/build.gradle.kts`](../app/build.gradle.kts) constrains the related Multipaz artifacts to that version. Libraries are resolved from the repositories in [`settings.gradle.kts`](../settings.gradle.kts); version pins do not make them vendored. |
| Android Maven mirror | `settings.gradle.kts` selects the fork's published Maven mirror for specific groups. [`.github/maven-mirror/manifest.json`](../.github/maven-mirror/manifest.json) records artifact hashes. The `cose-java` snapshot has checked-in files under [`.github/maven-mirror/vendored/`](../.github/maven-mirror/vendored/); other mirror artifacts are fetched from their recorded sources. This is a selective mirror, not an offline copy of every Android dependency. |
| Python | [`pyproject.toml`](../pyproject.toml) and [`uv.lock`](../uv.lock) record the dependencies. The current `make py-deps` uses `uv sync --locked --only-group ci --only-group lint`; upgrades must update the declared inputs and lock together. |
| Toolchains | [`mise.toml`](../mise.toml) records Go 1.26, Python 3.12, Ruff 0.16.6, Rust 1.95.0 and uv 0.13.7 for local work. CI takes Go from `go.mod`; its Rust version follows the runner rather than an explicit install pin. JDK **17** is selected by the Android build/workflow, not pinned in `mise.toml`. The [Gradle wrapper](../gradle/wrapper/gradle-wrapper.properties) pins Gradle **8.11.1** and its distribution checksum. |

## Routine maintenance and upgrade review

The proposed routine is a **monthly review**, plus a review when upstream or a
dependency publishes a relevant release. This is a proposed cadence, not a claim
that reviews have already happened or an upstream support commitment. Record the
review date and outcome, including a decision to keep a pin unchanged.

Review upstream history and release notes, then propose small dependency changes
with the affected version declarations, lockfiles, mirror metadata or toolchain
configuration updated together. Keep Android versions in the catalog and its
existing constraints consistent. Rebuild the native dependencies when their
revision, crate resolution or toolchain changes. This note changes no pins.

The canonical post-upgrade checks are **`make doctor`**, **`make check`**, and
**`./gradlew :app:testLocal_mocksUnitTest`** with JDK 17. The definitions in
[`Makefile`](../Makefile), [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)
and [`.github/workflows/app.yml`](../.github/workflows/app.yml) are authoritative;
[DEVELOPMENT.md](DEVELOPMENT.md) and [tests/README.md](../tests/README.md) describe
prerequisites and additional native/Android checks for the affected paths.
Follow the repository's bounded-batch instructions when running checks. Record
which checks actually ran and their results; this documentation change did not
run them and supplies no new build, compatibility or security assurance.

## Single-maintainer condition and succession

**Planning condition `[JUDGEMENT]`: while no second maintainer has explicitly
accepted responsibility, the current maintainer carries the fork's maintenance
load.** A current collaborator roster was not refreshed (`[UNVERIFIED]` as of
2027-01-01). The repository snapshot has **no `CODEOWNERS` file**, so it names no
second reviewer through that mechanism. This is not proof that no other
contributor exists or that nobody could help.

A successor or second maintainer needs an agreed handover of:

1. **Access and responsibility:** repository-owner approval for their own fork
   access and review/merge role; an inventory of who owns CI configuration and
   the Maven mirror; confirmation of which public repository and branches are
   maintained. Preserve the rule to push only to `fork`, never to `origin`.
2. **Build knowledge:** the toolchain/catalog/lockfile locations above, the
   Longfellow sibling layout, Android JDK/SDK prerequisites, and the canonical
   checks. Reproduce the build from the documented setup and record any missing
   prerequisites or checks before accepting maintenance responsibility.
3. **Documentation and open work:** [the document index](README.md),
   [development guide](DEVELOPMENT.md), [test guide](../tests/README.md),
   [conformity record](CONFORMITY.md), [R10](research/2026-10-23-shared-appendices.md#a4)
   and [Story 8.9 / the backlog](../_bmad-output/planning-artifacts/epics.md#story-89-upstream-dormancy-maintenance-position),
   plus the latest upstream comparison and upgrade-review record.

The handover concerns access roles, build knowledge and records; it excludes
credentials, private keys and deployment operations. Once someone accepts the
second-maintainer role, record the responsibility and review arrangements and
update this condition. Finding that person or a successor organisation is
outside this note's scope.
