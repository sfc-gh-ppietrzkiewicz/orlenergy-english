"""
ORLEN Group Analytics Platform — CFO Technical Documentation Deck
Generates: ORLEN_CFO_Documentation.pptx

Run: python3 generate_cfo_deck.py
Output: /tmp/orlenrfp/ORLEN_CFO_Documentation.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Palette ────────────────────────────────────────────────────────────────────
RED    = RGBColor(0xE3, 0x06, 0x13)
DARK   = RGBColor(0x0E, 0x11, 0x17)
MID    = RGBColor(0x1A, 0x1A, 0x1A)
CARD   = RGBColor(0x13, 0x16, 0x1E)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
GRAY   = RGBColor(0x88, 0x88, 0x88)
LGRAY  = RGBColor(0xCC, 0xCC, 0xCC)
BLUE   = RGBColor(0x29, 0xB5, 0xE8)
GREEN  = RGBColor(0x27, 0xAE, 0x60)
ORANGE = RGBColor(0xF5, 0xA6, 0x23)
PURPLE = RGBColor(0x9B, 0x59, 0xB6)
DKGRAY = RGBColor(0x33, 0x33, 0x33)

W = Inches(13.33)
H = Inches(7.5)


# ── Helpers ────────────────────────────────────────────────────────────────────
def new_prs():
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H
    return prs


def blank_slide(prs):
    layout = prs.slide_layouts[6]  # completely blank
    return prs.slides.add_slide(layout)


def rect(slide, x, y, w, h, fill=DARK, alpha=None):
    from pptx.util import Emu
    shp = slide.shapes.add_shape(1, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    return shp


def txbox(slide, text, x, y, w, h,
          size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT,
          italic=False, wrap=True):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def hline(slide, y, color=RED, thickness=Pt(2)):
    from pptx.util import Inches
    ln = slide.shapes.add_connector(1, Inches(0.5), y, W - Inches(0.5), y)
    ln.line.color.rgb = color
    ln.line.width = thickness


def add_label_value(slide, label, value, x, y, lw=Inches(2.2), vw=Inches(4.5),
                    lsize=11, vsize=13, vbold=True):
    txbox(slide, label, x, y, lw, Inches(0.3), size=lsize, color=GRAY)
    txbox(slide, value, x + lw, y, vw, Inches(0.3), size=vsize, bold=vbold, color=WHITE)


def section_title(slide, text, color=RED):
    txbox(slide, text.upper(), Inches(0.5), Inches(0.18), W - Inches(1), Inches(0.4),
          size=10, bold=True, color=color)


def slide_title(slide, title, subtitle=None):
    txbox(slide, title, Inches(0.5), Inches(0.55), W - Inches(1), Inches(0.65),
          size=28, bold=True, color=WHITE)
    if subtitle:
        txbox(slide, subtitle, Inches(0.5), Inches(1.18), W - Inches(1), Inches(0.4),
              size=14, color=GRAY, italic=True)


def card(slide, x, y, w, h, title, body_lines, accent=RED, title_size=13, body_size=11):
    rect(slide, x, y, w, h, fill=MID)
    rect(slide, x, y, Inches(0.04), h, fill=accent)
    txbox(slide, title, x + Inches(0.12), y + Inches(0.08), w - Inches(0.2),
          Inches(0.32), size=title_size, bold=True, color=WHITE)
    body_y = y + Inches(0.42)
    line_h = Inches(0.26)
    for line in body_lines:
        if body_y + line_h > y + h - Inches(0.1):
            break
        txbox(slide, line, x + Inches(0.12), body_y,
              w - Inches(0.2), line_h, size=body_size, color=LGRAY)
        body_y += line_h


def two_col_table(slide, headers, rows, x, y, w, h,
                  col_widths=None, hdr_color=RED, row_colors=None):
    n_cols = len(headers)
    if col_widths is None:
        col_widths = [w / n_cols] * n_cols
    row_h = Inches(0.3)
    # header row
    cx = x
    for i, hdr in enumerate(headers):
        rect(slide, cx, y, col_widths[i], row_h, fill=hdr_color)
        txbox(slide, hdr, cx + Inches(0.04), y + Inches(0.04),
              col_widths[i] - Inches(0.08), row_h,
              size=10, bold=True, color=WHITE)
        cx += col_widths[i]
    # date rows
    for ri, row in enumerate(rows):
        ry = y + row_h * (ri + 1)
        if ry + row_h > y + h:
            break
        fill = CARD if ri % 2 == 0 else MID
        cx = x
        for ci, cell in enumerate(row):
            rect(slide, cx, ry, col_widths[ci], row_h, fill=fill)
            txbox(slide, str(cell), cx + Inches(0.04), ry + Inches(0.04),
                  col_widths[ci] - Inches(0.08), row_h,
                  size=9, color=LGRAY if ci > 0 else WHITE)
            cx += col_widths[ci]


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE BUILDERS
# ═══════════════════════════════════════════════════════════════════════════════

def slide_cover(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    # Left accent bar
    rect(sl, 0, 0, Inches(0.18), H, RED)
    # ORLEN red stripe
    rect(sl, 0, Inches(3.1), W, Inches(0.06), RED)

    txbox(sl, "ORLEN GROUP", Inches(0.5), Inches(0.8), W, Inches(0.7),
          size=15, bold=True, color=GRAY)
    txbox(sl, "Date Platform", Inches(0.5), Inches(1.5), W, Inches(1.0),
          size=52, bold=True, color=WHITE)
    txbox(sl, "CFO Technical Documentation", Inches(0.5), Inches(2.55), W, Inches(0.7),
          size=26, bold=False, color=RED)
    txbox(sl, "Architecture · Lineage · KPIs · Semantic Layer · AI Agent Capabilities",
          Inches(0.5), Inches(3.25), W - Inches(1), Inches(0.45),
          size=14, color=GRAY, italic=True)

    # meta
    meta = [
        ("Platform", "Snowflake Date Cloud — Azure UAE North"),
        ("Schema",   "ORLEN_ENGLISH_DEMO.RFP"),
        ("Author",   "Piotr Pietrzkiewicz — Snowflake SE"),
        ("Status",   "Proof of Concept — April 2026"),
    ]
    for i, (k, v) in enumerate(meta):
        y = Inches(4.2) + i * Inches(0.5)
        txbox(sl, k + ":", Inches(0.5), y, Inches(1.6), Inches(0.4),
              size=11, color=GRAY)
        txbox(sl, v, Inches(2.1), y, Inches(6.0), Inches(0.4),
              size=11, bold=True, color=WHITE)

    txbox(sl, "CONFIDENTIAL — INTERNAL USE ONLY", Inches(0.5), Inches(7.0),
          W - Inches(1), Inches(0.35), size=10, color=GRAY,
          align=PP_ALIGN.CENTER)
    return sl


def slide_toc(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "Table of Contents")
    slide_title(sl, "Documentation Structure")
    hline(sl, Inches(1.6))

    sections = [
        ("01", "Platform Architecture",      "End-to-end stack, date flows, deployment"),
        ("02", "Date Governance",             "Tags, naming policy, cost centers, column lineage"),
        ("03", "Use Case Date Models",        "UC1–UC7: tables, columns, business logic, KPIs"),
        ("04", "Semantic Layer Glossary",     "All synonyms, dimensions, metrics, facts per UC"),
        ("05", "KPI & Metrics Inventory",     "Every measure defined — formula, grain, owner"),
        ("06", "AI Agent — ORLEN Analyst",   "Architecture, tools, knowledge base, sample Q&A"),
        ("07", "FinOps & Cost Intelligence", "Warehouse credits, token usage, chargeback tracking"),
        ("08", "Performance Optimisation",   "Clustering keys, Search Optimization, warehouses"),
        ("09", "Appendix",                   "Column classifications, full table catalog"),
    ]

    col1 = sections[:5]
    col2 = sections[5:]
    for i, (num, title, desc) in enumerate(col1):
        y = Inches(1.75) + i * Inches(0.98)
        rect(sl, Inches(0.4), y, Inches(5.9), Inches(0.82), fill=MID)
        rect(sl, Inches(0.4), y, Inches(0.04), Inches(0.82), fill=RED)
        txbox(sl, num, Inches(0.55), y + Inches(0.08), Inches(0.5), Inches(0.35),
              size=20, bold=True, color=RED)
        txbox(sl, title, Inches(1.05), y + Inches(0.06), Inches(4.0), Inches(0.32),
              size=13, bold=True, color=WHITE)
        txbox(sl, desc, Inches(1.05), y + Inches(0.42), Inches(4.5), Inches(0.3),
              size=10, color=GRAY)
    for i, (num, title, desc) in enumerate(col2):
        y = Inches(1.75) + i * Inches(0.98)
        rect(sl, Inches(6.85), y, Inches(5.9), Inches(0.82), fill=MID)
        rect(sl, Inches(6.85), y, Inches(0.04), Inches(0.82), fill=BLUE)
        txbox(sl, num, Inches(7.0), y + Inches(0.08), Inches(0.5), Inches(0.35),
              size=20, bold=True, color=BLUE)
        txbox(sl, title, Inches(7.5), y + Inches(0.06), Inches(4.0), Inches(0.32),
              size=13, bold=True, color=WHITE)
        txbox(sl, desc, Inches(7.5), y + Inches(0.42), Inches(4.5), Inches(0.3),
              size=10, color=GRAY)
    return sl


def slide_architecture(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "01 — Platform Architecture")
    slide_title(sl, "End-to-End Stack", "Sources → Ingestion → Storage → Semantic → Apps")
    hline(sl, Inches(1.6))

    layers = [
        (RED,    "SOURCE SYSTEMS",
         ["IEA MODS API (monthly oil date)",
          "SAP PL / CZ / DE — ERP cost date",
          "Oracle EBS — refinery ops",
          "AVEVA PI — turbinee sensor stream (15 min)",
          "IMGW — meteorological station (hourly)",
          "PSE / TGE — electricity market prices"]),
        (ORANGE, "INGESTION & STORAGE",
         ["Snowflake External Stage (CSV / JSON)",
          "Snow CLI batch load scripts",
          "ORLEN_ENGLISH_DEMO.RFP schema — 9 raw tables",
          "UC_TAG + COST_CENTER_TAG governance tags",
          "84 bilingual PL+EN column comments",
          "AI_CLASSIFY — 84 column classifications"]),
        (BLUE,   "SEMANTIC LAYER",
         ["7 Semantic Views (SV_UC1 … SV_UC7)",
          "Cortex Analyst — natural-language SQL",
          "Cortex Search — RAG over 22 KB docs",
          "Cortex ML Forecast — 72h + 10d wind power",
          "Metrics, Dimensions, Synonyms per UC",
          "Corporate glossary aligned to ORLEN vocabulary"]),
        (GREEN,  "APPLICATIONS & AI",
         ["9 Streamlit-in-Snowflake apps (UC0–UC8)",
          "ORLEN_ANALYST — Cortex Agent (llama3.1-70b)",
          "Landing hub with tile navigation",
          "FinOps app — chargeback / notifyback",
          "Row Access Policies + MFA (planned)",
          "Deployed: Azure UAE North"]),
    ]

    lw = Inches(3.0)
    gap = Inches(0.18)
    for i, (color, title, items) in enumerate(layers):
        x = Inches(0.4) + i * (lw + gap)
        rect(sl, x, Inches(1.75), lw, Inches(5.4), fill=MID)
        rect(sl, x, Inches(1.75), lw, Inches(0.4), fill=color)
        txbox(sl, title, x + Inches(0.1), Inches(1.78), lw - Inches(0.2),
              Inches(0.35), size=11, bold=True, color=WHITE)
        for j, item in enumerate(items):
            y = Inches(2.25) + j * Inches(0.75)
            rect(sl, x + Inches(0.1), y, Inches(0.04), Inches(0.5), fill=color)
            txbox(sl, item, x + Inches(0.22), y, lw - Inches(0.32),
                  Inches(0.55), size=10, color=LGRAY)

    # Arrow connectors between layers
    for i in range(3):
        ax = Inches(0.4) + (i + 1) * (lw + gap) - gap
        ay = Inches(4.35)
        txbox(sl, "→", ax + Inches(0.02), ay, Inches(0.16), Inches(0.35),
              size=18, bold=True, color=GRAY, align=PP_ALIGN.CENTER)
    return sl


def slide_governance(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "02 — Date Governance")
    slide_title(sl, "Tagging, Naming Policy & Cost Centers")
    hline(sl, Inches(1.6))

    # Tags panel
    rect(sl, Inches(0.4), Inches(1.75), Inches(4.1), Inches(5.4), fill=MID)
    rect(sl, Inches(0.4), Inches(1.75), Inches(0.04), Inches(5.4), fill=RED)
    txbox(sl, "TAGS & GOVERNANCE OBJECTS", Inches(0.55), Inches(1.82),
          Inches(4.0), Inches(0.32), size=12, bold=True, color=WHITE)

    tag_items = [
        ("UC_TAG", "Allowed: UC1–UC8, UC0, PLATFORM",
         "Applied to all 9 tables in RFP schema"),
        ("COST_CENTER_TAG", "Allowed: DOWNSTREAM, UPSTREAM, FINANCE, ENERGY, CORPORATE",
         "Enables chargeback per business unit"),
        ("Column Comments", "84 bilingual PL+EN descriptions",
         "Format: [Polish meaning]. [English meaning]. [AI_CATEGORY]"),
        ("AI_CLASSIFY", "84 rows in COLUMN_CLASSIFICATIONS table",
         "9 categories: financial_metric, temporal_dimension, etc."),
        ("Schema", "ORLEN_ENGLISH_DEMO.RFP",
         "Single schema for all RFP objects"),
        ("Warehouse", "ORLEN_DEV (X-Small)",
         "All SiS apps + ingestion use same warehouse"),
    ]

    for i, (name, allowed, note) in enumerate(tag_items):
        y = Inches(2.25) + i * Inches(0.78)
        txbox(sl, name, Inches(0.6), y, Inches(2.0), Inches(0.3),
              size=11, bold=True, color=RED)
        txbox(sl, allowed, Inches(0.6), y + Inches(0.3), Inches(3.9),
              Inches(0.25), size=9, color=WHITE)
        txbox(sl, note, Inches(0.6), y + Inches(0.52), Inches(3.9),
              Inches(0.22), size=9, color=GRAY, italic=True)

    # Naming conventions
    rect(sl, Inches(4.75), Inches(1.75), Inches(4.1), Inches(2.6), fill=MID)
    rect(sl, Inches(4.75), Inches(1.75), Inches(0.04), Inches(2.6), fill=ORANGE)
    txbox(sl, "NAMING CONVENTIONS", Inches(4.9), Inches(1.82),
          Inches(4.0), Inches(0.32), size=12, bold=True, color=WHITE)

    naming = [
        ("Tables",           "UCx_<SUBJECT> (e.g. UC2_WHOLESALE)"),
        ("Semantic Views",   "SV_UCx_<SUBJECT> (e.g. SV_UC7_WIND)"),
        ("Streamlit Apps",   "UCx_<SHORT_NAME> (e.g. UC3_REVENUE)"),
        ("Tags",             "<SCOPE>_TAG (e.g. UC_TAG)"),
        ("Services",         "ORLEN_<TYPE>_<NAME>"),
        ("Agent",            "ORLEN_ANALYST"),
        ("Search Service",   "ORLEN_KB_SEARCH"),
        ("Stage",            "RFP_STAGE"),
    ]

    for i, (obj, pattern) in enumerate(naming):
        y = Inches(2.2) + i * Inches(0.28)
        txbox(sl, obj + ":", Inches(4.9), y, Inches(1.5), Inches(0.26),
              size=10, color=GRAY)
        txbox(sl, pattern, Inches(6.35), y, Inches(2.4), Inches(0.26),
              size=10, bold=True, color=WHITE)

    # Cost center table
    rect(sl, Inches(4.75), Inches(4.5), Inches(4.1), Inches(2.65), fill=MID)
    rect(sl, Inches(4.75), Inches(4.5), Inches(0.04), Inches(2.65), fill=GREEN)
    txbox(sl, "COST CENTER MAPPING", Inches(4.9), Inches(4.57),
          Inches(4.0), Inches(0.32), size=12, bold=True, color=WHITE)

    cc_rows = [
        ("DOWNSTREAM", "UC1, UC2, UC3", "Marek Sitarski"),
        ("FINANCE",    "UC3, UC4, UC5", "Robert Jedrzejczyk"),
        ("UPSTREAM",   "UC6",           "Ireneusz Prugar"),
        ("ENERGY",     "UC7",           "Tomasz Staszak"),
        ("CORPORATE",  "PLATFORM, UC0", "All Stakeholders"),
    ]

    headers = ["Cost Center", "Use Cases", "Owner"]
    col_w = [Inches(1.5), Inches(1.3), Inches(1.3)]
    two_col_table(sl, headers, cc_rows, Inches(4.9), Inches(4.98),
                  Inches(3.9), Inches(2.0), col_widths=col_w,
                  hdr_color=GREEN)

    # AI classification panel
    rect(sl, Inches(9.1), Inches(1.75), Inches(3.8), Inches(5.4), fill=MID)
    rect(sl, Inches(9.1), Inches(1.75), Inches(0.04), Inches(5.4), fill=BLUE)
    txbox(sl, "AI COLUMN CLASSIFICATION", Inches(9.25), Inches(1.82),
          Inches(3.6), Inches(0.32), size=12, bold=True, color=WHITE)
    txbox(sl, "AI_CLASSIFY applied to all 84 columns", Inches(9.25),
          Inches(2.22), Inches(3.6), Inches(0.3), size=10, color=GRAY)

    cats = [
        ("financial_metric",         "23 cols"),
        ("operational_metric",       "18 cols"),
        ("temporal_dimension",        "9 cols"),
        ("geographical_dimension",    "7 cols"),
        ("technical_identifier",      "8 cols"),
        ("environmental_metric",      "6 cols"),
        ("market_date",               "7 cols"),
        ("classification_attribute",  "4 cols"),
        ("compliance_regulatory",     "2 cols"),
    ]

    for i, (cat, count) in enumerate(cats):
        y = Inches(2.62) + i * Inches(0.5)
        rect(sl, Inches(9.25), y, Inches(3.5), Inches(0.38), fill=CARD)
        txbox(sl, cat, Inches(9.35), y + Inches(0.05),
              Inches(2.6), Inches(0.28), size=10, color=LGRAY)
        txbox(sl, count, Inches(11.9), y + Inches(0.05),
              Inches(0.8), Inches(0.28), size=10, bold=True,
              color=BLUE, align=PP_ALIGN.RIGHT)
    return sl


def slide_uc_overview(prs):
    """One slide showing all 8 use cases at a glance."""
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "03 — Use Case Date Models")
    slide_title(sl, "Use Case Inventory — All 8 UCs",
                "Source tables, grain, stakeholders, and semantic view status")
    hline(sl, Inches(1.6))

    headers = ["ID", "Title", "Source Table(s)", "Grain", "Stakeholder", "Semantic View", "App"]
    rows = [
        ("UC0", "ORLEN Analyst",       "All UC tables + KB", "On-demand",   "All",               "Agent-driven",    "UC0_ORLEN_AGENT"),
        ("UC1", "MODS Report",         "UC1_MODS",           "Monthly",     "VP Downstream",     "SV_UC1_MODS",     "UC1_MODS"),
        ("UC2", "Wholesale Volume",    "UC2_WHOLESALE",      "Daily",       "VP Downstream",     "SV_UC2_WHOLESALE","UC2_WHOLESALE"),
        ("UC3", "Revenue Segmentation","UC3_REVENUE",        "Monthly",     "VP Finance",        "SV_UC3_REVENUE",  "UC3_REVENUE"),
        ("UC4", "FX Differences",      "UC4_FX",             "Daily",       "VP Finance",        "SV_UC4_FX",       "UC4_FX"),
        ("UC5", "Cost Report",         "UC5_COSTS",          "Monthly",     "VP Finance",        "SV_UC5_COSTS",    "UC5_COSTS"),
        ("UC6", "Upstream Ops",        "UC6_UPSTREAM",       "Monthly",     "VP Upstream",       "SV_UC6_UPSTREAM", "UC6_UPSTREAM"),
        ("UC7", "Wind Farm Forecast",  "UC7_WIND_SENSOR\nUC7_WEATHER\nUC7_MARKET", "15-min/hourly", "VP Energy", "SV_UC7_WIND","UC7_WIND_FARM"),
        ("UC8", "Retail HLD",          "Architecture HLD",   "N/A",         "VP Consumers",      "—",               "UC8_RETAIL_HLD"),
    ]

    col_w = [Inches(0.45), Inches(1.6), Inches(2.0), Inches(1.0),
             Inches(1.6), Inches(1.9), Inches(1.8)]
    two_col_table(sl, headers, rows, Inches(0.4), Inches(1.75),
                  Inches(12.5), Inches(5.4), col_widths=col_w,
                  hdr_color=RED)
    return sl


def slide_uc_detail(prs, uc_id, title, subtitle, color,
                    tables, columns, kpis, logic, sv_name, synonyms):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, f"03 — Use Case {uc_id}")
    rect(sl, 0, 0, Inches(0.18), H, color)

    txbox(sl, f"UC{uc_id[-1] if len(uc_id) <= 3 else uc_id[2:]}", Inches(0.35),
          Inches(0.55), Inches(1.0), Inches(0.6), size=28, bold=True, color=color)
    txbox(sl, title, Inches(1.4), Inches(0.55), Inches(8.0), Inches(0.65),
          size=28, bold=True, color=WHITE)
    txbox(sl, subtitle, Inches(1.4), Inches(1.18), Inches(8.0), Inches(0.4),
          size=13, color=GRAY, italic=True)
    hline(sl, Inches(1.6), color=color)

    # Tables & Columns
    card(sl, Inches(0.35), Inches(1.75), Inches(3.2), Inches(2.55),
         "SOURCE TABLES",
         [f"• {t}" for t in tables],
         accent=color, title_size=11, body_size=10)

    card(sl, Inches(0.35), Inches(4.45), Inches(3.2), Inches(2.7),
         "KEY COLUMNS",
         [f"• {c}" for c in columns],
         accent=color, title_size=11, body_size=9)

    # KPIs
    card(sl, Inches(3.7), Inches(1.75), Inches(3.2), Inches(2.55),
         "KPIs & METRICS",
         [f"• {k}" for k in kpis],
         accent=BLUE, title_size=11, body_size=10)

    # Business logic
    card(sl, Inches(3.7), Inches(4.45), Inches(3.2), Inches(2.7),
         "BUSINESS LOGIC & CALCULATIONS",
         [f"• {l}" for l in logic],
         accent=ORANGE, title_size=11, body_size=9)

    # Semantic view
    rect(sl, Inches(7.05), Inches(1.75), Inches(5.85), Inches(5.4), fill=MID)
    rect(sl, Inches(7.05), Inches(1.75), Inches(0.04), Inches(5.4), fill=PURPLE)
    txbox(sl, "SEMANTIC VIEW — " + sv_name, Inches(7.2), Inches(1.82),
          Inches(5.6), Inches(0.32), size=11, bold=True, color=WHITE)
    txbox(sl, "Corporate Synonyms & Glossary Terms",
          Inches(7.2), Inches(2.2), Inches(5.6), Inches(0.3),
          size=10, color=GRAY, italic=True)

    col1 = synonyms[:len(synonyms)//2 + 1]
    col2 = synonyms[len(synonyms)//2 + 1:]
    for i, (term, aliases) in enumerate(col1):
        y = Inches(2.6) + i * Inches(0.56)
        txbox(sl, term, Inches(7.2), y, Inches(2.5), Inches(0.3),
              size=10, bold=True, color=color)
        txbox(sl, aliases, Inches(7.2), y + Inches(0.28), Inches(2.7),
              Inches(0.25), size=9, color=LGRAY, italic=True)
    for i, (term, aliases) in enumerate(col2):
        y = Inches(2.6) + i * Inches(0.56)
        txbox(sl, term, Inches(10.0), y, Inches(2.5), Inches(0.3),
              size=10, bold=True, color=color)
        txbox(sl, aliases, Inches(10.0), y + Inches(0.28), Inches(2.7),
              Inches(0.25), size=9, color=LGRAY, italic=True)
    return sl


def slide_semantic_glossary(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "04 — Semantic Layer Glossary")
    slide_title(sl, "Corporate Language — Key Terms Defined",
                "All synonyms registered in Snowflake Semantic Views — aligned to ORLEN Group vocabulary")
    hline(sl, Inches(1.6))

    cols = [
        [
            ("REPORT_DATE", "report date, month, period, date"),
            ("PRODUCT_CODE", "product, product code, rodzaj paliwa"),
            ("REGION", "region, country, area, rynek"),
            ("DEMAND_MT", "demand, zapotrzebowanie, volume demandu"),
            ("SUPPLY_MT", "podaz, produkcja, import, eksport"),
            ("OECD_STOCKS", "inventories, magasyny, stocki OECD"),
            ("VOLUME_KG", "volume sprzedazy, ilosc, kg"),
            ("PLAN_VOLUME", "plan, budget sprzedazy, target"),
            ("EXECUTION_PCT", "realizacja, wykonanie, procent planu"),
            ("SEGMENT", "segment, linia biznesowa, IFRS 15"),
        ],
        [
            ("REVENUE_PLN", "przychod, sprzedaz, revenue, obroty"),
            ("CONTRACT_ASSET", "naleznosc kontraktowa, asset IFRS"),
            ("POSITION_TYPE", "pozycja, naleznosci, zobowiazania, FX"),
            ("FX_DIFF_PLN", "roznica rateowa, FX P&L, rate walutowy"),
            ("NBP_MID_RATE", "rate NBP, rate sredni, fixing"),
            ("COST_CATEGORY", "kategoria costow, typ costu"),
            ("OPEX_PLN", "costs operacyjne, OPEX, wydatki"),
            ("CAPEX_USD", "investment outlays, CAPEX"),
            ("PRODUCTION_MMBOE", "mining, E&P production, barrels"),
            ("RESERVES_MMBOE", "rezerwy, zasoby, zasoby ropy"),
        ],
        [
            ("POWER_OUTPUT_KW", "power turbiney, generacja, produkcja"),
            ("WIND_SPEED_MS", "predkosc wiatru, wiatr, m/s"),
            ("TURBINE_ID", "turbinee, T01-T18, numer turbiney"),
            ("STATUS", "status turbiney, failure, FAULT, OK"),
            ("AVAILABILITY", "dostepnosc, dyspozycyjnosc farmy"),
            ("TOTAL_FARM_POWER", "power farmy, laczna generacja"),
            ("PSE_PRICE", "price energii PSE, price hurtowa"),
            ("TGE_PRICE", "price TGE, price spot, fixing energii"),
            ("FORECAST_KW", "prognoza, forecast Cortex ML, 72h"),
            ("TS_HOUR", "godzina, czas, timestamp godzinowy"),
        ],
    ]

    for ci, col_items in enumerate(cols):
        x = Inches(0.4) + ci * Inches(4.3)
        rect(sl, x, Inches(1.75), Inches(4.1), Inches(5.4), fill=MID)
        hdr_color = [RED, BLUE, GREEN][ci]
        uc_label = ["UC1–UC3 (Market & Sales)", "UC4–UC6 (Finance & E&P)", "UC7 (Wind Farm)"][ci]
        rect(sl, x, Inches(1.75), Inches(4.1), Inches(0.38), fill=hdr_color)
        txbox(sl, uc_label, x + Inches(0.1), Inches(1.78),
              Inches(3.9), Inches(0.32), size=11, bold=True, color=WHITE)
        for i, (col, syns) in enumerate(col_items):
            y = Inches(2.22) + i * Inches(0.48)
            txbox(sl, col, x + Inches(0.1), y, Inches(3.9), Inches(0.26),
                  size=10, bold=True, color=WHITE)
            txbox(sl, syns, x + Inches(0.1), y + Inches(0.24),
                  Inches(3.9), Inches(0.22), size=9, color=GRAY, italic=True)
    return sl


def slide_kpi_inventory(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "05 — KPI & Metrics Inventory")
    slide_title(sl, "All Metrics Defined — Formula, Grain, Owner")
    hline(sl, Inches(1.6))

    headers = ["Metric Name", "Formula / Logic", "Grain", "UC", "Owner"]
    rows = [
        ("Total Demand (MT)", "SUM(demand_mt)", "Monthly", "UC1", "VP Downstream"),
        ("Supply Gap (MT)", "SUM(supply_mt) - SUM(demand_mt)", "Monthly", "UC1", "VP Downstream"),
        ("Execution %", "(actual_volume / plan_volume)*100", "Daily", "UC2", "VP Downstream"),
        ("Volume Deviation", "actual_volume - plan_volume", "Daily", "UC2", "VP Downstream"),
        ("Revenue (PLN)", "SUM(revenue_pln)", "Monthly", "UC3", "VP Finance"),
        ("Contract Asset", "SUM(contract_asset_pln)", "Monthly", "UC3", "VP Finance"),
        ("FX Difference", "SUM(fx_diff_pln)", "Daily", "UC4", "VP Finance"),
        ("NBP Mid Rate", "AVG(nbp_mid_rate)", "Daily", "UC4", "VP Finance"),
        ("Total OPEX", "SUM(opex_pln)", "Monthly", "UC5", "VP Finance"),
        ("Total CAPEX", "SUM(capex_usd)", "Monthly", "UC5", "VP Finance"),
        ("OPEX per BOE", "SUM(opex_pln) / SUM(production_mmboe)*1000", "Monthly", "UC6", "VP Upstream"),
        ("Production (MMBOE)", "SUM(production_mmboe)", "Monthly", "UC6", "VP Upstream"),
        ("Farm Power (kW)", "SUM(power_output_kw)", "15-min/hourly", "UC7", "VP Energy"),
        ("Availability (%)", "COUNT_IF(status='OK') / COUNT(status)*100", "15-min", "UC7", "VP Energy"),
        ("Fault Count", "COUNT_IF(status='FAULT')", "15-min", "UC7", "VP Energy"),
        ("Avg PSE Price", "AVG(pse_price_pln_mwh)", "Hourly", "UC7", "VP Energy"),
        ("Forecast Accuracy", "1 - MAE(forecast_kw, actual_kw)/AVG(actual_kw)", "72h horizon", "UC7", "VP Energy"),
    ]

    col_w = [Inches(2.2), Inches(4.0), Inches(1.2), Inches(0.6), Inches(1.8)]
    two_col_table(sl, headers, rows, Inches(0.4), Inches(1.75),
                  Inches(12.4), Inches(5.5), col_widths=col_w,
                  hdr_color=RED)
    return sl


def slide_agent(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "06 — AI Agent")
    rect(sl, 0, 0, Inches(0.18), H, PURPLE)
    slide_title(sl, "ORLEN_ANALYST — Cortex Agent",
                "Polish-language AI assistant with access to all 7 use-case datesets + knowledge base + web")
    hline(sl, Inches(1.6), color=PURPLE)

    # Architecture
    rect(sl, Inches(0.35), Inches(1.75), Inches(3.5), Inches(5.4), fill=MID)
    rect(sl, Inches(0.35), Inches(1.75), Inches(0.04), Inches(5.4), fill=PURPLE)
    txbox(sl, "AGENT ARCHITECTURE", Inches(0.5), Inches(1.82),
          Inches(3.3), Inches(0.32), size=11, bold=True, color=WHITE)

    arch = [
        ("Model",      "llama3.1-70b (Cortex LLM)"),
        ("DDL",        "CREATE AGENT … FROM SPECIFICATION"),
        ("Interface",  "DATA_AGENT_RUN() SQL function"),
        ("Language",   "Polish (system prompt) + English KB"),
        ("Thread Mgmt","Thread ID + Parent Msg ID tracking"),
        ("Streaming",  "stream: false (SiS compatibility)"),
        ("Auth",       "ORLEN_DEV warehouse via SiS session"),
        ("Deployment", "ORLEN_ENGLISH_DEMO.RFP.ORLEN_ANALYST"),
    ]

    for i, (k, v) in enumerate(arch):
        y = Inches(2.25) + i * Inches(0.55)
        txbox(sl, k + ":", Inches(0.5), y, Inches(1.2), Inches(0.32),
              size=10, color=GRAY)
        txbox(sl, v, Inches(1.7), y, Inches(2.1), Inches(0.32),
              size=10, bold=True, color=WHITE)

    # Tools
    rect(sl, Inches(4.0), Inches(1.75), Inches(4.3), Inches(5.4), fill=MID)
    rect(sl, Inches(4.0), Inches(1.75), Inches(0.04), Inches(5.4), fill=BLUE)
    txbox(sl, "TOOLS & DATA SOURCES", Inches(4.15), Inches(1.82),
          Inches(4.1), Inches(0.32), size=11, bold=True, color=WHITE)

    tools = [
        (BLUE,   "cortex_analyst_text_to_sql",
                 "UC2_ANALYST → SV_UC2_WHOLESALE",
                 "Refinery daily wholesale volumes"),
        (BLUE,   "cortex_analyst_text_to_sql",
                 "UC3_ANALYST → SV_UC3_REVENUE",
                 "IFRS 15 revenue segmentation"),
        (BLUE,   "cortex_analyst_text_to_sql",
                 "UC4_ANALYST → SV_UC4_FX",
                 "Daily FX differences + NBP rates"),
        (BLUE,   "cortex_analyst_text_to_sql",
                 "UC5_ANALYST → SV_UC5_COSTS",
                 "Multi-ERP OPEX/CAPEX consolidation"),
        (BLUE,   "cortex_analyst_text_to_sql",
                 "UC6_ANALYST → SV_UC6_UPSTREAM",
                 "E&P production, reserves, financials"),
        (BLUE,   "cortex_analyst_text_to_sql",
                 "UC7_ANALYST → SV_UC7_WIND",
                 "Wind farm sensor + market date"),
        (GREEN,  "cortex_search",
                 "ORLEN_KB_SEARCH",
                 "22-doc knowledge base (RAG)"),
        (ORANGE, "web_search",
                 "Tavily Web Search",
                 "Live energy market intelligence"),
    ]

    for i, (c, tool_type, name, desc) in enumerate(tools):
        y = Inches(2.22) + i * Inches(0.6)
        rect(sl, Inches(4.15), y, Inches(0.04), Inches(0.5), fill=c)
        txbox(sl, name, Inches(4.28), y, Inches(3.8), Inches(0.26),
              size=10, bold=True, color=WHITE)
        txbox(sl, desc, Inches(4.28), y + Inches(0.27), Inches(3.8),
              Inches(0.22), size=9, color=GRAY, italic=True)

    # Knowledge base + sample Qs
    rect(sl, Inches(8.5), Inches(1.75), Inches(4.45), Inches(2.5), fill=MID)
    rect(sl, Inches(8.5), Inches(1.75), Inches(0.04), Inches(2.5), fill=GREEN)
    txbox(sl, "KNOWLEDGE BASE — 22 DOCUMENTS", Inches(8.65), Inches(1.82),
          Inches(4.2), Inches(0.32), size=11, bold=True, color=WHITE)

    kb_items = [
        "UC1–UC8 use-case documentation",
        "IEA MODS methodology + date dictionary",
        "IFRS 15 / MSSF 15 compliance guide",
        "PSE/TGE market mechanics",
        "ORLEN Group corporate overview",
        "Snowflake Cortex AI capabilities",
        "AVEVA PI date model",
        "IMGW weather API reference",
    ]
    for i, item in enumerate(kb_items):
        y = Inches(2.2) + i * Inches(0.33)
        txbox(sl, "• " + item, Inches(8.65), y, Inches(4.2),
              Inches(0.3), size=9, color=LGRAY)

    rect(sl, Inches(8.5), Inches(4.4), Inches(4.45), Inches(2.75), fill=MID)
    rect(sl, Inches(8.5), Inches(4.4), Inches(0.04), Inches(2.75), fill=ORANGE)
    txbox(sl, "SAMPLE QUESTIONS AGENT CAN ANSWER", Inches(8.65), Inches(4.47),
          Inches(4.2), Inches(0.32), size=11, bold=True, color=WHITE)

    sample_qs = [
        '"Jaki jest prognozowany volume sprzedazy na Q3?"',
        '"Pokaz mi 5 klientow z najwyzszymi roznicami rateowymi"',
        '"Ile wynosi laczna power farmy wiatrowej dzisiaj?"',
        '"Porownaj costs OPEX Q1 2024 vs Q1 2025 per company"',
        '"Jakie sa aktualne rezerwy Upstream w MMBOE?"',
        '"Ile wynosi execution rate dla paliw lotniczych?"',
        '"Explain IFRS 15 contract assets in our date"',
    ]
    for i, q in enumerate(sample_qs):
        y = Inches(4.9) + i * Inches(0.31)
        txbox(sl, q, Inches(8.65), y, Inches(4.2),
              Inches(0.28), size=9, color=LGRAY, italic=True)
    return sl


def slide_finops(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "07 — FinOps & Cost Intelligence")
    slide_title(sl, "Snowflake FinOps App — Chargeback & Notifyback",
                "Track every credit, token, and user — attribute costs to COST_CENTER_TAG")
    hline(sl, Inches(1.6))

    panels = [
        (GREEN, "WAREHOUSE CREDITS", [
            "ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY",
            "Credits per warehouse per hour",
            "Filter by COST_CENTER_TAG value",
            "ORLEN_DEV: UC apps + ingestion",
            "Compute Large (FinOps app)",
            "Trend: daily / weekly / monthly",
            "Alert threshold: configurable",
        ]),
        (BLUE, "TOKEN USAGE (AI)", [
            "SNOWFLAKE.ACCOUNT_USAGE.CORTEX_TOKEN_USAGE",
            "Tokens by model (llama3.1-70b, etc.)",
            "Tokens by user + session",
            "Cortex Agent vs Cortex Analyst",
            "Cortex Search: documents indexed",
            "AI_CLASSIFY batch cost tracking",
            "Cost per 1M tokens: model-specific",
        ]),
        (ORANGE, "USER COST TRACKING", [
            "QUERY_HISTORY joined to USER",
            "Credits consumed per user",
            "Most expensive queries (by cost)",
            "Longest running queries",
            "Bytes scanned per user",
            "Partition pruning efficiency",
            "Top 10 spenders leaderboard",
        ]),
        (RED, "CHARGEBACK / NOTIFYBACK", [
            "Allocate costs to COST_CENTER_TAG",
            "DOWNSTREAM / UPSTREAM / FINANCE",
            "ENERGY / CORPORATE cost buckets",
            "Auto-email notifyback on threshold",
            "Budget caps per cost center",
            "Monthly PDF report generation",
            "Exportable CSV for finance team",
        ]),
    ]

    pw = Inches(3.0)
    gap = Inches(0.18)
    for i, (color, title, items) in enumerate(panels):
        x = Inches(0.35) + i * (pw + gap)
        rect(sl, x, Inches(1.75), pw, Inches(5.4), fill=MID)
        rect(sl, x, Inches(1.75), pw, Inches(0.38), fill=color)
        txbox(sl, title, x + Inches(0.1), Inches(1.78),
              pw - Inches(0.2), Inches(0.32), size=11, bold=True, color=WHITE)
        for j, item in enumerate(items):
            y = Inches(2.25) + j * Inches(0.68)
            rect(sl, x + Inches(0.1), y + Inches(0.1),
                 Inches(0.05), Inches(0.38), fill=color)
            txbox(sl, item, x + Inches(0.22), y,
                  pw - Inches(0.32), Inches(0.62), size=9, color=LGRAY)
    return sl


def slide_performance(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "08 — Performance Optimisation")
    slide_title(sl, "Clustering & Search Optimization",
                "Applied based on app WHERE-clause patterns and column cardinality analysis")
    hline(sl, Inches(1.6))

    # Clustering
    rect(sl, Inches(0.35), Inches(1.75), Inches(6.0), Inches(5.4), fill=MID)
    rect(sl, Inches(0.35), Inches(1.75), Inches(0.04), Inches(5.4), fill=ORANGE)
    txbox(sl, "CLUSTER BY — Applied Tables", Inches(0.5), Inches(1.82),
          Inches(5.8), Inches(0.32), size=12, bold=True, color=WHITE)

    clustering = [
        ("UC1_MODS",        "REPORT_DATE, PRODUCT_CODE, REGION",
         "Month-range filters; product/region slices"),
        ("UC2_WHOLESALE",   "SALE_DATE, CUSTOMER_ID, PRODUCT_CODE",
         "Daily execution — always filtered by date + product"),
        ("UC3_REVENUE",     "REPORT_DATE, SEGMENT, ENTITY_ID",
         "IFRS 15 segment reporting by period + entity"),
        ("UC4_FX",          "TRADE_DATE, CURRENCY_PAIR, POSITION_TYPE",
         "Daily FX scan — always by date + currency"),
        ("UC5_COSTS",       "COST_DATE, ENTITY_ID, COST_CATEGORY",
         "Multi-ERP cost consolidation — entity + period"),
        ("UC6_UPSTREAM",    "REPORT_DATE, ASSET_NAME, BUSINESS_LINE",
         "E&P asset reporting — always filtered by period + asset"),
        ("UC7_WIND_SENSOR", "TS, TURBINE_ID",
         "High-freq 15-min date; time + turbinee always filtered"),
        ("UC7_WEATHER",     "TS",
         "Hourly join key in all wind farm queries"),
        ("UC7_MARKET",      "TS",
         "Hourly PSE/TGE price lookups"),
    ]

    headers_c = ["Table", "CLUSTER BY Keys", "Rationale"]
    col_w_c = [Inches(1.6), Inches(2.2), Inches(2.1)]
    two_col_table(sl, headers_c, clustering,
                  Inches(0.5), Inches(2.2),
                  Inches(5.8), Inches(4.8),
                  col_widths=col_w_c, hdr_color=ORANGE)

    # Search Optimization
    rect(sl, Inches(6.55), Inches(1.75), Inches(6.4), Inches(5.4), fill=MID)
    rect(sl, Inches(6.55), Inches(1.75), Inches(0.04), Inches(5.4), fill=BLUE)
    txbox(sl, "SEARCH OPTIMIZATION — Needle-in-Haystack Columns",
          Inches(6.7), Inches(1.82), Inches(6.2), Inches(0.32),
          size=12, bold=True, color=WHITE)

    so_items = [
        ("UC2_WHOLESALE",   "CUSTOMER_ID",
         "Point lookups by individual customer in 7yr dateset"),
        ("UC2_WHOLESALE",   "INVOICE_NUMBER",
         "Exact invoice retrieval for dispute resolution"),
        ("UC3_REVENUE",     "CONTRACT_ID",
         "IFRS 15 per-contract asset/liability lookup"),
        ("UC4_FX",          "TRANSACTION_REF",
         "Individual FX transaction reconciliation"),
        ("UC4_FX",          "CLIENT_ID",
         "Per-client FX exposure queries"),
        ("UC5_COSTS",       "PO_NUMBER",
         "Purchase order lookup in multi-ERP dateset"),
        ("UC5_COSTS",       "COST_CENTER_CODE",
         "Exact cost center filter in 4-ERP dateset"),
        ("UC6_UPSTREAM",    "WELL_ID",
         "Individual well production lookup"),
        ("UC6_UPSTREAM",    "ASSET_NAME",
         "Asset-level filter in reserves dateset"),
        ("UC7_WIND_SENSOR", "TURBINE_ID",
         "Per-turbinee fault history retrieval"),
    ]

    headers_s = ["Table", "Column", "Rationale"]
    col_w_s = [Inches(1.6), Inches(1.5), Inches(3.2)]
    two_col_table(sl, headers_s, so_items,
                  Inches(6.7), Inches(2.2),
                  Inches(6.1), Inches(4.8),
                  col_widths=col_w_s, hdr_color=BLUE)
    return sl


def slide_lineage(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "03 — Date Lineage")
    slide_title(sl, "End-to-End Lineage — Source to App",
                "Every date object and its upstream origin")
    hline(sl, Inches(1.6))

    headers = ["Source System", "Raw Table", "Semantic View", "App", "AI Service"]
    rows = [
        ("IEA MODS API",         "UC1_MODS",        "SV_UC1_MODS",        "UC1_MODS",       "Cortex Analyst"),
        ("SAP PL/CZ/DE + Oracle","UC2_WHOLESALE",   "SV_UC2_WHOLESALE",   "UC2_WHOLESALE",  "Cortex Analyst"),
        ("SAP Finance / Oracle", "UC3_REVENUE",     "SV_UC3_REVENUE",     "UC3_REVENUE",    "Cortex Analyst"),
        ("Treasury / NBP API",   "UC4_FX",          "SV_UC4_FX",          "UC4_FX",         "Cortex Analyst"),
        ("SAP PL + CZ/DE + EBS", "UC5_COSTS",       "SV_UC5_COSTS",       "UC5_COSTS",      "Cortex Analyst"),
        ("E&P Systems / SAP",    "UC6_UPSTREAM",    "SV_UC6_UPSTREAM",    "UC6_UPSTREAM",   "Cortex Analyst"),
        ("AVEVA PI (15-min)",    "UC7_WIND_SENSOR", "SV_UC7_WIND",        "UC7_WIND_FARM",  "Cortex ML Forecast"),
        ("IMGW Meteo API",       "UC7_WEATHER",     "SV_UC7_WIND (join)", "UC7_WIND_FARM",  "Cortex Analyst"),
        ("PSE / TGE Market",     "UC7_MARKET",      "SV_UC7_WIND (join)", "UC7_WIND_FARM",  "Cortex Analyst"),
        ("Web + RFP docs",       "RFP_KNOWLEDGE_BASE", "ORLEN_KB_SEARCH", "UC0_ORLEN_AGENT","Cortex Search + Agent"),
        ("All tables",           "COLUMN_CLASSIFICATIONS", "—",           "—",              "AI_CLASSIFY"),
    ]

    col_w = [Inches(2.0), Inches(2.0), Inches(2.3), Inches(2.1), Inches(2.0)]
    two_col_table(sl, headers, rows, Inches(0.4), Inches(1.75),
                  Inches(12.4), Inches(5.5), col_widths=col_w,
                  hdr_color=RED)
    return sl


def slide_appendix(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    section_title(sl, "09 — Appendix")
    slide_title(sl, "Object Inventory — Full Catalog")
    hline(sl, Inches(1.6))

    headers = ["Object Type", "Name", "Schema", "Purpose"]
    rows = [
        ("TABLE",          "UC1_MODS",              "RFP", "IEA MODS monthly oil date"),
        ("TABLE",          "UC2_WHOLESALE",          "RFP", "Daily refinery wholesale sales"),
        ("TABLE",          "UC3_REVENUE",            "RFP", "IFRS 15 revenue by segment"),
        ("TABLE",          "UC4_FX",                 "RFP", "Daily FX differences + NBP rates"),
        ("TABLE",          "UC5_COSTS",              "RFP", "Multi-ERP OPEX/CAPEX"),
        ("TABLE",          "UC6_UPSTREAM",           "RFP", "E&P production, reserves, financials"),
        ("TABLE",          "UC7_WIND_SENSOR",        "RFP", "Turbinee 15-min sensor readings"),
        ("TABLE",          "UC7_WEATHER",            "RFP", "Hourly meteorological date"),
        ("TABLE",          "UC7_MARKET",             "RFP", "Hourly PSE/TGE energy prices"),
        ("TABLE",          "RFP_KNOWLEDGE_BASE",     "RFP", "22-doc AI knowledge base"),
        ("TABLE",          "COLUMN_CLASSIFICATIONS", "RFP", "AI_CLASSIFY results — 84 rows"),
        ("SEMANTIC VIEW",  "SV_UC1_MODS",            "RFP", "Cortex Analyst text-to-SQL"),
        ("SEMANTIC VIEW",  "SV_UC2_WHOLESALE",       "RFP", "Cortex Analyst text-to-SQL"),
        ("SEMANTIC VIEW",  "SV_UC3_REVENUE",         "RFP", "Cortex Analyst text-to-SQL"),
        ("SEMANTIC VIEW",  "SV_UC4_FX",              "RFP", "Cortex Analyst text-to-SQL"),
        ("SEMANTIC VIEW",  "SV_UC5_COSTS",           "RFP", "Cortex Analyst text-to-SQL"),
        ("SEMANTIC VIEW",  "SV_UC6_UPSTREAM",        "RFP", "Cortex Analyst text-to-SQL"),
        ("SEMANTIC VIEW",  "SV_UC7_WIND",            "RFP", "3-table wind + weather + market"),
        ("SEARCH SERVICE", "ORLEN_KB_SEARCH",        "RFP", "Cortex Search over KB (1-day lag)"),
        ("AGENT",          "ORLEN_ANALYST",          "RFP", "7 Analyst tools + KB + web search"),
        ("TAG",            "UC_TAG",                 "RFP", "Use-case governance tag"),
        ("TAG",            "COST_CENTER_TAG",        "RFP", "Business unit chargeback tag"),
        ("STREAMLIT",      "LANDING",                "RFP", "Hub — all 10 apps"),
        ("STREAMLIT",      "UC0_ORLEN_AGENT",        "RFP", "Polish AI chat assistant"),
        ("STREAMLIT",      "UC1_MODS – UC8_RETAIL_HLD","RFP", "8 use-case analytics apps"),
    ]

    col_w = [Inches(1.5), Inches(2.4), Inches(0.7), Inches(4.5)]
    two_col_table(sl, headers, rows, Inches(0.4), Inches(1.75),
                  Inches(12.4), Inches(5.5), col_widths=col_w,
                  hdr_color=DKGRAY)
    return sl


def slide_closing(prs):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, DARK)
    rect(sl, 0, 0, Inches(0.18), H, RED)

    txbox(sl, "ORLEN GROUP DATA PLATFORM",
          Inches(0.5), Inches(1.8), W, Inches(0.6),
          size=15, bold=True, color=GRAY)
    txbox(sl, "Built on Snowflake",
          Inches(0.5), Inches(2.4), W, Inches(0.9),
          size=48, bold=True, color=WHITE)
    txbox(sl, "Cortex AI  ·  Semantic Views  ·  Streamlit  ·  Cortex Agent",
          Inches(0.5), Inches(3.35), W - Inches(1), Inches(0.5),
          size=18, color=RED)

    summary = [
        ("9 tables",         "UC1–UC7 date + KB + classifications"),
        ("7 semantic views", "SV_UC1 through SV_UC7 — Cortex Analyst ready"),
        ("84 columns",       "Bilingual PL+EN comments + AI categories"),
        ("22 KB documents",  "Indexed by Cortex Search"),
        ("10 SiS apps",      "UC0–UC8 + Landing Hub"),
        ("1 AI agent",       "ORLEN_ANALYST — 8 tools, Polish language"),
    ]
    for i, (k, v) in enumerate(summary):
        col_i = i % 2
        row_i = i // 2
        x = Inches(0.5) + col_i * Inches(5.5)
        y = Inches(4.1) + row_i * Inches(0.65)
        txbox(sl, k, x, y, Inches(1.5), Inches(0.4),
              size=16, bold=True, color=RED)
        txbox(sl, v, x + Inches(1.6), y, Inches(3.8), Inches(0.4),
              size=13, color=LGRAY)

    txbox(sl, "ORLEN Date Platform RFP Demo  ·  Snowflake  ·  April 2026",
          Inches(0.5), Inches(7.05), W - Inches(1), Inches(0.35),
          size=10, color=GRAY, align=PP_ALIGN.CENTER)
    return sl


# ═══════════════════════════════════════════════════════════════════════════════
# UC DETAIL DATA
# ═══════════════════════════════════════════════════════════════════════════════

UC_DETAILS = [
    dict(
        uc_id="UC1", title="MODS Report", color=RED,
        subtitle="Monthly Oil Date Service — IEA Global Supply/Demand Trends",
        tables=["UC1_MODS", "Columns: 9", "Grain: Monthly", "Source: IEA MODS API"],
        columns=["REPORT_DATE — Report date (monthly)",
                 "PRODUCT_CODE — Product code naftowego",
                 "REGION — Region geograficzny",
                 "DEMAND_MT — Demand (million tonnes)",
                 "SUPPLY_MT — Podaz (million tonnes)",
                 "OECD_STOCKS — Inventories OECD (days cover)"],
        kpis=["SUM(demand_mt) — Total Demand",
              "SUM(supply_mt) — Total Supply",
              "supply_mt - demand_mt — Supply Gap",
              "OECD stock days trend",
              "YoY demand growth %",
              "Regional demand share %"],
        logic=["Monthly grain — no intra-month date",
               "OECD stocks in days of forward cover",
               "Supply gap = positive means surplus",
               "Products: crude, gasoline, diesel, jet",
               "Region hierarchy: Global > OECD > Country",
               "IEA preliminary vs final revisions"],
        sv_name="SV_UC1_MODS",
        synonyms=[
            ("DEMAND_MT", "demand, zapotrzebowanie, volume demandu"),
            ("SUPPLY_MT", "podaz, produkcja, import, eksport"),
            ("OECD_STOCKS", "inventories, magasyny, stocki, dni pokrycia"),
            ("PRODUCT_CODE", "product, rodzaj paliwa, kod"),
            ("REPORT_DATE", "date, month, period, kwartal"),
            ("REGION", "region, country, geographic area"),
        ]
    ),
    dict(
        uc_id="UC2", title="Wholesale Volume", color=RED,
        subtitle="Refinery Sales Execution vs Plan — Daily Grain — 2019-2025",
        tables=["UC2_WHOLESALE", "Columns: 11", "Grain: Daily", "Source: SAP PL + Oracle EBS"],
        columns=["SALE_DATE — Date sprzedazy",
                 "CUSTOMER_ID — Identyfikator klienta",
                 "PRODUCT_CODE — Product code",
                 "ACTUAL_VOLUME_KG — Volume rzeczywisty",
                 "PLAN_VOLUME_KG — Volume planowy",
                 "INVOICE_NUMBER — Numer faktury"],
        kpis=["SUM(actual_volume_kg) — Actual Sales",
              "SUM(plan_volume_kg) — Plan Volume",
              "(actual/plan)*100 — Execution %",
              "actual - plan — Volume Deviation",
              "COUNT(DISTINCT customer_id) — Active Customers",
              "Revenue per kg — Unit Price"],
        logic=["Execution % = actual/plan * 100",
               "Negative deviation = underperformance",
               "Daily grain; 7-year history (2019-2025)",
               "Products: fuels, lubricants, petrochems",
               "Multi-customer: B2B + distributor",
               "CSV export for ops review"],
        sv_name="SV_UC2_WHOLESALE",
        synonyms=[
            ("ACTUAL_VOLUME_KG", "sprzedaz rzeczywista, wykonanie, volume"),
            ("PLAN_VOLUME_KG", "plan sprzedazy, budzet, target"),
            ("EXECUTION_PCT", "realizacja planu, wykonanie %, procent"),
            ("CUSTOMER_ID", "klient, odbiorca, kontrahent"),
            ("SALE_DATE", "date sprzedazy, day, transakcja"),
            ("DEVIATION", "deviation, delta, roznica vs plan"),
        ]
    ),
    dict(
        uc_id="UC3", title="Revenue Segmentation", color=RED,
        subtitle="IFRS 15 / MSSF 15 Compliance — Contract Assets & Liabilities",
        tables=["UC3_REVENUE", "Columns: 10", "Grain: Monthly", "Source: SAP Finance"],
        columns=["REPORT_DATE — Period sprawozdawczy",
                 "ENTITY_ID - ORLEN Group company",
                 "SEGMENT — Segment biznesowy",
                 "REVENUE_PLN — Przychod ze sprzedazy",
                 "CONTRACT_ASSET_PLN — Naleznosc kontraktowa",
                 "CONTRACT_ID — Identyfikator umowy"],
        kpis=["SUM(revenue_pln) — Segment Revenue",
              "SUM(contract_asset_pln) — Contract Assets",
              "Revenue by entity (6 ORLEN entities)",
              "YoY revenue growth by segment",
              "Contract asset / revenue ratio",
              "IFRS 15 compliance score"],
        logic=["IFRS 15 5-step model applied",
               "Performance obligation recognition",
               "Contract asset = accrued not yet billed",
               "Segments: Downstream, Upstream, Energy",
               "6-entity group consolidation",
               "Monthly close cycle"],
        sv_name="SV_UC3_REVENUE",
        synonyms=[
            ("REVENUE_PLN", "przychod, sprzedaz, revenue, obroty"),
            ("SEGMENT", "segment, linia biznesowa, IFRS segment"),
            ("CONTRACT_ASSET_PLN", "naleznosc kontraktowa, asset IFRS"),
            ("ENTITY_ID", "company, unit, ORLEN Group entity"),
            ("REPORT_DATE", "period, month sprawozdawczy"),
            ("CONTRACT_ID", "umowa, kontrakt, agreement"),
        ]
    ),
    dict(
        uc_id="UC4", title="FX Differences", color=RED,
        subtitle="Daily Treasury Risk — FX P&L per Client and Currency",
        tables=["UC4_FX", "Columns: 10", "Grain: Daily", "Source: Treasury / NBP API"],
        columns=["TRADE_DATE — Date transakcji",
                 "CURRENCY_PAIR — Para walutowa (USD/PLN etc.)",
                 "CLIENT_ID — Klient / kontrahent",
                 "POSITION_TYPE — Naleznosci / Zobowiazania",
                 "FX_DIFF_PLN — Roznica rateowa PLN",
                 "NBP_MID_RATE — Rate sredni NBP"],
        kpis=["SUM(fx_diff_pln) — Net FX P&L",
              "AVG(nbp_mid_rate) — Average NBP Rate",
              "FX exposure by currency pair",
              "FX diff by position type",
              "Unrealised vs realised FX gains",
              "Top 5 clients by FX exposure"],
        logic=["Calculates FX diff = (closing - opening) * nominal",
               "NBP mid-rate from official fixing",
               "Position types: receivables / payables",
               "Multi-currency: USD, EUR, CZK, HUF",
               "Daily grain for treasury reporting",
               "Mark-to-market valuation"],
        sv_name="SV_UC4_FX",
        synonyms=[
            ("FX_DIFF_PLN", "roznica rateowa, FX gain/loss, rate"),
            ("CURRENCY_PAIR", "para walutowa, currency, currency"),
            ("NBP_MID_RATE", "rate NBP, rate sredni, fixing NBP"),
            ("POSITION_TYPE", "pozycja, naleznosci, zobowiazania"),
            ("CLIENT_ID", "klient, kontrahent, eksporter"),
            ("TRADE_DATE", "date transakcji, day, fixing date"),
        ]
    ),
    dict(
        uc_id="UC5", title="Cost Report", color=RED,
        subtitle="Project Skylane — Multi-ERP OPEX/CAPEX Consolidation",
        tables=["UC5_COSTS", "Columns: 11", "Grain: Monthly", "Sources: SAP PL/CZ/DE + Oracle EBS"],
        columns=["COST_DATE — Period costowy",
                 "ENTITY_ID - Company (4 ERP sources)",
                 "COST_CATEGORY — Kategoria costu",
                 "OPEX_PLN — Costs operacyjne PLN",
                 "CAPEX_USD - USD capital expenditure",
                 "PO_NUMBER — Numer zamowienia purchaseu"],
        kpis=["SUM(opex_pln) — Total OPEX",
              "SUM(capex_usd) — Total CAPEX",
              "OPEX by category (legal, marketing, IT)",
              "CAPEX by entity and project",
              "Budget vs actual by cost center",
              "YoY cost growth by category"],
        logic=["4 ERP sources: SAP PL, SAP CZ/DE, Oracle EBS",
               "Currency normalization to PLN + USD",
               "Categories: consulting, legal, marketing,",
               "  sponsoring, PR (Skylane scope)",
               "Entity consolidation to ORLEN Group",
               "Monthly accounting close cycle"],
        sv_name="SV_UC5_COSTS",
        synonyms=[
            ("OPEX_PLN", "costs operacyjne, OPEX, wydatki, costs"),
            ("CAPEX_USD", "expenditures, CAPEX, investments, capex"),
            ("COST_CATEGORY", "kategoria, rodzaj costu, typ wydatku"),
            ("ENTITY_ID", "company, unit, ERP source"),
            ("COST_DATE", "period, month, date ksiegowania"),
            ("PO_NUMBER", "zamowienie, PO, purchase order"),
        ]
    ),
    dict(
        uc_id="UC6", title="Upstream Operational", color=RED,
        subtitle="E&P Multi-Currency Financials — Production, Reserves, CAPEX/OPEX",
        tables=["UC6_UPSTREAM", "Columns: 13", "Grain: Monthly", "Source: E&P / SAP"],
        columns=["REPORT_DATE — Period reportowania",
                 "ASSET_NAME — Nazwa aktywa E&P",
                 "PRODUCTION_MMBOE — Wydobycie (MMBOE)",
                 "RESERVES_MMBOE — Rezerwy udokumentowane",
                 "CAPEX_USD - E&P capital expenditures",
                 "BUSINESS_LINE — Linia biznesowa E&P"],
        kpis=["SUM(production_mmboe) — Total Production",
              "SUM(reserves_mmboe) — Proven Reserves",
              "SUM(capex_usd) — E&P CAPEX",
              "OPEX per BOE (USD/BOE)",
              "Reserve replacement ratio",
              "Production by asset + country"],
        logic=["Multi-currency: USD / PLN / local FC",
               "Currency toggle in app (user selection)",
               "Business lines: Norway, Canada, Pakistan",
               "MMBOE = million barrels of oil equivalent",
               "Reserves: 1P proven + 2P probable",
               "OPEX/BOE = key E&P efficiency metric"],
        sv_name="SV_UC6_UPSTREAM",
        synonyms=[
            ("PRODUCTION_MMBOE", "mining, E&P production, barrels, BOE"),
            ("RESERVES_MMBOE", "rezerwy, zasoby, rezerwy udokumentowane"),
            ("CAPEX_USD", "E&P expenditures, mining investments"),
            ("ASSET_NAME", "asset, deposit, oil field, project"),
            ("BUSINESS_LINE", "linia biznesowa, country, segment E&P"),
            ("OPEX_PER_BOE", "cost wydobycia, OPEX/BOE, lifting cost"),
        ]
    ),
    dict(
        uc_id="UC7", title="Wind Farm Forecasting", color=BLUE,
        subtitle="18-Turbinee Kobylnica — Cortex ML + PSE/TGE Market Intelligence",
        tables=["UC7_WIND_SENSOR (15-min, 18 turbinees)",
                "UC7_WEATHER (hourly, IMGW Kobylnica)",
                "UC7_MARKET (hourly, PSE/TGE)"],
        columns=["TS — Timestamp (15-min / hourly)",
                 "TURBINE_ID — T01 through T18",
                 "POWER_OUTPUT_KW — Power turbiney (kW)",
                 "WIND_SPEED_MS — Predkosc wiatru (m/s)",
                 "PSE_PRICE_PLN_MWH — Price energii PSE",
                 "TS_HOUR — Godzinowy klucz joinowy"],
        kpis=["SUM(power_output_kw) — Farm Power",
              "(COUNT_IF status=OK)/COUNT*100 — Availability %",
              "COUNT_IF(status=FAULT) — Fault Count",
              "AVG(pse_price_pln_mwh) — Avg PSE Price",
              "Cortex ML 72h hourly forecast",
              "Cortex ML 10-day daily forecast"],
        logic=["3-table join via TS_HOUR column",
               "TS_HOUR = DATE_TRUNC('HOUR', TS) materialised",
               "Relationships: sensor→weather, sensor→market",
               "Cortex ML Forecast trained on power_output_kw",
               "Market price used for revenue estimation",
               "Availability = uptime / total time * 100"],
        sv_name="SV_UC7_WIND",
        synonyms=[
            ("POWER_OUTPUT_KW", "power turbiney, generacja, produkcja wiatrakow"),
            ("WIND_SPEED_MS", "predkosc wiatru, wiatr, m/s, anemometr"),
            ("TURBINE_ID", "turbinee, numer turbiney, T01-T18"),
            ("STATUS", "status turbiney, failure, FAULT, OK, WARNING"),
            ("PSE_PRICE_PLN_MWH", "price energii PSE, price hurtowa, rynek"),
            ("AVAILABILITY", "dostepnosc, dyspozycyjnosc, uptime farmy"),
        ]
    ),
]


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    prs = new_prs()

    slide_cover(prs)
    slide_toc(prs)
    slide_architecture(prs)
    slide_governance(prs)
    slide_lineage(prs)
    slide_uc_overview(prs)

    for uc in UC_DETAILS:
        slide_uc_detail(
            prs,
            uc_id=uc["uc_id"],
            title=uc["title"],
            subtitle=uc["subtitle"],
            color=uc["color"],
            tables=uc["tables"],
            columns=uc["columns"],
            kpis=uc["kpis"],
            logic=uc["logic"],
            sv_name=uc["sv_name"],
            synonyms=uc["synonyms"],
        )

    slide_semantic_glossary(prs)
    slide_kpi_inventory(prs)
    slide_agent(prs)
    slide_finops(prs)
    slide_performance(prs)
    slide_appendix(prs)
    slide_closing(prs)

    out = "/tmp/orlenrfp/ORLEN_CFO_Documentation.pptx"
    prs.save(out)
    print(f"Saved: {out}")
    print(f"Slides: {len(prs.slides)}")


if __name__ == "__main__":
    main()
