"""
Custom Inference Engine for the Bangladesh Legal Advisory Expert System.
Implements:
- Working Memory (Predicate Logic Fact Store)
- Forward Chaining (Data-driven: Facts -> Conclusions, multi-step fixpoint)
- Backward Chaining (Goal-driven: Goal -> Proof Tree of Facts)
- Exception Handling (Detects legal exceptions & missing evidence)
- Explanation Facility (Human-readable trace of rules, FOL, and legal citations)
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple


@dataclass
class Fact:
    """Represents a ground predicate fact in Working Memory."""
    predicate: str
    source: str = "user_input"  # "user_input" or rule_code
    truth: bool = True

    def __str__(self) -> str:
        return self.predicate


@dataclass
class ReasoningStep:
    """Single step in Forward Chaining execution."""
    step_num: int
    rule_code: str
    rule_name: str
    matched_antecedents: List[str]
    derived_consequent: str
    fol_formula: str
    legal_reference: str
    recommended_action: str
    required_documents: List[str]
    explanation: str
    exception_triggered: bool = False
    exception_note: str = ""


@dataclass
class ProofNode:
    """Recursive node in a Backward Chaining Proof Tree."""
    goal: str
    status: str  # "TRUE_FACT", "TRUE_DERIVED", "BLOCKED_BY_EXCEPTION", "FALSE_MISSING_FACT"
    rule_code: Optional[str] = None
    rule_name: Optional[str] = None
    fol_formula: Optional[str] = None
    legal_reference: Optional[str] = None
    exception_note: Optional[str] = None
    missing_facts: List[str] = field(default_factory=list)
    children: List["ProofNode"] = field(default_factory=list)


class WorkingMemory:
    """Stores known ground predicates and tracks whether they came from user input or inference."""

    def __init__(self, initial_facts: Optional[List[str]] = None) -> None:
        self.facts: Dict[str, Fact] = {}
        if initial_facts:
            for f in initial_facts:
                self.add_fact(f, source="user_input")

    def add_fact(self, predicate: str, source: str = "user_input") -> bool:
        """Add a fact if not already present. Returns True if newly added."""
        clean = predicate.strip()
        if not clean:
            return False
        if clean not in self.facts:
            self.facts[clean] = Fact(predicate=clean, source=source, truth=True)
            return True
        return False

    def has_fact(self, predicate: str) -> bool:
        return predicate.strip() in self.facts

    def all_predicates(self) -> List[str]:
        return list(self.facts.keys())

    def user_predicates(self) -> List[str]:
        return [k for k, v in self.facts.items() if v.source == "user_input"]

    def inferred_predicates(self) -> List[str]:
        return [k for k, v in self.facts.items() if v.source != "user_input"]


class LegalInferenceEngine:
    """
    Rule-based AI Inference Engine supporting Forward Chaining and Backward Chaining
    over Predicate Logic production rules from the SQLite Knowledge Base.
    """

    def __init__(self, rules: List[Dict[str, Any]]) -> None:
        self.rules = sorted(rules, key=lambda r: r.get("priority", 10), reverse=True)

    def forward_chain(self, initial_facts: List[str]) -> Dict[str, Any]:
        """
        Data-driven Forward Chaining (Facts -> Conclusions).
        Iteratively fires rules whose antecedents are satisfied in Working Memory
        until a fixpoint is reached (no new facts can be derived).
        """
        wm = WorkingMemory(initial_facts)
        steps: List[ReasoningStep] = []
        fired_rules: Set[str] = set()
        exceptions_triggered: List[Dict[str, str]] = []
        step_counter = 1

        changed = True
        while changed:
            changed = False
            for rule in self.rules:
                code = rule["rule_code"]
                if code in fired_rules:
                    continue

                antecedents = rule["antecedents"]
                consequent = rule["consequent"]
                exception_cond = (rule.get("exception_condition") or "").strip()

                # Check if all antecedents are satisfied in Working Memory
                if all(wm.has_fact(ant) for ant in antecedents):
                    # Check exception handling
                    if exception_cond and wm.has_fact(exception_cond):
                        fired_rules.add(code)
                        exc_note = rule.get("exception_note") or f"Exception condition {exception_cond} applies."
                        exceptions_triggered.append(
                            {
                                "rule_code": code,
                                "rule_name": rule["name"],
                                "exception_condition": exception_cond,
                                "exception_note": exc_note,
                            }
                        )
                        steps.append(
                            ReasoningStep(
                                step_num=step_counter,
                                rule_code=code,
                                rule_name=rule["name"],
                                matched_antecedents=antecedents,
                                derived_consequent=f"BLOCKED({consequent})",
                                fol_formula=rule["fol_formula"],
                                legal_reference=rule["legal_reference"],
                                recommended_action=rule["recommended_action"],
                                required_documents=rule["required_documents"],
                                explanation=f"Rule {code} matched antecedents, but was blocked by exception: {exc_note}",
                                exception_triggered=True,
                                exception_note=exc_note,
                            )
                        )
                        step_counter += 1
                        continue

                    # Fire rule and assert consequent into Working Memory
                    added = wm.add_fact(consequent, source=code)
                    fired_rules.add(code)
                    if added:
                        changed = True

                    steps.append(
                        ReasoningStep(
                            step_num=step_counter,
                            rule_code=code,
                            rule_name=rule["name"],
                            matched_antecedents=antecedents,
                            derived_consequent=consequent,
                            fol_formula=rule["fol_formula"],
                            legal_reference=rule["legal_reference"],
                            recommended_action=rule["recommended_action"],
                            required_documents=rule["required_documents"],
                            explanation=rule["english_explanation"],
                            exception_triggered=False,
                        )
                    )
                    step_counter += 1

        # Aggregate unique recommendations, documents, and legal citations from non-blocked steps
        active_steps = [s for s in steps if not s.exception_triggered]
        actions = list(dict.fromkeys(s.recommended_action for s in active_steps if s.recommended_action))
        docs = list(dict.fromkeys(d for s in active_steps for d in s.required_documents))
        citations = list(dict.fromkeys(s.legal_reference for s in active_steps if s.legal_reference))

        return {
            "initial_facts": initial_facts,
            "final_facts": wm.all_predicates(),
            "inferred_facts": wm.inferred_predicates(),
            "steps": steps,
            "activated_rule_codes": [s.rule_code for s in active_steps],
            "exceptions": exceptions_triggered,
            "recommended_actions": actions,
            "required_documents": docs,
            "legal_citations": citations,
        }

    def backward_chain(self, goal: str, initial_facts: List[str]) -> Tuple[bool, ProofNode]:
        """
        Goal-driven Backward Chaining (Goal -> Checking Facts).
        Returns (is_proven, ProofNode tree).
        """
        wm = WorkingMemory(initial_facts)
        return self._prove_goal(goal.strip(), wm, visited=set())

    def _prove_goal(
        self, goal: str, wm: WorkingMemory, visited: Set[str]
    ) -> Tuple[bool, ProofNode]:
        # 1. Base case: Goal is already a known fact in Working Memory
        if wm.has_fact(goal):
            return True, ProofNode(goal=goal, status="TRUE_FACT")

        # Cycle guard
        if goal in visited:
            return False, ProofNode(goal=goal, status="FALSE_MISSING_FACT", missing_facts=[goal])

        visited_next = visited | {goal}

        # 2. Find all rules whose consequent matches the target goal
        matching_rules = [r for r in self.rules if r["consequent"].strip() == goal]
        if not matching_rules:
            return False, ProofNode(goal=goal, status="FALSE_MISSING_FACT", missing_facts=[goal])

        best_failed_node: Optional[ProofNode] = None

        for rule in matching_rules:
            exception_cond = (rule.get("exception_condition") or "").strip()
            if exception_cond and wm.has_fact(exception_cond):
                node = ProofNode(
                    goal=goal,
                    status="BLOCKED_BY_EXCEPTION",
                    rule_code=rule["rule_code"],
                    rule_name=rule["name"],
                    fol_formula=rule["fol_formula"],
                    legal_reference=rule["legal_reference"],
                    exception_note=rule.get("exception_note") or f"Blocked by {exception_cond}",
                )
                best_failed_node = node
                continue

            child_nodes: List[ProofNode] = []
            missing: List[str] = []
            all_proven = True

            for ant in rule["antecedents"]:
                ok, child = self._prove_goal(ant, wm, visited_next)
                child_nodes.append(child)
                if not ok:
                    all_proven = False
                    missing.extend(child.missing_facts or [ant])

            if all_proven:
                return True, ProofNode(
                    goal=goal,
                    status="TRUE_DERIVED",
                    rule_code=rule["rule_code"],
                    rule_name=rule["name"],
                    fol_formula=rule["fol_formula"],
                    legal_reference=rule["legal_reference"],
                    children=child_nodes,
                )
            else:
                best_failed_node = ProofNode(
                    goal=goal,
                    status="FALSE_MISSING_FACT",
                    rule_code=rule["rule_code"],
                    rule_name=rule["name"],
                    fol_formula=rule["fol_formula"],
                    legal_reference=rule["legal_reference"],
                    missing_facts=list(dict.fromkeys(missing)),
                    children=child_nodes,
                )

        assert best_failed_node is not None
        return False, best_failed_node


def build_facts_from_questionnaire(
    category: str, answers: Dict[str, bool]
) -> List[str]:
    """Convert structured user questionnaire answers into Predicate Logic ground facts."""
    facts: List[str] = []

    if answers.get("purchased_product"):
        facts.append("PurchasedProduct(Customer, Product)")
    if answers.get("purchased_service"):
        facts.append("PurchasedService(Customer, Service)")
    if answers.get("has_receipt"):
        facts.append("HasReceipt(Customer)")
    else:
        facts.append("NoReceipt(Customer)")

    if answers.get("has_warranty"):
        facts.append("HasWarranty(Customer)")
    if answers.get("contacted_seller"):
        facts.append("ContactedSeller(Customer)")
    if answers.get("not_resolved"):
        facts.append("NotResolved(Customer)")
    if answers.get("within_30_days", True):
        facts.append("WithinTimeLimit(Customer)")
    else:
        facts.append("Exceeded30Days(Customer)")

    if answers.get("commercial_resale"):
        facts.append("CommercialResale(Customer)")

    # Category-specific predicates
    if category == "Defective Products":
        if answers.get("is_defective"):
            facts.append("Defective(Product)")
    elif category == "Misleading Advertisements":
        if answers.get("differs_from_ad"):
            facts.append("ProductDiffersFromAd(Product)")
        if answers.get("false_claim"):
            facts.append("FalseClaimMade(Seller)")
    elif category == "Incorrect Pricing":
        if answers.get("charged_above_mrp"):
            facts.append("ChargedAboveMRP(Seller)")
        if answers.get("has_price_proof"):
            facts.append("HasPriceProof(Customer)")
    elif category == "Poor-Quality Services":
        if answers.get("service_negligence"):
            facts.append("ServiceNegligence(Service)")
        if answers.get("financial_or_physical_harm"):
            facts.append("FinancialOrPhysicalHarm(Customer)")
    elif category == "Warranty Issues":
        if answers.get("is_defective"):
            facts.append("Defective(Product)")
        if answers.get("warranty_refused"):
            facts.append("WarrantyRefused(Seller)")
        if answers.get("warranty_expired"):
            facts.append("WarrantyExpired(Product)")

    return facts
