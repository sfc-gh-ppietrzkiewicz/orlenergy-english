"""
UC5 — Cost Report
Cost Report - Multi-ERP Consolidation (SAP + Oracle)

Version : 2.0.0
Created : 2026-04-01
Updated : 2026-04-12
Deployed: ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS
Stage   : @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc5_costs/
Date    : UC5_COSTS (view → UC5_COSTS_DT → SAP_COEP)

Change log
----------
2026-04-01  v1.0  Initial release.
2026-04-12  v2.0  sidebar_manual + info_tip. Polish translations. Performance caching.
2026-04-13 v2.1 EAC/ETC/VAC earned value metrics. S-Curve - Cumulative Budget vs. Execution with EAC Forecast.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, page_header, metric_row, section, info_tip, sidebar_manual

st.set_page_config(page_title="UC5 — Cost report", page_icon="O", layout="wide")
apply_theme()

session = get_active_session()


@st.cache_date(ttl=300)
def get_uc5_filter_options():
    """Load filter options once — entities, categories, ERP sources, date range."""
    entities = session.sql(
        "SELECT DISTINCT ENTITY FROM ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS ORDER BY 1"
    ).to_pandas()["ENTITY"].tolist()
    categories = session.sql(
        "SELECT DISTINCT COST_CATEGORY FROM ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS ORDER BY 1"
    ).to_pandas()["COST_CATEGORY"].tolist()
    erp_sources = session.sql(
        "SELECT DISTINCT ERP_SOURCE FROM ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS ORDER BY 1"
    ).to_pandas()["ERP_SOURCE"].tolist()
    dates = session.sql(
        "SELECT MIN(PERIOD) mn, MAX(PERIOD) mx, "
        "MAX(CASE WHEN PERIOD < DATE_TRUNC('MONTH', CURRENT_DATE()) THEN PERIOD END) mx_hist "
        "FROM ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS"
    ).to_pandas()
    d_min = pd.to_datetime(dates["MN"][0]).date()
    d_max = pd.to_datetime(dates["MX"][0]).date()
    d_default_max = pd.to_datetime(dates["MX_HIST"][0]).date() if dates["MX_HIST"][0] is not None else d_max
    return entities, categories, erp_sources, d_min, d_max, d_default_max


entities, categories, erp_sources, d_min, d_max, d_default_max = get_uc5_filter_options()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Cost report")
    st.caption("Konsolidacja OPEX / CAPEX na poziomie Grupy")
    st.markdown("---")

    sel_entities = st.multiselect("Podmiot", entities, default=entities)
    sel_cat = st.multiselect("Kategoria costów", categories, default=categories)
    sel_erp = st.multiselect("Źródło ERP", erp_sources, default=erp_sources)
    capex_opex = st.radio("CAPEX / OPEX", ["Wszystkie", "CAPEX", "OPEX"])
    co_filter  = "" if capex_opex == "Wszystkie" else f"AND CAPEX_OPEX = '{capex_opex}'"

    sel_dates = st.date_input("Period range", value=(d_min, d_default_max),
                              min_value=d_min, max_value=d_max)
    st.markdown("---")
    st.caption("Źródła: SAP_CO · SAP_MM · SAP_FI")

    sidebar_manual([
        {"heading": "Target dashboardu",
         "body": "<p>Consolidation of OPEX/CAPEX from SAP modules (CO, MM, FI)."
                 "Answers: <b>how are costs distributed by category and entity?</b></p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>OPEX łączny</b> — costs operacyjne (utrzymanie, energy, katalizatory, logistyka)</li>"
                 "<li><b>CAPEX łączny</b> — nakłady inwestycyjne</li>"
                 "<li><b>Budget vs Wykonanie</b> — deviation from plan budżetowego</li>"
                  "<li><b>Trend m/m</b> — dynamika costów month do montha</li>"
                  "<li><b>EAC/ETC/VAC</b> — wskaźniki earned value: szacunek końcowy, do poniesienia, deviation VAC</li>"
                  "</ul>"},
        {"heading": "How to read charts",
         "body": "<ul>"
                 "<li><b>Waterfall</b> — dekompozycja costów wg kategorii</li>"
                 "<li><b>Trend</b> — ewolucja OPEX/CAPEX w czasie</li>"
                   "<li><b>Wg podmiotu</b> — rozkład costów wg spółek ORLEN Group</li>"
                  "<li><b>Krzywa S</b> — kumulatywny plan vs wykonanie; przerywana linia pomarańczowa = forecast EAC przy aktualnym CPI</li>"
                  "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Select <b>cost category</b>, <b>entity</b> and <b>date range</b>.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Identyfikacja przekroczeń budżetowych wg kategorii</li>"
                 "<li>Konsolidacja costów multi-ERP dla reportowania grupowego</li>"
                 "<li>Optymalizacja costów utrzymania, energii i logistyki</li>"
                 "</ul>"},
    ])

# ── Load Date ─────────────────────────────────────────────────────────────────
ef        = "', '".join(sel_entities) if sel_entities else "''"
cf_filter = "', '".join(sel_cat) if sel_cat else "''"
erp_f     = "', '".join(sel_erp) if sel_erp else "''"
d_from    = sel_dates[0] if isinstance(sel_dates, (tuple, list)) and len(sel_dates) == 2 else d_min
d_to      = sel_dates[1] if isinstance(sel_dates, (tuple, list)) and len(sel_dates) == 2 else d_max

df = session.sql(f"""
    SELECT PERIOD, ENTITY, COST_CATEGORY, SUBCATEGORY, VENDOR_NAME,
           CAPEX_OPEX, BUDGET_PLN, ACTUAL_PLN, COMMITMENT_PLN, ERP_SOURCE
    FROM ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS
    WHERE ENTITY IN ('{ef}')
      AND COST_CATEGORY IN ('{cf_filter}')
      AND ERP_SOURCE IN ('{erp_f}')
      AND PERIOD BETWEEN '{d_from}' AND '{d_to}'
      {co_filter}
    ORDER BY PERIOD
