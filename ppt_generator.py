"""
Cool Minimalist PowerPoint (.pptx) Generator for Legal Advisory Expert System.
10-Slide Structure:
1. Title Slide  2. Content  3. Introduction  4. Problem Statement  5. Objectives
6. Methodology  7. Conclusion  8. Limitations  9. Future Works  10. Thank You
"""

import io
from typing import List, Optional
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# Cool Minimalist Ice-Slate & Electric Sky-Blue Palette
BG_LIGHT = RGBColor(248, 250, 252)      # #F8FAFC
BG_DARK = RGBColor(15, 37, 87)          # #0F2557 (Deep Sapphire)
ACCENT_BLUE = RGBColor(2, 132, 199)     # #0284C7 (Electric Sky-Blue)
ACCENT_CYAN = RGBColor(56, 189, 248)    # #38BDF8 (Bright Cyan)
INK_DARK = RGBColor(15, 23, 42)         # #0F172A
INK_BODY = RGBColor(51, 65, 85)         # #334155
INK_MUTED = RGBColor(100, 116, 139)     # #64748B
CARD_BG = RGBColor(255, 255, 255)       # #FFFFFF
CARD_BORDER = RGBColor(226, 232, 240)   # #E2E8F0
WHITE = RGBColor(255, 255, 255)
ICE_TEXT = RGBColor(224, 242, 254)      # #E0F2FE

LIVE_URL = "https://turag10-legal-advisory-expert-system-app-dya7xu.streamlit.app/"


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_minimal_chrome(slide, title: str, section_tag: str, slide_num: int, prs_w: int, prs_h: int) -> None:
    """Clean minimalist header: thin top accent bar, small uppercase tag, bold title, subtle footer."""
    _set_bg(slide, BG_LIGHT)

    # Thin top accent line
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs_w, Inches(0.08))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = ACCENT_BLUE
    top_bar.line.fill.background()

    # Section tag
    tag_box = slide.shapes.add_textbox(Inches(0.9), Inches(0.42), Inches(6.0), Inches(0.32))
    tp = tag_box.text_frame.paragraphs[0]
    tr = tp.add_run()
    tr.text = section_tag.upper()
    tr.font.name = "Calibri"
    tr.font.size = Pt(11)
    tr.font.bold = True
    tr.font.color.rgb = ACCENT_BLUE

    # Slide Title
    title_box = slide.shapes.add_textbox(Inches(0.9), Inches(0.72), Inches(11.5), Inches(0.65))
    p = title_box.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Calibri"
    r.font.size = Pt(32)
    r.font.bold = True
    r.font.color.rgb = INK_DARK

    # Minimal underline accent
    uline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(1.42), Inches(0.85), Inches(0.05))
    uline.fill.solid()
    uline.fill.fore_color.rgb = ACCENT_CYAN
    uline.line.fill.background()

    # Minimal footer
    f_box = slide.shapes.add_textbox(Inches(0.9), prs_h - Inches(0.5), Inches(8.5), Inches(0.3))
    fp = f_box.text_frame.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Legal Advisory Expert System  •  NITER CSE"
    fr.font.name = "Calibri"
    fr.font.size = Pt(10)
    fr.font.color.rgb = INK_MUTED

    n_box = slide.shapes.add_textbox(prs_w - Inches(1.4), prs_h - Inches(0.5), Inches(0.5), Inches(0.3))
    np = n_box.text_frame.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    nr = np.add_run()
    nr.text = f"{slide_num:02d}"
    nr.font.name = "Calibri"
    nr.font.size = Pt(11)
    nr.font.bold = True
    nr.font.color.rgb = ACCENT_BLUE


