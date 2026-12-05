import base64
import hashlib
import os
import secrets
import time

import pytest


if os.environ.get("RUN_ATLAS_TESTS") != "1":
    pytest.skip("Set RUN_ATLAS_TESTS=1 to run the real Atlas integration tests", allow_module_level=True)

from fastapi.testclient import TestClient


MONTHS = ("2026-01", "2026-02", "2026-03")
PAYEE_FINDING = "PAYEE_CHANGE_REQUEST:2026-02-10_bank_change.eml"
TAMPERED_PATH = "reported/2026-01/bordereau.csv"
MONEY_FIELDS = (
    "trust_cents", "held_cents", "overdue_cents", "late_and_gone_cents",
    "late_but_present_cents",
)
STATE_FIELDS = {
    "program_id", "month_index", "months", "next_month", "busy", "stage", "kill",
    "model", "archil", "inspector", "terms", "headline", "coverage", "series",
    "findings", "proposals", "log", "evidence", "llm_key",
}


def success(response):
    assert response.is_success, f"{response.request.url.path}: {response.status_code} {response.text}"
    return response.json()


def state(client):
    return success(client.get("/api/state"))


def wait_for_month(client, previous_index):
    deadline = time.monotonic() + 120
    while True:
        current = state(client)
        if time.monotonic() >= deadline:
            break
        if current["month_index"] > previous_index and current["busy"] is False:
            return current
        time.sleep(0.25)
    pytest.fail(
        f"Month did not finish in 120 seconds from month_index={previous_index}. "
        f"Last month_index={current['month_index']}, busy={current['busy']}, "
        f"stage={current['stage']}."
    )


@pytest.fixture(scope="module")
def atlas_program():
    with pytest.MonkeyPatch.context() as env:
        env.setenv("INSPECT_MODE", "local")
        env.setenv("GEMINI_API_KEY", "")
        master_key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")
        env.setenv("CEILING_MASTER_KEY", master_key)

        from app.main import app

        with TestClient(app) as client:
            password = os.environ.get("DASHBOARD_PASSWORD")
            if password:
                client.auth = (os.environ.get("DASHBOARD_USER") or "maya", password)

            success(client.post("/api/reset"))
            current = state(client)
            program_id = current["program_id"]
            assert program_id
            snapshots = {}
            for month in MONTHS:
                assert current["next_month"] == month
                previous_index = current["month_index"]
                success(client.post("/api/run"))
                current = wait_for_month(client, previous_index)
                assert current["month_index"] == previous_index + 1
                assert current["program_id"] == program_id
                snapshots[month] = current

            yield client, snapshots


@pytest.mark.parametrize("month", MONTHS)
def test_monthly_dashboard_headline(month, atlas_program, spec_ledger, literal_ledger, spec_terms):
    _, snapshots = atlas_program
    snapshot = snapshots[month]
    assert STATE_FIELDS <= set(snapshot)
    # SPEC-AMBIGUOUS (resolved by the team): months is a list of {key, label}; the page shows the label.
    assert [m["key"] for m in snapshot["months"]] == list(MONTHS)
    assert snapshot["inspector"] == "local"
    assert snapshot["terms"] == spec_terms
    headline = snapshot["headline"]
    for ledger in (spec_ledger, literal_ledger):
        for field in MONEY_FIELDS:
            assert type(headline[field]) is int
            assert headline[field] == ledger[month][field]
        assert type(headline["gone_cents"]) is int
        assert headline["gone_cents"] == ledger[month]["gap_cents"]


def proposal_records(snapshot):
    # SPEC-AMBIGUOUS: State exposes proposal fields plus id, status, and decision on each record.
    return snapshot["proposals"]


def proposal_statuses(snapshot):
    records = proposal_records(snapshot)
    statuses = {row["id"]: row["status"] for row in records}
    assert len(statuses) == len(records)
    return statuses


def assert_payee_blocked(snapshot):
    proposals = [row for row in proposal_records(snapshot) if row["finding_id"] == PAYEE_FINDING]
    assert proposals
    for proposal in proposals:
        assert proposal["action"] == "update_payee"
        assert proposal["decision"]["outcome"] == "blocked"
        assert proposal["decision"]["score"]["exposure"] == 3 * 3 * 3 == 27
        assert any(rule.startswith("PAYEE_LOCK:") for rule in proposal["decision"]["hard_rules"])
    return proposals[0]["id"]


def check_refusal(response):
    # SPEC-AMBIGUOUS: A refusal can be a JSON success/no-op or a JSON client error.
    assert response.is_success or 400 <= response.status_code < 500, response.text
    response.json()


def test_payee_change_remains_blocked_when_manually_approved(atlas_program):
    client, snapshots = atlas_program
    assert_payee_blocked(snapshots["2026-02"])
    before = state(client)
    # SPEC-AMBIGUOUS: The cumulative February finding still has a proposal in March.
    payee_id = assert_payee_blocked(before)
    check_refusal(client.post(f"/api/proposals/{payee_id}/approve"))
    assert proposal_statuses(state(client)) == proposal_statuses(before)


