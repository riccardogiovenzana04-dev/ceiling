"""Archil: the shared evidence folder between the MGA and the insurer.

The MGA's files are uploaded under programs/<program_id>/<month>/..., each file's SHA-256 goes into
the audit log, and a sandbox command (disk.exec) lists and fingerprints them independently.
If Archil is unreachable the app keeps working on local copies and says "Archil offline".
A hash proves a file wasn't changed after upload, not that the MGA's statement is genuine.
"""
import hashlib
import os

ARCHIL_OK = bool(os.environ.get("ARCHIL_API_KEY") and os.environ.get("ARCHIL_DISK_ID"))
_disk = None


def _get_disk():
    global _disk
    if _disk is None:
        from archil import Archil
        _disk = Archil(timeout=120).disks.get(os.environ["ARCHIL_DISK_ID"])
    return _disk


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def upload(program_id: str, files: dict) -> dict:
    """Upload a month's files. Returns {key: sha256}, plus where they live."""
    hashes = {}
    online = ARCHIL_OK
    for rel, text in files.items():
        key = f"programs/{program_id}/{rel}"
        data = text.encode()
        hashes[key] = sha256(data)
        if online:
            try:
                _get_disk().put_object(key, data, content_type="text/plain")
            except Exception:
                online = False
    return {"hashes": hashes, "archil": online}


def sandbox_fingerprint(program_id: str, month: str) -> str | None:
    """Ask Archil's isolated sandbox to fingerprint the month's files on the disk itself."""
    if not ARCHIL_OK:
        return None
    try:
        r = _get_disk().exec(
            f"cd /mnt/archil/programs/{program_id}/{month} && find . -type f | sort | xargs sha256sum",
            timeout_seconds=90,
        )
        return (getattr(r, "stdout", "") or "").strip()
    except Exception as e:  # keep the demo running
        return f"sandbox unavailable: {type(e).__name__}"


def read(key: str) -> bytes | None:
    if not ARCHIL_OK:
        return None
    try:
        return _get_disk().get_object(key)
    except Exception:
        return None


def tamper(key: str) -> bool:
    """Demo only: play the MGA quietly editing a statement after it was submitted."""
    data = read(key)
    if data is None:
        return False
    edited = data.decode().replace("Transfer to MGA operating", "Bank fee refund adjustment")
    _get_disk().put_object(key, edited.encode(), content_type="text/plain")
    return True
