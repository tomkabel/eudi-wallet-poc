package main

import (
	"bytes"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/x509"
	"encoding/json"
	"encoding/pem"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"

	"github.com/tomkabel/eudi-wallet-poc/verifier/go/internal/jose"
	"github.com/tomkabel/eudi-wallet-poc/verifier/go/oid4vp"
)

func TestPEMResponseKeyPublication(t *testing.T) {
	priv, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		t.Fatal(err)
	}
	sec1, err := x509.MarshalECPrivateKey(priv)
	if err != nil {
		t.Fatal(err)
	}
	pkcs8, err := x509.MarshalPKCS8PrivateKey(priv)
	if err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct {
		name string
		der  []byte
	}{
		{"EC PRIVATE KEY", sec1},
		{"PRIVATE KEY", pkcs8},
	} {
		t.Run(tc.name, func(t *testing.T) {
			data := pem.EncodeToMemory(&pem.Block{Type: tc.name, Bytes: tc.der})
			responseKey, err := loadResponseKey(data)
			if err != nil {
				t.Fatal(err)
			}
			// Request-signing and root keys still use the generic loader.
			requestKey, err := jose.LoadPEMKey(data)
			if err != nil {
				t.Fatal(err)
			}
			if requestKey.Alg != "" {
				t.Fatalf("request key acquired response alg %q", requestKey.Alg)
			}
			want := jose.ThumbprintB64(requestKey)
			if want == "" || jose.ThumbprintB64(responseKey) != want {
				t.Fatal("response algorithm changed the RFC 7638 thumbprint")
			}
			st := oid4vp.NewStore(time.Minute)
			defer st.Stop()
			p := &presenter{store: st, responseKey: responseKey, clientID: "rp",
				register: testRegister(t), registerService: "age-verification"}
			tp, err := responseKey.Thumbprint()
			if err != nil {
				t.Fatal(err)
			}
			s, err := st.New("rp", "https://rp.example/response", avQuery(), tp)
			if err != nil {
				t.Fatal(err)
			}
			if !s.RequireEncryptedResponse {
				t.Fatal("session does not require an encrypted response")
			}
			for _, path := range []string{"/present/jwks.json", "/present/request/" + s.ID} {
				w := httptest.NewRecorder()
				r := httptest.NewRequest(http.MethodGet, path, nil)
				if path == "/present/jwks.json" {
					p.handleJWKS(w, r)
				} else {
					p.handleRequest(w, r)
				}
				if w.Code != http.StatusOK {
					t.Fatalf("%s: status %d: %s", path, w.Code, w.Body.String())
				}
				if bytes.Contains(w.Body.Bytes(), []byte(`"d":`)) {
					t.Fatalf("%s published private key material", path)
				}
				var keys jose.JWKSet
				if path == "/present/jwks.json" {
					if err := json.Unmarshal(w.Body.Bytes(), &keys); err != nil {
						t.Fatal(err)
					}
				} else {
					var req authorizationRequest
					if err := json.Unmarshal(w.Body.Bytes(), &req); err != nil {
						t.Fatal(err)
					}
					if req.ClientMetadata == nil || req.ClientMetadata.JWKS == nil {
						t.Fatal("request omitted client_metadata.jwks")
					}
					keys = *req.ClientMetadata.JWKS
				}
				if len(keys.Keys) != 1 || keys.Keys[0].Alg != "ECDH-ES" {
					t.Fatalf("%s: keys = %+v, want one ECDH-ES key", path, keys.Keys)
				}
				if jose.ThumbprintB64(&keys.Keys[0]) != want {
					t.Fatalf("%s changed the published thumbprint", path)
				}
			}
		})
	}
}

func TestLoadResponseKeyRejectsInvalidPEM(t *testing.T) {
	if _, err := loadResponseKey([]byte("not a PEM key")); err == nil {
		t.Fatal("accepted an invalid response key")
	}
}
