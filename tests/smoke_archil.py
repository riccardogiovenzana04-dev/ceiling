"""Smoke test: Archil disk upload/read-back and a sandbox with the evidence disk mounted READ-ONLY.

Run: .venv/bin/python tests/smoke_archil.py
Needs ARCHIL_API_KEY, ARCHIL_REGION, ARCHIL_DISK_ID in .env.
Free plan: sandboxes get ~1 hour/month, so the sandbox is capped at 5 minutes and deleted at the end.
"""
import hashlib, os, sys, time
from dotenv import load_dotenv
import archil

load_dotenv()
for k in ("ARCHIL_API_KEY", "ARCHIL_REGION", "ARCHIL_DISK_ID"):
    if not os.environ.get(k):
        sys.exit(f"FAIL: {k} missing from .env")
disk_id = os.environ["ARCHIL_DISK_ID"]

# 1. Disk: upload, read back, hash matches
disk = archil.get_disk(disk_id)
print(f"PASS got disk {disk.name} ({disk.region})")
key = "smoke/hello.csv"
body = b"policy_ref,gross_premium\nP-001,1200.00\n"
disk.put_object(key, body, "text/csv")
back = disk.get_object(key)
same = hashlib.sha256(back).hexdigest() == hashlib.sha256(body).hexdigest()
print(("PASS" if same else "FAIL") + f" upload + read back, sha256 {hashlib.sha256(back).hexdigest()[:12]}…")

# 2. Sandbox with the disk mounted read-only
t = time.time()
sb = archil.create_sandbox(
    name="ceiling-smoke",
    base_image="python:3.13",
    max_ttl_seconds=300, on_timeout="delete",
    mounts=[archil.SandboxMountSpec(disk=disk_id, path="/mnt/evidence", read_only=True)],
    # Deny all outbound traffic except the model API: the inspector cannot reach a bank or exfiltrate.
    network=archil.SandboxNetwork(egress=archil.SandboxEgressPolicy(default="deny", allow=["generativelanguage.googleapis.com"])),
)
print(f"PASS sandbox {sb.id} started in {time.time()-t:.1f}s")
try:
    r = sb.exec("python3 -c \"import hashlib;print(hashlib.sha256(open('/mnt/evidence/smoke/hello.csv','rb').read()).hexdigest())\"")
    inside = (r.stdout or "").strip()
    print(("PASS" if inside == hashlib.sha256(body).hexdigest() else "FAIL") + f" sandbox reads evidence, same hash inside: {inside[:12]}…")

    w = sb.exec("echo tamper > /mnt/evidence/smoke/hello.csv && echo WROTE || echo BLOCKED")
    out = ((w.stdout or "") + (w.stderr or "")).strip()
    print(("PASS" if "BLOCKED" in out else "FAIL") + f" write to read-only evidence mount -> {out.splitlines()[-1] if out else '?'}")

    s = sb.exec("mkdir -p /app/state && echo '{\"month\":\"2026-01\"}' > /app/state/last.json && cat /app/state/last.json")
    print(("PASS" if "2026-01" in (s.stdout or "") else "FAIL") + " sandbox can write its own working state (/app/state)")

    n = sb.exec("curl -s -m 5 -o /dev/null -w '%{http_code}' https://example.com || echo BLOCKED")
    print(("PASS" if "BLOCKED" in (n.stdout or "") else "FAIL") + " egress to example.com blocked (deny-by-default)")
    g = sb.exec("curl -s -m 5 -o /dev/null -w '%{http_code}' https://generativelanguage.googleapis.com || echo BLOCKED")
    print(("PASS" if "BLOCKED" not in (g.stdout or "") else "FAIL") + " egress to Gemini API allowed")
finally:
    try:
        sb.stop(); sb.delete(); print("DONE sandbox stopped and deleted")
    except Exception as e:
        print(f"WARN cleanup: {e} -> delete 'ceiling-smoke' in the Archil console")

# Disk unchanged after the write attempt?
print(("PASS" if disk.get_object(key) == body else "FAIL") + " evidence on disk unchanged after sandbox write attempt")
