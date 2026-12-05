import base64
import hashlib
import json

import pytest

from app.keyvault import decrypt_secret, encrypt_secret, master_key_from_env, public_view


MASTER_KEY = bytes(range(32))
TENANT = "harbor"
SECRET = "demo-key-銀行-0731"


def test_aes_record_round_trip_random_nonce_and_plaintext_free_public_view():
    first = encrypt_secret(SECRET, MASTER_KEY, TENANT)
    second = encrypt_secret(SECRET, MASTER_KEY, TENANT)
    fingerprint = hashlib.sha256(SECRET.encode("utf-8")).hexdigest()[:12]

    nonces = []
    ciphertexts = []
    for record in (first, second):
        assert set(record) == {
            "alg", "tenant_id", "nonce_b64", "ciphertext_b64", "last4", "fingerprint"
        }
        assert record["alg"] == "AES-256-GCM"
        assert record["tenant_id"] == TENANT
        assert SECRET not in json.dumps(record, ensure_ascii=False)
        nonce = base64.urlsafe_b64decode(record["nonce_b64"])
        ciphertext = base64.urlsafe_b64decode(record["ciphertext_b64"])
        assert len(nonce) == 12
        assert SECRET.encode("utf-8") not in ciphertext
        assert decrypt_secret(record, MASTER_KEY, TENANT) == SECRET
        assert record["last4"] == "0731"
        assert record["fingerprint"] == fingerprint
        assert public_view(record) == {"set": True, "last4": "0731", "fingerprint": fingerprint}
        nonces.append(nonce)
        ciphertexts.append(ciphertext)
    assert nonces[0] != nonces[1]
    assert ciphertexts[0] != ciphertexts[1]


def test_unset_public_view():
    # SPEC-AMBIGUOUS: An unset public view has null last4 and fingerprint.
    assert public_view(None) == {"set": False, "last4": None, "fingerprint": None}


def test_ciphertext_cannot_be_moved_to_another_tenant_even_if_relabeled():
    record = encrypt_secret(SECRET, MASTER_KEY, TENANT)
    other_tenant = "another-insurer"

    with pytest.raises(ValueError):
        decrypt_secret(record, MASTER_KEY, other_tenant)

    copied_record = {**record, "tenant_id": other_tenant}
    with pytest.raises(ValueError):
        decrypt_secret(copied_record, MASTER_KEY, other_tenant)


def test_wrong_master_key_is_rejected():
    record = encrypt_secret(SECRET, MASTER_KEY, TENANT)

    with pytest.raises(ValueError):
        decrypt_secret(record, bytes(reversed(MASTER_KEY)), TENANT)


def test_ciphertext_bit_flip_fails_authentication():
    record = encrypt_secret(SECRET, MASTER_KEY, TENANT)
    encoded = record["ciphertext_b64"]
    ciphertext = bytearray(base64.urlsafe_b64decode(encoded))
    ciphertext[0] ^= 1
    encode = base64.urlsafe_b64encode if "-" in encoded or "_" in encoded else base64.b64encode
    tampered = {**record, "ciphertext_b64": encode(ciphertext).decode("ascii")}

    with pytest.raises(ValueError):
        decrypt_secret(tampered, MASTER_KEY, TENANT)


def test_master_key_from_env_decodes_urlsafe_base64_and_handles_unset(monkeypatch):
    monkeypatch.delenv("CEILING_MASTER_KEY", raising=False)
    assert master_key_from_env() is None

    key_with_urlsafe_chars = b"\xfb\xff" * 16
    encoded = base64.urlsafe_b64encode(key_with_urlsafe_chars).decode("ascii")
    assert "-" in encoded and "_" in encoded
    monkeypatch.setenv("CEILING_MASTER_KEY", encoded)
    assert master_key_from_env() == key_with_urlsafe_chars


@pytest.mark.parametrize(
    "encoded", ["invalid base64!", base64.urlsafe_b64encode(b"x" * 31).decode("ascii"),
                base64.urlsafe_b64encode(b"x" * 33).decode("ascii")]
)
def test_master_key_rejects_bad_encoding_and_wrong_lengths(encoded, monkeypatch):
    monkeypatch.setenv("CEILING_MASTER_KEY", encoded)
    with pytest.raises(ValueError):
        master_key_from_env()
