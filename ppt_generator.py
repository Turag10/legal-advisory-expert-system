"""
PowerPoint (.pptx) Generator for Legal Advisory Expert System.
Follows the NITER Dept. of CSE 13-slide blueprint structure with full project content
and returns bytes (for Streamlit download) or writes directly to a .pptx file.
"""

import io
from typing import List, Optional, Tuple
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# Blueprint Palette (NITER Template)
NAVY_TITLE = RGBColor(11, 45, 130)      # #0B2D82
DARK_SLATE = RGBColor(20, 50, 95)       # #14325F
TEXT_DARK = RGBColor(30, 41, 59)        # #1E293B
MUTED_GRAY = RGBColor(148, 163, 184)    # #94A3B8
BAR_SKY = RGBColor(112, 193, 240)       # #70C1F0
BAR_BLUE = RGBColor(25, 118, 210)       # #1976D2
BAR_ORANGE = RGBColor(255, 152, 0)      # #FF9800
BAR_PINK = RGBColor(233, 30, 99)        # #E91E63
TABLE_HDR = RGBColor(96, 179, 232)      # #60B3E8
TABLE_ROW_A = RGBColor(241, 245, 249)   # #F1F5F9
TABLE_ROW_B = RGBColor(248, 250, 252)   # #F8FAFC
WHITE = RGBColor(255, 255, 255)


def _add_bottom_bar(slide, prs_width: int, prs_height: int) -> None:
    """Add the 4-color segmented bottom bar matching the NITER blueprint."""
    bar_h = Inches(0.14)
    y = prs_height - bar_h
    segments = [
        (0.0, 0.10, BAR_SKY),
        (0.10, 0.70, BAR_BLUE),
        (0.80, 0.10, BAR_ORANGE),
        (0.90, 0.10, BAR_PINK),
    ]
    for start_frac, width_frac, color in segments:
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            int(prs_width * start_frac),
            y,
            int(prs_width * width_frac) + 2,
            bar_h,
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()


def _add_split_bar(slide, prs_width: int, y_inches: float = 2.65) -> None:
    """Add the split 4-color bar with center quote icon for Title & Divider slides."""
    bar_h = Inches(0.12)
    y = Inches(y_inches)
    left_segs = [(0.0, 0.18, BAR_SKY), (0.18, 0.19, BAR_BLUE)]
    right_segs = [(0.63, 0.19, BAR_ORANGE), (0.82, 0.18, BAR_PINK)]
    for start_frac, width_frac, color in left_segs + right_segs:
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            int(prs_width * start_frac),
            y,
            int(prs_width * width_frac) + 2,
            bar_h,
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()

    q_box = slide.shapes.add_textbox(Inches(6.15), Inches(y_inches - 0.18), Inches(1.0), Inches(0.75))
    tf = q_box.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "“"
    r.font.name = "Georgia"
    r.font.size = Pt(64)
    r.font.bold = True
    r.font.color.rgb = MUTED_GRAY


def _add_header(slide, title: str, slide_num: int, prs_width: int, prs_height: int) -> None:
    """Add centered title, dotted navy divider line with end-caps, NITER badge, and slide number."""
    # Title
    tbox = slide.shapes.add_textbox(Inches(0.8), Inches(0.28), Inches(11.7), Inches(0.75))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = title
    r.font.name = "Georgia"
    r.font.size = Pt(32)
    r.font.bold = True
    r.font.color.rgb = NAVY_TITLE

    # Dotted divider line
    line_y = Inches(1.12)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), line_y, Inches(11.1), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = NAVY_TITLE
    line.line.fill.background()

    for dot_x in (Inches(1.05), Inches(12.2)):
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, dot_x, line_y - Inches(0.045), Inches(0.11), Inches(0.11))
        dot.fill.solid()
        dot.fill.fore_color.rgb = NAVY_TITLE
        dot.line.fill.background()

    # Top-right NITER emblem badge
    badge = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(12.25), Inches(0.18), Inches(0.82), Inches(0.82))
    badge.fill.solid()
    badge.fill.fore_color.rgb = DARK_SLATE
    badge.line.color.rgb = BAR_SKY
    badge.line.width = Pt(2)
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run()
    br.text = "NITER\nCSE"
    br.font.name = "Calibri"
    br.font.size = Pt(10)
    br.font.bold = True
    br.font.color.rgb = WHITE

    # Slide number bottom-right
    nbox = slide.shapes.add_textbox(Inches(12.4), prs_height - Inches(0.55), Inches(0.7), Inches(0.35))
    np = nbox.text_frame.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    nr = np.add_run()
    nr.text = str(slide_num)
    nr.font.name = "Calibri"
    nr.font.size = Pt(14)
    nr.font.color.rgb = MUTED_GRAY

    _add_bottom_bar(slide, prs_width, prs_height)


