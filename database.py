"""
Database & Knowledge Base Layer for the Bangladesh Legal Advisory Expert System.
Uses SQLite to store legal concepts, IF-THEN production rules with First-Order Logic,
semantic network relations, Bangladesh Consumer Rights Protection Act (2009) library,
user profiles, and assessment history.
"""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).parent / "legal_expert_system.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize all SQLite tables and seed default Bangladesh consumer law knowledge if empty."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS knowledge_concepts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            term TEXT UNIQUE NOT NULL,
            definition TEXT NOT NULL,
            category TEXT NOT NULL,
            legal_reference TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS predicate_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rule_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            antecedents_json TEXT NOT NULL,
            consequent TEXT NOT NULL,
            fol_formula TEXT NOT NULL,
            english_explanation TEXT NOT NULL,
            legal_reference TEXT NOT NULL,
            recommended_action TEXT NOT NULL,
            required_documents_json TEXT NOT NULL,
            priority INTEGER DEFAULT 10,
            exception_condition TEXT DEFAULT '',
            exception_note TEXT DEFAULT '',
            is_active INTEGER DEFAULT 1
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS semantic_relations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            relation TEXT NOT NULL,
            target TEXT NOT NULL,
            source_type TEXT NOT NULL,
            target_type TEXT NOT NULL,
            UNIQUE(source, relation, target)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS legal_library (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            act_name TEXT NOT NULL,
            section TEXT NOT NULL,
            category TEXT NOT NULL,
            summary TEXT NOT NULL,
            consumer_rights TEXT NOT NULL,
            complaint_procedure TEXT NOT NULL,
            required_documents TEXT NOT NULL,
            official_source TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS user_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            district TEXT NOT NULL,
            occupation TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT NOT NULL,
            district TEXT NOT NULL,
            category TEXT NOT NULL,
            facts_json TEXT NOT NULL,
            conclusion TEXT NOT NULL,
            activated_rules_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    conn.commit()

    # Seed only if tables are empty
    if cur.execute("SELECT COUNT(*) FROM knowledge_concepts").fetchone()[0] == 0:
        _seed_concepts(cur)
    if cur.execute("SELECT COUNT(*) FROM predicate_rules").fetchone()[0] == 0:
        _seed_rules(cur)
    if cur.execute("SELECT COUNT(*) FROM semantic_relations").fetchone()[0] == 0:
        _seed_relations(cur)
    if cur.execute("SELECT COUNT(*) FROM legal_library").fetchone()[0] == 0:
        _seed_library(cur)

    conn.commit()
    conn.close()


def _seed_concepts(cur: sqlite3.Cursor) -> None:
    concepts = [
        (
            "Consumer",
            "Any person who buys or uses goods or services for personal/household use (not for commercial resale) for consideration.",
            "Core Entity",
            "Section 2(19), Consumer Rights Protection Act, 2009",
        ),
        (
            "Seller",
            "A person, shop, e-commerce vendor, or business entity that sells, supplies, or distributes goods or services.",
            "Core Entity",
            "Section 2(18), Consumer Rights Protection Act, 2009",
        ),
        (
            "Defective Product",
            "A product that has manufacturing defects, adulteration, damage, or fails to meet promised safety or quality standards.",
            "Issue Type",
            "Section 2(20) & Section 44-45, CRPA 2009",
        ),
        (
            "Purchase Receipt",
            "Cash memo, invoice, digital order confirmation, or payment slip serving as primary evidence of a transaction.",
            "Evidence",
            "Section 38 & Complaint Rules, DNCRP",
        ),
        (
            "Warranty",
            "A written or explicit commitment by a seller or manufacturer to repair, replace, or refund a product within a specified period.",
            "Legal Commitment",
            "Section 45, Consumer Rights Protection Act, 2009",
        ),
        (
            "Misleading Advertisement",
            "False, deceptive, or exaggerated claims in ads regarding product quality, origin, price, or performance.",
            "Issue Type",
            "Section 44, Consumer Rights Protection Act, 2009",
        ),
        (
            "Incorrect Pricing",
            "Charging a price higher than the Maximum Retail Price (MRP), displayed price tag, or agreed rate.",
            "Issue Type",
            "Section 40, Consumer Rights Protection Act, 2009",
        ),
        (
            "Poor-Quality Service",
            "Negligence, irresponsibility, or failure to deliver promised service standards causing loss or harm to a consumer.",
            "Issue Type",
            "Section 45 & Section 53, CRPA 2009",
        ),
        (
            "DNCRP",
            "Directorate of National Consumer Rights Protection — the statutory authority in Bangladesh enforcing consumer rights (Hotline: 16121).",
            "Institution",
            "Chapter III, Consumer Rights Protection Act, 2009",
        ),
        (
            "30-Day Filing Window",
            "Complaints to DNCRP should generally be filed within 30 days from the date the cause of action arose.",
            "Procedural Condition",
            "Section 60, Consumer Rights Protection Act, 2009",
        ),
    ]
    cur.executemany(
        "INSERT INTO knowledge_concepts (term, definition, category, legal_reference) VALUES (?, ?, ?, ?)",
        concepts,
    )


def _seed_rules(cur: sqlite3.Cursor) -> None:
    rules = [
        (
            "RULE_01",
            "Defective Product Identification",
            "Defective Products",
            json.dumps(["PurchasedProduct(Customer, Product)", "Defective(Product)"]),
            "PossibleConsumerIssue(Customer)",
            "∀x ∀p (PurchasedProduct(x, p) ∧ Defective(p) → PossibleConsumerIssue(x))",
            "If a customer purchased a product and the product is defective, a possible consumer rights issue is identified.",
            "Section 44 & 45, Consumer Rights Protection Act, 2009",
            "Document the defect with photos/videos and contact the seller for repair, replacement, or refund.",
            json.dumps(["Purchase Receipt / Cash Memo", "Photos or Video of Defect", "Product Packaging"]),
            100,
            "CommercialResale(Customer)",
            "Exception: Purchases strictly for commercial resale may not qualify as personal consumer transactions under Section 2(19).",
        ),
        (
            "RULE_02",
            "Evidence Preservation Recommendation",
            "General",
            json.dumps(["HasReceipt(Customer)", "PossibleConsumerIssue(Customer)"]),
            "HasValidPurchaseEvidence(Customer)",
            "∀x (HasReceipt(x) ∧ PossibleConsumerIssue(x) → HasValidPurchaseEvidence(x))",
            "If a customer has a purchase receipt and faces a consumer issue, they hold valid primary purchase evidence.",
            "Section 38, Consumer Rights Protection Act, 2009",
            "Preserve the original cash memo, invoice, or digital payment screenshot safely.",
            json.dumps(["Original Cash Memo / Invoice", "bKash/Nagad/Card Payment Record"]),
            90,
            "",
            "",
        ),
        (
            "RULE_03",
            "Warranty Breach Detection",
            "Warranty Issues",
            json.dumps(["PurchasedProduct(Customer, Product)", "HasWarranty(Customer)", "Defective(Product)", "WarrantyRefused(Seller)"]),
            "WarrantyViolationIssue(Customer)",
            "∀x ∀p ∀s (PurchasedProduct(x, p) ∧ HasWarranty(x) ∧ Defective(p) ∧ WarrantyRefused(s) → WarrantyViolationIssue(x))",
            "If a defective product is covered by a warranty and the seller refuses to honor it, a warranty violation issue exists.",
            "Section 45, Consumer Rights Protection Act, 2009",
            "Present the warranty card in writing to the seller/brand service center; if refused, escalate to DNCRP.",
            json.dumps(["Signed Warranty Card", "Purchase Receipt", "Written Refusal or Chat Log"]),
            95,
            "WarrantyExpired(Product)",
            "Exception: If the warranty period has already expired or physical damage voided terms, seller warranty obligation may not apply.",
        ),
        (
            "RULE_04",
            "Seller Unresolved Escalation",
            "General",
            json.dumps(["PossibleConsumerIssue(Customer)", "ContactedSeller(Customer)", "NotResolved(Customer)"]),
            "NeedsFormalEscalation(Customer)",
            "∀x (PossibleConsumerIssue(x) ∧ ContactedSeller(x) ∧ NotResolved(x) → NeedsFormalEscalation(x))",
            "If the customer contacted the seller about a consumer issue and it remains unresolved, formal escalation is recommended.",
            "Section 60, Consumer Rights Protection Act, 2009",
            "Prepare a formal complaint for the Directorate of National Consumer Rights Protection (DNCRP) via hotline 16121 or online portal.",
            json.dumps(["Communication Log / Call Record", "Written Complaint Draft", "Purchase Receipt"]),
            85,
            "",
            "",
        ),
        (
            "RULE_05",
            "DNCRP Complaint Eligibility",
            "General",
            json.dumps(["NeedsFormalEscalation(Customer)", "HasValidPurchaseEvidence(Customer)"]),
            "EligibleForDNCRPComplaint(Customer)",
            "∀x (NeedsFormalEscalation(x) ∧ HasValidPurchaseEvidence(x) ∧ ¬Exceeded30Days(x) → EligibleForDNCRPComplaint(x))",
            "If formal escalation is needed, valid evidence exists, and the issue is within the 30-day window, the customer is eligible to file a DNCRP complaint.",
            "Section 60 & 76, Consumer Rights Protection Act, 2009",
            "Submit complaint to DNCRP (dncrp.gov.bd) within 30 days of the incident. Note: Complainants may receive 25% of any fine imposed under Section 76(4).",
            json.dumps(["NID Copy", "Purchase Receipt", "Complaint Application", "Supporting Evidence"]),
            80,
            "Exceeded30Days(Customer)",
            "Exception: Under Section 60, complaints filed after 30 days may be rejected unless valid delay justification is accepted.",
        ),
        (
            "RULE_06",
            "Misleading Advertisement Issue",
            "Misleading Advertisements",
            json.dumps(["PurchasedProduct(Customer, Product)", "ProductDiffersFromAd(Product)"]),
            "PossibleConsumerIssue(Customer)",
            "∀x ∀p (PurchasedProduct(x, p) ∧ ProductDiffersFromAd(p) → PossibleConsumerIssue(x))",
            "If a purchased product or service materially differs from its advertisement, it indicates a possible misleading advertisement violation.",
            "Section 44, Consumer Rights Protection Act, 2009",
            "Save screenshots/links of the original advertisement alongside photos of the delivered item.",
            json.dumps(["Ad Screenshot / URL", "Delivered Product Photos", "Order Confirmation"]),
            95,
            "",
            "",
        ),
        (
            "RULE_07",
            "Misleading Ad Specific Violation",
            "Misleading Advertisements",
            json.dumps(["PossibleConsumerIssue(Customer)", "ProductDiffersFromAd(Product)", "FalseClaimMade(Seller)"]),
            "MisleadingAdViolation(Customer)",
            "∀x ∀p ∀s (PossibleConsumerIssue(x) ∧ ProductDiffersFromAd(p) ∧ FalseClaimMade(s) → MisleadingAdViolation(x))",
            "If a seller made false claims and the delivered product differs from the ad, a deceptive advertisement violation is indicated.",
            "Section 44, Consumer Rights Protection Act, 2009 (Penalty: up to 1 year imprisonment or BDT 2,00,000 fine or both)",
            "Request full refund for misrepresentation and report the deceptive ad to DNCRP.",
            json.dumps(["Advertisement Proof", "Product Comparison Photos", "Invoice"]),
            88,
            "",
            "",
        ),
        (
            "RULE_08",
            "Incorrect Pricing / Overcharging",
            "Incorrect Pricing",
            json.dumps(["PurchasedProduct(Customer, Product)", "ChargedAboveMRP(Seller)"]),
            "PossibleConsumerIssue(Customer)",
            "∀x ∀p ∀s (PurchasedProduct(x, p) ∧ ChargedAboveMRP(s) → PossibleConsumerIssue(x))",
            "If a seller charged higher than the Maximum Retail Price (MRP) or displayed price tag, a consumer pricing issue is identified.",
            "Section 40, Consumer Rights Protection Act, 2009",
            "Keep the printed receipt showing the overcharged amount and photo of the MRP/price tag.",
            json.dumps(["Printed Receipt Showing Overcharge", "Photo of MRP / Price Label"]),
            95,
            "",
            "",
        ),
        (
            "RULE_09",
            "Overcharging Specific Violation",
            "Incorrect Pricing",
            json.dumps(["PossibleConsumerIssue(Customer)", "ChargedAboveMRP(Seller)", "HasPriceProof(Customer)"]),
            "OverchargingViolation(Customer)",
            "∀x ∀s (PossibleConsumerIssue(x) ∧ ChargedAboveMRP(s) ∧ HasPriceProof(x) → OverchargingViolation(x))",
            "With proof of displayed price/MRP and an overcharged receipt, a Section 40 overcharging violation can be substantiated.",
            "Section 40, Consumer Rights Protection Act, 2009 (Penalty: up to 1 year imprisonment or BDT 50,000 fine or both)",
            "Demand refund of excess amount or file a Section 40 complaint with DNCRP.",
            json.dumps(["Overcharged Receipt", "MRP / Menu / Price Tag Photo"]),
            88,
            "",
            "",
        ),
        (
            "RULE_10",
            "Poor-Quality Service Issue",
            "Poor-Quality Services",
            json.dumps(["PurchasedService(Customer, Service)", "ServiceNegligence(Service)"]),
            "PossibleConsumerIssue(Customer)",
            "∀x ∀sv (PurchasedService(x, sv) ∧ ServiceNegligence(sv) → PossibleConsumerIssue(x))",
            "If a consumer paid for a service and experienced negligence or substandard delivery, a consumer service issue is identified.",
            "Section 45 & Section 53, Consumer Rights Protection Act, 2009",
            "Record service details, dates, and any financial or physical harm caused by negligence.",
            json.dumps(["Service Agreement / Booking Slip", "Payment Receipt", "Incident Log"]),
            95,
            "",
            "",
        ),
        (
            "RULE_11",
            "Service Deficiency Violation",
            "Poor-Quality Services",
            json.dumps(["PossibleConsumerIssue(Customer)", "ServiceNegligence(Service)", "FinancialOrPhysicalHarm(Customer)"]),
            "ServiceDeficiencyViolation(Customer)",
            "∀x ∀sv (PossibleConsumerIssue(x) ∧ ServiceNegligence(sv) ∧ FinancialOrPhysicalHarm(x) → ServiceDeficiencyViolation(x))",
            "If service negligence caused financial loss or harm, a service deficiency violation under Section 45/53 is indicated.",
            "Section 45 & 53, Consumer Rights Protection Act, 2009",
            "Seek compensation or service rectification; escalate to DNCRP if unresolved.",
            json.dumps(["Service Contract", "Damage/Loss Proof", "Payment Proof"]),
            87,
            "",
            "",
        ),
        (
            "RULE_12",
            "Missing Evidence Advisory",
            "General",
            json.dumps(["PossibleConsumerIssue(Customer)", "NoReceipt(Customer)"]),
            "WeakEvidenceWarning(Customer)",
            "∀x (PossibleConsumerIssue(x) ∧ NoReceipt(x) → WeakEvidenceWarning(x))",
            "If a consumer issue exists but no receipt is available, alternative proof (SMS, bank/MFS log, witnesses) is needed.",
            "DNCRP Complaint Evidence Guidelines",
            "Gather alternative transaction proof such as bKash/Nagad SMS, bank statement, or CCTV/witness details before filing.",
            json.dumps(["MFS/Bank Transaction SMS", "Witness Statement", "Shop Photo"]),
            75,
            "",
            "",
        ),
    ]
    cur.executemany(
        """
        INSERT INTO predicate_rules (
            rule_code, name, category, antecedents_json, consequent, fol_formula,
            english_explanation, legal_reference, recommended_action,
            required_documents_json, priority, exception_condition, exception_note
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rules,
    )


def _seed_relations(cur: sqlite3.Cursor) -> None:
    relations = [
        ("Consumer", "Purchases", "Product", "Entity", "Object"),
        ("Consumer", "Avails", "Service", "Entity", "Object"),
        ("Product", "Sold By", "Seller", "Object", "Entity"),
        ("Service", "Provided By", "Seller", "Object", "Entity"),
        ("Seller", "May Provide", "Warranty", "Entity", "LegalConcept"),
        ("Seller", "Issues", "Purchase Receipt", "Entity", "Evidence"),
        ("Consumer", "Holds", "Consumer Rights", "Entity", "LegalConcept"),
        ("Consumer Rights", "Protected Under", "CRPA 2009", "LegalConcept", "Legislation"),
        ("Defective Product", "Violates", "Consumer Rights", "Issue", "LegalConcept"),
        ("Misleading Ad", "Violates", "Consumer Rights", "Issue", "LegalConcept"),
        ("Incorrect Pricing", "Violates", "Consumer Rights", "Issue", "LegalConcept"),
        ("Poor-Quality Service", "Violates", "Consumer Rights", "Issue", "LegalConcept"),
        ("Warranty Breach", "Violates", "Warranty", "Issue", "LegalConcept"),
        ("Consumer", "Files", "Complaint", "Entity", "Action"),
        ("Complaint", "Supported By", "Purchase Receipt", "Action", "Evidence"),
        ("Complaint", "Submitted To", "DNCRP", "Action", "Institution"),
        ("DNCRP", "Enforces", "CRPA 2009", "Institution", "Legislation"),
    ]
    cur.executemany(
        "INSERT INTO semantic_relations (source, relation, target, source_type, target_type) VALUES (?, ?, ?, ?, ?)",
        relations,
    )


def _seed_library(cur: sqlite3.Cursor) -> None:
    entries = [
        (
            "Defective, Adulterated, or Unpromised Goods",
            "Consumer Rights Protection Act, 2009",
            "Section 44 & Section 45",
            "Defective Products",
            "Protects consumers against receiving defective, adulterated, expired, or non-conforming goods that do not match promised quality.",
            "Right to repair, replacement, or full refund; right to file a complaint if seller refuses remedy.",
            "1. Contact seller with receipt. 2. If unresolved, file written/online complaint with DNCRP within 30 days. 3. Call 16121 for guidance.",
            "Cash memo/invoice, warranty card, photos/videos of defect, NID copy.",
            "Directorate of National Consumer Rights Protection (dncrp.gov.bd)",
        ),
        (
            "Deceptive & Misleading Advertisements",
            "Consumer Rights Protection Act, 2009",
            "Section 44",
            "Misleading Advertisements",
            "Prohibits any person or business from deceiving consumers by false or untrue representation in advertisements about quality, quantity, or origin.",
            "Right to accurate product information and protection against deceptive marketing.",
            "1. Capture screenshots/recordings of the ad. 2. Preserve delivery slip & product photos. 3. Submit complaint to DNCRP.",
            "Screenshot/URL of advertisement, order invoice, photos of actual product received.",
            "Consumer Rights Protection Act, 2009 — Section 44",
        ),
        (
            "Overcharging Above MRP or Displayed Price",
            "Consumer Rights Protection Act, 2009",
            "Section 40",
            "Incorrect Pricing",
            "Prohibits selling any goods, medicine, or service at a price higher than the fixed Maximum Retail Price (MRP) or displayed price list.",
            "Right to pay no more than the displayed or regulated MRP.",
            "1. Request itemized receipt. 2. Photograph displayed price/MRP. 3. Report immediately to DNCRP (16121).",
            "Printed receipt/bill, photo of MRP/price tag/menu.",
            "Consumer Rights Protection Act, 2009 — Section 40",
        ),
        (
            "Negligence & Substandard Service Delivery",
            "Consumer Rights Protection Act, 2009",
            "Section 45 & Section 53",
            "Poor-Quality Services",
            "Covers failure to provide promised services or endangering consumer safety/property through negligence or irresponsibility.",
            "Right to safe, promised-quality service and compensation/remedy for deficiency.",
            "1. Document service failure and losses. 2. Notify service provider in writing. 3. Escalate to DNCRP within 30 days.",
            "Service booking/contract, payment receipt, evidence of loss or negligence.",
            "Consumer Rights Protection Act, 2009 — Sections 45, 53",
        ),
        (
            "Warranty Commitments & Complaint Procedure",
            "Consumer Rights Protection Act, 2009",
            "Section 45, 60 & 76",
            "Warranty Issues",
            "Enforces written/promised seller commitments and sets the 30-day complaint filing window and 25% fine incentive for complainants.",
            "Right to promised after-sales warranty service and statutory redress through DNCRP.",
            "1. Present warranty card to authorized center. 2. Record refusal if denied. 3. File complaint via dncrp.gov.bd or local DNCRP office.",
            "Signed warranty card, purchase invoice, written/chat refusal record.",
            "DNCRP Official Portal (dncrp.gov.bd) & Hotline 16121",
        ),
    ]
    cur.executemany(
        """
        INSERT INTO legal_library (
            title, act_name, section, category, summary, consumer_rights,
            complaint_procedure, required_documents, official_source
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        entries,
    )


# --- CRUD Helpers ---

def fetch_all(table: str, order_by: str = "id ASC") -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(f"SELECT * FROM {table} ORDER BY {order_by}").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_active_rules() -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM predicate_rules WHERE is_active = 1 ORDER BY priority DESC, id ASC"
    ).fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        d["antecedents"] = json.loads(d["antecedents_json"])
        d["required_documents"] = json.loads(d["required_documents_json"])
        result.append(d)
    return result


def add_rule(rule_data: Dict[str, Any]) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO predicate_rules (
            rule_code, name, category, antecedents_json, consequent, fol_formula,
            english_explanation, legal_reference, recommended_action,
            required_documents_json, priority, exception_condition, exception_note, is_active
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """,
        (
            rule_data["rule_code"],
            rule_data["name"],
            rule_data["category"],
            json.dumps(rule_data["antecedents"]),
            rule_data["consequent"],
            rule_data["fol_formula"],
            rule_data["english_explanation"],
            rule_data["legal_reference"],
            rule_data["recommended_action"],
            json.dumps(rule_data.get("required_documents", [])),
            int(rule_data.get("priority", 80)),
            rule_data.get("exception_condition", ""),
            rule_data.get("exception_note", ""),
        ),
    )
    conn.commit()
    conn.close()


def toggle_rule_status(rule_id: int, is_active: int) -> None:
    conn = get_connection()
    conn.execute("UPDATE predicate_rules SET is_active = ? WHERE id = ?", (is_active, rule_id))
    conn.commit()
    conn.close()


def delete_rule(rule_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM predicate_rules WHERE id = ?", (rule_id,))
    conn.commit()
    conn.close()


def add_concept(term: str, definition: str, category: str, legal_reference: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO knowledge_concepts (term, definition, category, legal_reference) VALUES (?, ?, ?, ?)",
        (term, definition, category, legal_reference),
    )
    conn.commit()
    conn.close()


def delete_concept(concept_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM knowledge_concepts WHERE id = ?", (concept_id,))
    conn.commit()
    conn.close()


def add_semantic_relation(source: str, relation: str, target: str, source_type: str, target_type: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT OR IGNORE INTO semantic_relations (source, relation, target, source_type, target_type) VALUES (?, ?, ?, ?, ?)",
        (source, relation, target, source_type, target_type),
    )
    conn.commit()
    conn.close()


def delete_semantic_relation(rel_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM semantic_relations WHERE id = ?", (rel_id,))
    conn.commit()
    conn.close()


def save_user_profile(name: str, email: str, phone: str, district: str, occupation: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO user_profiles (name, email, phone, district, occupation) VALUES (?, ?, ?, ?, ?)",
        (name, email, phone, district, occupation),
    )
    conn.commit()
    conn.close()


def save_assessment(
    user_name: str,
    district: str,
    category: str,
    facts: List[str],
    conclusion: str,
    activated_rules: List[str],
) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO assessments (user_name, district, category, facts_json, conclusion, activated_rules_json)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_name, district, category, json.dumps(facts), conclusion, json.dumps(activated_rules)),
    )
    conn.commit()
    conn.close()


def get_dashboard_stats() -> Dict[str, int]:
    conn = get_connection()
    stats = {
        "concepts": conn.execute("SELECT COUNT(*) FROM knowledge_concepts").fetchone()[0],
        "rules": conn.execute("SELECT COUNT(*) FROM predicate_rules WHERE is_active = 1").fetchone()[0],
        "relations": conn.execute("SELECT COUNT(*) FROM semantic_relations").fetchone()[0],
        "library": conn.execute("SELECT COUNT(*) FROM legal_library").fetchone()[0],
        "assessments": conn.execute("SELECT COUNT(*) FROM assessments").fetchone()[0],
    }
    conn.close()
    return stats
