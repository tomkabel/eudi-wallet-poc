# Algorithm inventory against ECCG ACM v2.0

## Scope and sources

This documentary inventory addresses Issue #69 / Story 7.7 (FR36): the presence
of four named non-ZKP primitives in the public wallet and verifier source, and
their catalogue locations. It is not a security, strength, parameter-conformance
or certification review. Catalogue names do not establish implementation
conformance or approval of a protocol or proof system. No catalogue conditions,
mathematical assumptions or hardness are assessed here.

- **Source snapshot:** `031fefa059e1e170e1ecb612b38c09f125b37cfc`.
  The references below identify source declarations or calls at that commit;
  they are presence evidence, not evidence of runtime execution or an exhaustive
  inventory of algorithms and dependencies.
- **Checked on:** 1 January 2027, using the supplied read-only primary PDF text
  extraction and ENISA publication-page capture. Page numbers below are the
  printed pages of the 53-page PDF, which match its PDF page numbers.
- **Historical catalogue baseline:** ECCG, [*Agreed Cryptographic Mechanisms*,
  Version 2.0][acm-v2], cover dated April 2025. This is the edition named in
  [`spec/EE-EUDIW-TS-1.0.md:637`](../spec/EE-EUDIW-TS-1.0.md#L637)
  (`ZKP_08`) and requested for this inventory.
- **Publication status:** the supplied [ENISA publication record][enisa]
  lists version 3 under **Applicable version**, dated **3 December 2026**, and
  version 2 under **Archive**, dated **6 May 2025**. Version 2 is not the current
  publication. Version 3's catalogue contents are outside this inventory.

## Four-primitive catalogue map

**Checked** means the named entry and its location were read in the primary v2
text. It does not mean the implementation meets that entry's conditions.
`[UNVERIFIED]` marks a direct mapping that has not been established; a related
family entry is identified separately from the JOSE algorithm identifier.

| Primitive | Source presence at the snapshot | ACM v2.0 catalogue location and mapping status |
|---|---|---|
| **P-256** | Android response-key curve check: [`app/src/main/kotlin/ee/cyber/wallet/domain/presentation/HaipResponsePolicy.kt:36`](../app/src/main/kotlin/ee/cyber/wallet/domain/presentation/HaipResponsePolicy.kt#L36), `Curve.P_256`. Go response-key generation: [`verifier/go/internal/jose/jwk.go:36`](../verifier/go/internal/jose/jwk.go#L36), `ecdh.P256().GenerateKey`. | **Checked:** §4.3, “Discrete Logarithm in Elliptic Curves” (starts p. 27), entry **NIST P-256**, p. **28**. This maps the curve name only. |
| **ECDH-ES** | Android declares `JWEAlgorithm.ECDH_ES`: [`app/src/main/kotlin/ee/cyber/wallet/domain/presentation/HaipResponsePolicy.kt:27`](../app/src/main/kotlin/ee/cyber/wallet/domain/presentation/HaipResponsePolicy.kt#L27). The Python holder and Go verifier instead name the JOSE variant `ECDH-ES+A256KW`: [`wallet/present.py:118`](../wallet/present.py#L118), [`verifier/go/internal/jose/jwe.go:21`](../verifier/go/internal/jose/jwe.go#L21). | **Not explicitly named in v2; direct JOSE mapping [UNVERIFIED].** **Checked related family only:** §5.4, “Key Establishment and Key Encapsulation” (starts p. 34), entry **DH**, p. **35**. That entry is not an explicit listing of `ECDH-ES` or `ECDH-ES+A256KW`; this inventory does not equate either JOSE identifier with it. |
| **AES-GCM** | Android codec names `AES/GCM/NoPadding`: [`app/src/main/kotlin/ee/cyber/wallet/security/AesGcmStreamCodec.kt:80`](../app/src/main/kotlin/ee/cyber/wallet/security/AesGcmStreamCodec.kt#L80). Go constructs AES and GCM: [`verifier/go/internal/jose/jwe.go:348`](../verifier/go/internal/jose/jwe.go#L348), `aes.NewCipher`, and [`verifier/go/internal/jose/jwe.go:352`](../verifier/go/internal/jose/jwe.go#L352), `cipher.NewGCM`. | **Checked:** **AES**, §2.1, “Block Ciphers”, p. **12**; **GCM**, §3.5, “Authenticated Encryption”, p. **20**. These are the primitive and mode entries, not a certification of a JOSE identifier or local parameter choices. |
| **SHA-256** | Python holder hashes handover information: [`wallet/present.py:52`](../wallet/present.py#L52), `hashlib.sha256`. Go verifier does likewise: [`verifier/go/oid4vp/transcript.go:95`](../verifier/go/oid4vp/transcript.go#L95), `sha256.Sum256`. | **Checked:** §2.3, “Hash Functions”, p. **13**, **SHA-2** entry, **SHA-256** variant. This maps the hash name only. |

## ZKP listing gap and limits

ACM v2.0 contains no catalogue listing for a ZKP, anonymous-credential, BBS or
other zero-knowledge scheme. **`longfellow-libzk-v1` is not claimed as
ECCG-covered.** The wallet's use of that identifier is visible at
[`app/src/main/kotlin/ee/cyber/wallet/domain/presentation/SignedCircuitList.kt:33`](../app/src/main/kotlin/ee/cyber/wallet/domain/presentation/SignedCircuitList.kt#L33).
The primitive entries above do not establish catalogue coverage of that proof
system.

The absence finding is bounded to the supplied v2 primary-PDF text extraction:
the contents on pp. 3–4 and the cited catalogue entries were checked, and
case-insensitive whole-text searches found no `ECDH-ES` (including space/hyphen variants), `ZKP`
or `ZKPs`, `zero knowledge` (including space/hyphen variants), `anonymous`,
`credential`, `BBS` or `longfellow`. This establishes a name/listing gap in that
edition. Text search can miss alternate names or non-text material; no semantic
equivalence, implementation conformance or conclusion about v3 is inferred.

For historical public background, see
[`analysis/ZKP08-ANALYSIS.md`](analysis/ZKP08-ANALYSIS.md) and the specification's
[§10.3](../spec/EE-EUDIW-TS-1.0.md#103-the-zkp_08-problem-stated-plainly).
Their security assessments are not reproduced or adopted here; use the ENISA
publication evidence above for version status. Resolving the interpretation of
`ZKP_08` remains outside Issue #69 (Story 8.1 / Issue #74). Recheck this map when
the source snapshot or selected catalogue edition changes.

[acm-v2]: https://certification.enisa.europa.eu/document/download/a845662b-aee0-484e-9191-890c4cfa7aaa_en?filename=ECCG%20Agreed%20Cryptographic%20Mechanisms%20version%202.pdf
[enisa]: https://certification.enisa.europa.eu/publications/eucc-guidelines-cryptography_en
