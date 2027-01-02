package jose

import (
	"encoding/json"
	"errors"
	"strings"
	"testing"
)

// Generated with jwcrypto 1.6.1 (uv.lock) after make py-deps, 2027-01-02.
// Only the existing RFC 7520 recipient's public coordinates enter the generator:
//
/*
from jwcrypto import jwk, jwe
from importlib.metadata import version
import json

assert version("jwcrypto") == "1.6.1"
key = jwk.JWK(kty="EC", crv="P-256",
              x="Ze2loSV3wrroKUN_4zhwGhCqo3Xhu1td4QjeQ5wIVR0",
              y="HlLtdXARY_f55A3fnzQbPcm6hgr34Mp8p-nuzQCE0Zw")
for alg in ("ECDH-ES", "ECDH-ES+A256KW"):
    for party in (False, True):
        header = {"alg": alg, "enc": "A256GCM"}
        if party:
            header.update(apu="QWxpY2U", apv="Qm9i")
        token = jwe.JWE(b"independent JOSE interoperability", recipient=key,
                        protected=header).serialize(compact=True)
        print(json.dumps({"alg": alg, "party": party, "token": token}))
*/
// Random ephemerals/IVs are fixed below; regeneration produces different tokens.
var jwcryptoTokens = []struct {
	name  string
	token string
}{
	{"direct_no_party_info", "eyJhbGciOiJFQ0RILUVTIiwiZW5jIjoiQTI1NkdDTSIsImVwayI6eyJjcnYiOiJQLTI1NiIsImt0eSI6IkVDIiwieCI6IndoUVQ5ZkhxWEJ2OW9yY1U0RnFtVE4zQVJ6czFBUVZrVGJPMGtnUU1YTGciLCJ5IjoiQ0ZnZEdZamN6RTlJWWVmTmZNNFU1d2x1eHppTlZ0a0piRTZ1Tk1sN3Y3SSJ9fQ..j8ntvSIyWTEVd-7_.mKoYBxdp2pF0fJ4lG9CnkXX77EhdSmzILlKDPh-AMj2-.Olxs9UibkbQd5NttaMBJgw"},
	{"direct_party_info", "eyJhbGciOiJFQ0RILUVTIiwiYXB1IjoiUVd4cFkyVSIsImFwdiI6IlFtOWkiLCJlbmMiOiJBMjU2R0NNIiwiZXBrIjp7ImNydiI6IlAtMjU2Iiwia3R5IjoiRUMiLCJ4Ijoiby04WVM4VmJrLU0xN2FRVXVMUnpUTlhOU0NWNlEtb2NvYjNtLUI2V2QtRSIsInkiOiJrNVNCV2dMeEpxbklZaTc1MFZmZW1pc3NaY25XMkwteFhBWXV3OVhoMWhvIn19..bpQRfITS8nIbAqrL.Wrl7yH8L8sIhM7Ly0vWSQhvM4SWtqKcqKA7vQxmLx32g.eAEQHvJe4p07jd2wmdHruQ"},
	{"wrapped_no_party_info", "eyJhbGciOiJFQ0RILUVTK0EyNTZLVyIsImVuYyI6IkEyNTZHQ00iLCJlcGsiOnsiY3J2IjoiUC0yNTYiLCJrdHkiOiJFQyIsIngiOiJ1M2lQelUyZ09VZjYtRUVfMGh0M2l5Q2c1cEZzZ2trLWhBZUcxeVR1Mk9JIiwieSI6Im1YeG1idEpaeVJsUkJvRWhTTmFYT3FDd0hvMnZ4WkUzbEJ0YlBwTGxZXzQifX0.WkndHI4U_9z895NdpS-nkcUYfaJnPH-uZtx_09JgWvTWKNQhit1-kg.4u1gTlzdMPPBqyiY.dDFTUQzsU2U277NvU5aTlWp1myI4RhX12mVo_0CzbMPi.LFh_CZttze_TdA1Ew5dbLQ"},
	{"wrapped_party_info", "eyJhbGciOiJFQ0RILUVTK0EyNTZLVyIsImFwdSI6IlFXeHBZMlUiLCJhcHYiOiJRbTlpIiwiZW5jIjoiQTI1NkdDTSIsImVwayI6eyJjcnYiOiJQLTI1NiIsImt0eSI6IkVDIiwieCI6ImJ0NjV1QVQzSHl1U1pzQ2hIV3h1X3pGTFVlZGZadDhRUXVQamN1eFF2X0kiLCJ5IjoiVFk2ckw0OTNTQjVxQXJob3VaN1FNZDlBWnNsY0UxTTdicXZmd3VFbkRocyJ9fQ.yTPcdap9CWJxRcf3mebjkA0an9qNGe1xtHGpeYIOYicz0nZdmBtltg.UL6THerR6aQHkueU.43kr6S-v0H2f-xwlatTQBkPWjEwoaqOr7AqsJeMdfz8Q.P6zoODrTCWm4voO5m0k6sA"},
}

func jwcryptoRecipient(t *testing.T) JWK {
	t.Helper()
	// Same RFC 7520 recipient as TestJWEDecryptsForeignLibToken; no new secret.
	var recipient JWK
	if err := json.Unmarshal([]byte(`{"kty":"EC","crv":"P-256",
        "x":"Ze2loSV3wrroKUN_4zhwGhCqo3Xhu1td4QjeQ5wIVR0",
        "y":"HlLtdXARY_f55A3fnzQbPcm6hgr34Mp8p-nuzQCE0Zw",
        "d":"r_kHyZ-a06rmxM3yESK84r1otSg-aQcVStkRhA-iCM8"}`), &recipient); err != nil {
		t.Fatal(err)
	}
	return recipient
}

func TestJWEDecryptsJWCrypto(t *testing.T) {
	recipient := jwcryptoRecipient(t)
	for _, tc := range jwcryptoTokens {
		t.Run(tc.name, func(t *testing.T) {
			got, err := Decrypt(&recipient, tc.token)
			if err != nil {
				t.Fatalf("Decrypt: %v", err)
			}
			if string(got) != "independent JOSE interoperability" {
				t.Fatalf("plaintext = %q", got)
			}
		})
	}
}

func TestJWEPartyInfoValidation(t *testing.T) {
	recipient := jwcryptoRecipient(t)
	for _, tc := range jwcryptoTokens {
		for _, member := range []string{"apu", "apv"} {
			for _, value := range []string{"!", "QWxpY2U=", b64([]byte("changed"))} {
				t.Run(tc.name+"/"+member+"/"+value, func(t *testing.T) {
					parts := strings.Split(tc.token, ".")
					raw, err := unb64(parts[0])
					if err != nil {
						t.Fatal(err)
					}
					var header map[string]any
					if err := json.Unmarshal(raw, &header); err != nil {
						t.Fatal(err)
					}
					header[member] = value
					raw, err = json.Marshal(header)
					if err != nil {
						t.Fatal(err)
					}
					parts[0] = b64(raw)
					want := ErrParse
					if value == b64([]byte("changed")) {
						want = ErrDecrypt
					}
					if _, err := Decrypt(&recipient, strings.Join(parts, ".")); !errors.Is(err, want) {
						t.Fatalf("Decrypt with %s=%q: %v, want %v", member, value, err, want)
					}
				})
			}
		}
	}
}
