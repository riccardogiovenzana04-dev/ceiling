"""Bank-feed signatures. In the demo the 'bank' signs each statement with a key the MGA never holds,
so an MGA that edits a statement after it arrives breaks the signature. Production: the bank's own
signed file feed (BAI2 over SFTP) or Open Banking, delivered straight to Ceiling."""
import hashlib
import hmac
import os


def sign(data: bytes, key: bytes) -> str:
    return hmac.new(key, data, hashlib.sha256).hexdigest()


def verify(data: bytes, signature_hex, key: bytes) -> bool:
    try:
        expected = sign(data, key)
        given = signature_hex.decode() if isinstance(signature_hex, bytes) else str(signature_hex)
        return hmac.compare_digest(expected, given.strip().lower())
    except Exception:
        return False


def bank_key() -> bytes:
    return os.environ.get("BANK_FEED_KEY", "demo-bank-feed-key").encode()
