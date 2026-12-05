#!/usr/bin/env bash
# MongoDB Atlas roles for Ceiling, with the Atlas CLI (https://www.mongodb.com/docs/atlas/cli/).
# The log is tamper-evident because the app's own login can ADD to audit_events but never edit
# or delete it. Nothing gets REMOVE anywhere: a reset starts a new program_id.
#
# Same thing by hand: Atlas UI → Database Access → Custom Roles → add the privileges below,
# then Database Users → ceiling_gateway gets ceilingGateway, ceiling_watcher gets ceilingWatcher.
# Check afterwards: .venv/bin/python tests/smoke_mongo.py, and the Security page should show
# "App's database login can't edit or delete the log" as Working.
#
# Usage: atlas auth login && DB=ceiling_demo bash deploy/atlas_roles.sh
set -euo pipefail
DB="${DB:-ceiling_demo}"

atlas customDbRoles create ceilingGateway \
  --privilege "FIND@$DB.audit_events" --privilege "INSERT@$DB.audit_events" --privilege "CREATE_INDEX@$DB.audit_events" \
  --privilege "FIND@$DB.state" --privilege "INSERT@$DB.state" --privilege "UPDATE@$DB.state" \
  --privilege "FIND@$DB.proposals" --privilege "INSERT@$DB.proposals" --privilege "UPDATE@$DB.proposals" --privilege "CREATE_INDEX@$DB.proposals" \
  --privilege "FIND@$DB.alerts" --privilege "INSERT@$DB.alerts" --privilege "UPDATE@$DB.alerts" --privilege "CREATE_INDEX@$DB.alerts" \
  --privilege "FIND@$DB.evidence_files" --privilege "INSERT@$DB.evidence_files" --privilege "CREATE_INDEX@$DB.evidence_files" \
  --privilege "FIND@$DB.watch_state" --privilege "INSERT@$DB.watch_state" --privilege "UPDATE@$DB.watch_state" \
  --privilege "FIND@$DB.programs" --privilege "INSERT@$DB.programs" --privilege "UPDATE@$DB.programs"

atlas customDbRoles create ceilingWatcher --privilege "FIND@$DB"

echo "Roles created. Now assign them to ceiling_gateway and ceiling_watcher (Atlas UI → Database Users),"
echo "and restrict Network Access to the VPS's IP."
