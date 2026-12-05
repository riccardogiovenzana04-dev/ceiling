"""Archil: where the MGA's files and the bank feed land, and where they are inspected.

- Files go to the Archil disk under programs/<program_id>/<relpath>. Each file's SHA-256 goes into the log.
- The inspector (app/inspector.py, standard library only) runs INSIDE an Archil sandbox that mounts only
  this program's folder, read-only, with all outbound network denied. The MGA's files are parsed there,
  never in the app that holds the database and API keys.
- Fallbacks, shown in the UI: "archil-disk" (disk.exec) if a sandbox can't start, "local" if Archil is
  unreachable. A local mirror under var/evidence/ is always written so the demo survives bad wifi.
"""
import base64
import hashlib
import json
import os
import threading
from pathlib import Path

from . import inspector as _inspector

ARCHIL_OK = bool(os.environ.get("ARCHIL_API_KEY") and os.environ.get("ARCHIL_DISK_ID"))
LOCAL_ROOT = Path(__file__).resolve().parent.parent / "var" / "evidence"
INSPECTOR_SRC = Path(_inspector.__file__).read_bytes()
_disk = None
_sandboxes = {}
_sb_lock = threading.Lock()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mode() -> str:
    m = os.environ.get("INSPECT_MODE", "").strip().lower()
    if m in ("sandbox", "disk", "local"):
        return m if (m == "local" or ARCHIL_OK) else "local"
    return "sandbox" if ARCHIL_OK else "local"


def _get_disk():
    global _disk
    if _disk is None:
        import archil
        _disk = archil.get_disk(os.environ["ARCHIL_DISK_ID"])
    return _disk


def local_dir(program_id: str) -> Path:
    return LOCAL_ROOT / program_id


def upload(program_id: str, files: dict) -> dict:
    """Store a month's files on Archil (and the local mirror). Returns {"hashes": {rel: sha}, "archil": bool}."""
    online = ARCHIL_OK and mode() != "local"
    hashes = {}
    for rel, data in files.items():
        hashes[rel] = sha256(data)
        p = local_dir(program_id) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        if online:
            try:
                _get_disk().put_object(f"programs/{program_id}/{rel}", data, "text/plain")
            except Exception:
                online = False
    return {"hashes": hashes, "archil": online}


def read(program_id: str, rel: str, archil_copy: bool = True):
    if archil_copy and ARCHIL_OK and mode() != "local":
        try:
            return _get_disk().get_object(f"programs/{program_id}/{rel}")
        except Exception:
            pass
    p = local_dir(program_id) / rel
    return p.read_bytes() if p.is_file() else None


def write(program_id: str, rel: str, data: bytes, archil_copy: bool = True):
    """Demo only (the tamper button): plays Coastline editing a file after submitting it."""
    p = local_dir(program_id) / rel
    p.write_bytes(data)
    if archil_copy and ARCHIL_OK and mode() != "local":
        try:
            _get_disk().put_object(f"programs/{program_id}/{rel}", data, "text/plain")
        except Exception:
            pass


def _command(root: str, month: str, terms: dict, verified: list) -> str:
    b64 = base64.b64encode(INSPECTOR_SRC).decode()
    args = " ".join("'" + json.dumps(x).replace("'", "'\\''") + "'" for x in (terms, verified))
    return (f"mkdir -p /tmp/ceiling && echo {b64} | base64 -d > /tmp/ceiling/inspector.py && "
            f"python3 /tmp/ceiling/inspector.py {root} {month} {args}")


def _sandbox(program_id: str):
    with _sb_lock:
        sb = _sandboxes.get(program_id)
        if sb is not None:
            return sb
        import archil
        sb = archil.create_sandbox(
            name=f"ceiling-{program_id}"[:60], base_image="python:3.13",
            max_ttl_seconds=1800, idle_ttl_seconds=300, on_timeout="delete",
            labels={"app": "ceiling", "tenant": "harbor"},
            # Only this program's folder, read-only. One insurer's sandbox never sees another's files.
            mounts=[archil.SandboxMountSpec(disk=os.environ["ARCHIL_DISK_ID"], path="/mnt/evidence",
                                            subdirectory=f"programs/{program_id}", read_only=True)],
            # The inspector needs no network at all.
            network=archil.SandboxNetwork(egress=archil.SandboxEgressPolicy(default="deny", allow=[])))
        _sandboxes[program_id] = sb
        return sb


def stop_sandbox(program_id: str):
    with _sb_lock:
        sb = _sandboxes.pop(program_id, None)
    if sb is not None:
        try:
            sb.stop()
            sb.delete()
        except Exception:
            pass


def run_inspector(program_id: str, month: str, terms: dict, verified: list) -> tuple[dict, str, str]:
    """Returns (result, where, note). where is archil-sandbox, archil-disk or local."""
    m, note = mode(), ""
    if m == "sandbox":
        # A fresh sandbox per inspection: a long-lived mount doesn't see files uploaded after it started
        # (found in the live run: February's files were invisible). Starting one takes about a second.
        stop_sandbox(program_id)
        try:
            r = _sandbox(program_id).exec(_command("/mnt/evidence", month, terms, verified), timeout_seconds=120)
            return json.loads(r.stdout), "archil-sandbox", ""
        except Exception as e:
            note = f"sandbox unavailable ({type(e).__name__}); "
            m = "disk"
        finally:
            stop_sandbox(program_id)
    if m == "disk":
        try:
            r = _get_disk().exec(_command(f"/mnt/archil/programs/{program_id}", month, terms, verified),
                                 timeout_seconds=120)
            return json.loads(r.stdout), "archil-disk", note
        except Exception as e:
            note += f"disk exec unavailable ({type(e).__name__}); "
    return _inspector.inspect(local_dir(program_id), month, terms, verified), "local", note + "ran locally"