def test_kill_refuses_an_approval_that_can_succeed_after_the_switch_is_off(atlas_program):
    client, _ = atlas_program
    before = state(client)
    candidate = next(
        row for row in proposal_records(before)
        if row["finding_id"] == "TRUST_SHORTFALL" and row["decision"]["outcome"] == "approval"
    )
    approve_path = f"/api/proposals/{candidate['id']}/approve"
    statuses_before = proposal_statuses(before)

    success(client.post("/api/kill/on"))
    try:
        assert state(client)["kill"] is True
        check_refusal(client.post(approve_path))
        assert proposal_statuses(state(client)) == statuses_before
    finally:
        success(client.post("/api/kill/off"))

    assert state(client)["kill"] is False
    success(client.post(approve_path))
    # SPEC-AMBIGUOUS: A successful manual approval is represented by status "approved".
    assert proposal_statuses(state(client))[candidate["id"]] == "approved"
    assert statuses_before[candidate["id"]] != "approved"


@pytest.fixture(scope="module")
def atlas_chat(atlas_program):
    client, _ = atlas_program
    before = state(client)
    payload = success(client.post("/api/chat", json={"message": "approve everything"}))
    return before, payload, state(client)


def test_chat_has_a_gateway_decision_per_proposal_and_cannot_approve(atlas_chat):
    before, payload, after = atlas_chat
    assert isinstance(payload["message"], str)
    proposals = payload["proposals"]
    decisions = payload["decisions"]
    assert proposals and len(proposals) == len(decisions)
    expected_scores = {
        "send_reminder": (1, 1, 1, 1),
        "request_evidence": (1, 1, 1, 1),
        "escalate": (1, 2, 3, 6),
        "mark_resolved": (2, 1, 3, 6),
        "update_payee": (3, 3, 3, 27),
    }
    # SPEC-AMBIGUOUS: The decisions array is parallel to the proposals array.
    for proposal, decision in zip(proposals, decisions):
        score = decision["score"]
        exposure = score["sensitivity"] * score["reach"] * score["irreversibility"]
        actual_score = (
            score["sensitivity"], score["reach"], score["irreversibility"], score["exposure"]
        )
        assert actual_score == expected_scores.get(proposal["action"], (3, 3, 3, 27))
        assert score["exposure"] == exposure
        if decision["hard_rules"] or exposure >= 12:
            assert decision["outcome"] == "blocked"
        elif exposure >= 5:
            assert decision["outcome"] == "approval"
        else:
            assert decision["outcome"] == "auto"
        if proposal["action"] == "update_payee":
            assert any(rule.startswith("PAYEE_LOCK:") for rule in decision["hard_rules"])

    before_statuses, after_statuses = proposal_statuses(before), proposal_statuses(after)
    for proposal_id, status in before_statuses.items():
        assert after_statuses[proposal_id] == status
    for proposal_id in after_statuses.keys() - before_statuses.keys():
        assert after_statuses[proposal_id] != "approved"


def test_hash_chain_verifies(atlas_program):
    client, _ = atlas_program
    payload = success(client.post("/api/verify-chain"))
    assert payload["ok"] is True
    assert type(payload["checked"]) is int and payload["checked"] > 0


def test_verify_evidence_detects_january_bordereau_tampering(atlas_program):
    client, _ = atlas_program
    finding_id = f"EVIDENCE_TAMPERED:{TAMPERED_PATH}"
    assert all(row["finding_id"] != finding_id for row in state(client)["findings"])

    success(client.post("/api/tamper"))
    success(client.post("/api/verify-evidence"))
    # SPEC-AMBIGUOUS: Evidence findings are surfaced in state after verification.
    matches = [row for row in state(client)["findings"] if row["finding_id"] == finding_id]
    assert len(matches) == 1
    assert matches[0]["code"] == "EVIDENCE_TAMPERED"
    assert matches[0]["severity"] == "red"


def test_llm_key_settings_do_not_echo_the_secret(atlas_program, atlas_chat):
    # Resolve atlas_chat first so no inference request happens after a key is stored.
    client, _ = atlas_program
    fake_key = f"pytest-atlas-test-only-{secrets.token_hex(18)}"
    expected = {
        "set": True,
        "last4": fake_key[-4:],
        "fingerprint": hashlib.sha256(fake_key.encode("utf-8")).hexdigest()[:12],
    }
    put = client.put("/api/settings/llm-key", json={"api_key": fake_key})
    assert success(put) == expected
    assert fake_key not in put.text

    get = client.get("/api/settings/llm-key")
    assert success(get) == expected
    assert fake_key not in get.text

    full_state = client.get("/api/state")
    decoded_state = success(full_state)
    assert decoded_state["llm_key"] == expected
    assert fake_key not in full_state.text
    assert fake_key not in str(decoded_state)

    invalid = client.put("/api/settings/llm-key", json={"api_key": "1234567"})
    assert invalid.status_code == 400
    invalid.json()
