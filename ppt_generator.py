"""
Cool Minimalist PowerPoint (.pptx) Generator for Legal Advisory Expert System.
10-Slide Structure:
1. Title Slide (Whitish Hero + Website Logo + NITER Logo)  2. Content  3. Introduction
4. Problem Statement  5. Objectives  6. Methodology  7. Conclusion
8. Limitations  9. Future Works  10. Thank You
"""

import io
from pathlib import Path
from typing import List
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# Cool Minimalist Ice-Slate & Electric Sky-Blue Palette
BG_LIGHT = RGBColor(248, 250, 252)      # #F8FAFC
BG_DARK = RGBColor(15, 37, 87)          # #0F2557
ACCENT_BLUE = RGBColor(2, 132, 199)     # #0284C7
ACCENT_CYAN = RGBColor(56, 189, 248)    # #38BDF8
INK_DARK = RGBColor(15, 23, 42)         # #0F172A
INK_BODY = RGBColor(51, 65, 85)         # #334155
INK_MUTED = RGBColor(100, 116, 139)     # #64748B
CARD_BG = RGBColor(255, 255, 255)       # #FFFFFF
CARD_BORDER = RGBColor(203, 213, 225)   # #CBD5E1
WHITE = RGBColor(255, 255, 255)
ICE_TEXT = RGBColor(224, 242, 254)      # #E0F2FE

LIVE_URL = "https://turag10-legal-advisory-expert-system-app-dya7xu.streamlit.app/"
ASSETS_DIR = Path(__file__).parent / "assets"
NITER_LOGO_PATH = ASSETS_DIR / "niter_logo.png"
WEBSITE_LOGO_PATH = ASSETS_DIR / "website_logo.png"


