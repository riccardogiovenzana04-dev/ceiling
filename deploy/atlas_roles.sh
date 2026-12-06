#!/usr/bin/env bash
# Sets up Ceiling's two MongoDB Atlas logins, with the Atlas CLI (https://www.mongodb.com/docs/atlas/cli/).
#
#   ceiling_gateway  the app's login. It can ADD to audit_events but never edit or delete it, so the
#                    hash-chained log is tamper-evident. Nothing gets REMOVE anywhere: a reset starts
#                    a new program_id.
#   ceiling_watcher  read-only. Verifies the chain and serves the dashboard.
#
# Usage (after `atlas auth login`, with a cluster already created):
#   CLUSTER=Cluster0 bash deploy/atlas_roles.sh
# Optional: DB=ceiling_demo (default), PROJECT_ID=<id> (default: the CLI's current project).
#
# It prints the two lines to paste into .env. The passwords are random and shown once.
# Running it again is safe: existing roles and users are left as they are.
#
# Same thing by hand: Atlas UI → Database Access → Custom Roles → add the privileges below,
# then Database Users → ceiling_gateway gets ceilingGateway, ceiling_watcher gets ceilingWatcher.
# Check afterwards: .venv/bin/python tests/smoke_mongo.py. The Security page (/security) should show
# "App's database login can't edit or delete the log" as Working.
set -euo pipefail
DB="${DB:-ceiling_demo}"
CLUSTER="${CLUSTER:?Set CLUSTER to your Atlas cluster name, e.g. CLUSTER=Cluster0}"
P=()
if [ -n "${PROJECT_ID:-}" ]; then P=(--projectId "$PROJECT_ID"); fi

command -v atlas >/dev/null || { echo "Install the Atlas CLI first: https://www.mongodb.com/docs/atlas/cli/current/install-atlas-cli/"; exit 1; }

role() {  # role NAME PRIVILEGES...
  local name="$1"; shift
  if atlas customDbRoles describe "$name" ${P[@]+"${P[@]}"} >/dev/null 2>&1; then
    echo "Role $name already exists, leaving it."
  else
    local args=(); for p in "$@"; do args+=(--privilege "$p"); done
    atlas customDbRoles create "$name" "${args[@]}" ${P[@]+"${P[@]}"} >/dev/null
    echo "Created role $name."
  fi
}

role ceilingGateway \
  "FIND@$DB.audit_events" "INSERT@$DB.audit_events" "CREATE_INDEX@$DB.audit_events" \
  "FIND@$DB.state" "INSERT@$DB.state" "UPDATE@$DB.state" \
  "FIND@$DB.proposals" "INSERT@$DB.proposals" "UPDATE@$DB.proposals" "CREATE_INDEX@$DB.proposals" \
  "FIND@$DB.alerts" "INSERT@$DB.alerts" "UPDATE@$DB.alerts" "CREATE_INDEX@$DB.alerts" \
  "FIND@$DB.evidence_files" "INSERT@$DB.evidence_files" "CREATE_INDEX@$DB.evidence_files" \
  "FIND@$DB.watch_state" "INSERT@$DB.watch_state" "UPDATE@$DB.watch_state" \
  "FIND@$DB.programs" "INSERT@$DB.programs" "UPDATE@$DB.programs"
role ceilingWatcher "FIND@$DB"

host=$(atlas clusters connectionStrings describe "$CLUSTER" ${P[@]+"${P[@]}"} -o json \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['standardSrv'].split('://',1)[1].rstrip('/'))")

user() {  # user NAME ROLE ENVVAR
  if atlas dbusers describe "$1" ${P[@]+"${P[@]}"} >/dev/null 2>&1; then
    echo "User $1 already exists, leaving it. Its connection string is already in your .env (or reset its password in the Atlas UI)."
    return
  fi
  local pw; pw=$(python3 -c "import secrets; print(secrets.token_urlsafe(24))")
  atlas dbusers create --username "$1" --password "$pw" --role "$2@admin" ${P[@]+"${P[@]}"} >/dev/null
  echo "Created user $1."
  LINES+=("$3=mongodb+srv://$1:$pw@$host/?retryWrites=true&w=majority")
}

LINES=()
user ceiling_gateway ceilingGateway MONGODB_URI
user ceiling_watcher ceilingWatcher MONGODB_URI_WATCHER

if [ ${#LINES[@]} -gt 0 ]; then
  echo
  echo "Paste these into .env (replace the placeholder lines). They're shown only once:"
  echo
  printf '%s\n' "${LINES[@]}"
  echo "MONGODB_DB=$DB"
fi
echo
echo "Also: Atlas UI → Network Access → allow your computer's IP (or your server's)."
echo "Then check: .venv/bin/python tests/smoke_mongo.py"
