package jose

import "testing"

// RFC 7518 Appendix C gives Z and the resulting 128-bit key explicitly.
func TestConcatKDFRFC7518AppendixC(t *testing.T) {
	z := []byte{158, 86, 217, 29, 129, 113, 53, 211, 114, 131, 66, 131, 191, 132,
		38, 156, 251, 49, 110, 163, 218, 128, 106, 72, 246, 218, 167, 121, 140, 254, 144, 196}
	key, err := concatKDF(z, []byte("A128GCM"), []byte("Alice"), []byte("Bob"), 128)
	if err != nil {
		t.Fatal(err)
	}
	if got := b64(key); got != "VqqN6vgjbSBcIijNcacQGg" {
		t.Fatalf("derived key = %s, want VqqN6vgjbSBcIijNcacQGg", got)
	}
}