def ensure_website_logo() -> Path:
    """Render a crisp transparent PNG of the website's Scales of Justice + Orbital AI logo."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(3.2, 3.2), dpi=250)
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 120)
    ax.set_aspect("equal")
    ax.axis("off")

    # Deep sapphire circle backdrop
    bg_circle = patches.Circle((60, 60), 56, facecolor="#0F2557", edgecolor="#0284C7", linewidth=2.5)
    ax.add_patch(bg_circle)

    # Orbital rings
    ring1 = patches.Circle((60, 60), 49, facecolor="none", edgecolor="#38BDF8", linewidth=1.4, linestyle="--", alpha=0.8)
    ring2 = patches.Circle((60, 60), 41, facecolor="none", edgecolor="#7DD3FC", linewidth=1.6, alpha=0.9)
    ax.add_patch(ring1)
    ax.add_patch(ring2)

    # Orbital AI nodes
    for nx, ny in [(11, 60), (109, 60), (60, 11), (60, 109)]:
        node = patches.Circle((nx, ny), 4.2, facecolor="#0284C7", edgecolor="#E0F2FE", linewidth=1.2, zorder=5)
        ax.add_patch(node)

    # Scales of Justice (white & electric cyan)
    ax.plot([60, 60], [32, 86], color="#FFFFFF", linewidth=3.2, solid_capstyle="round", zorder=4)
    ax.plot([42, 78], [32, 32], color="#FFFFFF", linewidth=3.2, solid_capstyle="round", zorder=4)
    ax.plot([33, 87], [78, 78], color="#FFFFFF", linewidth=3.0, solid_capstyle="round", zorder=4)

    # Left & right scale strings + pans
    for cx in (33, 87):
        ax.plot([cx, cx - 9], [78, 54], color="#BAE6FD", linewidth=1.8, zorder=4)
        ax.plot([cx, cx + 9], [78, 54], color="#BAE6FD", linewidth=1.8, zorder=4)
        pan = patches.Wedge((cx, 54), 10.5, 180, 360, facecolor="#38BDF8", edgecolor="#FFFFFF", linewidth=1.5, zorder=5)
        ax.add_patch(pan)

    plt.tight_layout(pad=0.05)
    fig.savefig(str(WEBSITE_LOGO_PATH), transparent=True, dpi=250)
    plt.close(fig)
    return WEBSITE_LOGO_PATH


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _place_niter_logo(slide, prs_w: int) -> None:
    if NITER_LOGO_PATH.exists():
        slide.shapes.add_picture(str(NITER_LOGO_PATH), prs_w - Inches(1.35), Inches(0.24), height=Inches(0.95))


def _add_minimal_chrome(slide, title: str, section_tag: str, slide_num: int, prs_w: int, prs_h: int) -> None:
    """Clean minimalist header with top accent bar, tag, title, NITER logo, and subtle footer."""
    _set_bg(slide, BG_LIGHT)

    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs_w, Inches(0.08))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = ACCENT_BLUE
    top_bar.line.fill.background()

    _place_niter_logo(slide, prs_w)

    tag_box = slide.shapes.add_textbox(Inches(0.9), Inches(0.42), Inches(6.0), Inches(0.32))
    tp = tag_box.text_frame.paragraphs[0]
    tr = tp.add_run()
    tr.text = section_tag.upper()
    tr.font.name = "Calibri"
    tr.font.size = Pt(11)
    tr.font.bold = True
    tr.font.color.rgb = ACCENT_BLUE

    title_box = slide.shapes.add_textbox(Inches(0.9), Inches(0.72), Inches(10.5), Inches(0.65))
    p = title_box.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Calibri"
    r.font.size = Pt(32)
    r.font.bold = True
    r.font.color.rgb = INK_DARK

    uline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(1.42), Inches(0.85), Inches(0.05))
    uline.fill.solid()
    uline.fill.fore_color.rgb = ACCENT_CYAN
    uline.line.fill.background()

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
    presenter_name: str = "Abdullah Al Fahad",
    presenter_roll: str = "DU Roll: 1340\nDU Registration: 736",
    supervisor_name: str = "Utpol Kanti Das",
    supervisor_designation: str = "Lecturer, Department of Computer Science",
) -> bytes:
    """Generate the 10-slide cool minimal PowerPoint presentation and return bytes."""
    ensure_website_logo()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # 1. TITLE SLIDE (Powerful Minimal Whitish Theme + Website Logo + NITER Logo)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, BG_LIGHT)

    # Bold dual-tone left accent strip (Deep Sapphire + Electric Cyan)
    strip_main = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.26), prs.slide_height)
    strip_main.fill.solid()
    strip_main.fill.fore_color.rgb = BG_DARK
    strip_main.line.fill.background()

    strip_sub = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.26), 0, Inches(0.08), prs.slide_height)
    strip_sub.fill.solid()
    strip_sub.fill.fore_color.rgb = ACCENT_CYAN
    strip_sub.line.fill.background()

    # Subtle top accent bar
    top1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.34), 0, prs.slide_width - Inches(0.34), Inches(0.07))
    top1.fill.solid()
    top1.fill.fore_color.rgb = ACCENT_BLUE
    top1.line.fill.background()

    # Top-right University Logo (NITER)
    _place_niter_logo(s1, prs.slide_width)

    # Website Logo BEFORE Website Title (vertically balanced hero)
    s1.shapes.add_picture(str(WEBSITE_LOGO_PATH), Inches(1.0), Inches(1.25), width=Inches(1.65), height=Inches(1.65))

    # Website Title & Motto next to Website Logo
    tbox = s1.shapes.add_textbox(Inches(2.9), Inches(1.32), Inches(9.1), Inches(1.6))
    tf = tbox.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Legal Advisory Expert System"
    r1.font.name = "Calibri"
    r1.font.size = Pt(44)
    r1.font.bold = True
    r1.font.color.rgb = BG_DARK

    p2 = tf.add_paragraph()
    p2.space_before = Pt(8)
    r2 = p2.add_run()
    r2.text = "An AI-powered legal expert system"
    r2.font.name = "Calibri"
    r2.font.size = Pt(22)
    r2.font.color.rgb = ACCENT_BLUE

    # Two clean white elevated cards at bottom: Presented By & Submitted To
    for cx, label, lines in [
        (Inches(1.0), "PRESENTED BY", f"{presenter_name}\n{presenter_roll}"),
        (Inches(6.95), "SUBMITTED TO", f"{supervisor_name}\n{supervisor_designation}\nNational Institute of Textile Engineering and Research"),
    ]:
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(4.45), Inches(5.45), Inches(2.25))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1.2)

        top_acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(4.45), Inches(5.45), Inches(0.08))
        top_acc.fill.solid()
        top_acc.fill.fore_color.rgb = ACCENT_BLUE
        top_acc.line.fill.background()

        tb = s1.shapes.add_textbox(cx + Inches(0.32), Inches(4.72), Inches(4.85), Inches(1.8))
        btf = tb.text_frame
        btf.word_wrap = True
        bp0 = btf.paragraphs[0]
        br0 = bp0.add_run()
        br0.text = label
        br0.font.name = "Calibri"
        br0.font.size = Pt(11.5)
        br0.font.bold = True
        br0.font.color.rgb = ACCENT_BLUE

        bp1 = btf.add_paragraph()
        bp1.space_before = Pt(8)
        br1 = bp1.add_run()
        br1.text = lines
        br1.font.name = "Calibri"
        br1.font.size = Pt(16)
        br1.font.color.rgb = INK_DARK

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
    # 5. OBJECTIVES (2x2 Visual Block-Wise Grid)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s5, "Objectives", "Section 03", 5, prs.slide_width, prs.slide_height)

    obj_blocks = [
        ("01", "Knowledge Representation", "Encode Bangladesh consumer laws (CRPA 2009) using Predicate Logic, First-Order Logic (∀x), and IF-THEN production rules.", RGBColor(15, 37, 87)),
        ("02", "Custom Inference Engine", "Implement Forward Chaining (Facts → Conclusions) and Backward Chaining (Goal → Proof Tree) from scratch in Python.", RGBColor(2, 132, 199)),
        ("03", "Explainable AI & Graph", "Deliver step-by-step rule traces, exception alerts, document checklists, and an interactive NetworkX Knowledge Graph.", RGBColor(14, 116, 194)),
        ("04", "Dynamic Knowledge Base", "Empower administrators to add, toggle, or update legal rules and concepts in SQLite with immediate reasoning impact.", RGBColor(3, 105, 161)),
    ]

    bw = Inches(5.55)
    bh = Inches(2.22)
    for idx, (num, otitle, obody, ocol) in enumerate(obj_blocks):
        col = idx % 2
        row = idx // 2
        bx = Inches(0.9 + col * 5.95)
        by = Inches(1.82 + row * 2.52)

        card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, bx, by, bw, bh)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1.2)

        # Top colored accent bar on card
        top_strip = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, by, bw, Inches(0.09))
        top_strip.fill.solid()
        top_strip.fill.fore_color.rgb = ocol
        top_strip.line.fill.background()

        # Number badge pill
        pill = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, bx + Inches(0.28), by + Inches(0.28), Inches(1.35), Inches(0.36))
        pill.fill.solid()
        pill.fill.fore_color.rgb = ocol
        pill.line.fill.background()
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = ptf.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        pr = pp.add_run()
        pr.text = f"OBJECTIVE {num}"
        pr.font.name = "Calibri"
        pr.font.size = Pt(10.5)
        pr.font.bold = True
        pr.font.color.rgb = WHITE

        # Title + Body
        tb = s5.shapes.add_textbox(bx + Inches(0.28), by + Inches(0.75), bw - Inches(0.56), Inches(1.32))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = otitle
        r1.font.name = "Calibri"
        r1.font.size = Pt(18)
        r1.font.bold = True
        r1.font.color.rgb = INK_DARK

        p2 = tf.add_paragraph()
        p2.space_before = Pt(6)
        r2 = p2.add_run()
        r2.text = obody
        r2.font.name = "Calibri"
        r2.font.size = Pt(13.5)
        r2.font.color.rgb = INK_BODY

    # ------------------------------------------------------------------
    # 6. METHODOLOGY (Visual Step-by-Step Block-Wise Pipeline)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    _add_minimal_chrome(s6, "Methodology", "Section 04", 6, prs.slide_width, prs.slide_height)

    steps = [
        ("01", "User Intake", "5-category guided questions convert answers into Predicate Facts.", RGBColor(14, 116, 194)),
        ("02", "Working Memory", "Stores ground predicates (Purchased, Defective, HasReceipt).", RGBColor(2, 132, 199)),
        ("03", "Knowledge Base", "SQLite holds 12+ IF-THEN rules, FOL (∀x) & CRPA 2009 laws.", RGBColor(15, 37, 87)),
        ("04", "Inference Engine", "Forward & Backward Chaining + Exception Detection.", RGBColor(2, 132, 199)),
        ("05", "Advisory Output", "Legal rights, document checklist, explanation & graph.", RGBColor(14, 116, 194)),
    ]

    block_w = Inches(2.12)
    block_h = Inches(2.55)
    gap_w = Inches(0.26)
    start_x = Inches(0.85)
    top_y = Inches(1.85)

    for idx, (num, title_txt, desc_txt, hdr_col) in enumerate(steps):
        bx = start_x + idx * (block_w + gap_w)

        # Outer block card
        blk = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, bx, top_y, block_w, block_h)
        blk.fill.solid()
        blk.fill.fore_color.rgb = CARD_BG
        blk.line.color.rgb = CARD_BORDER
        blk.line.width = Pt(1.2)

        # Colored top header inside block
        bhdr = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, bx, top_y, block_w, Inches(0.68))
        bhdr.fill.solid()
        bhdr.fill.fore_color.rgb = hdr_col
        bhdr.line.fill.background()

        htf = bhdr.text_frame
        htf.vertical_anchor = MSO_ANCHOR.MIDDLE
        hp = htf.paragraphs[0]
        hp.alignment = PP_ALIGN.CENTER
        hr = hp.add_run()
        hr.text = f"STEP {num}\n{title_txt}"
        hr.font.name = "Calibri"
        hr.font.size = Pt(12.5)
        hr.font.bold = True
        hr.font.color.rgb = WHITE

        # Body text inside block
        btb = s6.shapes.add_textbox(bx + Inches(0.12), top_y + Inches(0.82), block_w - Inches(0.24), Inches(1.6))
        btf = btb.text_frame
        btf.word_wrap = True
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run()
        br.text = desc_txt
        br.font.name = "Calibri"
        br.font.size = Pt(12.5)
        br.font.color.rgb = INK_BODY

        # Connector arrow to next block
        if idx < len(steps) - 1:
            arr = s6.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                bx + block_w + Inches(0.04),
                top_y + Inches(1.12),
                Inches(0.18),
                Inches(0.28),
            )
            arr.fill.solid()
            arr.fill.fore_color.rgb = ACCENT_CYAN
            arr.line.fill.background()

    # Bottom summary strip explaining the two reasoning modes
    _add_minimal_cards(
        s6,
        [
            ("Dual Reasoning & Exception Handling", "Forward Chaining (Facts → Conclusions) derives eligible remedies via fixpoint iteration, while Backward Chaining (Goal → Proof Tree) verifies specific legal goals and flags exceptions like Exceeded30Days or WarrantyExpired."),
        ],
        top=4.85,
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

    _place_niter_logo(s10, prs.slide_width)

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