""").to_pandas()

# ── Header ────────────────────────────────────────────────────────────────────
page_header("UC5 — Cost report", "Maintenance · Energy · Catalysts · Logistics · Environment · IT · CAPEX - Consolidation of the ORLEN Group's multi-ERP")

# Multi-ERP banner
st.markdown(
    "<div style='background:#0d1a0d;border:1px solid #2a4a2a;border-left:4px solid #90EE90;"
    "border-radius:0 8px 8px 0;padding:10px 18px;margin-bottom:16px;'>"
    "<span style='color:#90EE90;font-weight:bold;font-size:13px;'>KONSOLIDACJA MULTI-ERP</span>"
    "<span style='color:#aaa;font-size:12px;'> — Transformacja finansowa · "
    "Consolidation of SAP modules (CO · MM · FI) into a unified group cost report</span>"
    "</div>",
    unsafe_allow_html=True,
)

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Key stakeholder</span><br>"
    "<span style='color:#888;font-size:12px;'>VP ds. Finansów · Kontroling i nadzór costowy</span>"
    "</div>",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No date available for selected filters.")
    st.stop()

# ── KPIs ──────────────────────────────────────────────────────────────────────
total_budget = df["BUDGET_PLN"].sum()
total_actual = df["ACTUAL_PLN"].sum()
total_commit = df["COMMITMENT_PLN"].sum()
budget_exec  = (total_actual / total_budget * 100) if total_budget > 0 else 0
total_exposure = total_actual + total_commit

metric_row([
    {"label": "Budget (PLN)",              "value": f"{total_budget/1e9:.2f} mld" if abs(total_budget) >= 1e9 else f"{total_budget/1e6:.1f}M",   "delta": "", "delta_positive": True},
    {"label": "Wydatki rzeczywiste (PLN)",  "value": f"{total_actual/1e9:.2f} mld" if abs(total_actual) >= 1e9 else f"{total_actual/1e6:.1f}M",   "delta": "", "delta_positive": True},
    {"label": "Liabilities (PLN)",         "value": f"{total_commit/1e9:.2f} mld" if abs(total_commit) >= 1e9 else f"{total_commit/1e6:.1f}M",   "delta": "", "delta_positive": True},
    {"label": "Budget utilization",      "value": f"{budget_exec:.1f}%",        "delta": f"{budget_exec-100:+.1f}pp", "delta_positive": budget_exec <= 100},
    {"label": "Total exposure",          "value": f"{total_exposure/1e9:.2f} mld" if abs(total_exposure) >= 1e9 else f"{total_exposure/1e6:.1f}M", "delta": "", "delta_positive": True},
])

st.markdown("<br>", unsafe_allow_html=True)

# ── EAC / Earned Value ────────────────────────────────────────────────────────
cpi = total_actual / total_budget if total_budget > 0 else 1.0
eac = total_budget / cpi if cpi > 0 else total_budget
etc = eac - total_actual
vac = total_budget - eac

st.markdown("<p style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;'>EARNED VALUE</p>", unsafe_allow_html=True)
col_ev1, col_ev2, col_ev3 = st.columns(3)

def _fmt_pln(v):
    return f"{v/1e9:.2f} mld" if abs(v) >= 1e9 else f"{v/1e6:.1f}M"

with col_ev1:
    st.markdown(
        f"<div style='background:#1a1a1a;border:1px solid #333;border-radius:8px;padding:14px 18px;'>"
        f"<div style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>EAC (Szacunek całkowity)</div>"
        f"<div style='color:#fff;font-size:22px;font-weight:700;margin-top:4px;'>{_fmt_pln(eac)}</div>"
        f"</div>", unsafe_allow_html=True
    )
with col_ev2:
    st.markdown(
        f"<div style='background:#1a1a1a;border:1px solid #333;border-radius:8px;padding:14px 18px;'>"
        f"<div style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>ETC (Do poniesienia)</div>"
        f"<div style='color:#fff;font-size:22px;font-weight:700;margin-top:4px;'>{_fmt_pln(etc)}</div>"
        f"</div>", unsafe_allow_html=True
    )
with col_ev3:
    vac_color = "#90EE90" if vac >= 0 else "#E30613"
    st.markdown(
        f"<div style='background:#1a1a1a;border:1px solid #333;border-radius:8px;padding:14px 18px;'>"
        f"<div style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>VAC (Deviation końcowe)</div>"
        f"<div style='color:{vac_color};font-size:22px;font-weight:700;margin-top:4px;'>{_fmt_pln(vac)}</div>"
        f"</div>", unsafe_allow_html=True
    )
st.markdown("<br>", unsafe_allow_html=True)
info_tip("EAC = BAC/CPI — szacowany cost całkowity projektu przy obecnym tempie wykonania. VAC < 0 = przekroczenie budżetu.")

# ── S-Curve ───────────────────────────────────────────────────────────────────
section("Krzywa S — Kumulatywny budżet vs wykonanie + forecast EAC")
info_tip("Krzywa S pokazuje narastające costs w czasie. Deviation linii czerwonej od szarej = przekroczenie lub oszczędność budżetu. Przerywana = forecast EAC.")
df_scurve = df.copy()
df_scurve["MONTH"] = pd.to_datetime(df_scurve["PERIOD"]).dt.to_period("M").dt.to_timestamp()
monthly = df_scurve.groupby("MONTH")[["BUDGET_PLN", "ACTUAL_PLN"]].sum().reset_index().sort_values("MONTH")
monthly["CUM_BUDGET"] = monthly["BUDGET_PLN"].cumsum()
monthly["CUM_ACTUAL"] = monthly["ACTUAL_PLN"].cumsum()
# EAC projection: show trajectory at current CPI rate from midpoint onward
# Use same CPI as the Earned Value KPI section so EAC values are consistent
cpi_s = cpi  # reuse CPI from Earned Value section above (total_actual / total_budget)
eac_final = eac  # reuse EAC from Earned Value section (total_budget / cpi)
# Build EAC line from the midpoint of the date through the end + 6 future months.
# This makes the EAC divergence from budget visible even when CPI ≈ 1.
mid = len(monthly) // 2
eac_line_x = monthly["MONTH"].iloc[mid:].tolist()
# At each historical month, EAC projection = CUM_BUDGET * CPI (what we'd spend at this rate)
eac_line_y = (monthly["CUM_BUDGET"].iloc[mid:] * cpi_s).tolist()
# Extend 6 months into the future
last_month = monthly["MONTH"].iloc[-1]
last_cum_budget = monthly["CUM_BUDGET"].iloc[-1]
avg_monthly_budget = monthly["BUDGET_PLN"].mean()
for i in range(1, 7):
    eac_line_x.append(last_month + pd.DateOffset(months=i))
    projected_cum_budget = last_cum_budget + avg_monthly_budget * i
    eac_line_y.append(projected_cum_budget * cpi_s)
fig_sc = go.Figure()
# Extend budget line into future months too, so budget vs EAC divergence is visible
budget_ext_x = monthly["MONTH"].tolist()
budget_ext_y = monthly["CUM_BUDGET"].tolist()
for i in range(1, 7):
    budget_ext_x.append(last_month + pd.DateOffset(months=i))
    budget_ext_y.append(last_cum_budget + avg_monthly_budget * i)
fig_sc.add_trace(go.Scatter(x=budget_ext_x, y=[v/1e6 for v in budget_ext_y],
                            name="Cumulative. budget", line=dict(color="#444", width=2, dash="dot"), fill="tozeroy",
                            fillcolor="rgba(100,100,100,0.08)"))
fig_sc.add_trace(go.Scatter(x=monthly["MONTH"], y=monthly["CUM_ACTUAL"]/1e6,
                            name="Kumulat. wykonanie", line=dict(color="#E30613", width=2.5)))
fig_sc.add_trace(go.Scatter(x=eac_line_x, y=[v/1e6 for v in eac_line_y],
                            name="Forecast EAC", line=dict(color="#F5A623", width=2.5, dash="dash")))
# Add EAC endpoint annotation — use the same EAC value as the Earned Value KPIs
fig_sc.add_annotation(
    x=eac_line_x[-1], y=eac_line_y[-1]/1e6,
    text=f"EAC: {eac_final/1e6:.0f}M",
    showarrow=True, arrowhead=2, arrowcolor="#F5A623",
    font=dict(color="#F5A623", size=11),
    bgcolor="rgba(14,17,23,0.85)", bordercolor="#F5A623",
)
fig_sc.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                     xaxis_title="", yaxis_title="PLN mln (kumulatywnie)",
                     height=300, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig_sc, use_container_width=True)
st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row 1 ──────────────────────────────────────────────────────────────
col1, col2 = st.columns(2, gap="medium")

with col1:
    section("Budget vs Wykonanie vs Commitments — Monthly")
    info_tip("Szare słupki = budżet, czerwone = wykonanie, żółte = liabilities — grupowane wg montha.")
    df_m = df.copy()
    df_m["MONTH"] = pd.to_datetime(df_m["PERIOD"]).dt.to_period("M").dt.to_timestamp()
    trend = df_m.groupby("MONTH")[["BUDGET_PLN","ACTUAL_PLN","COMMITMENT_PLN"]].sum().reset_index()
    trend = trend.sort_values("MONTH")
    fig = go.Figure()
    fig.add_trace(go.Bar(x=trend["MONTH"], y=trend["BUDGET_PLN"]/1e6,
                         name="Budget", marker_color="#444"))
    fig.add_trace(go.Bar(x=trend["MONTH"], y=trend["ACTUAL_PLN"]/1e6,
                         name="Wykonanie", marker_color="#E30613"))
    fig.add_trace(go.Bar(x=trend["MONTH"], y=trend["COMMITMENT_PLN"]/1e6,
                         name="Commitments", marker_color="#F5A623", opacity=0.8))
    fig.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                      barmode="group", xaxis_title="", yaxis_title="PLN mln",
                      height=320, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    section("Costs wg podmiotu (wykonanie)")
    info_tip("Poziome słupki pokazują łączne wydatki rzeczywiste wg podmiotu ORLEN Group.")
    ent_costs = df.groupby("ENTITY")["ACTUAL_PLN"].sum().reset_index().sort_values("ACTUAL_PLN")
    fig2 = go.Figure(go.Bar(
        y=ent_costs["ENTITY"], x=ent_costs["ACTUAL_PLN"]/1e6,
        orientation="h", marker_color="#E30613",
        text=[f"{v:.1f}M" for v in ent_costs["ACTUAL_PLN"]/1e6], textposition="auto",
    ))
    fig2.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="PLN mln", yaxis_title="",
                       height=320, margin=dict(t=20, b=20))
    st.plotly_chart(fig2, use_container_width=True)

# ── ERP Source Breakdown ──────────────────────────────────────────────────────
col_erp1, col_erp2 = st.columns(2, gap="medium")

with col_erp1:
    section("Mix źródeł ERP — Wydatki rzeczywiste")
    info_tip("Kolory odróżniają moduły SAP: CO (controlling), MM (materiały), FI (finanse).")
    erp_agg = df.groupby("ERP_SOURCE")["ACTUAL_PLN"].sum().reset_index().sort_values("ACTUAL_PLN")
    erp_colors = {
        "SAP_CO": "#E30613", "SAP_MM": "#c41e1e",
        "SAP_FI": "#FF6B6B",
    }
    fig_erp = go.Figure(go.Bar(
        y=erp_agg["ERP_SOURCE"], x=erp_agg["ACTUAL_PLN"]/1e6,
        orientation="h",
        marker_color=[erp_colors.get(s, "#888") for s in erp_agg["ERP_SOURCE"]],
        text=[f"{v:.1f}M" for v in erp_agg["ACTUAL_PLN"]/1e6], textposition="auto",
    ))
    fig_erp.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                          xaxis_title="PLN mln", yaxis_title="",
                          height=280, margin=dict(t=20, b=20))
    st.plotly_chart(fig_erp, use_container_width=True)

with col_erp2:
    section("Podział wg kategorii — Wykonanie vs Budget")
    info_tip("Nałożone słupki: szary = budżet, czerwony = wykonanie — przekroczenie widoczne jako czerwony wystający.")
    cat = df.groupby("COST_CATEGORY")[["BUDGET_PLN","ACTUAL_PLN"]].sum().reset_index()
    cat = cat.sort_values("ACTUAL_PLN", ascending=True)
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(y=cat["COST_CATEGORY"], x=cat["BUDGET_PLN"]/1e6,
                          orientation="h", name="Budget", marker_color="#444"))
    fig3.add_trace(go.Bar(y=cat["COST_CATEGORY"], x=cat["ACTUAL_PLN"]/1e6,
                          orientation="h", name="Wykonanie", marker_color="#E30613"))
    fig3.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       barmode="overlay", xaxis_title="PLN mln", yaxis_title="",
                       height=280, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig3, use_container_width=True)

# ── Top Vendors + Waterfall ────────────────────────────────────────────────────
col5, col6 = st.columns(2, gap="medium")

with col5:
    section("Top 10 dostawców wg wydatków")
    info_tip("Ranking dostawców wg łącznych wydatków rzeczywistych w wybranym periodie.")
    vendors = df.groupby("VENDOR_NAME")["ACTUAL_PLN"].sum().reset_index()
    vendors = vendors.sort_values("ACTUAL_PLN", ascending=False).head(10)
    fig4 = go.Figure(go.Bar(
        y=vendors["VENDOR_NAME"], x=vendors["ACTUAL_PLN"]/1e6,
        orientation="h", marker_color="#c41e1e",
        text=[_fmt_pln(v) for v in vendors["ACTUAL_PLN"]], textposition="auto",
    ))
    fig4.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="PLN mln", yaxis_title="",
                       height=310, margin=dict(t=20, b=20))
    st.plotly_chart(fig4, use_container_width=True)

with col6:
    section("Kaskada wykorzystania budżetu — wg kategorii")
    info_tip("Czerwone = przekroczenie budżetu, zielone = oszczędność, niebieski = total netto.")
    cat_w = df.groupby("COST_CATEGORY")[["BUDGET_PLN","ACTUAL_PLN"]].sum().reset_index()
    cat_w["VARIANCE"] = cat_w["ACTUAL_PLN"] - cat_w["BUDGET_PLN"]
    measure  = ["relative"] * len(cat_w) + ["total"]
    x_labels = list(cat_w["COST_CATEGORY"]) + ["RAZEM"]
    y_vals   = list(cat_w["VARIANCE"]/1e6) + [cat_w["VARIANCE"].sum()/1e6]
    fig5 = go.Figure(go.Waterfall(
        orientation="v", measure=measure, x=x_labels, y=y_vals,
        connector={"line": {"color": "#555"}},
        increasing=dict(marker_color="#E30613"),
        decreasing=dict(marker_color="#90EE90"),
        totals=dict(marker_color="#29B5E8"),
    ))
    fig5.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="Deviation (PLN mln)",
                       height=310, margin=dict(t=20, b=20))
    st.plotly_chart(fig5, use_container_width=True)

with st.expander("Surowe data"):
    st.dateframe(df, use_container_width=True)