def _add_minimal_cards(slide, items: List[tuple], top: float = 1.78) -> None:
    """Render clean white minimalist cards with left sky-blue accent stripe."""
    card_h = Inches(1.12 if len(items) <= 4 else 0.92)
    gap = Inches(0.2 if len(items) <= 4 else 0.14)
    y = Inches(top)
    w = Inches(11.53)
    x = Inches(0.9)

    for heading, body in items:
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, card_h)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1)

        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y + Inches(0.14), Inches(0.07), card_h - Inches(0.28))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = ACCENT_BLUE
        stripe.line.fill.background()

        tb = slide.shapes.add_textbox(x + Inches(0.28), y + Inches(0.12), w - Inches(0.45), card_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = heading
        r1.font.name = "Calibri"
        r1.font.size = Pt(16)
        r1.font.bold = True
        r1.font.color.rgb = INK_DARK

        p2 = tf.add_paragraph()
        p2.space_before = Pt(3)
        r2 = p2.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(14)
        r2.font.color.rgb = INK_BODY

        y += card_h + gap


def build_presentation_bytes(
    presenter_name: str = "Student Name",
    presenter_roll: str = "DU Roll: XXXX",
    supervisor_name: str = "Mr. ABC",
    supervisor_designation: str = "Lecturer, Dept. of CSE, NITER",
) -> bytes:
    """Generate the 10-slide cool minimal PowerPoint presentation and return bytes."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # 1. TITLE SLIDE
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, BG_DARK)

    # Minimal geometric accent bar on left
    left_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.22), prs.slide_height)
    left_bar.fill.solid()
    left_bar.fill.fore_color.rgb = ACCENT_CYAN
    left_bar.line.fill.background()

    # Title & Motto
    tbox = s1.shapes.add_textbox(Inches(1.1), Inches(1.25), Inches(11.2), Inches(2.5))
    tf = tbox.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "ARTIFICIAL INTELLIGENCE LAB PRESENTATION"
    r0.font.name = "Calibri"
    r0.font.size = Pt(13)
    r0.font.bold = True
    r0.font.color.rgb = ACCENT_CYAN

    p1 = tf.add_paragraph()
    p1.space_before = Pt(12)
    r1 = p1.add_run()
    r1.text = "Legal Advisory Expert System"
    r1.font.name = "Calibri"
    r1.font.size = Pt(46)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(8)
    r2 = p2.add_run()
    r2.text = "An AI-powered legal expert system"
    r2.font.name = "Calibri"
    r2.font.size = Pt(22)
    r2.font.color.rgb = ICE_TEXT

    # Live URL pill
    url_pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(3.85), Inches(8.6), Inches(0.48))
    url_pill.fill.solid()
    url_pill.fill.fore_color.rgb = RGBColor(23, 56, 122)
    url_pill.line.color.rgb = ACCENT_CYAN
    url_pill.line.width = Pt(1)
    utf = url_pill.text_frame
    utf.vertical_anchor = MSO_ANCHOR.MIDDLE
    up = utf.paragraphs[0]
    up.alignment = PP_ALIGN.CENTER
    ur = up.add_run()
    ur.text = f"Live App:  {LIVE_URL}"
    ur.font.name = "Calibri"
    ur.font.size = Pt(13)
    ur.font.color.rgb = ACCENT_CYAN

    # Bottom Presenter & Supervisor metadata (Single Member)
    meta_box = s1.shapes.add_textbox(Inches(1.1), Inches(5.15), Inches(5.4), Inches(1.6))
    mtf = meta_box.text_frame
    mtf.word_wrap = True
    mp0 = mtf.paragraphs[0]
    mr0 = mp0.add_run()
    mr0.text = "PRESENTED BY"
    mr0.font.size = Pt(11)
    mr0.font.bold = True
    mr0.font.color.rgb = ACCENT_CYAN
    mp1 = mtf.add_paragraph()
    mp1.space_before = Pt(6)
    mr1 = mp1.add_run()
    mr1.text = f"{presenter_name}\n{presenter_roll}"
    mr1.font.size = Pt(16)
    mr1.font.color.rgb = WHITE

    sup_box = s1.shapes.add_textbox(Inches(6.9), Inches(5.15), Inches(5.5), Inches(1.6))
    stf = sup_box.text_frame
    stf.word_wrap = True
    sp0 = stf.paragraphs[0]
    sr0 = sp0.add_run()
    sr0.text = "SUPERVISED BY"
    sr0.font.size = Pt(11)
    sr0.font.bold = True
    sr0.font.color.rgb = ACCENT_CYAN
    sp1 = stf.add_paragraph()
    sp1.space_before = Pt(6)
    sr1 = sp1.add_run()
    sr1.text = f"{supervisor_name}\n{supervisor_designation}"
    sr1.font.size = Pt(16)
    sr1.font.color.rgb = WHITE

    # ------------------------------------------------------------------
    # 2. CONTENT
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s2, "Content", "Overview", 2, prs.slide_width, prs.slide_height)

    toc_items = [
        ("01", "Introduction"),
        ("02", "Problem Statement"),
        ("03", "Objectives"),
        ("04", "Methodology"),
        ("05", "Conclusion"),
        ("06", "Limitations"),
        ("07", "Future Works"),
        ("08", "Thank You"),
    ]
    for idx, (num, label) in enumerate(toc_items):
        col = idx // 4
        row = idx % 4
        x = Inches(0.9 + col * 5.95)
        y = Inches(1.9 + row * 1.18)
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.55), Inches(0.92))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1)

        tb = s2.shapes.add_textbox(x + Inches(0.25), y + Inches(0.2), Inches(5.0), Inches(0.55))
        p = tb.text_frame.paragraphs[0]
        r_num = p.add_run()
        r_num.text = f"{num}   "
        r_num.font.name = "Calibri"
        r_num.font.size = Pt(18)
        r_num.font.bold = True
        r_num.font.color.rgb = ACCENT_BLUE

        r_lbl = p.add_run()
        r_lbl.text = label
        r_lbl.font.name = "Calibri"
        r_lbl.font.size = Pt(18)
        r_lbl.font.bold = True
        r_lbl.font.color.rgb = INK_DARK

    # ------------------------------------------------------------------
    # 3. INTRODUCTION
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s3, "Introduction", "Section 01", 3, prs.slide_width, prs.slide_height)
    _add_minimal_cards(
        s3,
        [
            ("What Is It?", "An AI-powered Knowledge-Based Expert System that helps citizens understand consumer rights and identify legal options."),
            ("Legal Domain", "Focused on Bangladesh's Consumer Rights Protection Act, 2009 (CRPA) and DNCRP complaint procedures (Hotline: 16121)."),
            ("5 Core Categories", "Covers Defective Products, Misleading Advertisements, Incorrect Pricing, Poor-Quality Services, and Warranty Issues."),
            ("AI Core", "Demonstrates Predicate Logic, First-Order Logic (∀x), IF-THEN Rules, Semantic Networks, and custom Forward & Backward Chaining."),
        ],
    )

    # ------------------------------------------------------------------
    # 4. PROBLEM STATEMENT
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s4, "Problem Statement", "Section 02", 4, prs.slide_width, prs.slide_height)
    _add_minimal_cards(
        s4,
        [
            ("Low Legal Awareness", "Most consumers do not know which statutory sections (e.g., Sections 40, 44, 45, 53, 60) protect their purchases."),
            ("Complex Statutory Language", "Legal acts and procedural rules are difficult for everyday citizens to interpret without guidance."),
            ("Opaque AI Chatbots", "Generic LLM chatbots often hallucinate legal provisions without showing logical proof or rule traceability."),
            ("Missed Evidence & Deadlines", "Consumers lose valid claims due to missing receipts or exceeding the 30-day DNCRP filing window."),
        ],
    )

    # ------------------------------------------------------------------
    # 5. OBJECTIVES
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s5, "Objectives", "Section 03", 5, prs.slide_width, prs.slide_height)
    _add_minimal_cards(
        s5,
        [
            ("Formal Knowledge Representation", "Encode Bangladesh consumer protection laws using Predicate Logic, First-Order Logic, and IF-THEN production rules."),
            ("Custom Inference Engine", "Implement Forward Chaining (Facts → Conclusions) and Backward Chaining (Goal → Proof Tree) from scratch in Python."),
            ("Transparent Explanation & Graph", "Provide a step-by-step Explanation Facility, exception alerts, document checklist, and interactive Knowledge Graph."),
            ("Dynamic Knowledge Base", "Enable administrators to add, toggle, or edit legal rules in SQLite with immediate effect on reasoning."),
        ],
    )

    # ------------------------------------------------------------------
    # 6. METHODOLOGY
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s6, "Methodology", "Section 04", 6, prs.slide_width, prs.slide_height)
    _add_minimal_cards(
        s6,
        [
            ("1. SQLite Knowledge Base", "Stores legal concepts, 12+ IF-THEN rules with FOL formulas, semantic triples, and CRPA 2009 law library."),
            ("2. Working Memory & Predicates", "Converts user questionnaire answers into ground facts like PurchasedProduct(Customer, Product) and Defective(Product)."),
            ("3. Forward & Backward Chaining", "Priority-sorted iterative fixpoint engine derives conclusions; recursive prover verifies target goals via Proof Trees."),
            ("4. Exception & Graph Engine", "Detects legal exceptions (Exceeded30Days, CommercialResale, WarrantyExpired) and visualizes concepts via NetworkX & Plotly."),
        ],
    )

    # ------------------------------------------------------------------
    # 7. CONCLUSION
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s7, "Conclusion", "Section 05", 7, prs.slide_width, prs.slide_height)
    _add_minimal_cards(
        s7,
        [
            ("Live Deployed System", f"Successfully built and deployed using Python, Streamlit, SQLite, NetworkX, Plotly, and Matplotlib at {LIVE_URL}"),
            ("Explainable Legal AI", "Separates legal knowledge from inference control, ensuring every conclusion is backed by verifiable rules and CRPA 2009 citations."),
            ("Practical Citizen Impact", "Guides consumers on required evidence, legal rights, and DNCRP filing eligibility within seconds."),
        ],
    )

    # ------------------------------------------------------------------
    # 8. LIMITATIONS
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s8, "Limitations", "Section 06", 8, prs.slide_width, prs.slide_height)
    _add_minimal_cards(
        s8,
        [
            ("Focused Legal Scope", "Currently covers 5 consumer protection categories under CRPA 2009 rather than all areas of Bangladesh law."),
            ("Structured Input Requirement", "Uses guided questionnaire checkboxes rather than free-form natural language (NLP) story parsing."),
            ("Educational Scope", "Provides preliminary legal information and procedural guidance, not formal legal representation."),
        ],
    )

    # ------------------------------------------------------------------
    # 9. FUTURE WORKS
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s9, "Future Works", "Section 07", 9, prs.slide_width, prs.slide_height)
    _add_minimal_cards(
        s9,
        [
            ("Bangla & English Bilingual Support", "Add full Bangla statutory text, voice-assisted intake, and automated DNCRP complaint PDF generation."),
            ("Hybrid Neuro-Symbolic AI", "Use an NLP/LLM extractor to convert free-text user stories into predicate facts while keeping deterministic rule reasoning."),
            ("Expanded Legal Modules", "Incorporate Cyber Security Act, Labor Law, and Tenancy/Property dispute rules with verified legal references."),
        ],
    )

    # ------------------------------------------------------------------
    # 10. THANK YOU
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    _set_bg(s10, BG_DARK)

    left_bar2 = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.22), prs.slide_height)
    left_bar2.fill.solid()
    left_bar2.fill.fore_color.rgb = ACCENT_CYAN
    left_bar2.line.fill.background()

    ty_box = s10.shapes.add_textbox(Inches(1.1), Inches(2.3), Inches(11.1), Inches(2.6))
    ty_tf = ty_box.text_frame
    ty_tf.word_wrap = True
    tp0 = ty_tf.paragraphs[0]
    tp0.alignment = PP_ALIGN.CENTER
    tr0 = tp0.add_run()
    tr0.text = "Thank You"
    tr0.font.name = "Calibri"
    tr0.font.size = Pt(54)
    tr0.font.bold = True
    tr0.font.color.rgb = WHITE

    tp1 = ty_tf.add_paragraph()
    tp1.alignment = PP_ALIGN.CENTER
    tp1.space_before = Pt(12)
    tr1 = tp1.add_run()
    tr1.text = "Questions & Discussion"
    tr1.font.name = "Calibri"
    tr1.font.size = Pt(22)
    tr1.font.color.rgb = ACCENT_CYAN

    tp2 = ty_tf.add_paragraph()
    tp2.alignment = PP_ALIGN.CENTER
    tp2.space_before = Pt(20)
    tr2 = tp2.add_run()
    tr2.text = LIVE_URL
    tr2.font.name = "Calibri"
    tr2.font.size = Pt(14)
    tr2.font.color.rgb = ICE_TEXT

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()
