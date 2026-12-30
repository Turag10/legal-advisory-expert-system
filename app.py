"""
NYAYA-AI: Bangladesh Legal Information & Advisory Expert System
Topic: Knowledge Representation and Knowledge-Based Reasoning
Built with Python, Streamlit, SQLite, NetworkX, Plotly, and Matplotlib.
"""

import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import database as db
from inference_engine import (
    LegalInferenceEngine,
    ProofNode,
    build_facts_from_questionnaire,
)
from knowledge_graph import (
    render_matplotlib_knowledge_graph,
    render_plotly_knowledge_graph,
)
from theme import inject_custom_css, render_hero_hud

# Page Configuration
st.set_page_config(
    page_title="Legal Advisory Expert System",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize DB & Theme
db.init_db()
inject_custom_css()

# Session State Initialization
if "working_facts" not in st.session_state:
    st.session_state.working_facts = [
        "PurchasedProduct(Customer, Product)",
        "Defective(Product)",
        "HasReceipt(Customer)",
        "HasWarranty(Customer)",
        "ContactedSeller(Customer)",
        "NotResolved(Customer)",
        "WithinTimeLimit(Customer)",
    ]
if "selected_category" not in st.session_state:
    st.session_state.selected_category = "Defective Products"
if "last_fc_result" not in st.session_state:
    st.session_state.last_fc_result = None
if "last_bc_result" not in st.session_state:
    st.session_state.last_bc_result = None
if "active_user" not in st.session_state:
    st.session_state.active_user = {
        "name": "Citizen User",
        "district": "Dhaka",
        "email": "",
        "phone": "",
        "occupation": "Student / Consumer",
    }

# Sidebar Navigation
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center; padding: 0.6rem 0 1rem 0; border-bottom: 1px solid rgba(103,232,249,0.35);">
            <div style="font-family:'Orbitron',sans-serif; font-size:1.05rem; font-weight:800; color:#67E8F9; letter-spacing:0.06em; text-shadow:0 0 14px rgba(103,232,249,0.6);">
                ⚖️ Legal Advisory Expert System
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    MODULES = [
        "Dashboard",
        "User Profile",
        "Legal Problem Assessment",
        "Legal Analysis",
        "Final Suggestion",
        "Forward Chaining",
        "Backward Chaining",
        "Knowledge Base",
        "Knowledge Graph",
        "Explanation System",
        "Legal Information Library",
        "Admin Panel",
        "About Project",
    ]
    selected_module = st.radio("System Modules", MODULES, index=0)


# Top-Right Profile Utility Bar (moved from sidebar with nice icon)
_top_spacer, _top_profile_col = st.columns([5.2, 1.8])
with _top_profile_col:
    _u = st.session_state.active_user
    with st.popover(f"👤 {_u['name']} ({_u['district']})", use_container_width=True):
        st.markdown(
            """
            <div style="display:flex; align-items:center; gap:0.6rem; margin-bottom:0.6rem;">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#67E8F9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                    <circle cx="12" cy="7" r="4"/>
                </svg>
                <div>
                    <div style="font-family:'Orbitron',sans-serif; font-size:0.82rem; color:#67E8F9;">ACTIVE CITIZEN PROFILE</div>
                    <div style="font-size:0.75rem; color:#BAE6FD;">Quick Update</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("quick_profile_popover"):
            q_name = st.text_input("Name", value=_u["name"])
            q_dist = st.selectbox(
                "District",
                ["Dhaka", "Chattogram", "Rajshahi", "Khulna", "Sylhet", "Barishal", "Rangpur", "Mymensingh", "Cumilla", "Gazipur"],
                index=["Dhaka", "Chattogram", "Rajshahi", "Khulna", "Sylhet", "Barishal", "Rangpur", "Mymensingh", "Cumilla", "Gazipur"].index(_u["district"])
                if _u["district"] in ["Dhaka", "Chattogram", "Rajshahi", "Khulna", "Sylhet", "Barishal", "Rangpur", "Mymensingh", "Cumilla", "Gazipur"]
                else 0,
            )
            q_occ = st.text_input("Occupation", value=_u["occupation"])
            if st.form_submit_button("Update Profile"):
                st.session_state.active_user["name"] = q_name or "Citizen User"
                st.session_state.active_user["district"] = q_dist
                st.session_state.active_user["occupation"] = q_occ
                db.save_user_profile(
                    st.session_state.active_user["name"],
                    _u.get("email", ""),
                    _u.get("phone", ""),
                    q_dist,
                    q_occ,
                )
                st.success("Profile updated!")
                st.rerun()
        st.caption(f"Working Memory: {len(st.session_state.working_facts)} active facts")


def render_proof_tree(node: ProofNode, indent: int = 0) -> None:
    """Recursively render a Backward Chaining ProofTree in Streamlit."""
    pad = "&nbsp;" * (indent * 6)
    if node.status == "TRUE_FACT":
        icon, color = "✅", "#6EE7B7"
        detail = "Known Fact in Working Memory"
    elif node.status == "TRUE_DERIVED":
        icon, color = "⚡", "#38BDF8"
        detail = f"Proven via <code>{node.rule_code}</code> ({node.rule_name})"
    elif node.status == "BLOCKED_BY_EXCEPTION":
        icon, color = "⚠️", "#F472B6"
        detail = f"Blocked by Exception ({node.rule_code}): {node.exception_note}"
    else:
        icon, color = "❌", "#F87171"
        detail = f"Unproven (Missing: {', '.join(node.missing_facts)})" if node.missing_facts else "Unproven"

    st.markdown(
        f"""
        <div style="margin: 0.3rem 0; padding: 0.45rem 0.75rem; border-left: 3px solid {color}; background: rgba(24,52,108,0.78); border-radius: 6px;">
            {pad}{icon} <strong style="color:{color}; font-family:'JetBrains Mono',monospace;">{node.goal}</strong>
            <span style="color:#E0F2FE; font-size:0.84rem;"> — {detail}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for child in node.children:
        render_proof_tree(child, indent + 1)


# ==============================================================================
# 1. DASHBOARD
# ==============================================================================
if selected_module == "Dashboard":
    render_hero_hud("Legal Advisory Expert System", "An AI-powered legal expert system")

    stats = db.get_dashboard_stats()
    c1, c2, c3, c4, c5 = st.columns(5)
    metrics = [
        (c1, stats["concepts"], "Legal Concepts"),
        (c2, stats["rules"], "Active Rules"),
        (c3, stats["relations"], "Graph Relations"),
        (c4, stats["library"], "Law Sections"),
        (c5, stats["assessments"], "Saved Cases"),
    ]
    for col, val, label in metrics:
        with col:
            st.markdown(
                f"""
                <div class="hud-metric">
                    <div class="hud-metric-value">{val}</div>
                    <div class="hud-metric-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)
    col_l, col_r = st.columns([1.2, 1])

    with col_l:
        st.markdown(
            """
            <div class="cyber-card">
                <div class="cyber-card-title">System Architecture Pipeline</div>
                <p style="color:#CBD5E1; font-size:0.9rem; line-height:1.6;">
                    <strong>1. Knowledge Base (SQLite):</strong> Stores Bangladesh Consumer Rights Protection Act (2009) concepts, IF-THEN rules, and First-Order Logic.<br>
                    <strong>2. Working Memory:</strong> Holds ground predicates like <code>PurchasedProduct(Customer, Product)</code> and <code>Defective(Product)</code>.<br>
                    <strong>3. Inference Engine (Custom Python):</strong> Executes both <em>Forward Chaining</em> (Facts &rarr; Conclusions) and <em>Backward Chaining</em> (Goal &rarr; Proof).<br>
                    <strong>4. Explanation &amp; Graph Facility:</strong> Explains every fired rule, legal exception, and renders an interactive Semantic Network.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_r:
        # Plotly Donut Chart of Rules by Category
        rules = db.get_active_rules()
        cat_counts = pd.Series([r["category"] for r in rules]).value_counts()
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=cat_counts.index,
                    values=cat_counts.values,
                    hole=0.58,
                    marker=dict(
                        colors=["#38BDF8", "#0EA5E9", "#22D3EE", "#818CF8", "#34D399", "#F472B6"]
                    ),
                    textfont=dict(color="#F8FAFC"),
                )
            ]
        )
        fig.update_layout(
            title=dict(text="Active Rules by Legal Category", font=dict(color="#67E8F9", size=14)),
            paper_bgcolor="rgba(22,48,98,0.85)",
            plot_bgcolor="rgba(22,48,98,0.85)",
            legend=dict(font=dict(color="#F1F5F9", size=11)),
            margin=dict(t=45, b=15, l=15, r=15),
            height=290,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Recent Assessments
    st.subheader("Recent Case Assessments")
    assessments = db.fetch_all("assessments", "id DESC")
    if assessments:
        df = pd.DataFrame(assessments)[["id", "user_name", "district", "category", "conclusion", "created_at"]]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No saved assessments yet. Go to **Legal Problem Assessment** & **Legal Analysis** to evaluate a case.")


# ==============================================================================
# 2. USER PROFILE
# ==============================================================================
elif selected_module == "User Profile":
    render_hero_hud("Citizen / User Profile", "Store your profile context for personalized legal assessment records.")
    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name", value=st.session_state.active_user["name"])
            email = st.text_input("Email (Optional)", value=st.session_state.active_user["email"])
            occupation = st.text_input("Occupation", value=st.session_state.active_user["occupation"])
        with col2:
            district = st.selectbox(
                "District (Bangladesh)",
                ["Dhaka", "Chattogram", "Rajshahi", "Khulna", "Sylhet", "Barishal", "Rangpur", "Mymensingh", "Cumilla", "Gazipur"],
                index=0,
            )
            phone = st.text_input("Phone (Optional)", value=st.session_state.active_user["phone"])

        submitted = st.form_submit_button("Save User Profile")
        if submitted:
            st.session_state.active_user = {
                "name": name or "Citizen User",
                "email": email,
                "phone": phone,
                "district": district,
                "occupation": occupation,
            }
            db.save_user_profile(name or "Citizen User", email, phone, district, occupation)
            st.success("Profile saved to SQLite database and activated for this session!")

    profiles = db.fetch_all("user_profiles", "id DESC")
    if profiles:
        st.subheader("Saved Profiles")
        st.dataframe(pd.DataFrame(profiles), use_container_width=True, hide_index=True)


# ==============================================================================
# 3. LEGAL PROBLEM ASSESSMENT
# ==============================================================================
elif selected_module == "Legal Problem Assessment":
    render_hero_hud("Legal Problem Assessment", "Answer structured questions to populate AI Working Memory with Predicate Logic facts.")

    categories = [
        "Defective Products",
        "Misleading Advertisements",
        "Incorrect Pricing",
        "Poor-Quality Services",
        "Warranty Issues",
    ]
    category = st.selectbox("Select Consumer Issue Category", categories, index=categories.index(st.session_state.selected_category))
    st.session_state.selected_category = category

    with st.form("assessment_form"):
        st.markdown(f"### Questions for: **{category}**")
        col1, col2 = st.columns(2)
        answers = {}

        with col1:
            if category == "Poor-Quality Services":
                answers["purchased_service"] = st.checkbox("Did you pay for / avail a service?", value=True)
                answers["service_negligence"] = st.checkbox("Was there negligence or substandard service delivery?", value=True)
                answers["financial_or_physical_harm"] = st.checkbox("Did it cause financial loss or physical harm?", value=True)
            else:
                answers["purchased_product"] = st.checkbox("Did you purchase a product?", value=True)

            if category == "Defective Products":
                answers["is_defective"] = st.checkbox("Is the product defective or damaged?", value=True)
            elif category == "Misleading Advertisements":
                answers["differs_from_ad"] = st.checkbox("Does the product differ from what was advertised?", value=True)
                answers["false_claim"] = st.checkbox("Did the seller make false/deceptive claims?", value=True)
            elif category == "Incorrect Pricing":
                answers["charged_above_mrp"] = st.checkbox("Were you charged above MRP / displayed price?", value=True)
                answers["has_price_proof"] = st.checkbox("Do you have proof of the displayed price / MRP?", value=True)
            elif category == "Warranty Issues":
                answers["is_defective"] = st.checkbox("Does the product have a defect covered by warranty?", value=True)
                answers["warranty_refused"] = st.checkbox("Did the seller/service center refuse warranty service?", value=True)
                answers["warranty_expired"] = st.checkbox("Has the warranty period already expired? (Exception)", value=False)

        with col2:
            answers["has_receipt"] = st.checkbox("Do you have a purchase receipt / cash memo / digital invoice?", value=True)
            if category != "Warranty Issues":
                answers["has_warranty"] = st.checkbox("Did the seller provide a warranty?", value=True)
            else:
                answers["has_warranty"] = True
            answers["contacted_seller"] = st.checkbox("Did you contact the seller regarding the issue?", value=True)
            answers["not_resolved"] = st.checkbox("Was the problem left unresolved by the seller?", value=True)
            answers["within_30_days"] = st.checkbox("Did the incident occur within the last 30 days?", value=True)
            answers["commercial_resale"] = st.checkbox("Was this purchase strictly for commercial resale? (Exception)", value=False)

        submit_btn = st.form_submit_button("Load Facts into Working Memory & Analyze")

    if submit_btn:
        facts = build_facts_from_questionnaire(category, answers)
        st.session_state.working_facts = facts
        engine = LegalInferenceEngine(db.get_active_rules())
        fc_res = engine.forward_chain(facts)
        st.session_state.last_fc_result = fc_res

        primary_conclusion = ", ".join(fc_res["inferred_facts"]) if fc_res["inferred_facts"] else "No violation inferred"
        db.save_assessment(
            st.session_state.active_user["name"],
            st.session_state.active_user["district"],
            category,
            facts,
            primary_conclusion,
            fc_res["activated_rule_codes"],
        )
        st.success("Facts loaded into Working Memory and analyzed! View full details in **Legal Analysis** or **Explanation System**.")

    st.subheader("Current Working Memory (Predicate Facts)")
    pills_html = "".join(f'<span class="logic-pill">{f}</span>' for f in st.session_state.working_facts)
    st.markdown(f'<div class="cyber-card">{pills_html}</div>', unsafe_allow_html=True)


# ==============================================================================
# 4. LEGAL ANALYSIS
# ==============================================================================
elif selected_module == "Legal Analysis":
    render_hero_hud("Comprehensive Legal Analysis", "Combined Forward & Backward Chaining evaluation of your current case.")

    rules = db.get_active_rules()
    engine = LegalInferenceEngine(rules)
    facts = st.session_state.working_facts
    fc_res = engine.forward_chain(facts)
    st.session_state.last_fc_result = fc_res

    inferred = fc_res["inferred_facts"]
    if inferred:
        st.markdown(
            f"""
            <div class="cyber-card">
                <div class="cyber-card-title">Derived Legal Conclusions ({len(inferred)})</div>
                {"".join(f'<span class="logic-pill logic-pill-inferred">{f}</span>' for f in inferred)}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.warning("No legal conclusions were derived from the current facts.")

    if fc_res["exceptions"]:
        for exc in fc_res["exceptions"]:
            st.error(f"**Exception Triggered ({exc['rule_code']} - {exc['rule_name']}):** {exc['exception_note']}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="cyber-card"><div class="cyber-card-title">Recommended Next Steps</div>', unsafe_allow_html=True)
        if fc_res["recommended_actions"]:
            for i, act in enumerate(fc_res["recommended_actions"], 1):
                st.markdown(f"**{i}.** {act}")
        else:
            st.write("No specific actions triggered.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="cyber-card"><div class="cyber-card-title">Required Documents &amp; Evidence Checklist</div>', unsafe_allow_html=True)
        if fc_res["required_documents"]:
            for doc in fc_res["required_documents"]:
                st.markdown(f"- [x] {doc}")
        else:
            st.write("No specific documents required.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="cyber-card"><div class="cyber-card-title">Supporting Bangladesh Legal Provisions</div>', unsafe_allow_html=True)
    for cite in fc_res["legal_citations"]:
        st.markdown(f"- 📜 **{cite}**")
    st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# 4B. FINAL SUGGESTION (Applied Rules + Forward & Backward Chaining)
# ==============================================================================
elif selected_module == "Final Suggestion":
    render_hero_hud(
        "Final Legal Suggestion",
        "Actionable legal suggestions backed by Applied Rules, Forward Chaining, and Backward Chaining verification.",
    )

    rules = db.get_active_rules()
    engine = LegalInferenceEngine(rules)
    facts = st.session_state.working_facts
    fc_res = engine.forward_chain(facts)
    st.session_state.last_fc_result = fc_res

    inferred = fc_res["inferred_facts"]
    applied_steps = [s for s in fc_res["steps"] if not s.exception_triggered]
    blocked_steps = [s for s in fc_res["steps"] if s.exception_triggered]

    # 1. Final Suggestion Summary
    if fc_res["recommended_actions"]:
        actions_html = "".join(
            f"<div style='margin:0.35rem 0; color:#F1F5F9;'><strong>{i}.</strong> {act}</div>"
            for i, act in enumerate(fc_res["recommended_actions"], 1)
        )
        st.markdown(
            f"""
            <div class="cyber-card">
                <div class="cyber-card-title">Final Suggested Actions ({len(fc_res['recommended_actions'])})</div>
                {actions_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.warning("No final suggestions were triggered from the current Working Memory facts. Complete **Legal Problem Assessment** first.")

    if blocked_steps:
        for b in blocked_steps:
            st.error(f"**Exception Alert ({b.rule_code} — {b.rule_name}):** {b.exception_note}")

    col_doc, col_law = st.columns(2)
    with col_doc:
        st.markdown('<div class="cyber-card"><div class="cyber-card-title">Required Documents</div>', unsafe_allow_html=True)
        if fc_res["required_documents"]:
            for d in fc_res["required_documents"]:
                st.markdown(f"- [x] {d}")
        else:
            st.write("None")
        st.markdown("</div>", unsafe_allow_html=True)
    with col_law:
        st.markdown('<div class="cyber-card"><div class="cyber-card-title">Applicable Legal Citations</div>', unsafe_allow_html=True)
        if fc_res["legal_citations"]:
            for c in fc_res["legal_citations"]:
                st.markdown(f"- 📜 **{c}**")
        else:
            st.write("None")
        st.markdown("</div>", unsafe_allow_html=True)

    # 2. Applied Rules for the Suggestion
    st.subheader("Applied Rules for This Suggestion")
    if applied_steps:
        for s in applied_steps:
            st.markdown(
                f"""
                <div class="cyber-card">
                    <div class="cyber-card-title">{s.rule_code} — {s.rule_name}</div>
                    <div><strong>IF:</strong> {' <strong style="color:#67E8F9;">AND</strong> '.join(f'<code>{a}</code>' for a in s.matched_antecedents)}</div>
                    <div style="margin-top:0.25rem;"><strong>THEN:</strong> <span class="logic-pill logic-pill-inferred">{s.derived_consequent}</span></div>
                    <div style="margin-top:0.35rem; color:#BAE6FD; font-family:'JetBrains Mono',monospace; font-size:0.83rem;">FOL: {s.fol_formula}</div>
                    <div style="margin-top:0.3rem; color:#E0F2FE; font-size:0.88rem;"><strong>Suggested Action:</strong> {s.recommended_action}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No rules were applied for the current facts.")

    # 3. Forward Chaining & Backward Chaining Tabs for the Suggestion
    tab_fc, tab_bc = st.tabs(["Forward Chaining (Facts → Suggestion)", "Backward Chaining (Goal → Proof Tree)"])

    with tab_fc:
        st.markdown("**Initial Working Memory Facts:**")
        st.markdown("".join(f'<span class="logic-pill">{f}</span>' for f in fc_res["initial_facts"]), unsafe_allow_html=True)
        st.markdown("<br>**Step-by-Step Forward Chaining Derivation:**", unsafe_allow_html=True)
        if fc_res["steps"]:
            for step in fc_res["steps"]:
                badge = "⚠️ EXCEPTION BLOCKED" if step.exception_triggered else "✅ RULE FIRED"
                st.markdown(
                    f"""
                    <div class="cyber-card">
                        <div class="cyber-card-title">Step {step.step_num}: {step.rule_code} — {step.rule_name} [{badge}]</div>
                        <div><strong>Matched:</strong> {' ∧ '.join(f'<code>{a}</code>' for a in step.matched_antecedents)}</div>
                        <div style="margin-top:0.25rem;"><strong>Derived:</strong> <span class="logic-pill {'logic-pill-exception' if step.exception_triggered else 'logic-pill-inferred'}">{step.derived_consequent}</span></div>
                        <div style="margin-top:0.25rem; color:#E0F2FE; font-size:0.86rem;">{step.explanation}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No Forward Chaining steps triggered.")

    with tab_bc:
        goal_options = inferred if inferred else sorted(list({r["consequent"] for r in rules}))
        default_idx = len(goal_options) - 1 if inferred else 0
        verify_goal = st.selectbox("Select Suggestion Goal to Verify:", goal_options, index=default_idx, key="final_sugg_bc_goal")
        proven, tree = engine.backward_chain(verify_goal, facts)
        if proven:
            st.success(f"VERIFIED TRUE: `{verify_goal}` is logically proven by your facts.")
        else:
            st.error(f"NOT PROVEN: `{verify_goal}` could not be established (missing facts or blocked by exception).")
        st.markdown("**Backward Chaining Recursive Proof Tree:**")
        render_proof_tree(tree)


# ==============================================================================
# 5. FORWARD CHAINING
# ==============================================================================
elif selected_module == "Forward Chaining":
    render_hero_hud("Forward Chaining Engine (Facts → Conclusions)", "Interactive data-driven inference trace written from scratch in Python.")

    rules = db.get_active_rules()
    all_possible_facts = sorted(
        list(
            {ant for r in rules for ant in r["antecedents"]}
            | {r["exception_condition"] for r in rules if r.get("exception_condition")}
            | set(st.session_state.working_facts)
        )
    )

    selected_facts = st.multiselect(
        "Select Initial Facts in Working Memory:",
        options=all_possible_facts,
        default=[f for f in st.session_state.working_facts if f in all_possible_facts],
    )

    if st.button("Run Forward Chaining"):
        st.session_state.working_facts = selected_facts
        engine = LegalInferenceEngine(rules)
        res = engine.forward_chain(selected_facts)
        st.session_state.last_fc_result = res

        st.subheader("Step-by-Step Inference Trace")
        if not res["steps"]:
            st.info("No rules matched the selected initial facts.")
        for step in res["steps"]:
            badge = "⚠️ EXCEPTION BLOCKED" if step.exception_triggered else "✅ RULE FIRED"
            st.markdown(
                f"""
                <div class="cyber-card">
                    <div class="cyber-card-title">Step {step.step_num}: {step.rule_code} — {step.rule_name} [{badge}]</div>
                    <div><strong>Matched Facts:</strong> {' ∧ '.join(f'<code>{a}</code>' for a in step.matched_antecedents)}</div>
                    <div style="margin-top:0.35rem;"><strong>Derived:</strong> <span class="logic-pill {'logic-pill-exception' if step.exception_triggered else 'logic-pill-inferred'}">{step.derived_consequent}</span></div>
                    <div style="margin-top:0.35rem; color:#94A3B8; font-size:0.88rem;"><strong>FOL:</strong> <code>{step.fol_formula}</code></div>
                    <div style="margin-top:0.35rem; color:#CBD5E1; font-size:0.88rem;">{step.explanation}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ==============================================================================
# 6. BACKWARD CHAINING
# ==============================================================================
elif selected_module == "Backward Chaining":
    render_hero_hud("Backward Chaining Engine (Goal → Proof)", "Goal-driven recursive verification against Working Memory.")

    rules = db.get_active_rules()
    possible_goals = sorted(list({r["consequent"] for r in rules}))
    target_goal = st.selectbox("Select Target Legal Goal to Prove:", possible_goals)

    st.markdown("**Current Working Memory Facts:**")
    st.markdown("".join(f'<span class="logic-pill">{f}</span>' for f in st.session_state.working_facts), unsafe_allow_html=True)

    if st.button("Verify Goal via Backward Chaining"):
        engine = LegalInferenceEngine(rules)
        proven, tree = engine.backward_chain(target_goal, st.session_state.working_facts)
        st.session_state.last_bc_result = (target_goal, proven, tree)

        if proven:
            st.success(f"GOAL PROVEN TRUE: `{target_goal}` is supported by current facts.")
        else:
            st.error(f"GOAL NOT PROVEN (FALSE / BLOCKED): `{target_goal}` could not be established.")

        st.subheader("Recursive Goal Proof Tree")
        render_proof_tree(tree)


# ==============================================================================
# 7. KNOWLEDGE BASE (PREDICATE LOGIC & PRODUCTION RULES)
# ==============================================================================
elif selected_module == "Knowledge Base":
    render_hero_hud("Knowledge Base & Predicate Logic", "Inspect First-Order Logic (∀x) rules, IF-THEN productions, and core legal concepts.")

    tab1, tab2 = st.tabs(["IF-THEN Rules & First-Order Logic", "Legal Concepts"])
    with tab1:
        rules = db.get_active_rules()
        for r in rules:
            st.markdown(
                f"""
                <div class="cyber-card">
                    <div class="cyber-card-title">{r['rule_code']} &bull; {r['name']} ({r['category']})</div>
                    <div><strong>IF:</strong> {' <strong style="color:#38BDF8;">AND</strong> '.join(f'<code>{a}</code>' for a in r['antecedents'])}</div>
                    <div style="margin-top:0.25rem;"><strong>THEN:</strong> <span class="logic-pill logic-pill-inferred">{r['consequent']}</span></div>
                    <div style="margin-top:0.4rem; color:#7DD3FC; font-family:'JetBrains Mono',monospace; font-size:0.84rem;">FOL: {r['fol_formula']}</div>
                    <div style="margin-top:0.35rem; color:#CBD5E1; font-size:0.88rem;">{r['english_explanation']}</div>
                    <div style="margin-top:0.3rem; color:#94A3B8; font-size:0.82rem;"><strong>Source:</strong> {r['legal_reference']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab2:
        concepts = db.fetch_all("knowledge_concepts")
        st.dataframe(pd.DataFrame(concepts), use_container_width=True, hide_index=True)


# ==============================================================================
# 8. KNOWLEDGE GRAPH
# ==============================================================================
elif selected_module == "Knowledge Graph":
    render_hero_hud("Interactive Legal Knowledge Graph", "Semantic Network of Bangladesh Consumer Protection concepts rendered with NetworkX & Plotly.")

    relations = db.fetch_all("semantic_relations")
    fig = render_plotly_knowledge_graph(relations)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Generate Static Matplotlib Graph (High-DPI PNG)"):
            png_bytes = render_matplotlib_knowledge_graph(relations)
            st.image(png_bytes, caption="Semantic Network (Matplotlib Export)", use_container_width=True)
            st.download_button("Download PNG", data=png_bytes, file_name="legal_knowledge_graph.png", mime="image/png")

    with col2:
        st.subheader("Semantic Triples")
        st.dataframe(pd.DataFrame(relations)[["source", "relation", "target"]], use_container_width=True, hide_index=True)


# ==============================================================================
# 9. EXPLANATION SYSTEM
# ==============================================================================
elif selected_module == "Explanation System":
    render_hero_hud("AI Explanation Facility", "Transparent audit trail showing why conclusions were reached or blocked.")

    engine = LegalInferenceEngine(db.get_active_rules())
    fc_res = engine.forward_chain(st.session_state.working_facts)

    st.markdown(
        """
        <div class="cyber-card">
            <div class="cyber-card-title">Working Memory Snapshot</div>
            <p style="color:#94A3B8; font-size:0.86rem;">Initial user facts vs. newly inferred conclusions:</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Initial Facts (User Input)**")
        st.markdown("".join(f'<span class="logic-pill">{f}</span>' for f in fc_res["initial_facts"]), unsafe_allow_html=True)
    with c2:
        st.markdown("**Inferred Conclusions (AI Derived)**")
        if fc_res["inferred_facts"]:
            st.markdown("".join(f'<span class="logic-pill logic-pill-inferred">{f}</span>' for f in fc_res["inferred_facts"]), unsafe_allow_html=True)
        else:
            st.write("None")

    st.subheader("Rule Activation Reasoning Chain")
    for s in fc_res["steps"]:
        with st.expander(f"Step {s.step_num}: {s.rule_code} — {s.rule_name}", expanded=True):
            st.write(f"**English Explanation:** {s.explanation}")
            st.code(s.fol_formula, language="text")
            st.write(f"**Legal Citation:** {s.legal_reference}")
            if s.exception_triggered:
                st.warning(f"Exception: {s.exception_note}")


# ==============================================================================
# 10. LEGAL INFORMATION LIBRARY
# ==============================================================================
elif selected_module == "Legal Information Library":
    render_hero_hud("Bangladesh Consumer Law Library", "Educational reference to the Consumer Rights Protection Act, 2009 & DNCRP procedures.")

    entries = db.fetch_all("legal_library")
    for e in entries:
        with st.expander(f"📜 {e['title']} — {e['section']}", expanded=True):
            st.markdown(f"**Legislation:** {e['act_name']} ({e['section']})")
            st.markdown(f"**Summary:** {e['summary']}")
            st.markdown(f"**Consumer Rights:** {e['consumer_rights']}")
            st.markdown(f"**Complaint Procedure:** {e['complaint_procedure']}")
            st.markdown(f"**Required Documents:** {e['required_documents']}")
            st.caption(f"Source: {e['official_source']}")


# ==============================================================================
# 11. ADMIN PANEL
# ==============================================================================
elif selected_module == "Admin Panel":
    render_hero_hud("Dynamic Knowledge Base Admin", "Add, toggle, or delete rules, concepts, and semantic relations. Changes immediately affect reasoning.")

    t1, t2, t3 = st.tabs(["Manage Rules", "Manage Concepts", "Manage Semantic Graph"])

    with t1:
        with st.form("add_rule_form"):
            st.subheader("Add New IF-THEN Production Rule")
            c1, c2 = st.columns(2)
            with c1:
                r_code = st.text_input("Rule Code", value="RULE_13")
                r_name = st.text_input("Rule Name", value="E-Commerce Non-Delivery")
                r_cat = st.selectbox("Category", ["Defective Products", "Misleading Advertisements", "Incorrect Pricing", "Poor-Quality Services", "Warranty Issues", "General"])
                r_ants = st.text_input("Antecedents (comma-separated)", value="PurchasedProduct(Customer, Product), PaidInAdvance(Customer), NotDelivered(Seller)")
                r_cons = st.text_input("Consequent", value="PossibleConsumerIssue(Customer)")
            with c2:
                r_fol = st.text_input("First-Order Logic Formula", value="∀x ∀p (PurchasedProduct(x, p) ∧ PaidInAdvance(x) ∧ NotDelivered(Seller) → PossibleConsumerIssue(x))")
                r_exp = st.text_input("English Explanation", value="If a consumer paid in advance and the seller failed to deliver, a consumer issue exists.")
                r_ref = st.text_input("Legal Reference", value="Section 45, Consumer Rights Protection Act, 2009")
                r_act = st.text_input("Recommended Action", value="Preserve payment receipt and file a complaint with DNCRP.")
                r_prio = st.number_input("Priority", min_value=1, max_value=200, value=85)

            if st.form_submit_button("Add Rule to SQLite Knowledge Base"):
                db.add_rule(
                    {
                        "rule_code": r_code,
                        "name": r_name,
                        "category": r_cat,
                        "antecedents": [a.strip() for a in r_ants.split(",") if a.strip()],
                        "consequent": r_cons.strip(),
                        "fol_formula": r_fol,
                        "english_explanation": r_exp,
                        "legal_reference": r_ref,
                        "recommended_action": r_act,
                        "required_documents": ["Payment Receipt", "Order Confirmation"],
                        "priority": r_prio,
                    }
                )
                st.success(f"Rule {r_code} added!")
                st.rerun()

        st.subheader("Existing Rules")
        all_rules = db.fetch_all("predicate_rules", "priority DESC")
        for r in all_rules:
            col_a, col_b, col_c = st.columns([5, 1, 1])
            col_a.write(f"**{r['rule_code']}** — {r['name']} (`{r['consequent']}`) | Active: {bool(r['is_active'])}")
            if col_b.button("Toggle", key=f"tog_{r['id']}"):
                db.toggle_rule_status(r["id"], 0 if r["is_active"] else 1)
                st.rerun()
            if col_c.button("Delete", key=f"del_{r['id']}"):
                db.delete_rule(r["id"])
                st.rerun()

    with t2:
        with st.form("add_concept_form"):
            c_term = st.text_input("Concept Term")
            c_def = st.text_area("Definition")
            c_cat = st.text_input("Category", value="Legal Concept")
            c_ref = st.text_input("Legal Reference", value="Consumer Rights Protection Act, 2009")
            if st.form_submit_button("Add Concept") and c_term:
                db.add_concept(c_term, c_def, c_cat, c_ref)
                st.success("Concept added!")
                st.rerun()
        st.dataframe(pd.DataFrame(db.fetch_all("knowledge_concepts")), use_container_width=True, hide_index=True)

    with t3:
        with st.form("add_rel_form"):
            c1, c2, c3 = st.columns(3)
            src = c1.text_input("Source Node")
            rel = c2.text_input("Relation Label")
            tgt = c3.text_input("Target Node")
            if st.form_submit_button("Add Semantic Relation") and src and rel and tgt:
                db.add_semantic_relation(src, rel, tgt, "LegalConcept", "LegalConcept")
                st.success("Relation added to Knowledge Graph!")
                st.rerun()
        st.dataframe(pd.DataFrame(db.fetch_all("semantic_relations")), use_container_width=True, hide_index=True)


# ==============================================================================
# 12. ABOUT PROJECT
# ==============================================================================
elif selected_module == "About Project":
    render_hero_hud("About Legal Advisory Expert System", "Artificial Intelligence Lab — Knowledge Representation & Knowledge-Based Reasoning")

    st.markdown(
        """
        <div class="cyber-card">
            <div class="cyber-card-title">Why This Is a Genuine AI Expert System</div>
            <p style="color:#CBD5E1; line-height:1.65;">
                Unlike a static form or simple database lookup, <strong>Legal Advisory Expert System</strong> separates domain knowledge
                from reasoning control using classical Artificial Intelligence architecture:
            </p>
            <ul style="color:#CBD5E1; line-height:1.7;">
                <li><strong>Knowledge Representation:</strong> Predicate Logic (<code>PurchasedProduct(Customer, Product)</code>), First-Order Logic (<code>&forall;x</code>), IF-THEN Production Rules, and Semantic Networks.</li>
                <li><strong>Custom Forward Chaining:</strong> Iterative fixpoint engine written from scratch in Python (<code>inference_engine.py</code>) that derives new legal conclusions from Working Memory.</li>
                <li><strong>Custom Backward Chaining:</strong> Recursive goal-driven prover that constructs a visual Proof Tree from target legal conclusions back to known facts.</li>
                <li><strong>Exception Handling:</strong> Detects legal exceptions such as expired warranties, commercial resale, or exceeding the 30-day DNCRP filing window.</li>
                <li><strong>Explanation Facility:</strong> Traces every fired rule, matched antecedent, and legal citation under Bangladesh's <em>Consumer Rights Protection Act, 2009</em>.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
