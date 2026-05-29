"""
ORLEN Group Analytics Platform — RFP Presentation Deck Generator
Generates: ORLEN_Analytics_Platform_RFP.pptx

Run: python3 generate_deck.py
Output: /tmp/orlenrfp/ORLEN_Analytics_Platform_RFP.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── Palette ────────────────────────────────────────────────────────────────────
RED     = RGBColor(0xE3, 0x06, 0x13)   # ORLEN red
DARK    = RGBColor(0x0E, 0x11, 0x17)   # Dark background
MID     = RGBColor(0x1A, 0x1A, 0x1A)   # Card background
LIGHT   = RGBColor(0xF5, 0xF5, 0xF5)   # Light background
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
GRAY    = RGBColor(0x88, 0x88, 0x88)
BLUE    = RGBColor(0x29, 0xB5, 0xE8)   # Snowflake blue
ORANGE  = RGBColor(0xF5, 0xA6, 0x23)
GREEN   = RGBColor(0x90, 0xEE, 0x90)
DKGRAY  = RGBColor(0x33, 0x33, 0x33)
LTGRAY  = RGBColor(0xCC, 0xCC, 0xCC)
OFFWHT  = RGBColor(0xFA, 0xFA, 0xFA)

W = Inches(13.33)   # widescreen 16:9 width
H = Inches(7.5)     # widescreen 16:9 height


def new_prs():
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H
    return prs


def blank_layout(prs):
    return prs.slide_layouts[6]   # completely blank


# ── Primitive helpers ──────────────────────────────────────────────────────────
def add_rect(slide, l, t, w, h, fill_rgb, alpha=None):
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    shp = slide.shapes.add_shape(1, l, t, w, h)   # MSO_SHAPE_TYPE.RECTANGLE = 1
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    shp.line.fill.background()
    return shp


def add_text(slide, text, l, t, w, h,
             font_size=18, bold=False, italic=False,
             color=WHITE, align=PP_ALIGN.LEFT,
             wrap=True, valign=None):
    from pptx.enum.text import MSO_ANCHOR
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf    = txBox.text_frame
    tf.word_wrap = wrap
    if valign:
        tf.vertical_anchor = valign
    p  = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size  = Pt(font_size)
    run.font.bold  = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txBox


def add_multiline(slide, lines, l, t, w, h,
                  font_size=14, color=WHITE, bullet=False,
                  leading_color=None, bold_first=False):
    """lines: list of str, or list of (str, RGBColor) tuples for per-line color"""
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf    = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if isinstance(line, tuple):
            txt, clr = line
        else:
            txt, clr = line, color
        p   = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = ("• " + txt) if bullet else txt
        run.font.size = Pt(font_size)
        run.font.bold = (bold_first and i == 0)
        run.font.color.rgb = clr if clr else color
    return txBox


# ── Slide templates ────────────────────────────────────────────────────────────
def make_cover(prs, title, subtitle, badge=None):
    sl = prs.slides.add_slide(blank_layout(prs))
    # Full dark background
    add_rect(sl, 0, 0, W, H, DARK)
    # Left red bar
    add_rect(sl, 0, 0, Inches(0.12), H, RED)
    # Bottom accent band
    add_rect(sl, 0, H - Inches(0.8), W, Inches(0.8), MID)
    # Red accent line above bottom band
    add_rect(sl, 0, H - Inches(0.85), W, Inches(0.05), RED)
    # Title
    add_text(sl, title, Inches(0.5), Inches(2.5), Inches(12), Inches(1.4),
             font_size=40, bold=True, color=WHITE)
    # Red underline
    add_rect(sl, Inches(0.5), Inches(3.95), Inches(9), Inches(0.05), RED)
    # Subtitle
    add_text(sl, subtitle, Inches(0.5), Inches(4.1), Inches(11), Inches(0.8),
             font_size=20, color=LTGRAY)
    # Badge bottom-right
    if badge:
        add_text(sl, badge, Inches(8), H - Inches(0.7), Inches(5), Inches(0.5),
                 font_size=11, color=GRAY, align=PP_ALIGN.RIGHT)
    # "ORLEN" logo text (left of bottom band)
    add_text(sl, "ORLEN GROUP", Inches(0.5), H - Inches(0.65), Inches(4), Inches(0.5),
             font_size=13, bold=True, color=RED)
    add_text(sl, "Confidential — For Discussion Purposes Only",
             Inches(0.5), H - Inches(0.4), Inches(8), Inches(0.35),
             font_size=9, color=GRAY)
    return sl


def make_section_divider(prs, section_num, section_title, subtitle=""):
    sl = prs.slides.add_slide(blank_layout(prs))
    add_rect(sl, 0, 0, W, H, DARK)
    add_rect(sl, 0, 0, Inches(0.12), H, RED)
    add_rect(sl, Inches(0.12), Inches(3.0), Inches(8), Inches(0.06), RED)
    add_text(sl, f"SECTION {section_num:02d}", Inches(0.5), Inches(1.8), Inches(8), Inches(0.6),
             font_size=12, bold=True, color=RED)
    add_text(sl, section_title, Inches(0.5), Inches(2.4), Inches(12), Inches(1.2),
             font_size=34, bold=True, color=WHITE)
    if subtitle:
        add_text(sl, subtitle, Inches(0.5), Inches(3.3), Inches(11), Inches(0.7),
                 font_size=16, color=LTGRAY)
    return sl


def make_content_slide(prs, title, notes=None):
    """Returns (slide, content_top) — caller adds content below the title bar."""
    sl = prs.slides.add_slide(blank_layout(prs))
    # Light background
    add_rect(sl, 0, 0, W, H, OFFWHT)
    # Top red bar
    add_rect(sl, 0, 0, W, Inches(1.1), RED)
    # Title text
    add_text(sl, title, Inches(0.35), Inches(0.15), Inches(12.5), Inches(0.8),
             font_size=22, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    # Bottom footer
    add_rect(sl, 0, H - Inches(0.35), W, Inches(0.35), RGBColor(0xEE, 0xEE, 0xEE))
    add_text(sl, "ORLEN Data Platform — RFP Response  |  Confidential",
             Inches(0.3), H - Inches(0.32), Inches(10), Inches(0.28),
             font_size=8, color=GRAY)
    if notes:
        sl.notes_slide.notes_text_frame.text = notes
    return sl, Inches(1.25)


def make_uc_slide(prs, uc_id, title, stakeholder, source,
                  challenge_lines, solution_lines, feature_lines,
                  color=None):
    if color is None:
        color = RED
    sl = prs.slides.add_slide(blank_layout(prs))
    # Light background
    add_rect(sl, 0, 0, W, H, OFFWHT)
    # Top bar in UC color
    add_rect(sl, 0, 0, W, Inches(1.0), color)
    # UC ID badge
    add_rect(sl, Inches(0.3), Inches(0.15), Inches(0.9), Inches(0.7),
             RGBColor(0xFF, 0xFF, 0xFF))
    add_text(sl, uc_id, Inches(0.3), Inches(0.15), Inches(0.9), Inches(0.7),
             font_size=20, bold=True, color=color, align=PP_ALIGN.CENTER)
    # Title
    add_text(sl, title, Inches(1.4), Inches(0.12), Inches(10), Inches(0.75),
             font_size=22, bold=True, color=WHITE)
    # Stakeholder tag
    add_text(sl, f"Stakeholder: {stakeholder}  ·  Source: {source}",
             Inches(1.4), Inches(0.72), Inches(11), Inches(0.25),
             font_size=10, color=RGBColor(0xFF, 0xDD, 0xDD))

    # Three columns: Challenge | Solution | Key Features
    col_w = Inches(3.8)
    gap   = Inches(0.25)
    top   = Inches(1.15)
    ht    = Inches(5.7)

    # Column 1 — Business Challenge
    add_rect(sl, Inches(0.3), top, col_w, ht, RGBColor(0xF8, 0xF8, 0xF8))
    add_rect(sl, Inches(0.3), top, col_w, Inches(0.4), color)
    add_text(sl, "Business Challenge", Inches(0.35), top + Emu(20000), col_w - Emu(50000), Inches(0.35),
             font_size=11, bold=True, color=WHITE)
    add_multiline(sl, challenge_lines,
                  Inches(0.4), top + Inches(0.5), col_w - Inches(0.2), ht - Inches(0.6),
                  font_size=12, color=DKGRAY, bullet=True)

    # Column 2 — Solution Delivered
    x2 = Inches(0.3) + col_w + gap
    add_rect(sl, x2, top, col_w, ht, RGBColor(0xF8, 0xF8, 0xF8))
    add_rect(sl, x2, top, col_w, Inches(0.4), color)
    add_text(sl, "Solution Delivered", x2 + Emu(50000), top + Emu(20000), col_w - Emu(50000), Inches(0.35),
             font_size=11, bold=True, color=WHITE)
    add_multiline(sl, solution_lines,
                  x2 + Inches(0.1), top + Inches(0.5), col_w - Inches(0.2), ht - Inches(0.6),
                  font_size=12, color=DKGRAY, bullet=True)

    # Column 3 — Key Features
    x3 = x2 + col_w + gap
    add_rect(sl, x3, top, col_w, ht, RGBColor(0xF8, 0xF8, 0xF8))
    add_rect(sl, x3, top, col_w, Inches(0.4), color)
    add_text(sl, "Key App Features", x3 + Emu(50000), top + Emu(20000), col_w - Emu(50000), Inches(0.35),
             font_size=11, bold=True, color=WHITE)
    add_multiline(sl, feature_lines,
                  x3 + Inches(0.1), top + Inches(0.5), col_w - Inches(0.2), ht - Inches(0.6),
                  font_size=12, color=DKGRAY, bullet=True)

    # Bottom footer
    add_rect(sl, 0, H - Inches(0.35), W, Inches(0.35), RGBColor(0xEE, 0xEE, 0xEE))
    add_text(sl, "ORLEN Data Platform — RFP Response  |  Confidential",
             Inches(0.3), H - Inches(0.32), Inches(10), Inches(0.28),
             font_size=8, color=GRAY)
    return sl


# ══════════════════════════════════════════════════════════════════
#  BUILD THE DECK
# ══════════════════════════════════════════════════════════════════
def build_deck(output_path: str):
    prs = new_prs()

    # ── SLIDE 1 — Cover ───────────────────────────────────────────────────────
    make_cover(prs,
               "ORLEN Group Analytics Platform",
               "Digital Transformation — RFP Response\nSnowflake Native Application Architecture",
               badge="April 2026  ·  AWS EU Frankfurt  ·  SFSEEUROPE ME_DEMO_603")

    # ── SLIDE 2 — Agenda ──────────────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Agenda")
    items = [
        ("01", "Current State & Challenges",       "Source complexity, data silos, multi-cloud"),
        ("02", "Target Architecture",               "Snowflake as unified ORLEN analytics platform"),
        ("03", "Phased Delivery Roadmap",            "5 phases from foundation to hypercare"),
        ("04", "Use Case Demonstrations",            "UC1–UC8 live walkthroughs"),
        ("05", "Security & Scalability",             "2FA/MFA, 2,000-user concurrency"),
        ("06", "Migration Path",                     "On-prem SAP → Cloud consolidation"),
        ("07", "Investment & Next Steps",            "Commercial proposal and timeline"),
    ]
    for i, (num, title_a, sub_a) in enumerate(items):
        y = ct + Inches(i * 0.82)
        add_rect(sl, Inches(0.35), y, Inches(0.55), Inches(0.55), RED)
        add_text(sl, num, Inches(0.35), y, Inches(0.55), Inches(0.55),
                 font_size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_text(sl, title_a, Inches(1.05), y + Emu(30000), Inches(5), Inches(0.35),
                 font_size=14, bold=True, color=DKGRAY)
        add_text(sl, sub_a, Inches(6.2), y + Emu(30000), Inches(6.5), Inches(0.35),
                 font_size=12, color=GRAY)
        add_rect(sl, Inches(0.35), y + Inches(0.58), Inches(12.7), Inches(0.01), LTGRAY)

    # ── SLIDE 3 — Executive Summary ───────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Executive Summary — ORLEN Analytics Platform",
        notes="Open with: 'We are proposing a single Snowflake-native analytics platform that replaces 4 disconnected BI tools and 5 data marts with one governed, AI-ready data platform.'")
    boxes = [
        ("8",    "Use Cases",        "End-to-end delivered\nUC1–UC8 full RFP scope",  RED),
        ("5",    "ERP Sources",      "SAP PL/CZ/DE · Oracle EBS\nEPS (SQL Server) · ZASP",  BLUE),
        ("2,000","Peak Users",       "Auto-scaling SPCS pods\nHorizontal multi-cluster", ORANGE),
        ("1",    "Platform",         "Snowflake — compute,\nAI, apps, governance",  GREEN),
    ]
    bw = Inches(2.8); bg = Inches(0.4)
    for k, (val, lbl, sub, clr) in enumerate(boxes):
        bx = Inches(0.4) + k * (bw + bg)
        add_rect(sl, bx, ct, bw, Inches(2.2), RGBColor(0xF0, 0xF0, 0xF0))
        add_rect(sl, bx, ct, bw, Inches(0.08), clr)
        add_text(sl, val, bx, ct + Inches(0.25), bw, Inches(1.0),
                 font_size=48, bold=True, color=clr, align=PP_ALIGN.CENTER)
        add_text(sl, lbl, bx, ct + Inches(1.15), bw, Inches(0.4),
                 font_size=14, bold=True, color=DKGRAY, align=PP_ALIGN.CENTER)
        add_text(sl, sub, bx, ct + Inches(1.55), bw, Inches(0.65),
                 font_size=10, color=GRAY, align=PP_ALIGN.CENTER)

    # Value statement
    add_text(sl,
             "\"One governed data platform consolidating all ORLEN Group analytics — "
             "from OECD petroleum intelligence to real-time wind farm ML forecasting — "
             "powered by Snowflake Cortex AI and deployed natively on Snowflake SiS.\"",
             Inches(0.4), ct + Inches(2.5), Inches(12.5), Inches(1.0),
             font_size=15, italic=True, color=DKGRAY)
    add_rect(sl, Inches(0.4), ct + Inches(2.45), Inches(0.06), Inches(1.0), RED)

    # Key differentiators
    diffs = [
        "No external BI licensing — all apps run natively inside Snowflake (SiS)",
        "AI/ML built-in — Cortex FORECAST for UC7 wind power generation (no MLOps overhead)",
        "Single security perimeter — RBAC + 2FA/MFA + Dynamic Data Masking for GDPR",
        "Incremental delivery — production-ready UCs in 6 weeks, not 6 months",
    ]
    add_multiline(sl, diffs, Inches(0.5), ct + Inches(3.6), Inches(12.4), Inches(1.8),
                  font_size=13, color=DKGRAY, bullet=True)

    # ── SLIDE 4 — Current State: Source Landscape ─────────────────────────────
    sl, ct = make_content_slide(prs, "Current State — Source Landscape & Integration Complexity",
        notes="Pain point: ORLEN currently has data scattered across 5+ source systems with manual Excel-based consolidation. Monthly close takes 3-5 days.")
    add_text(sl, "ORLEN Group today operates across multiple disconnected ERP, historian, and market data systems "
             "with no unified analytics layer. Data consolidation is manual, error-prone, and delayed.",
             Inches(0.4), ct, Inches(12.5), Inches(0.7), font_size=13, color=DKGRAY)

    systems = [
        ("SAP S/4HANA\nSAP_PL", "ORLEN SA (Poland)\nFinance, Costs, FX, Wholesale", RED),
        ("SAP ECC\nSAP_CZ", "Unipetrol (Czech)\nUpstream, Costs", RED),
        ("SAP ECC\nSAP_DE", "ORLEN Deutschland\nCosts, Marketing", RED),
        ("Oracle EBS", "ORLEN Upstream\nE&P Operations", BLUE),
        ("EPS\n(SQL Server)", "Retail POS / Loyalty\n~1,900 Stations", ORANGE),
        ("ZASP\n(SAP BTP)", "Integration Bus\nCDC Orchestration", RGBColor(0x80, 0x80, 0x80)),
    ]
    sw = Inches(1.9); sg = Inches(0.22)
    for k, (name, desc, clr) in enumerate(systems):
        sx = Inches(0.35) + k * (sw + sg)
        sy = ct + Inches(0.8)
        add_rect(sl, sx, sy, sw, Inches(1.5), RGBColor(0xF0, 0xF0, 0xF0))
        add_rect(sl, sx, sy, sw, Inches(0.07), clr)
        add_text(sl, name, sx, sy + Inches(0.15), sw, Inches(0.65),
                 font_size=11, bold=True, color=DKGRAY, align=PP_ALIGN.CENTER)
        add_text(sl, desc, sx, sy + Inches(0.85), sw, Inches(0.6),
                 font_size=9, color=GRAY, align=PP_ALIGN.CENTER)

    # Arrow down to "Snowflake" box
    add_text(sl, "↓  ↓  ↓  ↓  ↓  ↓  All sources consolidated into Snowflake  ↓  ↓  ↓  ↓  ↓  ↓",
             Inches(0.35), ct + Inches(2.55), Inches(12.5), Inches(0.4),
             font_size=12, bold=True, color=RED, align=PP_ALIGN.CENTER)
    add_rect(sl, Inches(1.5), ct + Inches(3.1), Inches(10.3), Inches(1.4),
             RGBColor(0xE8, 0xF4, 0xFD))
    add_rect(sl, Inches(1.5), ct + Inches(3.1), Inches(10.3), Inches(0.08), BLUE)
    add_text(sl, "SNOWFLAKE — Unified Analytics Platform",
             Inches(1.6), ct + Inches(3.2), Inches(10), Inches(0.5),
             font_size=16, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_text(sl, "Raw Layer  →  Refined Marts  →  Feature Store  →  Cortex AI  →  Streamlit Apps (SiS)",
             Inches(1.6), ct + Inches(3.7), Inches(10), Inches(0.4),
             font_size=11, color=DKGRAY, align=PP_ALIGN.CENTER)

    pain_points = [
        "Manual Excel consolidation — monthly close 3-5 days, error rate 15-20%",
        "No unified FX position view — UC4 treasury risk calculated in 3 separate spreadsheets",
        "E&P reporting in local currencies (CZK, EUR) requires manual FX conversion outside SAP",
        "No ML/AI forecasting — wind farm (UC7) generation planning uses static curves",
        "5 separate BI tools (Tableau, Power BI, SAP Analytics) — data inconsistency",
    ]
    add_text(sl, "Key Pain Points:", Inches(0.4), ct + Inches(4.7), Inches(5), Inches(0.3),
             font_size=11, bold=True, color=RED)
    add_multiline(sl, pain_points, Inches(0.4), ct + Inches(5.0), Inches(12.5), Inches(1.6),
                  font_size=10, color=DKGRAY, bullet=True)

    # ── SLIDE 5 — Target Architecture ─────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Target Architecture — Snowflake Unified Platform",
        notes="Key message: Everything runs inside Snowflake. No external infrastructure, no data movement to BI tools, no separate ML platform. Single security perimeter.")
    layers = [
        ("SOURCE LAYER",       "SAP_PL · SAP_CZ · SAP_DE · Oracle EBS · EPS · PSE · TGE · IMGW · IEA MODS · NBP API",  RGBColor(0xDD, 0xDD, 0xDD)),
        ("ZASP / CDC",         "Enterprise Integration Bus — SAP BTP — 15-minute SLA from source commit",                RGBColor(0xEE, 0xEE, 0xEE)),
        ("RAW LAYER",          "Snowpipe auto-ingest  ·  ORLEN_ENGLISH_DEMO.RFP schema  ·  Time Travel 90 days",                 RGBColor(0xE8, 0xF4, 0xFD)),
        ("REFINED MARTS",      "UC1–UC8 tables (92k rows UC2 daily · 12,960 UC7 sensor) · Feature Store (UC7 weather)",  RGBColor(0xE8, 0xF4, 0xFD)),
        ("CORTEX AI LAYER",    "ML FORECAST (UC7) · Cortex Analyst · Cortex Search · Dynamic Data Masking",              RGBColor(0xFD, 0xF3, 0xE8)),
        ("STREAMLIT IN SNOW.", "9 apps: Landing + UC1–UC8  ·  SPCS horizontal scaling  ·  OAuth 2.0 + 2FA/MFA",         RGBColor(0xE8, 0xFD, 0xEA)),
        ("END USERS",          "2,000 concurrent — Power Users · Analysts · Standard Viewers · Dashboard Consumers",     RGBColor(0xF8, 0xE8, 0xE8)),
    ]
    lh = Inches(0.62)
    layer_colors_left = [DKGRAY, DKGRAY, BLUE, BLUE, ORANGE, GREEN, RED]
    for k, ((lname, ldesc, lbg), lclr) in enumerate(zip(layers, layer_colors_left)):
        ly = ct + k * lh
        add_rect(sl, Inches(0.35), ly, Inches(12.7), lh - Inches(0.04), lbg)
        add_rect(sl, Inches(0.35), ly, Inches(0.08), lh - Inches(0.04), lclr)
        add_text(sl, lname, Inches(0.55), ly + Emu(40000), Inches(2.3), lh - Inches(0.1),
                 font_size=9, bold=True, color=lclr)
        add_text(sl, ldesc, Inches(2.9), ly + Emu(40000), Inches(10), lh - Inches(0.1),
                 font_size=10, color=DKGRAY)

    # ── SLIDE 6 — Phased Roadmap ──────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Phased Delivery Roadmap — 52-Week Programme",
        notes="Emphasize: phased delivery means business value from Week 6 (Foundation), not waiting for full implementation. Each phase has standalone deliverables.")

    phases = [
        ("01", "Foundation\n& Frameworking", "Wks 1-8",
         ["Architecture design & approval", "Data model schema design", "Snowflake account setup",
          "RBAC + security baseline", "ZASP connector PoC", "Dev/UAT environments"],
         RED),
        ("02", "Data\nConsolidation", "Wks 9-20",
         ["SAP CDC via ZASP live", "Oracle EBS extract", "EPS SQL Server connector",
          "IEA MODS / NBP API feeds", "AVEVA PI historian feed", "Data quality DMFs"],
         BLUE),
        ("03", "Core Analytics\nUC1–UC4", "Wks 17-28",
         ["UC1 MODS Report LIVE", "UC2 Wholesale Daily LIVE", "UC3 Revenue IFRS15 LIVE",
          "UC4 FX Daily Treasury LIVE", "User acceptance testing", "Performance tuning"],
         ORANGE),
        ("04", "Advanced\nUC5–UC8 + AI", "Wks 25-40",
         ["UC5 Multi-ERP Costs LIVE", "UC6 Upstream FC/PLN LIVE",
          "UC7 Cortex ML Forecast LIVE", "UC7 PSE/TGE Market LIVE",
          "UC8 Retail HLD delivery", "Cortex AI integration"],
         GREEN),
        ("05", "Go-Live\n& Hypercare", "Wks 38-52",
         ["All 8 UCs production", "2,000-user load test", "Security pen test",
          "GDPR / DPO sign-off", "Training & documentation", "Hypercare SLA"],
         RGBColor(0x80, 0x40, 0xC0)),
    ]

    pw = Inches(2.3); pg = Inches(0.15)
    for k, (num, name, wks, deliverables, clr) in enumerate(phases):
        px = Inches(0.35) + k * (pw + pg)
        py = ct
        ph = Inches(5.8)
        add_rect(sl, px, py, pw, ph, RGBColor(0xF5, 0xF5, 0xF5))
        add_rect(sl, px, py, pw, Inches(0.07), clr)
        # Phase number
        add_rect(sl, px + Inches(0.05), py + Inches(0.1), Inches(0.55), Inches(0.55), clr)
        add_text(sl, num, px + Inches(0.05), py + Inches(0.1), Inches(0.55), Inches(0.55),
                 font_size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        # Phase name
        add_text(sl, name, px + Inches(0.7), py + Inches(0.1), pw - Inches(0.75), Inches(0.6),
                 font_size=12, bold=True, color=DKGRAY)
        # Weeks
        add_rect(sl, px, py + Inches(0.75), pw, Inches(0.3), RGBColor(0xEE, 0xEE, 0xEE))
        add_text(sl, wks, px, py + Inches(0.78), pw, Inches(0.25),
                 font_size=10, bold=True, color=clr, align=PP_ALIGN.CENTER)
        # Deliverables
        add_multiline(sl, deliverables,
                      px + Inches(0.1), py + Inches(1.15), pw - Inches(0.15), ph - Inches(1.3),
                      font_size=10, color=DKGRAY, bullet=True)

    # Timeline bar at bottom
    add_rect(sl, Inches(0.35), ct + Inches(6.0), Inches(12.7), Inches(0.08),
             RGBColor(0xCC, 0xCC, 0xCC))
    add_text(sl, "Week 1", Inches(0.35), ct + Inches(6.1), Inches(1.5), Inches(0.3),
             font_size=9, color=GRAY)
    add_text(sl, "Week 52 →", Inches(11.5), ct + Inches(6.1), Inches(1.5), Inches(0.3),
             font_size=9, color=GRAY)

    # ── SLIDE 7 — Phase 1 Detail ──────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Phase 1 — Foundation & Frameworking (Weeks 1–8)",
        notes="Key gate: Architecture Decision Record (ADR) signed off by ORLEN IT, Finance, and Data Governance before proceeding to Phase 2.")
    left = [
        ("Data Architecture Design", [
            "Snowflake account topology (VPS Warsaw — EU data sovereignty)",
            "3-tier schema: Raw → Refined → Mart  +  Feature Store",
            "Naming conventions, tagging strategy, column-level lineage",
            "Time Travel / Fail-Safe policies (90 / 7 days)",
        ]),
        ("Security Baseline", [
            "RBAC role hierarchy: ORLEN_VIEWER → ANALYST → ADMIN",
            "Azure AD / Okta SSO + SAML 2.0 integration",
            "MFA enforcement policy for all human roles",
            "Dynamic Data Masking for PII fields (GDPR)",
        ]),
    ]
    right = [
        ("Environment Setup", [
            "Dev / UAT / Prod Snowflake environments",
            "Warehouse sizing matrix (XS→L) and auto-scaling config",
            "SPCS compute pools for SiS and ML workloads",
            "CI/CD pipeline: GitHub → Snow CLI → SiS deploy",
        ]),
        ("Integration POC", [
            "ZASP CDC connector — SAP_PL pilot (1 entity, 2 tables)",
            "Snowpipe auto-ingest validation from Azure Blob",
            "EPS SQL Server ODBC extract — test run",
            "API connectors: NBP mid-rates, PSE day-ahead",
        ]),
    ]
    for col_idx, sections in enumerate([left, right]):
        xl = Inches(0.4) if col_idx == 0 else Inches(6.8)
        yt = ct
        for sec_title, items in sections:
            add_rect(sl, xl, yt, Inches(6.0), Inches(0.35), RED)
            add_text(sl, sec_title, xl + Emu(50000), yt + Emu(25000), Inches(5.8), Inches(0.3),
                     font_size=11, bold=True, color=WHITE)
            add_multiline(sl, items, xl + Inches(0.1), yt + Inches(0.4),
                          Inches(5.8), Inches(1.35), font_size=11, color=DKGRAY, bullet=True)
            yt += Inches(1.9)

    add_text(sl, "Gate Criterion: Architecture Decision Record signed by ORLEN IT + Finance + Data Governance",
             Inches(0.4), H - Inches(0.8), Inches(12.5), Inches(0.35),
             font_size=11, bold=True, color=RED)

    # ── SLIDE 8 — Phase 2 Detail ──────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Phase 2 — Data Consolidation (Weeks 9–20)",
        notes="This phase often takes the longest in SAP-heavy organisations. ZASP de-risks it significantly — CDC means no batch windows or daily downtime.")
    integration_sources = [
        ("SAP_PL", "SAP S/4HANA · ORLEN SA Poland",
         "CDC via ZASP → Azure Blob → Snowpipe\n15-min SLA · Delta load only",
         "UC2,UC3,UC4,UC5", RED),
        ("SAP_CZ", "SAP ECC · Unipetrol Czech Republic",
         "CDC via ZASP → Azure Blob → Snowpipe\nBatch fallback available",
         "UC5,UC6", RED),
        ("SAP_DE", "SAP ECC · ORLEN Deutschland",
         "Batch extract → Azure Blob → Snowpipe\nT+1 daily close",
         "UC5", RED),
        ("Oracle EBS", "Oracle E-Business Suite · ORLEN Upstream",
         "NiFi extract → Stage → Snowpipe\nCustom schema mapping required",
         "UC5,UC6", BLUE),
        ("EPS", "SQL Server · Retail POS / Loyalty",
         "ODBC/SSIS → Azure Blob → Snowpipe\n~1,900 stations, T+1 aggregate",
         "UC8", ORANGE),
        ("Market APIs", "PSE · TGE · NBP · IEA MODS · IMGW",
         "REST API → Snowpipe (hourly/daily)\nIPython connector, secret management",
         "UC1,UC4,UC7", GREEN),
    ]
    rw = Inches(2.0); rg = Inches(0.14)
    for k, (sys, entity, method, ucs, clr) in enumerate(integration_sources):
        rx = Inches(0.35) + k * (rw + rg)
        ry = ct
        rh = Inches(4.2)
        add_rect(sl, rx, ry, rw, rh, RGBColor(0xF5, 0xF5, 0xF5))
        add_rect(sl, rx, ry, rw, Inches(0.07), clr)
        add_text(sl, sys, rx, ry + Inches(0.1), rw, Inches(0.45),
                 font_size=13, bold=True, color=clr, align=PP_ALIGN.CENTER)
        add_text(sl, entity, rx, ry + Inches(0.55), rw, Inches(0.5),
                 font_size=9, color=DKGRAY, align=PP_ALIGN.CENTER)
        add_text(sl, method, rx + Inches(0.1), ry + Inches(1.1), rw - Inches(0.2), Inches(1.0),
                 font_size=9, color=GRAY)
        add_rect(sl, rx + Inches(0.1), ry + Inches(2.2), rw - Inches(0.2), Inches(0.25),
                 RGBColor(0xEE, 0xEE, 0xEE))
        add_text(sl, f"UCs: {ucs}", rx + Inches(0.1), ry + Inches(2.2), rw - Inches(0.2), Inches(0.25),
                 font_size=9, bold=True, color=clr, align=PP_ALIGN.CENTER)

    quality_items = [
        "Data quality DMFs deployed on every mart table — completeness, uniqueness, referential integrity",
        "Automated data freshness monitoring — alert on SLA breach > 30 min from source commit",
        "Column-level lineage via OpenLineage extractors — full audit trail for GDPR right-of-access",
    ]
    add_text(sl, "Data Quality & Governance Controls:", Inches(0.4), ct + Inches(4.4), Inches(8), Inches(0.3),
             font_size=11, bold=True, color=RED)
    add_multiline(sl, quality_items, Inches(0.4), ct + Inches(4.75), Inches(12.5), Inches(0.9),
                  font_size=10, color=DKGRAY, bullet=True)

    # ── SLIDES 9-10 — Phase 3 & 4 ─────────────────────────────────────────────
    for phase_num, phase_title, phase_ucs, phase_weeks, phase_items in [
        (3, "Core Analytics — UC1–UC4 (Weeks 17–28)", ["UC1","UC2","UC3","UC4"], "Wks 17-28",
         [
             ("UC1 — MODS Report", "IEA flat file pipeline live. 8 chart types, regional supply/demand, 35-year depth, OECD compliance."),
             ("UC2 — Wholesale Volume", "Daily grain 2019-2025 (92k rows). Deviation alert panel, CSV export, SAP ERP feed."),
             ("UC3 — Revenue IFRS15", "IFRS 15 contract balance tracking. Quarterly/monthly toggle, stock exchange reporting KPIs."),
             ("UC4 — FX Differences", "Daily treasury FX. RECEIVABLE/LIABILITY split, NBP mid-rates, cumulative daily P&L trend."),
         ]),
        (4, "Advanced Analytics — UC5–UC8 + Cortex AI (Weeks 25–40)", ["UC5","UC6","UC7","UC8"], "Wks 25-40",
         [
             ("UC5 — Cost Report (Skylane)", "Multi-ERP consolidation (SAP PL/CZ/DE + Oracle EBS). ERP source mix chart, Project Skylane context."),
             ("UC6 — Upstream E&P", "FC/PLN/USD currency toggle. Business line filter (EP Poland/Czech/Baltics). CZK/EUR local financials."),
             ("UC7 — Wind Farm + AI", "18 turbines, Cortex ML FORECAST 72h+10day, PSE/TGE energy market tab, IMGW weather integration."),
             ("UC8 — Retail HLD", "Architecture for 2,000 stations. EPS+ZASP sources, 2FA/MFA, 2,000-user SPCS concurrency design."),
         ]),
    ]:
        sl, ct = make_content_slide(prs, f"Phase {phase_num} — {phase_title}",
            notes=f"Phase {phase_num} UCs: {', '.join(phase_ucs)}")
        uc_w = Inches(5.9); uc_g = Inches(0.5)
        for k, (uc_title, uc_desc) in enumerate(phase_items):
            ux = Inches(0.4) if k % 2 == 0 else Inches(0.4) + uc_w + uc_g
            uy = ct if k < 2 else ct + Inches(2.5)
            clr = RED if k < 3 else ORANGE
            add_rect(sl, ux, uy, uc_w, Inches(2.1), RGBColor(0xF5, 0xF5, 0xF5))
            add_rect(sl, ux, uy, uc_w, Inches(0.06), clr)
            add_text(sl, uc_title, ux + Inches(0.1), uy + Inches(0.1), uc_w - Inches(0.2), Inches(0.4),
                     font_size=13, bold=True, color=DKGRAY)
            add_text(sl, uc_desc, ux + Inches(0.1), uy + Inches(0.55), uc_w - Inches(0.2), Inches(1.4),
                     font_size=11, color=GRAY, wrap=True)

    # ── SECTION DIVIDER — UC Narratives ───────────────────────────────────────
    make_section_divider(prs, 4, "Use Case Demonstrations",
                         "Live walkthroughs — stakeholder narratives for RFP presentation")

    # ── UC NARRATIVE SLIDES ────────────────────────────────────────────────────
    uc_data = [
        ("UC1", "MODS Report — Global Petroleum Intelligence",
         "Marek Sitarski — VP Downstream", "IEA MODS flat files (CSV/TXT) · Monthly",
         [
             "No unified view of global petroleum supply and demand across regions and products",
             "OECD 90-day forward cover compliance not tracked in real time",
             "Trade & logistics decisions made from month-old IEA PDFs, not live dashboards",
             "Net import flows not visible — import sourcing decisions delayed by 3-5 days",
         ],
         [
             "IEA MODS flat files ingested monthly into Snowflake via Snowpipe",
             "8 interactive charts: supply/demand trend, regional breakdown, forward cover",
             "Net import flows by region — direct input for Sitarski trade decisions",
             "35-year historical depth (1990→present) available for long-range analysis",
             "OECD 90-day compliance monitoring with threshold line",
         ],
         [
             "Regional multiselect filter + product group selector",
             "Supply vs Demand trade balance area chart",
             "Net Import Flows by Region (area stacked)",
             "OECD Forward Cover compliance line (90-day minimum)",
             "IEA data coverage expander (source, depth, OECD scope)",
             "Raw data table export",
         ],
         RED),
        ("UC2", "Wholesale Volume — Refinery Sales Execution vs Plan",
         "Marek Sitarski — VP Downstream", "SAP ERP / Refinery System · Daily updates",
         [
             "Sales execution tracking vs plan was monthly — no daily visibility",
             "No automated deviation alerts — underperforming segments discovered late",
             "Only 3 months history — insufficient for seasonal trend analysis",
             "No CSV export — analysts re-query SAP for downstream models",
         ],
         [
             "Daily grain 2019-2025 (~92k rows) — 7 years of execution vs plan",
             "Configurable deviation alert panel (threshold ±5-25%) highlights under/over plan",
             "Product × Month heatmap for instant execution pattern spotting",
             "Segment-level plan execution % with RAG color coding",
             "CSV download button for downstream analyst workflows",
         ],
         [
             "Date range selector (default: last 90 days for performance)",
             "Deviation threshold slider — alert panel with drill-down",
             "Operational vs Financial Plan radio toggle",
             "Revenue by product horizontal bar chart",
             "Product × Month execution heatmap",
             "CSV export with filter state preserved",
         ],
         RED),
        ("UC3", "Revenue Segmentation — IFRS 15 / Stock Exchange Reporting",
         "Robert Jedrzejczyk — VP Finance", "SAP FI · Hyperion HFM · MSSF 15 Engine",
         [
             "IFRS 15 contract asset/liability balances tracked only in Excel — audit risk",
             "No quarterly vs monthly toggle — stock exchange reporting requires Q-view",
             "Deferred revenue by entity not visible — overstated/understated risk",
             "Performance obligation breakdown manually compiled from 4 SAP systems",
         ],
         [
             "IFRS 15 contract balance waterfall chart — assets, liabilities, net",
             "Quarterly/monthly toggle — direct input for stock exchange reporting cycle",
             "Deferred revenue by segment horizontal bar chart",
             "Contract settlement criteria by duration (Short/Medium/Long-term)",
             "4 reporting quality KPIs — completeness, IFRS 15 engine status",
         ],
         [
             "Quarterly/Monthly aggregation radio (stock exchange cycle)",
             "Performance obligation type pie chart (latest quarter)",
             "Contract Asset vs Liability waterfall (relative mode)",
             "Settlement duration × segment stacked bar",
             "Reporting Quality KPI row (4 indicators)",
             "Revenue heatmap: Segment × Period",
         ],
         RED),
        ("UC4", "FX Differences — Daily Treasury Risk Management",
         "Robert Jedrzejczyk — VP Finance", "SAP Treasury · NBP mid-rate API · Daily",
         [
             "FX exposure calculated monthly — 30-day gap between position and P&L",
             "No receivables vs liabilities split — net position masked credit risk",
             "NBP rate tracking manual — Excel VLOOKUP from NBP website",
             "8 counterparties tracked in separate spreadsheets — no consolidated view",
         ],
         [
             "Daily grain (2024-2025, ~5,848 rows) — position updated every business day",
             "POSITION_TYPE split (RECEIVABLE / LIABILITY) — 3 colored metric cards",
             "Cumulative daily P&L trend (realized + unrealized separately)",
             "NBP mid-rate random walk model per currency (EUR/USD/GBP/CZK)",
             "Receivables vs Liabilities by Currency grouped bar chart",
         ],
         [
             "POSITION_TYPE radio filter (All / RECEIVABLE / LIABILITY)",
             "3 colored KPI cards: Receivables / Liabilities / Net",
             "Receivables vs Liabilities by Currency grouped bar",
             "Cumulative daily FX P&L trend (filled area)",
             "NBP rate trend by currency (line chart)",
             "Top clients by net FX P&L (bar, color by sign)",
         ],
         RED),
        ("UC5", "Cost Report — Project Skylane Multi-ERP Consolidation",
         "Robert Jedrzejczyk — VP Finance", "SAP_PL · SAP_CZ · SAP_DE · Oracle EBS",
         [
             "Costs across 6 entities, 4 ERP systems — no unified group view",
             "Advisory, Legal, Marketing spend tracked in separate local reports",
             "Project Skylane finance transformation had no progress visibility",
             "ERP source provenance not tracked — data quality disputes between entities",
         ],
         [
             "Multi-ERP consolidation: SAP_PL, SAP_CZ, SAP_DE, Oracle EBS in one view",
             "ERP_SOURCE filter + source mix chart — shows which ERP drives which spend",
             "Project Skylane green banner provides finance transformation context",
             "Budget utilisation waterfall by category — variance at a glance",
             "Top 10 vendors by actual spend — procurement intelligence",
         ],
         [
             "Project Skylane context banner (green, top of page)",
             "ERP_SOURCE multiselect filter in sidebar",
             "ERP Source Mix horizontal bar chart (color-coded by system)",
             "Budget vs Actual vs Committed grouped bar (monthly)",
             "Category waterfall (Actual - Budget variance)",
             "Top 10 vendors by spend horizontal bar",
         ],
         RED),
        ("UC6", "Upstream E&P — Multi-Currency Financial Performance",
         "Ireneusz Prugar — VP Upstream", "ORLEN Upstream SCADA · HFM · Excel dictionaries",
         [
             "Czech assets (Bystrice, Duchcov) reported in CZK — no automatic PLN conversion",
             "Estonian Pakri (oil shale) in EUR — manual exchange rate application",
             "Business line P&L (EP Poland vs Czech vs Baltics) required manual aggregation",
             "No functional currency view — EBITDA margin analysis done in USD only",
         ],
         [
             "Functional Currency toggle: USD (reporting) / PLN (group) / FC (local)",
             "Business Line filter: EP Poland, EP Czech, EP Baltics",
             "FC info note shows currency per field (CZK/EUR/PLN) when FC mode active",
             "Production by Business Line quarterly trend (stacked bar)",
             "Revenue vs EBITDA with margin % dual-axis chart",
         ],
         [
             "Financial Display Currency radio (3 options)",
             "Business Line multiselect filter",
             "FC info note when local currency mode active",
             "Production by Business Line stacked bar (quarterly)",
             "Revenue vs EBITDA dual-axis chart (per selected currency)",
             "Field performance table with EBITDA color coding",
         ],
         RED),
        ("UC7", "Wind Farm Forecasting — ML + PSE/TGE Market Intelligence",
         "Tomasz Staszak — VP Energy, Orlen Energia", "AVEVA PI · Open-Meteo/IMGW · PSE · TGE",
         [
             "Generation forecast based on static power curves — RMSE >15%",
             "No connection between farm output and electricity market price — balancing cost unoptimized",
             "Only 8 turbines tracked — Kobylnica expanded to 18 turbines (36MW capacity)",
             "No 10-day outlook — trading desk flying blind on 3-10 day horizon",
         ],
         [
             "Cortex ML FORECAST: 72h hourly + 10-day daily generation forecast",
             "Tab 3 Energy Market: PSE day-ahead vs TGE spot prices, hourly",
             "System load, wind generation, balancing cost on PSE/TGE tab",
             "18 turbines (T01–T18), FAULT/WARNING/OK status per turbine",
             "Price heatmap: hour of day × date — spot trading decision support",
         ],
         [
             "Tab 1: Operational View (farm power, turbine status, power curve)",
             "Tab 2: ML Forecast — 72h hourly + 10-day daily bar chart + CI",
             "Tab 3: Energy Market — PSE/TGE price, load, wind, balancing cost",
             "IMGW/Open-Meteo weather source note in sidebar",
             "PSE price heatmap (hour × date)",
             "10-day daily forecast with ±20% CI error bars",
         ],
         BLUE),
        ("UC8", "Retail Architecture — Platform HLD & Security Design",
         "Michal Balawejder — VP Consumers", "EPS (SQL Server) · ZASP · SAP BTP",
         [
             "No unified platform architecture for ~1,900 retail station operators",
             "Station operators use 3 separate legacy tools for queue irregularity reporting",
             "Security architecture undefined — no 2FA policy, no GDPR role isolation",
             "Scalability not designed — concurrent user load unknown, no capacity plan",
         ],
         [
             "5-source architecture documented: SAP PL/CZ/DE + Oracle EBS + EPS + ZASP",
             "Security architecture: Azure AD SAML 2.0 + Okta MFA + Snowflake RBAC",
             "Scalability design: 2,000 concurrent users, ORLEN_VIEWER S × 8 clusters",
             "GDPR controls: Dynamic Data Masking on PII fields, DPO role isolation",
             "5 interactive sections: Overview / HLD / Security / Scalability / Sources",
         ],
         [
             "5-section radio navigation (no page reload)",
             "ASCII HLD architecture diagram with source → Snowflake → user layers",
             "Security section: 2FA/MFA flow, MFA policy table, GDPR controls",
             "Scalability section: warehouse sizing matrix, auto-scaling params, SLA table",
             "Data Sources section: all 12 source systems with load patterns",
             "RFP Alignment Matrix: UC1–UC8 delivery status table",
         ],
         ORANGE),
    ]

    for (uc_id, title, stakeholder, source,
         challenge_lines, solution_lines, feature_lines, color) in uc_data:
        make_uc_slide(prs, uc_id, title, stakeholder, source,
                      challenge_lines, solution_lines, feature_lines, color)

    # ── SECTION DIVIDER — Platform Deep-Dives ─────────────────────────────────
    make_section_divider(prs, 5, "Security, Scalability & Migration",
                         "Enterprise-grade architecture for 2,000 concurrent ORLEN users")

    # ── SLIDE — Security Architecture ─────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Security Architecture — 2FA/MFA, RBAC, GDPR",
        notes="Key message for CISO audience: Everything runs inside Snowflake's security perimeter. No data leaves to external BI tools. MFA is enforced at IdP level before any Snowflake token is issued.")
    sec_left = [
        ("Identity & Authentication", [
            "Azure AD / Okta SAML 2.0 SSO — corporate identity",
            "MFA enforced: TOTP (Okta Verify) or MS Authenticator push",
            "Snowflake OAuth 2.0 — 8h session, 30d refresh (role-configurable)",
            "Key-pair auth for service accounts (no MFA, no browser)",
            "Network Policy — IP allowlist, ORLEN corporate ranges only",
        ]),
        ("Role-Based Access Control", [
            "ORLEN_VIEWER: SiS app read-only, masked PII, no raw SQL",
            "ORLEN_ANALYST: Full mart access, hashed identifiers",
            "ORLEN_ADMIN: Full access, governance functions",
            "ORLEN_DPO: ACCESS_HISTORY read + masking override",
            "SERVICE_ACCOUNT: Key-pair, scoped to specific tables",
        ]),
    ]
    sec_right = [
        ("Data Protection (GDPR)", [
            "Encryption at rest: AES-256 (Snowflake-managed keys)",
            "Encryption in transit: TLS 1.3 mandatory",
            "Dynamic Data Masking: PII columns masked for VIEWER role",
            "Row Access Policies: business unit data isolation",
            "Right to Erasure: DELETE workflow with ACCESS_HISTORY audit",
            "Data residency: VPS Warsaw — EU data sovereignty guaranteed",
        ]),
        ("Audit & Compliance", [
            "ACCESS_HISTORY retained 365 days — who read what data",
            "QUERY_HISTORY — full audit trail for regulatory requests",
            "Snowflake Trust Center — continuous vulnerability scanning",
            "Column-level lineage via OpenLineage extractors",
            "GDPR Article 30 registry: DMFs classify PII automatically",
        ]),
    ]
    for col_idx, sections in enumerate([sec_left, sec_right]):
        xl = Inches(0.4) if col_idx == 0 else Inches(6.8)
        yt = ct
        for sec_title, items in sections:
            add_rect(sl, xl, yt, Inches(6.0), Inches(0.35), RED)
            add_text(sl, sec_title, xl + Emu(50000), yt + Emu(20000), Inches(5.8), Inches(0.3),
                     font_size=11, bold=True, color=WHITE)
            add_multiline(sl, items, xl + Inches(0.1), yt + Inches(0.4),
                          Inches(5.8), Inches(1.55), font_size=10, color=DKGRAY, bullet=True)
            yt += Inches(2.05)

    # ── SLIDE — Scalability ────────────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Scalability Architecture — 2,000 Concurrent Users",
        notes="Key number: 2,000 peak users from the retail operations team during budget cycle. Auto-scaling handles this transparently — no manual intervention required.")

    user_tiers = [
        ("50", "Power Users",       "Direct SQL via Snowsight\nANALYST warehouse L", RED),
        ("450", "Analysts",         "SiS apps — complex queries\nANALYST warehouse M × 4", BLUE),
        ("1,200", "Standard Users", "SiS apps — read/filter\nVIEWER warehouse S × 8", ORANGE),
        ("300", "Consumers",        "KPI dashboards only\nVIEWER warehouse XS × 2", GREEN),
    ]
    uw = Inches(2.9); ug = Inches(0.2)
    for k, (cnt, tier, desc, clr) in enumerate(user_tiers):
        ux = Inches(0.35) + k * (uw + ug)
        add_rect(sl, ux, ct, uw, Inches(1.9), RGBColor(0xF5, 0xF5, 0xF5))
        add_rect(sl, ux, ct, uw, Inches(0.06), clr)
        add_text(sl, cnt, ux, ct + Inches(0.1), uw, Inches(0.7),
                 font_size=36, bold=True, color=clr, align=PP_ALIGN.CENTER)
        add_text(sl, tier, ux, ct + Inches(0.8), uw, Inches(0.35),
                 font_size=13, bold=True, color=DKGRAY, align=PP_ALIGN.CENTER)
        add_text(sl, desc, ux, ct + Inches(1.15), uw, Inches(0.65),
                 font_size=9, color=GRAY, align=PP_ALIGN.CENTER)

    sla_items = [
        ("SiS App Load Time",    "< 3 seconds",  "Result cache + query optimisation"),
        ("KPI Refresh",          "< 5 seconds",  "Cached warehouse queries (24h result cache)"),
        ("ML FORECAST (72h)",    "< 30 seconds", "SPCS compute pool — dedicated resource"),
        ("ERP Data Freshness",   "15 minutes",   "Snowpipe + CDC from ZASP"),
        ("Platform Availability","99.9%",         "Snowflake SLA + multi-cluster HA"),
    ]
    add_text(sl, "SLA Targets", Inches(0.4), ct + Inches(2.1), Inches(4), Inches(0.3),
             font_size=12, bold=True, color=RED)
    for k, (metric, target, mechanism) in enumerate(sla_items):
        ry = ct + Inches(2.5) + k * Inches(0.6)
        bg = RGBColor(0xF5, 0xF5, 0xF5) if k % 2 == 0 else RGBColor(0xEE, 0xEE, 0xEE)
        add_rect(sl, Inches(0.4), ry, Inches(12.5), Inches(0.55), bg)
        add_text(sl, metric,    Inches(0.5),  ry + Emu(30000), Inches(3.5), Inches(0.45), font_size=11, color=DKGRAY)
        add_text(sl, target,    Inches(4.1),  ry + Emu(30000), Inches(2.0), Inches(0.45), font_size=11, bold=True, color=RED)
        add_text(sl, mechanism, Inches(6.3),  ry + Emu(30000), Inches(6.5), Inches(0.45), font_size=10, color=GRAY)

    # ── SLIDE — Migration Path ─────────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Migration Path — On-Prem SAP to Cloud-Native Analytics",
        notes="Critical message: We are NOT migrating SAP. SAP stays as source-of-truth. Snowflake is the analytics layer on top, receiving CDC feeds. Zero downtime, zero SAP change required.")
    add_text(sl,
             "IMPORTANT: This is NOT an SAP migration. SAP systems remain source-of-truth. "
             "Snowflake receives CDC streams from ZASP — zero changes to SAP, zero downtime.",
             Inches(0.4), ct, Inches(12.5), Inches(0.6),
             font_size=13, bold=True, color=RED)

    migration_steps = [
        ("Step 1\nAssess", "Inventory all SAP\nCBRT/BW reports.\nIdentify Snowflake\nequivalents.", RED),
        ("Step 2\nConnect", "ZASP CDC connectors\ninstalled on SAP ECC.\nFirst Snowpipe feed\nvalidated.", RED),
        ("Step 3\nParallel Run", "Snowflake + SAP BW\nrunning in parallel.\n4-week validation\nperiod.", ORANGE),
        ("Step 4\nCutover", "Business users\nswitch to SiS apps.\nSAP BW queries\nfrozen.", ORANGE),
        ("Step 5\nDecommission", "SAP BW jobs\nstopped. License\ncosts eliminated.\nHypercare begins.", GREEN),
    ]
    mw = Inches(2.2); mg = Inches(0.28)
    my = ct + Inches(0.8)
    for k, (step, desc, clr) in enumerate(migration_steps):
        mx = Inches(0.5) + k * (mw + mg)
        add_rect(sl, mx, my, mw, Inches(2.2), RGBColor(0xF5, 0xF5, 0xF5))
        add_rect(sl, mx, my, mw, Inches(0.07), clr)
        add_text(sl, step, mx, my + Inches(0.12), mw, Inches(0.6),
                 font_size=12, bold=True, color=clr, align=PP_ALIGN.CENTER)
        add_text(sl, desc, mx + Inches(0.1), my + Inches(0.75), mw - Inches(0.2), Inches(1.3),
                 font_size=10, color=DKGRAY, align=PP_ALIGN.CENTER)
        if k < 4:
            add_text(sl, "→", mx + mw + Emu(30000), my + Inches(0.8), Inches(0.2), Inches(0.5),
                     font_size=20, color=GRAY, align=PP_ALIGN.CENTER)

    risks = [
        ("SAP system stability", "ZASP CDC is read-only — no writes to SAP. Zero stability risk."),
        ("Data fidelity",        "4-week parallel run validates row counts and KPI values before cutover."),
        ("User adoption",        "SiS apps match existing SAP BW report layouts during transition."),
        ("License savings",      "SAP BW/BPC licenses (~€800k/yr) partially retired after Phase 5."),
    ]
    add_text(sl, "Risk Mitigation:", Inches(0.4), ct + Inches(3.3), Inches(4), Inches(0.3),
             font_size=11, bold=True, color=RED)
    for k, (risk, mitigation) in enumerate(risks):
        ry = ct + Inches(3.7) + k * Inches(0.5)
        add_text(sl, f"▸ {risk}:", Inches(0.5), ry, Inches(2.8), Inches(0.4),
                 font_size=11, bold=True, color=DKGRAY)
        add_text(sl, mitigation, Inches(3.4), ry, Inches(9.5), Inches(0.4),
                 font_size=11, color=GRAY)

    # ── SLIDE — Why Snowflake ──────────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Why Snowflake for ORLEN")
    reasons = [
        ("No External BI Licensing", BLUE,
         "All 9 apps run natively inside Snowflake (SiS). No Tableau, no Power BI licence needed. "
         "Analysts access reports from the same Snowsight environment they already use for SQL."),
        ("Cortex AI — No MLOps", RED,
         "Snowflake Cortex FORECAST delivered UC7 wind power ML in 1 sprint. No Python infrastructure, "
         "no model registry, no separate compute cluster. SQL call trains and deploys the model."),
        ("Single Security Perimeter", ORANGE,
         "Data never leaves Snowflake. MFA + RBAC + Dynamic Data Masking + VPS Warsaw. "
         "One platform for GDPR, right-of-access, and DPO audit — not 5 separate tools."),
        ("Elastic Scale — Zero Ops", GREEN,
         "ORLEN_VIEWER auto-scales from 2 clusters (off-peak) to 8 clusters (2,000 peak users). "
         "No DBA intervention, no weekend capacity planning calls. Credits billed per second."),
        ("EU Data Sovereignty", RGBColor(0x80, 0x40, 0xC0),
         "VPS Warsaw deployment keeps all ORLEN data within EU jurisdiction. "
         "Meets NIS2, GDPR Article 44, and ORLEN IT security policy requirements."),
        ("Incremental Value Delivery", DKGRAY,
         "Phase 1 delivers UC1 and UC2 LIVE in 8 weeks. Not 6 months. Each phase stands alone. "
         "Business stakeholders see working software before the next phase begins."),
    ]
    rw_w = Inches(5.9); rg_g = Inches(0.5)
    for k, (title_r, clr, desc_r) in enumerate(reasons):
        rx = Inches(0.4) if k % 2 == 0 else Inches(0.4) + rw_w + rg_g
        ry = ct + (k // 2) * Inches(1.9)
        add_rect(sl, rx, ry, rw_w, Inches(1.7), RGBColor(0xF5, 0xF5, 0xF5))
        add_rect(sl, rx, ry, Inches(0.07), Inches(1.7), clr)
        add_text(sl, title_r, rx + Inches(0.2), ry + Inches(0.1), rw_w - Inches(0.3), Inches(0.4),
                 font_size=13, bold=True, color=DKGRAY)
        add_text(sl, desc_r, rx + Inches(0.2), ry + Inches(0.55), rw_w - Inches(0.3), Inches(1.0),
                 font_size=11, color=GRAY, wrap=True)

    # ── SLIDE — Next Steps ─────────────────────────────────────────────────────
    sl, ct = make_content_slide(prs, "Next Steps — Proposed Commercial Timeline",
        notes="Close: 'We are asking for three things today: (1) confirm the architecture is aligned with ORLEN IT requirements, (2) grant access to SAP_PL for ZASP PoC, (3) schedule the commercial proposal review with procurement.'")

    next_steps = [
        ("1", "Architecture Workshop", "ORLEN IT + Finance + Data Governance review",
         "2-hour session — validate ADR, confirm security requirements, agree data model naming",
         "Week 1-2", RED),
        ("2", "ZASP PoC Access", "SAP_PL UAT environment",
         "Grant read access to 2 SAP tables for CDC PoC validation. ZASP connector pre-configured.",
         "Week 2-3", RED),
        ("3", "Commercial Proposal", "Procurement + Finance",
         "Snowflake platform licensing, ZASP connector fees, Snowflake PS engagement pricing.",
         "Week 3-4", BLUE),
        ("4", "Contract Signing", "Legal + Procurement",
         "MSA + SOW for Phase 1 Foundation. Phase 2-5 as call-off orders against framework.",
         "Week 5-6", BLUE),
        ("5", "Phase 1 Kickoff", "Project team mobilisation",
         "Snowflake environments provisioned. Architecture team on-site. Sprint 1 begins.",
         "Week 6-8", GREEN),
    ]
    ns_w = Inches(2.2); ns_g = Inches(0.2)
    for k, (num, title_ns, audience, detail, timing, clr) in enumerate(next_steps):
        nx = Inches(0.35) + k * (ns_w + ns_g)
        add_rect(sl, nx, ct, ns_w, Inches(5.3), RGBColor(0xF5, 0xF5, 0xF5))
        add_rect(sl, nx, ct, ns_w, Inches(0.07), clr)
        add_rect(sl, nx + Inches(0.1), ct + Inches(0.12), Inches(0.55), Inches(0.55), clr)
        add_text(sl, num, nx + Inches(0.1), ct + Inches(0.12), Inches(0.55), Inches(0.55),
                 font_size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_text(sl, title_ns, nx + Inches(0.75), ct + Inches(0.15), ns_w - Inches(0.85), Inches(0.55),
                 font_size=12, bold=True, color=DKGRAY)
        add_text(sl, audience, nx + Inches(0.1), ct + Inches(0.8), ns_w - Inches(0.2), Inches(0.4),
                 font_size=9, color=clr)
        add_rect(sl, nx + Inches(0.1), ct + Inches(1.25), ns_w - Inches(0.2), Inches(0.01), LTGRAY)
        add_text(sl, detail, nx + Inches(0.1), ct + Inches(1.35), ns_w - Inches(0.2), Inches(1.6),
                 font_size=10, color=GRAY, wrap=True)
        add_rect(sl, nx, ct + Inches(4.85), ns_w, Inches(0.45), clr)
        add_text(sl, timing, nx, ct + Inches(4.88), ns_w, Inches(0.38),
                 font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    add_text(sl, "\"We are ready to begin Phase 1 within 2 weeks of contract signature.\"",
             Inches(0.4), ct + Inches(5.5), Inches(12.5), Inches(0.4),
             font_size=14, italic=True, bold=True, color=RED, align=PP_ALIGN.CENTER)

    # ── Final Cover (closing slide) ────────────────────────────────────────────
    make_cover(prs,
               "Thank You",
               "ORLEN Group Analytics Platform — RFP Response\nPowered by Snowflake",
               badge="Questions?  ·  April 2026")

    prs.save(output_path)
    print(f"✅ Deck saved → {output_path}  ({len(prs.slides)} slides)")


if __name__ == "__main__":
    out = "/tmp/orlenrfp/ORLEN_Analytics_Platform_RFP.pptx"
    build_deck(out)
