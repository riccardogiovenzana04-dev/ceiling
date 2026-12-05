# Deploying Ceiling on a VPS, hardened

One Ubuntu 24.04 VPS runs the one FastAPI app. It needs 1–2 vCPU and 2 GB of RAM, because the model is hosted (Gemini). Each step below closes a specific gap that the Security page (`/security`) checks live. [SECURITY_LAW_MAP.md](../docs/SECURITY_LAW_MAP.md) says which rule each one answers to.

## Steps

1. **Firewall and SSH.** Run `sudo bash deploy/firewall.sh`.
   - Only 22 (rate-limited), 80 and 443 are open.
   - SSH is keys only, with no root login.
   - Automatic security updates and fail2ban are turned on.
2. **App user and code.**
   ```bash
   sudo useradd --system --home /opt/ceiling --shell /usr/sbin/nologin ceiling
   sudo git clone https://github.com/riccardogiovenzana04-dev/ceiling /opt/ceiling
   cd /opt/ceiling && sudo python3 -m venv .venv && sudo .venv/bin/pip install -r requirements.txt
   sudo mkdir -p var && sudo chown -R ceiling:ceiling var
   ```
3. **Secrets.** Copy `.env.example` to `/opt/ceiling/.env` and fill it in. Then run `sudo chown ceiling:ceiling .env && sudo chmod 600 .env`. Set these:
   - `DASHBOARD_PASSWORD`: a long random password.
   - `BANK_FEED_KEY`: a random value, never the demo default.
   - `CEILING_MASTER_KEY`: 32 random bytes. The command is in `.env.example`.
   - `MONGODB_URI` / `MONGODB_URI_WATCHER`: the two least-privilege users from step 4.
4. **Atlas.**
   - Run `bash deploy/atlas_roles.sh`, or create the roles in the Atlas UI. The app's login can add to `audit_events` but never edit or delete it.
   - In Network Access, allow the VPS's IP only.
   - Check with `.venv/bin/python tests/smoke_mongo.py`.
5. **App service.** Run `sudo cp deploy/ceiling.service /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable --now ceiling`.
   - Uvicorn listens on 127.0.0.1:8000 only.
   - The unit is sandboxed: read-only code, writable `var/` only, no privilege escalation.
6. **HTTPS.**
   - Install Caddy and point a domain's A record at the VPS.
   - Put the domain in `deploy/Caddyfile`, then run `sudo cp deploy/Caddyfile /etc/caddy/Caddyfile && sudo systemctl reload caddy`.
   - Caddy gets the certificate and redirects HTTP to HTTPS.
7. **Check.** Open `https://<domain>/security`. Everything should read *Working*, except multi-factor login and the external hash anchor, which aren't built yet.

## What each piece enforces

| Piece | Enforces | Rule |
|---|---|---|
| `app/security.py` (in the app) | Content Security Policy, no framing, nosniff, cross-site POSTs refused, login lockout (10 failures in 5 min), no-store on the API, a live control check at `/api/security` | Part 500.7; OWASP ASVS |
| `Caddyfile` | HTTPS, HSTS, 64 KB request limit, access log kept 30 days | Part 500.15 (in transit); 500.6 |
| `ceiling.service` | Runs as an unprivileged user, read-only file system, localhost only | Part 500.7 (least privilege) |
| `firewall.sh` | Three open ports, SSH keys only, automatic patches, fail2ban | Part 500.7; NIST CSF 2.0 PR.PS |
| `atlas_roles.sh` | Log is insert-only for the app, read-only for the watcher, IP allowlist | Part 500.6, 500.7 |
| `.env` at mode 600 | Keys readable by the app user only | Part 500.7, 500.15 (at rest) |

## Not covered yet (say so)

- **Multi-factor login.** Part 500.12 requires it. The quickest route is to put the dashboard behind an identity provider the insurer already uses (an SSO proxy such as oauth2-proxy in front of Caddy) instead of building our own.
- **External anchor for the log's head hash.** Until each month's root is written outside Atlas, an Atlas admin could rewrite the whole chain without detection.
- **Real bank feed.** The feed is simulated and signed with a key the MGA doesn't hold. In production it comes straight from the bank.
