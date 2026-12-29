"""
Unit tests for the Bangladesh Legal Advisory Expert System inference engine and SQLite KB.
"""

import database as db
from inference_engine import LegalInferenceEngine, build_facts_from_questionnaire


def run_tests() -> None:
    db.init_db()
    rules = db.get_active_rules()
    assert len(rules) >= 12, f"Expected >= 12 seeded rules, got {len(rules)}"

    engine = LegalInferenceEngine(rules)

    # Test 1: Defective product multi-step forward chaining
    facts = build_facts_from_questionnaire(
        "Defective Products",
        {
            "purchased_product": True,
            "is_defective": True,
            "has_receipt": True,
            "has_warranty": True,
            "contacted_seller": True,
            "not_resolved": True,
            "within_30_days": True,
            "commercial_resale": False,
        },
    )
    fc = engine.forward_chain(facts)
    assert "PossibleConsumerIssue(Customer)" in fc["inferred_facts"]
    assert "HasValidPurchaseEvidence(Customer)" in fc["inferred_facts"]
    assert "NeedsFormalEscalation(Customer)" in fc["inferred_facts"]
    assert "EligibleForDNCRPComplaint(Customer)" in fc["inferred_facts"]
    assert len(fc["exceptions"]) == 0

    # Test 2: Backward chaining goal verification (TRUE)
    proven, tree = engine.backward_chain("EligibleForDNCRPComplaint(Customer)", facts)
    assert proven is True
    assert tree.status == "TRUE_DERIVED"

    # Test 3: Exception handling (Exceeded 30 days)
    facts_expired = build_facts_from_questionnaire(
        "Defective Products",
        {
            "purchased_product": True,
            "is_defective": True,
            "has_receipt": True,
            "contacted_seller": True,
            "not_resolved": True,
            "within_30_days": False,
            "commercial_resale": False,
        },
    )
    fc_exp = engine.forward_chain(facts_expired)
    assert any(e["rule_code"] == "RULE_05" for e in fc_exp["exceptions"])

    proven_exp, tree_exp = engine.backward_chain("EligibleForDNCRPComplaint(Customer)", facts_expired)
    assert proven_exp is False
    assert tree_exp.status == "BLOCKED_BY_EXCEPTION"

    print("ALL TESTS PASSED!")


if __name__ == "__main__":
    run_tests()