def _add_bullets(slide, items: List[str], top: float = 1.45, font_size: int = 20) -> None:
    box = slide.shapes.add_textbox(Inches(1.15), Inches(top), Inches(11.1), Inches(5.3))
    tf = box.text_frame
    tf.word_wrap = True
    for idx, text in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        r_sq = p.add_run()
        r_sq.text = "■  "
        r_sq.font.name = "Calibri"
        r_sq.font.size = Pt(font_size - 2)
        r_sq.font.color.rgb = NAVY_TITLE

        r = p.add_run()
        r.text = text
        r.font.name = "Georgia"
        r.font.size = Pt(font_size)
        r.font.color.rgb = TEXT_DARK


def _add_divider_slide(prs: Presentation, title: str, slide_num: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_split_bar(slide, prs.slide_width, y_inches=2.65)

    # Top-right NITER emblem badge
    badge = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(12.25), Inches(0.18), Inches(0.82), Inches(0.82))
    badge.fill.solid()
    badge.fill.fore_color.rgb = DARK_SLATE
    badge.line.color.rgb = BAR_SKY
    badge.line.width = Pt(2)
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run()
    br.text = "NITER\nCSE"
    br.font.size = Pt(10)
    br.font.bold = True
    br.font.color.rgb = WHITE

    tbox = slide.shapes.add_textbox(Inches(1.0), Inches(3.45), Inches(11.33), Inches(1.1))
    p = tbox.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = title
    r.font.name = "Georgia"
    r.font.size = Pt(38)
    r.font.bold = True
    r.font.color.rgb = NAVY_TITLE

    nbox = slide.shapes.add_textbox(Inches(6.1), prs.slide_height - Inches(0.55), Inches(1.1), Inches(0.35))
    np = nbox.text_frame.paragraphs[0]
    np.alignment = PP_ALIGN.CENTER
    nr = np.add_run()
    nr.text = str(slide_num)
    nr.font.size = Pt(14)
    nr.font.color.rgb = MUTED_GRAY


