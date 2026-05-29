"""UC3 - Segmentation of ORLEN Group revenues (IFRS 10+15 / IFRS 10+15)
Group consolidation: revenue recognition by legal entity and segment
with the elimination of intra-group transactions (IFRS 10).
Stakeholder: Vice President for Finance (IFRS 10+15 compliance, investor relations).

Changelog:
  2026-04-14 Expanded from single-entity (ORLEN Paliwa SA) to full GK ORLEN group consolidation.
              Added legal entity filter, consolidation toggle (IFRS 10), and IC elimination section."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, page_header, metric_row, section, info_tip, sidebar_manual

st.set_page_config(page_title="UC3 — Przychody GK ORLEN", page_icon="O", layout="wide")
apply_theme()

def fmt_pln(val, signed=False):
    """Format PLN value consistently: mld for >= 1 mld, M otherwise."""
    prefix = "+" if signed and val > 0 else ""
    av = abs(val)
    if av >= 1e9:
        return f"{prefix}{val/1e9:.2f} mld"
    if av >= 1e6:
        return f"{prefix}{val/1e6:.1f}M"
    if av >= 1e3:
        return f"{prefix}{val/1e3:.0f}K"
    return f"{prefix}{val:.0f}"

session = get_active_session()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Przychody GK ORLEN")
    st.caption("IFRS 10+15 · Konsolidacja grupowa")
    st.markdown("---")

    # Consolidation mode
    consol_mode = st.radio(
        "Widok konsolidacji",
        ["Skonsolidowany", "Individual companies", "IC eliminations"],
        help="Consolidated = sum of all entities with intra-group eliminations (IFRS 10)"
    )

    # Entity filter (only shown for entity-level view)
    if consol_mode == "Individual companies":
        entities = session.sql(
            "SELECT DISTINCT LEGAL_ENTITY FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT "
            "WHERE IS_ELIMINATION = FALSE ORDER BY 1"
        ).to_pandas()["LEGAL_ENTITY"].tolist()
        sel_entities = st.multiselect("Podmiot prawny", entities, default=entities)
    else:
        sel_entities = None

    st.markdown("---")

    segments = session.sql(
        "SELECT DISTINCT SEGMENT FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT ORDER BY 1"
    ).to_pandas()["SEGMENT"].tolist()
    sel_segments = st.multiselect("Segment", segments, default=segments)

    ob_types = session.sql(
        "SELECT DISTINCT OBLIGATION_TYPE FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT ORDER BY 1"
    ).to_pandas()["OBLIGATION_TYPE"].tolist()
    sel_ob = st.multiselect("Performance obligation", ob_types, default=ob_types)

    dates = session.sql(
        "SELECT MIN(PERIOD) mn, MAX(PERIOD) mx FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT"
    ).to_pandas()
    d_min = pd.to_datetime(dates["MN"][0]).date()
    d_max = pd.to_datetime(dates["MX"][0]).date()
    sel_dates = st.date_input("Period range", value=(d_min, d_max),
                              min_value=d_min, max_value=d_max)

    agg_mode = st.radio("Agregacja", ["Monthly", "Quarternie"])
    st.markdown("---")
    st.caption("Source: SAP FI FAGLFLEXA → Dynamic Table · IFRS 10+15")
    st.caption("Refresh: every 1h (Dynamic Table TARGET_LAG)")

    sidebar_manual([
        {"heading": "Target dashboardu",
         "body": "<p>Monitoring the sales value of the <b>ORLEN Group</b> by entities and segments"
                 "for compliance with <b>IFRS 10+15 / IFRS 10+15</b>."
                 "Supports the quality of stock exchange reporting of the ORLEN Group with IC eliminations.</p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Total revenue</b> — total revenues (consolidated or per entity)</li>"
                 "<li><b>IC eliminations</b> — intercompany transactions to be eliminated</li>"
                 "<li><b>Net position</b> — aktywa minus liabilities kontraktówe</li>"
                 "<li><b>Deferred revenues</b> — liabilities for future performance</li>"
                 "</ul>"},
        {"heading": "How to read charts",
         "body": "<ul>"
                 "<li><b>Revenue trend</b> — evolution by segment or entity</li>"
                 "<li><b>Consolidation structure</b> — entity share in group revenues</li>"
                 "<li><b>Eliminations</b> — IC transaction impact on consolidated result</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>widok konsolidacji</b>, <b>podmiot</b>, <b>segment</b> i <b>zakres dat</b>.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Identification of entities with declining share in group revenues</li>"
                 "<li>Verification of IC eliminations (IFRS 10) and IFRS 15 compliance</li>"
                 "<li>Input do skonsolidowanego sprawozdania finansowego (GPW)</li>"
                 "</ul>"},
    ])

# ── Load Date ─────────────────────────────────────────────────────────────────
sf     = "', '".join(sel_segments) if sel_segments else "''"
of     = "', '".join(sel_ob) if sel_ob else "''"
d_from = sel_dates[0] if isinstance(sel_dates, (tuple, list)) and len(sel_dates) == 2 else d_min
d_to   = sel_dates[1] if isinstance(sel_dates, (tuple, list)) and len(sel_dates) == 2 else d_max

if consol_mode == "Skonsolidowany":
    # All rows (entities + eliminations) — group by period/segment/subsegment/obligation
    df = session.sql(f"""
        SELECT PERIOD, SEGMENT, SUBSEGMENT, OBLIGATION_TYPE,
               SUM(REVENUE_RECOGNIZED_PLN)::FLOAT AS REVENUE_RECOGNIZED_PLN,
               SUM(CONTRACT_ASSET_PLN)::FLOAT AS CONTRACT_ASSET_PLN,
               SUM(CONTRACT_LIABILITY_PLN)::FLOAT AS CONTRACT_LIABILITY_PLN,
               SUM(DEFERRED_PLN)::FLOAT AS DEFERRED_PLN
        FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
        WHERE SEGMENT IN ('{sf}')
          AND OBLIGATION_TYPE IN ('{of}')
          AND PERIOD BETWEEN '{d_from}' AND '{d_to}'
        GROUP BY PERIOD, SEGMENT, SUBSEGMENT, OBLIGATION_TYPE
        ORDER BY PERIOD
    """).to_pandas()
elif consol_mode == "IC eliminations":
    df = session.sql(f"""
        SELECT PERIOD, SEGMENT, SUBSEGMENT, OBLIGATION_TYPE, LEGAL_ENTITY,
               REVENUE_RECOGNIZED_PLN::FLOAT AS REVENUE_RECOGNIZED_PLN,
               CONTRACT_ASSET_PLN::FLOAT AS CONTRACT_ASSET_PLN,
               CONTRACT_LIABILITY_PLN::FLOAT AS CONTRACT_LIABILITY_PLN,
               DEFERRED_PLN::FLOAT AS DEFERRED_PLN
        FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
        WHERE IS_ELIMINATION = TRUE
          AND SEGMENT IN ('{sf}')
          AND OBLIGATION_TYPE IN ('{of}')
          AND PERIOD BETWEEN '{d_from}' AND '{d_to}'
        ORDER BY PERIOD
    """).to_pandas()
else:
    # Individual entities
    ef = "', '".join(sel_entities) if sel_entities else "''"
    df = session.sql(f"""
        SELECT PERIOD, SEGMENT, SUBSEGMENT, OBLIGATION_TYPE, LEGAL_ENTITY,
               REVENUE_RECOGNIZED_PLN::FLOAT AS REVENUE_RECOGNIZED_PLN,
               CONTRACT_ASSET_PLN::FLOAT AS CONTRACT_ASSET_PLN,
               CONTRACT_LIABILITY_PLN::FLOAT AS CONTRACT_LIABILITY_PLN,
               DEFERRED_PLN::FLOAT AS DEFERRED_PLN
        FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
        WHERE IS_ELIMINATION = FALSE
          AND LEGAL_ENTITY IN ('{ef}')
          AND SEGMENT IN ('{sf}')
          AND OBLIGATION_TYPE IN ('{of}')
          AND PERIOD BETWEEN '{d_from}' AND '{d_to}'
        ORDER BY PERIOD
    """).to_pandas()

# ── Header ────────────────────────────────────────────────────────────────────
page_header("UC3 — Przychody GK ORLEN", "IFRS 10+15 / IFRS 10+15 · Group consolidation · Stock exchange reporting")

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Key stakeholder</span><br>"
    "<span style='color:#888;font-size:12px;'>VP Finance · IFRS 10+15 compatibility and investor relations</span>"
    "</div>",
    unsafe_allow_html=True,
)

# Consolidation mode badge
mode_colors = {"Skonsolidowany": "#29B5E8", "Individual companies": "#F5A623", "IC eliminations": "#E30613"}
st.markdown(
    f"<div style='display:inline-block;background:{mode_colors[consol_mode]}22;"
    f"border:1px solid {mode_colors[consol_mode]};border-radius:16px;padding:4px 16px;margin-bottom:16px;'>"
    f"<span style='color:{mode_colors[consol_mode]};font-size:12px;font-weight:bold;'>"
    f"{'Widok skonsolidowany (MSSF 10+15)' if consol_mode == 'Skonsolidowany' else consol_mode}</span>"
    f"</div>",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No date available for selected filters.")
    st.stop()

# ── Quarterly aggregation if selected ────────────────────────────────────────
if agg_mode == "Quarternie":
    df["PERIOD"] = pd.to_datetime(df["PERIOD"])
    df["PERIOD"] = df["PERIOD"].dt.to_period("Q").dt.to_timestamp()
    # Group by quarter to actually aggregate monthly rows
    group_cols = [c for c in ["PERIOD", "SEGMENT", "SUBSEGMENT", "OBLIGATION_TYPE", "LEGAL_ENTITY"] if c in df.columns]
    num_cols = ["REVENUE_RECOGNIZED_PLN", "CONTRACT_ASSET_PLN", "CONTRACT_LIABILITY_PLN", "DEFERRED_PLN"]
    df = df.groupby(group_cols, as_index=False)[num_cols].sum()

# ── KPIs ──────────────────────────────────────────────────────────────────────
total_rev   = df["REVENUE_RECOGNIZED_PLN"].sum()
total_asset = df["CONTRACT_ASSET_PLN"].sum()
total_liab  = df["CONTRACT_LIABILITY_PLN"].sum()
total_defer = df["DEFERRED_PLN"].sum()
net_pos     = total_asset - total_liab

kpi_label_prefix = "Skonsolid. " if consol_mode == "Skonsolidowany" else ""

metric_row([
    {"label": f"{kpi_label_prefix}Recognized revenue (PLN)", "value": fmt_pln(total_rev),
     "delta": "", "delta_positive": total_rev >= 0},
    {"label": "Contract assets (PLN)",    "value": fmt_pln(total_asset),
     "delta": "", "delta_positive": True},
    {"label": "Contract obligations",    "value": fmt_pln(total_liab),
     "delta": "", "delta_positive": False},
    {"label": "Net position of contractsa",   "value": fmt_pln(net_pos, signed=True),
     "delta": "", "delta_positive": net_pos >= 0},
    {"label": "Deferred revenues",         "value": fmt_pln(total_defer),
     "delta": "", "delta_positive": True},
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["Dashboard", "MSSF 15 — Report", "MSSF 10 — Konsolidacja"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    col1, col2 = st.columns(2, gap="medium")

    with col1:
        section(f"Przychody wg segmentu — {agg_mode}")
        info_tip("The bars show revenue byearen down by segment - look for segments with a downward trend.")
        seg_trend = df.groupby(["PERIOD","SEGMENT"])["REVENUE_RECOGNIZED_PLN"].sum().reset_index()
        fig = px.bar(seg_trend, x="PERIOD", y="REVENUE_RECOGNIZED_PLN", color="SEGMENT",
                     color_discrete_sequence=["#E30613","#c41e1e","#FF6B6B","#29B5E8","#71D3DC","#F5A623"])
        fig.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                          xaxis_title="", yaxis_title="PLN",
                          height=320, margin=dict(t=20, b=20),
                          legend=dict(orientation="h", y=1.1))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Entity breakdown chart (if entity-level date available)
        if "LEGAL_ENTITY" in df.columns and consol_mode == "Individual companies":
            section("Przychody wg podmiotu prawnego")
            info_tip("Udział każdego podmiotu GK ORLEN w przychodach — kluczowe dla MSSF 10.")
            ent_trend = df.groupby(["PERIOD","LEGAL_ENTITY"])["REVENUE_RECOGNIZED_PLN"].sum().reset_index()
            fig_ent = px.bar(ent_trend, x="PERIOD", y="REVENUE_RECOGNIZED_PLN", color="LEGAL_ENTITY",
                             color_discrete_sequence=["#E30613","#F5A623","#29B5E8","#90EE90","#FF6B6B","#71D3DC"])
            fig_ent.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                                  xaxis_title="", yaxis_title="PLN",
                                  height=320, margin=dict(t=20, b=20),
                                  legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fig_ent, use_container_width=True)
        elif consol_mode == "IC eliminations":
            section("IC eliminations wg segmentu")
            info_tip("Ujemne wartości = transakcje wewnątrzgrupowe wyłączone z konsolidacji — im większa, tym więcej IC.")
            ic_seg = df.groupby("SEGMENT")["REVENUE_RECOGNIZED_PLN"].sum().reset_index().sort_values("REVENUE_RECOGNIZED_PLN")
            fig_ic = go.Figure(go.Bar(
                x=ic_seg["REVENUE_RECOGNIZED_PLN"]/1e6, y=ic_seg["SEGMENT"],
                orientation="h", marker_color="#E30613",
                text=[fmt_pln(v) for v in ic_seg["REVENUE_RECOGNIZED_PLN"]], textposition="auto",
            ))
            fig_ic.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                                 xaxis_title="PLN mln (eliminacje)", yaxis_title="",
                                 height=320, margin=dict(t=20, b=20))
            st.plotly_chart(fig_ic, use_container_width=True)
        else:
            section("Podział zobowiązań do wykonania (ostatni period)")
            info_tip("Kołowy wykres udziału typów zobowiązań — dominacja jednego typu może sygnalizować ryzyko koncentracji.")
            latest_p  = df["PERIOD"].max()
            latest_df = df[df["PERIOD"] == latest_p]
            ob_agg    = latest_df.groupby("OBLIGATION_TYPE")["REVENUE_RECOGNIZED_PLN"].sum().reset_index()
            ob_agg    = ob_agg[ob_agg["REVENUE_RECOGNIZED_PLN"] > 0]
            if ob_agg.empty:
                ob_agg = latest_df.groupby("OBLIGATION_TYPE")["REVENUE_RECOGNIZED_PLN"].sum().abs().reset_index()
            fig2 = px.pie(ob_agg, names="OBLIGATION_TYPE", values="REVENUE_RECOGNIZED_PLN",
                          color_discrete_sequence=["#E30613","#c41e1e","#29B5E8","#F5A623","#90EE90"])
            fig2.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", height=320,
                               margin=dict(t=20, b=20))
            fig2.update_traces(textinfo="percent+label")
            st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2, gap="medium")

    with col3:
        if consol_mode == "IC eliminations":
            section("Trend eliminacji IC w czasie")
            info_tip("Increasing eliminations (more negative) mean more intra-group transactions.")
            ic_trend = df.groupby("PERIOD")["REVENUE_RECOGNIZED_PLN"].sum().reset_index().sort_values("PERIOD")
            fig3 = go.Figure()
            fig3.add_trace(go.Bar(x=ic_trend["PERIOD"], y=ic_trend["REVENUE_RECOGNIZED_PLN"]/1e6,
                                  name="IC eliminations", marker_color="#E30613"))
            fig3.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="", yaxis_title="PLN mln",
                               height=310, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fig3, use_container_width=True)
        else:
            section("Trend aktywów vs zobowiązań kontraktówych")
            info_tip("Zielone słupki to aktywa, czerwone liabilities — linia netto pokazuje pozycję kontraktówą.")
            bal = df.groupby("PERIOD")[["CONTRACT_ASSET_PLN","CONTRACT_LIABILITY_PLN"]].sum().reset_index()
            bal["NET"] = bal["CONTRACT_ASSET_PLN"] - bal["CONTRACT_LIABILITY_PLN"]
            fig3 = go.Figure()
            fig3.add_trace(go.Bar(x=bal["PERIOD"], y=bal["CONTRACT_ASSET_PLN"]/1e6,
                                  name="Aktywa", marker_color="#90EE90"))
            fig3.add_trace(go.Bar(x=bal["PERIOD"], y=-bal["CONTRACT_LIABILITY_PLN"]/1e6,
                                  name="Commitments", marker_color="#E30613"))
            fig3.add_trace(go.Scatter(x=bal["PERIOD"], y=bal["NET"]/1e6,
                                      name="Net position", line=dict(color="#F5A623", width=2)))
            fig3.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               barmode="relative", xaxis_title="", yaxis_title="PLN mln",
                               height=310, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fig3, use_container_width=True)

    with col4:
        if consol_mode == "IC eliminations":
            section("IC eliminations wg liabilities")
            info_tip("Podział eliminacji wg typu liabilities — identyfikuj, które typy generują najwięcej transakcji IC.")
            ic_ob = df.groupby("OBLIGATION_TYPE")["REVENUE_RECOGNIZED_PLN"].sum().reset_index().sort_values("REVENUE_RECOGNIZED_PLN")
            fig4 = go.Figure(go.Bar(
                x=ic_ob["REVENUE_RECOGNIZED_PLN"]/1e6, y=ic_ob["OBLIGATION_TYPE"],
                orientation="h", marker_color="#F5A623",
                text=[fmt_pln(v) for v in ic_ob["REVENUE_RECOGNIZED_PLN"]], textposition="auto",
            ))
            fig4.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="PLN mln", yaxis_title="",
                               height=310, margin=dict(t=20, b=20))
            st.plotly_chart(fig4, use_container_width=True)
        else:
            section("Deferred revenues wg segmentu")
            info_tip("Poziome słupki — im dłuższy słupek, tym większa amount odroczona w segmencie.")
            deferred = df.groupby("SEGMENT")["DEFERRED_PLN"].sum().reset_index().sort_values("DEFERRED_PLN")
            fig4 = go.Figure(go.Bar(
                x=deferred["DEFERRED_PLN"]/1e6, y=deferred["SEGMENT"],
                orientation="h", marker_color="#F5A623",
                text=[fmt_pln(v) for v in deferred["DEFERRED_PLN"]], textposition="auto",
            ))
            fig4.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="PLN mln", yaxis_title="",
                               height=310, margin=dict(t=20, b=20))
            st.plotly_chart(fig4, use_container_width=True)

    section("Kryteria rozliczenia kontraktów — Podział wg czasu trwania i typu")
    info_tip("Grupowanie wg horyzontu kontraktu — sprawdź, czy dominują krótko- czy długoterminowe liabilities.")
    dur_map = {
        "Point in Time":          "Short term (<1 year)",
        "Over Time - Fixed":      "Medium-term (1-3 years)",
        "Over Time - Variable":   "Medium-term (1-3 years)",
        "Long-term Contract":     "Long-term (>3 years)",
    }
    df["CONTRACT_DURATION"] = df["OBLIGATION_TYPE"].map(dur_map).fillna("Inne")
    dur_seg = df.groupby(["CONTRACT_DURATION","SEGMENT"])["REVENUE_RECOGNIZED_PLN"].sum().reset_index()
    fig6 = px.bar(dur_seg, x="CONTRACT_DURATION", y="REVENUE_RECOGNIZED_PLN",
                  color="SEGMENT",
                  color_discrete_sequence=["#E30613","#c41e1e","#FF6B6B","#29B5E8","#71D3DC","#F5A623"],
                  labels={"REVENUE_RECOGNIZED_PLN": "Revenue (PLN)", "CONTRACT_DURATION": "Czas rozliczenia"},
                  category_orders={"CONTRACT_DURATION": ["Short term (<1 year)","Medium-term (1-3 years)","Long-term (>3 years)"]})
    fig6.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="PLN",
                       height=280, margin=dict(t=20, b=20),
                       legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig6, use_container_width=True)

    section("Wskaźniki jakości reportowania — Compatibility giełdowa")
    info_tip("100% kompletności oznacza pełne pokrycie segmentów w każdym periodie reportowym.")
    n_periods    = df["PERIOD"].nunique()
    n_segs_total = df.groupby("PERIOD")["SEGMENT"].nunique().mean()
    completeness = min(n_segs_total / 4 * 100, 100)

    # Entity coverage (for consolidated view)
    entity_info = session.sql(
        "SELECT COUNT(DISTINCT LEGAL_ENTITY) AS cnt FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT WHERE IS_ELIMINATION = FALSE"
    ).to_pandas()["CNT"][0]

    q_cols = st.columns(4)
    for col, (label, val, color) in zip(q_cols, [
        ("Reportowane periody",       str(n_periods),         "#29B5E8"),
        ("Podmioty GK ORLEN",        str(entity_info),       "#F5A623"),
        ("Completeness danych",       f"{completeness:.0f}%", "#90EE90"),
        ("Silnik IFRS",              "MSSF 10+15",           "#888"),
    ]):
        col.markdown(
            f"<div style='background:#111;border:1px solid #333;border-top:3px solid {color};"
            f"border-radius:8px;padding:12px;text-align:center;'>"
            f"<div style='color:{color};font-size:20px;font-weight:bold;'>{val}</div>"
            f"<div style='color:#888;font-size:11px;'>{label}</div>"
            f"</div>", unsafe_allow_html=True
        )

    section(f"Map cieplna przychodów — Segment × Period")
    info_tip("Ciemniejsze komórki = wyższy revenue; białe pola mogą wskazywać brak danych.")
    df["PERIOD_STR"] = pd.to_datetime(df["PERIOD"]).dt.strftime(
        "%Y-%m" if agg_mode == "Monthly" else "%Y-Q%q")
    heat = df.groupby(["SEGMENT","PERIOD_STR"])["REVENUE_RECOGNIZED_PLN"].sum().reset_index()
    pivot = heat.pivot(index="SEGMENT", columns="PERIOD_STR",
                       values="REVENUE_RECOGNIZED_PLN").fillna(0) / 1e6
    fig5 = px.imshow(pivot, color_continuous_scale=["#111","#8b0000","#E30613"],
                     text_auto=".0f", labels=dict(color="PLN mln"))
    fig5.update_layout(template="plotly_dark", paper_bgcolor="#0e1117",
                       height=250, margin=dict(t=20, b=20),
                       xaxis_title="", yaxis_title="")
    st.plotly_chart(fig5, use_container_width=True)

    with st.expander("Surowe data"):
        st.dateframe(df, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — MSSF 15 RAPORT
# ══════════════════════════════════════════════════════════════════════════════
with tab2:

    # ── 5-step model ──────────────────────────────────────────────────────────
    section("Model 5 kyearów — MSSF 15 / IFRS 15")
    info_tip("Pięć kyearów MSSF 15 to ramy ujmowania przychodów — każdy kyear wpływa na result finansowy.")
    st.caption(
        "Standard MSSF 15 obowiązuje ORLEN od 01.01.2018. "
        "Poniższe kyeari stanowią podstawę ujęcia przychodu i noty do sprawozdań giełdowych."
    )

    STEPS = [
        ("1", "Identyfikacja umowy",
         "Identify the contract(s)",
         "The contract meets the criteria of IFRS 15: approval, rights and obligations of the parties,"
         "payment terms, probability of payment."
         "Dla ORLEN: kontrakty hurtowe B2B, umowy dystrybucji, kontrakty terminowe.",
         "#E30613"),
        ("2", "Identification of liabilities",
         "Identify performance obligations",
         "Each separate good or service is a separate obligation."
         "ORLEN: fuel deliveries (point-in-time), terminal services (over-time fixed),"
         "framework contracts (over-time variable), long-term projects (>3y).",
         "#c41e1e"),
        ("3", "Price transakcji",
         "Determine the transaction price",
         "Taking into account variable remuneration (volume discounts, bonuses, penalties)"
         "oraz komponentu finansowego. "
         "Estimation using the expected value or most probable amount method.",
         "#FF6B6B"),
        ("4", "Allocation prices",
         "Allocate the transaction price",
         "Allocation proportional to unit selling prices (SSP)."
         "ORLEN uses a residual approach for new products"
         "and adjusted market assessment for multi-component contracts.",
         "#29B5E8"),
        ("5", "Ujecie przychodu",
         "Recognise revenue",
         "Revenue recognized point-in-time or over-time"
         "satisfying the obligation. Over-time criterion: no alternative"
         "use of the asset + enforceable right to payment for the work performed.",
         "#F5A623"),
    ]

    step_cols = st.columns(5)
    for scol, (num, pl_title, en_title, desc, color) in zip(step_cols, STEPS):
        scol.markdown(
            f"<div style='background:#111;border:1px solid #333;border-top:4px solid {color};"
            f"border-radius:8px;padding:14px;min-height:255px;'>"
            f"<div style='color:{color};font-size:30px;font-weight:900;line-height:1;'>{num}</div>"
            f"<div style='color:#fff;font-weight:bold;font-size:13px;margin:6px 0 2px;'>{pl_title}</div>"
            f"<div style='color:#666;font-size:10px;margin-bottom:8px;font-style:italic;'>{en_title}</div>"
            f"<div style='color:#bbb;font-size:11px;line-height:1.5;'>{desc}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── MSSF 15 para 114 — Disaggregation ────────────────────────────────────
    section("MSSF 15 §114 — Dezagregacja przychodów")
    info_tip("Tabela dezagregacji to wymagana nota giełdowa — weryfikuj completeness segmentów.")
    st.caption("Wymagana nota: podział przychodów według kategorii i segmentu.")

    timing_map = {
        "Point in Time":        "W momencie (point-in-time)",
        "Over Time - Fixed":    "W czasie — stale (over-time fixed)",
        "Over Time - Variable": "W czasie — zmienne (over-time variable)",
        "Long-term Contract":   "Long-term contract",
    }
    df_m = df.copy()
    df_m["TIMING"] = df_m["OBLIGATION_TYPE"].map(timing_map).fillna(df_m["OBLIGATION_TYPE"])

    col_a, col_b = st.columns(2, gap="medium")

    with col_a:
        disag = df_m.groupby(["TIMING","SEGMENT"])["REVENUE_RECOGNIZED_PLN"].sum().reset_index()
        disag_pivot = (
            disag.pivot(index="TIMING", columns="SEGMENT", values="REVENUE_RECOGNIZED_PLN")
            .fillna(0) / 1e6
        )
        disag_pivot["RAZEM"] = disag_pivot.sum(axis=1)
        disag_pivot.loc["RAZEM"] = disag_pivot.sum()
        st.dateframe(
            disag_pivot.style.format("{:.1f}"),
            use_container_width=True,
        )

    with col_b:
        timing_trend = df_m.groupby(["PERIOD","TIMING"])["REVENUE_RECOGNIZED_PLN"].sum().reset_index()
        fig_t = px.bar(
            timing_trend, x="PERIOD", y="REVENUE_RECOGNIZED_PLN", color="TIMING",
            color_discrete_sequence=["#E30613","#F5A623","#29B5E8","#90EE90"],
            labels={"REVENUE_RECOGNIZED_PLN": "PLN", "TIMING": ""},
        )
        fig_t.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            height=320, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=-0.25, font=dict(size=10)),
        )
        st.plotly_chart(fig_t, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── MSSF 15 para 116 — Contract Balances Movement ────────────────────────
    section("MSSF 15 §116 — Salda kontraktówe")
    info_tip("Ruch sald kontraktówych — rosnące liabilities mogą wskazywać na opóźnienia w realizacji.")
    st.caption("Ruch sald: aktywa kontraktówe, zobowiązańia kontraktówe, przychody odroczone.")

    bal_p = (
        df_m.groupby("PERIOD")[
            ["CONTRACT_ASSET_PLN","CONTRACT_LIABILITY_PLN","DEFERRED_PLN","REVENUE_RECOGNIZED_PLN"]
        ].sum()
        .reset_index()
        .sort_values("PERIOD")
    )

    if len(bal_p) >= 2:
        bal_p["ASSET_DELTA"]    = bal_p["CONTRACT_ASSET_PLN"].diff().fillna(0)
        bal_p["LIAB_DELTA"]     = bal_p["CONTRACT_LIABILITY_PLN"].diff().fillna(0)
        bal_p["DEFERRED_DELTA"] = bal_p["DEFERRED_PLN"].diff().fillna(0)

        move = bal_p[[
            "PERIOD","CONTRACT_ASSET_PLN","ASSET_DELTA",
            "CONTRACT_LIABILITY_PLN","LIAB_DELTA",
            "DEFERRED_PLN","REVENUE_RECOGNIZED_PLN",
        ]].copy()
        move.columns = [
            "Period", "Aktywa kont. (PLN)", "Change of assets",
            "Account liabilities (PLN)", "Change of obligations",
            "Deferred revenues (PLN)", "Recognized revenue (PLN)",
        ]
        for c in move.columns[1:]:
            if "Zmiana" in c:
                move[c] = move[c].map(lambda v: fmt_pln(v, signed=True))
            else:
                move[c] = move[c].map(lambda v: fmt_pln(v))
        st.dateframe(move, use_container_width=True, hide_index=True)

    col_c, col_d = st.columns(2, gap="medium")

    with col_c:
        fig_bal = go.Figure()
        fig_bal.add_trace(go.Scatter(
            x=bal_p["PERIOD"], y=bal_p["CONTRACT_ASSET_PLN"]/1e6,
            name="Contract assets", line=dict(color="#90EE90", width=2),
            fill="tozeroy", fillcolor="rgba(144,238,144,0.08)",
        ))
        fig_bal.add_trace(go.Scatter(
            x=bal_p["PERIOD"], y=bal_p["CONTRACT_LIABILITY_PLN"]/1e6,
            name="Contractual obligations", line=dict(color="#E30613", width=2),
            fill="tozeroy", fillcolor="rgba(227,6,19,0.08)",
        ))
        fig_bal.add_trace(go.Scatter(
            x=bal_p["PERIOD"], y=bal_p["DEFERRED_PLN"]/1e6,
            name="Deferred revenues", line=dict(color="#F5A623", width=2, dash="dash"),
        ))
        fig_bal.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            xaxis_title="", yaxis_title="PLN mln", height=300,
            margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.15),
        )
        st.plotly_chart(fig_bal, use_container_width=True)

    with col_d:
        net_seg = df_m.groupby("SEGMENT")[
            ["CONTRACT_ASSET_PLN","CONTRACT_LIABILITY_PLN"]
        ].sum().reset_index()
        net_seg["NET"] = net_seg["CONTRACT_ASSET_PLN"] - net_seg["CONTRACT_LIABILITY_PLN"]
        net_seg = net_seg.sort_values("NET")
        fig_net = go.Figure(go.Bar(
            x=net_seg["NET"]/1e6,
            y=net_seg["SEGMENT"],
            orientation="h",
            marker_color=["#90EE90" if v >= 0 else "#E30613" for v in net_seg["NET"]],
            text=[fmt_pln(v, signed=True) for v in net_seg["NET"]],
            textposition="auto",
        ))
        fig_net.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            xaxis_title="Netto PLN mln", yaxis_title="",
            title="Net position wg segmentu",
            height=300, margin=dict(t=40, b=20),
        )
        st.plotly_chart(fig_net, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── MSSF 15 para 120 — Remaining Performance Obligations ─────────────────
    section("MSSF 15 §120 — Pozostale zobowiązańia do wykonania (RPO)")
    info_tip("RPO pokazuje przyszłe przychody do realizacji — kluczowe dla prognozowania cash flow.")
    st.caption(
        "Laczna price transakcyjna alokowana do zobowiązań niezrealizowanych. "
        "Deferred revenues stanowią przybliżony pomiar RPO według horyzontu."
    )

    rpo_map = {
        "Point in Time":        "< 1 year",
        "Over Time - Fixed":    "1-3 lata",
        "Over Time - Variable": "1-3 lata",
        "Long-term Contract":   "> 3 lata",
    }
    df_m["RPO_BUCKET"] = df_m["OBLIGATION_TYPE"].map(rpo_map).fillna("< 1 year")
    rpo = df_m.groupby("RPO_BUCKET")["DEFERRED_PLN"].sum().reset_index()
    rpo_order = ["< 1 year", "1-3 lata", "> 3 lata"]
    rpo["RPO_BUCKET"] = pd.Categorical(rpo["RPO_BUCKET"], categories=rpo_order, ordered=True)
    rpo = rpo.sort_values("RPO_BUCKET")

    col_e, col_f = st.columns([1, 2], gap="medium")

    with col_e:
        rpo_disp = rpo.copy()
        rpo_disp["DEFERRED_PLN"] = rpo_disp["DEFERRED_PLN"].map(lambda v: fmt_pln(v) + " PLN")
        rpo_disp.columns = ["Horyzont", "Deferred revenue"]
        st.dateframe(rpo_disp, use_container_width=True, hide_index=True)
        st.caption(
            "Grupa stosuje zwolnienie praktyczne z §121: "
            "does not disclose RPO for contracts with an original term of <= 1 year."
        )

    with col_f:
        fig_rpo = px.bar(
            rpo, x="RPO_BUCKET", y="DEFERRED_PLN",
            color="RPO_BUCKET",
            color_discrete_map={"< 1 year": "#29B5E8", "1-3 lata": "#F5A623", "> 3 lata": "#E30613"},
            labels={"DEFERRED_PLN": "PLN", "RPO_BUCKET": "Horyzont"},
            text_auto=".2s",
        )
        fig_rpo.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            height=260, margin=dict(t=20, b=20), showlegend=False,
            xaxis_title="", yaxis_title="PLN",
        )
        st.plotly_chart(fig_rpo, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── MSSF 15 para 123 — Significant Judgements ────────────────────────────
    section("MSSF 15 §123 — Istotne osądy i szacunki")
    info_tip("Cztery główne areay osądów — kluczowe dla audytorów i relacji inwestorskich.")

    JUDGEMENTS = [
        ("Zmienne wynagrodzenie", "Variable Consideration §126",
         "Estimation of volume discounts using the expected value method."
         "Limited to the amount for which it is highly probable that there will be no material reversal of revenue.",
         "#E30613"),
        ("Moment zaspokojenia", "Timing of Satisfaction §123(b)",
         "Dostawy paliw: transfer kontroli w momencie dostawy (point-in-time). "
         "Terminal services: progress measured using the output method.",
         "#F5A623"),
        ("Prices jednostkowe SSP", "Stand-Alone Selling Prices §79",
         "For products without an observable market price: adjusted market assessment approach"
         "taking into account the segment target margin.",
         "#29B5E8"),
        ("Komponent finansowy", "Significant Financing §61",
         "Contracts with payment terms > 12 months are subject to discounting"
         "risk-free rate. Applies to long-term upstream contracts.",
         "#90EE90"),
    ]

    j_cols = st.columns(4)
    for jcol, (pl_title, en_title, desc, color) in zip(j_cols, JUDGEMENTS):
        jcol.markdown(
            f"<div style='background:#111;border:1px solid #333;border-top:4px solid {color};"
            f"border-radius:8px;padding:14px;min-height:180px;'>"
            f"<div style='color:#fff;font-weight:bold;font-size:12px;margin-bottom:4px;'>{pl_title}</div>"
            f"<div style='color:#666;font-size:10px;margin-bottom:8px;font-style:italic;'>{en_title}</div>"
            f"<div style='color:#bbb;font-size:11px;line-height:1.5;'>{desc}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — MSSF 10 KONSOLIDACJA
# ══════════════════════════════════════════════════════════════════════════════
with tab3:

    section("IFRS 10 - Structure of the ORLEN Capital Group")
    info_tip("Each entity generates revenue in its segments - IC eliminations remove intra-group transactions.")
    st.caption(
        "The consolidated financial statements include the parent company (ORLEN SA)"
        "and subsidiaries over which it exercises control (IFRS 10 §6-7)."
    )

    # Load entity summary
    ent_summary = session.sql(f"""
        SELECT c.RBUKRS, c.LEGAL_ENTITY, c.SHORT_NAME, c.COUNTRY, c.CURRENCY,
               CASE WHEN c.IS_PARENT THEN 'Parent entity' ELSE 'Subsidiary' END AS ROLA,
               ROUND(SUM(d.REVENUE_RECOGNIZED_PLN)/1e9, 2) AS REV_BLN,
               COUNT(DISTINCT d.SEGMENT) AS SEGMENTY
        FROM ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_COMPANY_CODE_MAPPING c
        LEFT JOIN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT d ON c.RBUKRS = d.RBUKRS
        WHERE c.RBUKRS != 'IC00'
          AND (d.PERIOD BETWEEN '{d_from}' AND '{d_to}' OR d.PERIOD IS NULL)
        GROUP BY c.RBUKRS, c.LEGAL_ENTITY, c.SHORT_NAME, c.COUNTRY, c.CURRENCY, c.IS_PARENT
        ORDER BY REV_BLN DESC NULLS LAST
    """).to_pandas()

    st.dateframe(ent_summary, use_container_width=True, hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Entity revenue pie chart ──────────────────────────────────────────────
    col_g, col_h = st.columns(2, gap="medium")

    with col_g:
        section("Udział podmiotów w przychodach grupy")
        info_tip("Wykres kołowy pokazuje wagę każdego podmiotu — ORLEN SA jako dominujący powinien mieć największy udział.")
        if not ent_summary.empty:
            ent_pie = ent_summary[ent_summary["REV_BLN"] > 0]
            fig_ep = px.pie(ent_pie, names="SHORT_NAME", values="REV_BLN",
                            color_discrete_sequence=["#E30613","#F5A623","#29B5E8","#90EE90","#FF6B6B","#71D3DC"])
            fig_ep.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", height=320,
                                 margin=dict(t=20, b=20))
            fig_ep.update_traces(textinfo="percent+label")
            st.plotly_chart(fig_ep, use_container_width=True)

    with col_h:
        section("Eliminations konsolidacyjne (IC)")
        info_tip("Negative values ​​= intra-group transactions excluded from consolidation.")

        ic_date = session.sql(f"""
            SELECT SEGMENT, SUBSEGMENT,
                   ROUND(SUM(REVENUE_RECOGNIZED_PLN)/1e6, 1) AS IC_REV_MLN
            FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
            WHERE IS_ELIMINATION = TRUE
              AND PERIOD BETWEEN '{d_from}' AND '{d_to}'
            GROUP BY SEGMENT, SUBSEGMENT
            ORDER BY IC_REV_MLN
        """).to_pandas()

        if not ic_date.empty:
            fig_ic = go.Figure(go.Bar(
                x=ic_date["IC_REV_MLN"],
                y=ic_date["SUBSEGMENT"],
                orientation="h",
                marker_color="#E30613",
                text=[f"{v:.0f}M PLN" for v in ic_date["IC_REV_MLN"]],
                textposition="auto",
            ))
            fig_ic.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                xaxis_title="PLN mln (eliminacje)", yaxis_title="",
                height=320, margin=dict(t=20, b=20),
            )
            st.plotly_chart(fig_ic, use_container_width=True)
        else:
            st.info("No data o eliminacjach IC w wybranym zakresie.")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Consolidation reconciliation ──────────────────────────────────────────
    section("Uzgodnienie konsolidacyjne — Brutto → Netto")
    info_tip("Tabela uzgodnienia: total przychodów podmiotów minus eliminacje = skonsolidowany revenue grupy.")

    recon = session.sql(f"""
        SELECT
            'Podmioty (brutto)' AS POZYCJA,
            ROUND(SUM(CASE WHEN IS_ELIMINATION = FALSE THEN REVENUE_RECOGNIZED_PLN ELSE 0 END)/1e9, 2) AS WARTOSC_BLN
        FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
        WHERE PERIOD BETWEEN '{d_from}' AND '{d_to}'
        UNION ALL
        SELECT
            'IC eliminations' AS POZYCJA,
            ROUND(SUM(CASE WHEN IS_ELIMINATION = TRUE THEN REVENUE_RECOGNIZED_PLN ELSE 0 END)/1e9, 2)
        FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
        WHERE PERIOD BETWEEN '{d_from}' AND '{d_to}'
        UNION ALL
        SELECT
            'Skonsolidowany (netto)' AS POZYCJA,
            ROUND(SUM(REVENUE_RECOGNIZED_PLN)/1e9, 2)
        FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
        WHERE PERIOD BETWEEN '{d_from}' AND '{d_to}'
    """).to_pandas()

    recon_cols = st.columns(3)
    colors = ["#29B5E8", "#E30613", "#90EE90"]
    for rc, row_idx, color in zip(recon_cols, range(len(recon)), colors):
        val = recon.iloc[row_idx]["WARTOSC_BLN"]
        label = recon.iloc[row_idx]["POZYCJA"]
        rc.markdown(
            f"<div style='background:#111;border:1px solid #333;border-top:4px solid {color};"
            f"border-radius:8px;padding:16px;text-align:center;'>"
            f"<div style='color:{color};font-size:24px;font-weight:bold;'>"
            f"{'+ ' if val > 0 and row_idx == 0 else ''}{val:.2f} mld PLN</div>"
            f"<div style='color:#888;font-size:12px;margin-top:4px;'>{label}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── IC trend over time ────────────────────────────────────────────────────
    section("Trend eliminacji IC w czasie")
    info_tip("Rosnące eliminacje oznaczają więcej transakcji wewnątrzgrupowych — monitoruj stosunek IC/brutto.")

    ic_trend = session.sql(f"""
        SELECT PERIOD,
               ROUND(SUM(CASE WHEN IS_ELIMINATION = FALSE THEN REVENUE_RECOGNIZED_PLN ELSE 0 END)/1e6, 0) AS BRUTTO_MLN,
               ROUND(SUM(CASE WHEN IS_ELIMINATION = TRUE THEN REVENUE_RECOGNIZED_PLN ELSE 0 END)/1e6, 0) AS IC_MLN,
               ROUND(SUM(REVENUE_RECOGNIZED_PLN)/1e6, 0) AS NETTO_MLN
        FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
        WHERE PERIOD BETWEEN '{d_from}' AND '{d_to}'
        GROUP BY PERIOD ORDER BY PERIOD
    """).to_pandas()

    if not ic_trend.empty:
        fig_ict = go.Figure()
        fig_ict.add_trace(go.Bar(x=ic_trend["PERIOD"], y=ic_trend["BRUTTO_MLN"],
                                  name="Brutto (podmioty)", marker_color="#29B5E8"))
        fig_ict.add_trace(go.Bar(x=ic_trend["PERIOD"], y=ic_trend["IC_MLN"],
                                  name="IC eliminations", marker_color="#E30613"))
        fig_ict.add_trace(go.Scatter(x=ic_trend["PERIOD"], y=ic_trend["NETTO_MLN"],
                                      name="Netto (skonsolidowany)", line=dict(color="#90EE90", width=3)))
        fig_ict.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            barmode="relative", xaxis_title="", yaxis_title="PLN mln",
            height=320, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_ict, use_container_width=True)
