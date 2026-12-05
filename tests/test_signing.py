import pytest

from app import signing


def test_sign_matches_known_hmac_sha256_vector():
    key = bytes([0x0B]) * 20
    expected = "b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7"

    assert signing.sign(b"Hi There", key) == expected
    assert signing.verify(b"Hi There", expected, key) is True
    assert signing.verify(b"Hi There", expected, b"different key") is False


@pytest.mark.parametrize("signature", ["", "a" * 63, "a" * 65, "z" * 64, "é" * 64, "f" * 64])
def test_verify_rejects_bad_signatures_without_raising(signature):
    assert signing.verify(b"bank-feed", signature, b"test key") is False


def test_one_changed_byte_breaks_an_actual_bank_feed_signature(write_evidence):
    root, _ = write_evidence("2026-01")
    path = root / "bank-feed/2026-01.csv"
    signature = (root / "bank-feed/2026-01.csv.sig").read_text(encoding="ascii")
    original = path.read_bytes()
    key = b"demo-bank-feed-key"
    assert signing.verify(original, signature, key) is True

    offset = original.index(b"120000")
    path.write_bytes(original[:offset] + b"9" + original[offset + 1 :])
    assert signing.verify(path.read_bytes(), signature, key) is False


def test_bank_key_default_and_utf8_env_override(monkeypatch):
    monkeypatch.delenv("BANK_FEED_KEY", raising=False)
    assert signing.bank_key() == b"demo-bank-feed-key"

    monkeypatch.setenv("BANK_FEED_KEY", "clé-銀行")
    assert signing.bank_key() == "clé-銀行".encode("utf-8")
