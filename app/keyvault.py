"""Write-only storage for the insurer's own model API key. Spec: docs/BACKEND_SPEC.md section 7.

AES-256-GCM, random nonce, tenant ID bound in as associated data: a ciphertext copied into another
insurer's record will not decrypt. The master key lives only in the server's environment
(CEILING_MASTER_KEY), never in MongoDB, so a database dump alone reveals nothing. No API returns the key.
"""
import base64
import hashlib
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def encrypt_secret(plaintext: str, master_key: bytes, tenant_id: str) -> dict:
    nonce = os.urandom(12)
    ct = AESGCM(master_key).encrypt(nonce, plaintext.encode(), tenant_id.encode())
    return {"alg": "AES-256-GCM", "tenant_id": tenant_id,
            "nonce_b64": base64.b64encode(nonce).decode(), "ciphertext_b64": base64.b64encode(ct).decode(),
            "last4": plaintext[-4:], "fingerprint": hashlib.sha256(plaintext.encode()).hexdigest()[:12]}


def decrypt_secret(record: dict, master_key: bytes, tenant_id: str) -> str:
    try:
        nonce = base64.b64decode(record["nonce_b64"])
        ct = base64.b64decode(record["ciphertext_b64"])
        return AESGCM(master_key).decrypt(nonce, ct, tenant_id.encode()).decode()
    except (InvalidTag, KeyError, ValueError, TypeError) as e:
        raise ValueError("cannot decrypt: wrong key, wrong tenant, or changed ciphertext") from e


def public_view(record) -> dict:
    if not record:
        return {"set": False, "last4": None, "fingerprint": None}
    return {"set": True, "last4": record.get("last4"), "fingerprint": record.get("fingerprint")}


def master_key_from_env():
    raw = os.environ.get("CEILING_MASTER_KEY", "").strip()
    if not raw:
        return None
    try:
        key = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
    except Exception as e:
        raise ValueError("CEILING_MASTER_KEY is not valid base64") from e
    if len(key) != 32:
        raise ValueError("CEILING_MASTER_KEY must decode to 32 bytes")
    return key