def build_presentation_bytes(
    presenters: Optional[List[Tuple[str, str]]] = None,
    supervisor_name: str = "Mr. ABC",
    supervisor_designation: str = "Lecturer / Assistant Professor",
) -> bytes:
    """
    Build the complete NITER-blueprint PowerPoint presentation for Legal Advisory Expert System
    and return the .pptx file as bytes.
    """
    if not presenters:
        presenters = [
            ("Student Name 1", "DU Roll: XXXX"),
            ("Student Name 2", "DU Roll: XXXX"),
            ("Student Name 3", "DU Roll: XXXX"),
        ]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    _add_split_bar(s1, prs.slide_width, y_inches=2.65)

    badge1 = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(12.25), Inches(0.18), Inches(0.82), Inches(0.82))
    badge1.fill.solid()
    badge1.fill.fore_color.rgb = DARK_SLATE
    badge1.line.color.rgb = BAR_SKY
    badge1.line.width = Pt(2)
    btf = badge1.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run()
    br.text = "NITER\nCSE"
    br.font.size = Pt(10)
    br.font.bold = True
    br.font.color.rgb = WHITE

    hdr = s1.shapes.add_textbox(Inches(1.5), Inches(0.45), Inches(10.3), Inches(1.8))
    htf = hdr.text_frame
    htf.word_wrap = True
    hp1 = htf.paragraphs[0]
    hp1.alignment = PP_ALIGN.CENTER
    hr1 = hp1.add_run()
    hr1.text = "Presentation on"
    hr1.font.name = "Georgia"
    hr1.font.size = Pt(24)
    hr1.font.bold = True
    hr1.font.color.rgb = DARK_SLATE

    hp2 = htf.add_paragraph()
    hp2.alignment = PP_ALIGN.CENTER
    hp2.space_before = Pt(10)
    hr2 = hp2.add_run()
    hr2.text = "Legal Advisory Expert System"
    hr2.font.name = "Georgia"
    hr2.font.size = Pt(32)
    hr2.font.bold = True
    hr2.font.color.rgb = NAVY_TITLE

    hp3 = htf.add_paragraph()
    hp3.alignment = PP_ALIGN.CENTER
    hp3.space_before = Pt(6)
    hr3 = hp3.add_run()
    hr3.text = "An AI-powered legal expert system"
    hr3.font.name = "Georgia"
    hr3.font.size = Pt(18)
    hr3.font.italic = True
    hr3.font.color.rgb = BAR_BLUE

    # Left: Presented by
    pbox = s1.shapes.add_textbox(Inches(1.1), Inches(3.25), Inches(5.0), Inches(3.5))
    ptf = pbox.text_frame
    ptf.word_wrap = True
    pp0 = ptf.paragraphs[0]
    pr0 = pp0.add_run()
    pr0.text = "Presented by"
    pr0.font.name = "Georgia"
    pr0.font.size = Pt(20)
    pr0.font.bold = True
    pr0.font.color.rgb = NAVY_TITLE

    for idx, (pname, proll) in enumerate(presenters, 1):
        p_i = ptf.add_paragraph()
        p_i.space_before = Pt(10)
        r_i = p_i.add_run()
        r_i.text = f"{idx}.  {pname}\n     {proll}"
        r_i.font.name = "Georgia"
        r_i.font.size = Pt(16)
        r_i.font.color.rgb = NAVY_TITLE

    # Right: Supervised by
    sup_box = s1.shapes.add_textbox(Inches(6.4), Inches(3.25), Inches(6.2), Inches(3.5))
    stf = sup_box.text_frame
    stf.word_wrap = True
    sp0 = stf.paragraphs[0]
    sp0.alignment = PP_ALIGN.CENTER
    sr0 = sp0.add_run()
    sr0.text = "Supervised by"
    sr0.font.name = "Georgia"
    sr0.font.size = Pt(20)
    sr0.font.bold = True
    sr0.font.color.rgb = NAVY_TITLE

    sp1 = stf.add_paragraph()
    sp1.alignment = PP_ALIGN.CENTER
    sp1.space_before = Pt(10)
    sr1 = sp1.add_run()
    sr1.text = (
        f"{supervisor_name}\n"
        f"{supervisor_designation}\n"
        "Dept. of Computer Science and Engineering,\n"
        "National Institute of Textile Engineering and Research"
    )
    sr1.font.name = "Georgia"
    sr1.font.size = Pt(16)
    sr1.font.color.rgb = NAVY_TITLE

    n1 = s1.shapes.add_textbox(Inches(6.1), prs.slide_height - Inches(0.55), Inches(1.1), Inches(0.35))
    np1 = n1.text_frame.paragraphs[0]
    np1.alignment = PP_ALIGN.CENTER
    nr1 = np1.add_run()
    nr1.text = "1"
    nr1.font.size = Pt(14)
    nr1.font.color.rgb = MUTED_GRAY

    # ------------------------------------------------------------------
    # SLIDE 2: CONTENTS
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "CONTENTS", 2, prs.slide_width, prs.slide_height)
    _add_bullets(
        s2,
        [
            "Introduction",
            "Problem Statement",
            "Objectives",
            "Related Works",
            "Proposed Methodology",
            "Conclusion",
            "Limitations",
            "Future Works",
            "References",
        ],
        top=1.45,
        font_size=21,
    )

    # ------------------------------------------------------------------
    # SLIDE 3: INTRODUCTION
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "INTRODUCTION", 3, prs.slide_width, prs.slide_height)
    _add_bullets(
        s3,
        [
            "Legal Advisory Expert System is an AI-powered knowledge-based application designed to help citizens understand consumer rights and identify legal options.",
            "Built around Bangladesh's Consumer Rights Protection Act, 2009 (CRPA) and Directorate of National Consumer Rights Protection (DNCRP) procedures.",
            "Covers five core consumer domains: Defective Products, Misleading Advertisements, Incorrect Pricing, Poor-Quality Services, and Warranty Issues.",
            "Demonstrates core AI principles: Knowledge Representation (Predicate Logic & First-Order Logic), IF-THEN Production Rules, Semantic Networks, and Custom Inference.",
        ],
        top=1.5,
        font_size=19,
    )

    # ------------------------------------------------------------------
    # SLIDE 4: PROBLEM STATEMENT
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    _add_header(s4, "PROBLEM STATEMENT", 4, prs.slide_width, prs.slide_height)
    _add_bullets(
        s4,
        [
            "Limited Public Awareness: Many consumers in Bangladesh are unaware of their statutory protections (e.g., Sections 40, 44, 45, 53, 60 of CRPA 2009).",
            "Complex Legal Language: Statutory texts and complaint procedures are difficult for non-lawyers to interpret quickly.",
            "Lack of Transparent Reasoning: Generic LLM chatbots often hallucinate laws without showing which facts or rules led to a conclusion.",
            "Missed Deadlines & Missing Evidence: Consumers frequently lose eligibility due to missing purchase receipts or exceeding the 30-day DNCRP filing window.",
        ],
        top=1.5,
        font_size=19,
    )

    # ------------------------------------------------------------------
    # SLIDE 5: OBJECTIVES
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "OBJECTIVES", 5, prs.slide_width, prs.slide_height)
    _add_bullets(
        s5,
        [
            "Represent Bangladesh consumer protection laws using Predicate Logic, First-Order Logic (∀x), IF-THEN Production Rules, and Semantic Networks.",
            "Implement custom Forward Chaining (Facts → Conclusions) and Backward Chaining (Goal → Proof Tree) algorithms from scratch in Python.",
            "Provide an Explanation Facility that traces every fired rule, legal citation, required document checklist, and legal exception.",
            "Build an interactive Knowledge Graph (NetworkX + Plotly) and a dynamic SQLite Admin Panel so legal rules can be updated without code changes.",
        ],
        top=1.5,
        font_size=19,
    )

    # ------------------------------------------------------------------
    # SLIDE 6: RELATED WORKS (DIVIDER)
    # ------------------------------------------------------------------
    _add_divider_slide(prs, "RELATED WORKS", 6)

    # ------------------------------------------------------------------
    # SLIDE 7: RELATED WORKS (COMPARISON TABLE)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    _add_header(s7, "RELATED WORKS", 7, prs.slide_width, prs.slide_height)

    rows_data = [
        ["Article", "Title", "CONTRIBUTION", "MODEL USED", "OBSERVATION"],
        [
            "Sergot et al. [1]",
            "“The British Nationality Act as a Logic Program”",
            "Demonstrated formalizing statutory legislation into executable Horn-clause logic rules.",
            "• Logic Programming (Prolog)\n• Backward Chaining\n• Statutory Rule Encoding",
            "Proved legislation can be modeled logically, though lacked modern interactive explanation UI and dynamic web graph.",
        ],
        [
            "Prakken & Sartor [2]",
            "“Law and Logic: A Review from an Argumentation Perspective”",
            "Analyzed defeasible legal reasoning, rule priorities, and exception handling in AI & Law.",
            "• Defeasible Logic\n• Rule Priority & Exceptions\n• Formal Argumentation",
            "Highlighted the need for explicit exception handling and transparent explanation trails in legal expert systems.",
        ],
    ]

    table_shape = s7.shapes.add_table(3, 5, Inches(0.45), Inches(1.4), Inches(12.43), Inches(5.1))
    table = table_shape.table
    col_widths = [Inches(1.45), Inches(2.55), Inches(2.95), Inches(2.75), Inches(2.73)]
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = TABLE_HDR
            elif r_idx % 2 == 1:
                cell.fill.fore_color.rgb = TABLE_ROW_A
            else:
                cell.fill.fore_color.rgb = TABLE_ROW_B

            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if r_idx == 0 else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = val
            run.font.name = "Georgia"
            run.font.size = Pt(13 if r_idx == 0 else 12)
            run.font.bold = r_idx == 0
            run.font.color.rgb = TEXT_DARK

    # ------------------------------------------------------------------
    # SLIDE 8: METHODOLOGY (DIVIDER)
    # ------------------------------------------------------------------
    _add_divider_slide(prs, "METHODOLOGY", 8)

    # ------------------------------------------------------------------
    # SLIDE 9: PROPOSED METHODOLOGY — ARCHITECTURE & KNOWLEDGE REPRESENTATION
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    _add_header(s9, "PROPOSED METHODOLOGY", 9, prs.slide_width, prs.slide_height)
    _add_bullets(
        s9,
        [
            "Knowledge Base (SQLite): Stores 10+ legal concepts, 12+ IF-THEN production rules, First-Order Logic formulas, and CRPA 2009 sections.",
            "Predicate Logic & Working Memory: User answers are converted into ground predicates such as PurchasedProduct(Customer, Product) and Defective(Product).",
            "Forward Chaining Engine: Priority-sorted iterative fixpoint algorithm derives conclusions from known facts (Facts → Conclusions).",
            "Backward Chaining Engine: Recursive goal-driven prover builds a visual Proof Tree from a target legal goal back to supporting facts.",
            "Exception Handling & Explanation: Detects exceptions (e.g., Exceeded30Days, CommercialResale, WarrantyExpired) and generates step-by-step legal explanations.",
        ],
        top=1.45,
        font_size=17,
    )

    # ------------------------------------------------------------------
    # SLIDE 10: CONCLUSION
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    _add_header(s10, "CONCLUSION", 10, prs.slide_width, prs.slide_height)
    _add_bullets(
        s10,
        [
            "Successfully designed and implemented the Legal Advisory Expert System using Python, Streamlit, SQLite, NetworkX, Plotly, and Matplotlib.",
            "Demonstrates how classical Knowledge Representation and Logical Reasoning can make Bangladesh's Consumer Rights Protection Act, 2009 accessible.",
            "Provides transparent, auditable Forward and Backward Chaining traces alongside an interactive Semantic Knowledge Graph.",
            "Dynamic Admin Panel enables legal experts to add or modify rules in real time without altering source code.",
        ],
        top=1.5,
        font_size=19,
    )

    # ------------------------------------------------------------------
    # SLIDE 11: LIMITATIONS
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    _add_header(s11, "LIMITATIONS", 11, prs.slide_width, prs.slide_height)
    _add_bullets(
        s11,
        [
            "Domain Scope: Currently focuses on 5 major consumer protection categories under CRPA 2009 rather than all areas of Bangladesh law.",
            "Rule-Based Input: Relies on structured questionnaire selections rather than free-form natural language (NLP) legal narrative parsing.",
            "Educational Purpose: Provides preliminary legal information and procedural guidance, not binding legal representation.",
        ],
        top=1.5,
        font_size=19,
    )

    # ------------------------------------------------------------------
    # SLIDE 12: FUTURE WORKS
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    _add_header(s12, "FUTURE WORKS", 12, prs.slide_width, prs.slide_height)
    _add_bullets(
        s12,
        [
            "Bilingual Bangla & English Interface: Full Bangla statutory text, voice input, and automated DNCRP complaint draft PDF generation.",
            "Hybrid Neuro-Symbolic AI: Combine an NLP/LLM parser to extract predicate facts from free-text user stories while keeping deterministic rule reasoning.",
            "Expanded Legal Domains: Add Cyber Security Act, Labor Law, and Tenancy/Property dispute modules with verified legal citations.",
        ],
        top=1.5,
        font_size=19,
    )

    # ------------------------------------------------------------------
    # SLIDE 13: REFERENCES
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    _add_header(s13, "REFERENCES", 13, prs.slide_width, prs.slide_height)
    _add_bullets(
        s13,
        [
            "[1] M. J. Sergot, F. Sadri, R. A. Kowalski, F. Kriwaczek, P. Hammond, and H. T. Cory, \"The British Nationality Act as a Logic Program,\" Communications of the ACM, vol. 29, no. 5, pp. 370–386, 1986.",
            "[2] H. Prakken and G. Sartor, \"Law and Logic: A Review from an Argumentation Perspective,\" Artificial Intelligence, vol. 227, pp. 214–245, 2015.",
            "[3] Government of Bangladesh, \"Consumer Rights Protection Act, 2009 (Act No. XXVI of 2009),\" Directorate of National Consumer Rights Protection (DNCRP), https://dncrp.gov.bd.",
        ],
        top=1.5,
        font_size=16,
    )

    # ------------------------------------------------------------------
    # SLIDE 14: THANK YOU
    # ------------------------------------------------------------------
    _add_divider_slide(prs, "Thank You", 14)

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()
