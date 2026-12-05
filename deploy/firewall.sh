#!/usr/bin/env bash
# Firewall for the Ceiling VPS (Ubuntu 24.04). Run once as root: sudo bash deploy/firewall.sh
# Only SSH and HTTPS (plus HTTP for Let's Encrypt and the redirect) are reachable.
# Uvicorn (8000) and, if used, Ollama (11434) listen on 127.0.0.1 and are never opened here.
set -euo pipefail
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw limit 22/tcp comment 'SSH, rate-limited'
ufw allow 80/tcp comment 'HTTP: ACME challenge and redirect to HTTPS'
ufw allow 443/tcp comment 'HTTPS via Caddy'
ufw --force enable
ufw status verbose

# SSH: keys only, no root login.
sed -i -E 's/^#?PasswordAuthentication .*/PasswordAuthentication no/; s/^#?PermitRootLogin .*/PermitRootLogin no/' /etc/ssh/sshd_config
systemctl reload ssh
# Security updates install themselves.
apt-get install -y unattended-upgrades fail2ban
dpkg-reconfigure -f noninteractive unattended-upgrades
systemctl enable --now fail2ban
