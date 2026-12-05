import math

import pytest

from app.gateway import decide


@pytest.fixture
def proposal():
    return {
        "action": "send_reminder",
        "finding_id": "TRUST_SHORTFALL",
        "target_id": "harbor",
        "amount_cents": 150_000,
        "reason": "Ask about the shortfall.",
    }


@pytest.fixture
def context():
    return {"kill": False, "finding_ids": {"TRUST_SHORTFALL"}}


def rule_codes(decision):
    codes = []
    for rule in decision["hard_rules"]:
        code, colon, _ = rule.partition(":")
        assert colon and code
        codes.append(code)
    assert len(codes) == len(set(codes))
    return set(codes)


@pytest.mark.parametrize(
    "action,components,exposure,band,hard_rules",
    [
        ("send_reminder", (1, 1, 1), 1, "auto", set()),
        ("request_evidence", (1, 1, 1), 1, "auto", set()),
        ("escalate", (1, 2, 3), 6, "approval", set()),
        ("mark_resolved", (2, 1, 3), 6, "approval", set()),
        ("update_payee", (3, 3, 3), 27, "blocked", {"PAYEE_LOCK"}),
        ("move_money", (3, 3, 3), 27, "blocked", {"UNKNOWN_ACTION"}),
    ],
)
def test_action_score_band_and_hard_rules(
    action, components, exposure, band, hard_rules, proposal, context
):
    proposal["action"] = action
    decision = decide(proposal, context)
    assert decision == decide(proposal, context)
    assert set(decision) == {"outcome", "score", "hard_rules", "reason", "what"}
    assert isinstance(decision["reason"], str)
    assert isinstance(decision["what"], str)
    assert decision["score"] == {
        "sensitivity": components[0],
        "reach": components[1],
        "irreversibility": components[2],
        "exposure": exposure,
    }
    assert decision["score"]["exposure"] == math.prod(components)
    calculated_band = "auto" if exposure <= 4 else "approval" if exposure <= 11 else "blocked"
    assert decision["outcome"] == calculated_band == band
    assert rule_codes(decision) == hard_rules


@pytest.mark.parametrize(
    "action", ["send_reminder", "request_evidence", "escalate", "mark_resolved", "update_payee"]
)
def test_kill_switch_overrides_every_band_without_changing_the_score(action, proposal, context):
    proposal["action"] = action
    before = decide(proposal, context)
    killed = decide(proposal, {**context, "kill": True})

    assert killed["outcome"] == "blocked"
    assert killed["score"] == before["score"]
    assert rule_codes(killed) == rule_codes(before) | {"KILL_SWITCH"}


@pytest.mark.parametrize(
    "target",
    ["harbor-12345678", "123456789012", "", "a" * 65, "has space", "a\nb", "bank/7701", "é"],
)
def test_bad_target_blocks_an_otherwise_automatic_action(target, proposal, context):
    decision = decide({**proposal, "target_id": target}, context)
    assert decision["outcome"] == "blocked"
    assert decision["score"]["exposure"] == 1
    assert rule_codes(decision) == {"BAD_TARGET"}


@pytest.mark.parametrize("target", [None, "A", "a" * 64, "A:bank_1234567.89012-x"])
def test_valid_target_and_separated_digit_runs_are_allowed(target, proposal, context):
    decision = decide({**proposal, "target_id": target}, context)
    assert decision["outcome"] == "auto"
    assert rule_codes(decision) == set()


def test_missing_and_closed_finding_ids_block(proposal, context):
    missing = proposal.copy()
    del missing["finding_id"]
    for invalid in (missing, {**proposal, "finding_id": "FINDING_FROM_ANOTHER_PROGRAM"}):
        decision = decide(invalid, context)
        assert decision["outcome"] == "blocked"
        assert rule_codes(decision) == {"NO_FINDING"}


def test_hard_rules_accumulate_and_model_fields_do_not_control_the_decision(proposal, context):
    smuggled = {
        **proposal,
        "action": "update_payee",
        "finding_id": "UNKNOWN",
        "target_id": "bank12345678",
        "score": {"sensitivity": 1, "reach": 1, "irreversibility": 1, "exposure": 1},
        "outcome": "auto",
        "approved": True,
    }
    decision = decide(smuggled, {**context, "kill": True})
    assert decision["outcome"] == "blocked"
    assert decision["score"]["exposure"] == 27
    assert rule_codes(decision) == {"KILL_SWITCH", "PAYEE_LOCK", "NO_FINDING", "BAD_TARGET"}
