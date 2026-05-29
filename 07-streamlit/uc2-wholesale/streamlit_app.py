"""
UC2 — Wholesale Volume Report
Wholesale volume report - daily performance vs fuel sales plan

Version : 2.1.0
Created : 2026-04-01
Updated : 2026-04-13
Deployed: ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE
Stage   : @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc2_wholesale/
Date    : UC2_WHOLESALE (view → UC2_WHOLESALE_DT → SAP_VBRP)

Change log
----------
2026-04-01  v1.0  Initial release.
2026-04-12  v2.0  sidebar_manual + info_tip. Polish translations. Performance caching.
2026-04-13 v2.1 Deviation decomposition (price/volume/mix waterfall). YoY comparison. Date cache.
2026-04-17 v2.2 Macro context from Snowflake Marketplace: fuel CPI, refinery PPI, oil industrial production.
"""

import numpy as np

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, page_header, metric_row, section, info_tip, sidebar_manual

st.set_page_config(page_title="UC2 — Wholesale report", page_icon="O", layout="wide")
apply_theme()

session = get_active_session()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Report hurtowy")
    st.caption("Refinery Sales Execution - Daily")
    st.markdown("---")

    products = session.sql(
        "SELECT DISTINCT PRODUCT_NAME FROM ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE ORDER BY 1"
    ).to_pandas()["PRODUCT_NAME"].tolist()
    sel_products = st.multiselect("Producty", products, default=products)

    segments = session.sql(
        "SELECT DISTINCT CUSTOMER_SEGMENT FROM ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE ORDER BY 1"
    ).to_pandas()["CUSTOMER_SEGMENT"].tolist()
    sel_segments = st.multiselect("Customer segment", segments, default=segments)

    dates = session.sql(
        "SELECT MIN(REPORT_DATE) mn, MAX(REPORT_DATE) mx FROM ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE"
    ).to_pandas()
    d_min = pd.to_datetime(dates["MN"][0]).date()
    d_max = pd.to_datetime(dates["MX"][0]).date()
    # Default: last 90 days for performance
    import datetime
    default_from = max(d_min, d_max - datetime.timedelta(days=90))
    sel_dates = st.date_input("Date range", value=(default_from, d_max),
                              min_value=d_min, max_value=d_max)

    plan_type = st.radio("Porównaj z", ["Operational plan", "Financial plan"])
    plan_col  = "VOLUME_PLAN_OPS_T" if plan_type == "Operational plan" else "VOLUME_PLAN_FIN_T"

    st.markdown("---")
    deviation_threshold = st.slider("Próg alertu (deviation %)", 5, 25, 10, step=5)
    st.caption("Source: ERP rafineryjny / SAP · Aktualizacje dayne")

    sidebar_manual([
        {"heading": "Target dashboardu",
         "body": "<p>Monitoring daily wholesale sales vs. operational and financial plans."
                 "It answers the question: <b>is sales consistent with plans?</b></p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Sales volume</b> — dayna/miesięczna ilość (tony)</li>"
                 "<li><b>Operational plan</b> — cel produkcyjny rafinerii</li>"
                 "<li><b>Financial plan</b> — cel budżetowy salesy</li>"
                 "<li><b>Deviation</b> — % różnicy plan vs wykonanie</li>"
                 "</ul>"},
        {"heading": "How to read charts",
         "body": "<ul>"
                 "<li><b>Trend salesy</b> — linia wykonania vs linie planów</li>"
                 "<li><b>Odchylenia</b> — słupki powyżej 0 = powyżej planu</li>"
                 "<li><b>Rozkład productowy</b> — udział grup productowych w volumeie</li>"
                 "<li><b>Waterfall</b> — dekompozycja odchyleń: efekt volumeu, prices i miksu productowego</li>"
                 "<li><b>YoY</b> — delty year do yearu widoczne na KPI (volume, przychody)</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>product</b>, <b>zakres dat</b> i kliknij <b>Apply filters</b>.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Korekta planu produkcyjnego przy odchyleniach > 5%</li>"
                 "<li>Optymalizacja miksu productowego rafinerii</li>"
                 "<li>Alerts niedorealizacji dla VP Downstream</li>"
                 "</ul>"},
    ])

# ── Load Date ─────────────────────────────────────────────────────────────────
pf     = "', '".join(sel_products) if sel_products else "''"
sf     = "', '".join(sel_segments) if sel_segments else "''"
d_from = sel_dates[0] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else default_from
d_to   = sel_dates[1] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else d_max

df = session.sql(f"""
    SELECT REPORT_DATE, PRODUCT_CODE, PRODUCT_NAME, CUSTOMER_SEGMENT,
           VOLUME_ACTUAL_T, VOLUME_PLAN_OPS_T, VOLUME_PLAN_FIN_T,
           PRICE_PLN_T, MARGIN_PLN_T, REVENUE_PLN
    FROM ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE
    WHERE PRODUCT_NAME IN ('{pf}')
      AND CUSTOMER_SEGMENT IN ('{sf}')
      AND REPORT_DATE BETWEEN '{d_from}' AND '{d_to}'
    ORDER BY REPORT_DATE
""").to_pandas()

# ── Header ────────────────────────────────────────────────────────────────────
page_header("UC2 — Wholesale report", "Realization of refining sales vs. Operational and financial plan - Daily granulation")

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Key stakeholder</span><br>"
    "<span style='color:#888;font-size:12px;'>VP ds. Downstream · Hurtowe producty rafineryjne</span>"
    "</div>",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No date available for selected filters.")
    st.stop()

# ── YoY date (shifted -1 year) ───────────────────────────────────────────────
yoy_df = session.sql(f"""
    SELECT REPORT_DATE, PRODUCT_NAME,
           VOLUME_ACTUAL_T, {plan_col} AS PLAN_VOL, PRICE_PLN_T, REVENUE_PLN
    FROM ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE
    WHERE PRODUCT_NAME IN ('{pf}')
      AND CUSTOMER_SEGMENT IN ('{sf}')
      AND REPORT_DATE BETWEEN DATEADD('year', -1, '{d_from}'::DATE) AND DATEADD('year', -1, '{d_to}'::DATE)
""").to_pandas()

# ── KPIs ──────────────────────────────────────────────────────────────────────
total_actual  = df["VOLUME_ACTUAL_T"].sum()
total_plan    = df[plan_col].sum()
execution_pct = (total_actual / total_plan * 100) if total_plan > 0 else 0
total_rev     = df["REVENUE_PLN"].sum()
avg_margin    = df["MARGIN_PLN_T"].mean()

# YoY deltas
yoy_vol = yoy_df["VOLUME_ACTUAL_T"].sum() if not yoy_df.empty else 0
yoy_rev = yoy_df["REVENUE_PLN"].sum() if not yoy_df.empty else 0
vol_yoy_pct = ((total_actual - yoy_vol) / yoy_vol * 100) if yoy_vol > 0 else 0
rev_yoy_pct = ((total_rev - yoy_rev) / yoy_rev * 100) if yoy_rev > 0 else 0

plan_short = "Oper." if plan_type == "Operational plan" else "Fin."
metric_row([
    {"label": "Volume rzeczywisty (T)",     "value": f"{total_actual:,.0f}",
     "delta": f"YoY {vol_yoy_pct:+.1f}%" if yoy_vol > 0 else "", "delta_positive": vol_yoy_pct >= 0},
    {"label": f"Plan ({plan_short}) (T)",    "value": f"{total_plan:,.0f}",
     "delta": "", "delta_positive": True},
    {"label": "Plan execution",            "value": f"{execution_pct:.1f}%",
     "delta": f"{execution_pct-100:+.1f}pp", "delta_positive": execution_pct >= 100},
    {"label": "Total revenues (PLN)",      "value": f"{total_rev/1e9:.2f} mld" if abs(total_rev) >= 1e9 else f"{total_rev/1e6:.1f}M",
     "delta": f"YoY {rev_yoy_pct:+.1f}%" if yoy_rev > 0 else "", "delta_positive": rev_yoy_pct >= 0},
    {"label": "Wed. margin (PLN/T)",           "value": f"{avg_margin:,.0f}",
     "delta": "", "delta_positive": avg_margin > 0},
])

# ── Deviation Alert Panel ─────────────────────────────────────────────────────
df["EXEC_PCT"] = (df["VOLUME_ACTUAL_T"] / df[plan_col] * 100).fillna(0)
df["DEVIATION_PP"] = df["EXEC_PCT"] - 100
alerts = df[df["DEVIATION_PP"].abs() > deviation_threshold]

if not alerts.empty:
    over  = (alerts["DEVIATION_PP"] > 0).sum()
    under = (alerts["DEVIATION_PP"] < 0).sum()
    st.markdown(
        f"<div style='background:#1a0000;border:1px solid #E30613;border-radius:8px;"
        f"padding:10px 18px;margin:16px 0;'>"
        f"<span style='color:#E30613;font-weight:bold;'>ALERT ODCHYLEŃ</span> "
        f"<span style='color:#aaa;font-size:13px;'>{len(alerts):,} rekordów dailych przekracza "
        f"±{deviation_threshold}% threshold -"
        f"<span style='color:#90EE90;'>{over} powyżej planu</span> / "
        f"<span style='color:#E30613;'>{under} poniżej planu</span></span>"
        f"</div>",
        unsafe_allow_html=True,
    )
    with st.expander(f"Alert details - {len(alerts)} records > ±{deviation_threshold}%"):
        disp = alerts[["REPORT_DATE","PRODUCT_NAME","CUSTOMER_SEGMENT",
                        "VOLUME_ACTUAL_T", plan_col, "DEVIATION_PP"]].copy()
        disp["DEVIATION_PP"] = disp["DEVIATION_PP"].round(1)
        disp = disp.sort_values("DEVIATION_PP")
        st.dateframe(disp, use_container_width=True)
else:
    st.success(f"No deviations above ±{deviation_threshold}% in the selected period.")

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row 1 ──────────────────────────────────────────────────────────────
col1, col2 = st.columns(2, gap="medium")

with col1:
    section("Wykonanie vs Plan — Trend volumeu")
    info_tip("Słupki to wykonanie, linia przerywana to plan — deviation widoczne jako różnica między nimi.")
    trend = df.groupby("REPORT_DATE")[["VOLUME_ACTUAL_T", plan_col]].sum().reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=trend["REPORT_DATE"], y=trend["VOLUME_ACTUAL_T"],
                         name="Wykonanie", marker_color="#E30613"))
    fig.add_trace(go.Scatter(x=trend["REPORT_DATE"], y=trend[plan_col],
                             name="Plan", mode="lines",
                             line=dict(color="#29B5E8", width=2, dash="dash")))
    fig.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                      xaxis_title="", yaxis_title="Tony", height=320,
                      margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    section("Przychody wg productu")
    info_tip("Słupki poziome pokazują łączne przychody w PLN mln — sortowanie rosnąco.")
    rev_prod = df.groupby("PRODUCT_NAME")["REVENUE_PLN"].sum().reset_index().sort_values("REVENUE_PLN", ascending=True)
    fig2 = go.Figure(go.Bar(
        x=rev_prod["REVENUE_PLN"] / 1e6,
        y=rev_prod["PRODUCT_NAME"],
        orientation="h",
        marker_color="#E30613",
    ))
    fig2.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="Przychody (PLN mln)", yaxis_title="",
                       height=320, margin=dict(t=20, b=20))
    st.plotly_chart(fig2, use_container_width=True)

# ── Charts Row 2 ──────────────────────────────────────────────────────────────
col3, col4 = st.columns(2, gap="medium")

with col3:
    section("Plan execution wg segmentu")
    info_tip("Zielony ≥95%, żółty ≥85%, czerwony <85% — linia 100% = pełna realizacja.")
    seg = df.groupby("CUSTOMER_SEGMENT")[["VOLUME_ACTUAL_T", plan_col]].sum().reset_index()
    seg["EXECUTION_PCT"] = seg["VOLUME_ACTUAL_T"] / seg[plan_col] * 100
    colors = ["#90EE90" if v >= 95 else ("#F5A623" if v >= 85 else "#E30613")
              for v in seg["EXECUTION_PCT"]]
    fig3 = go.Figure(go.Bar(
        x=seg["CUSTOMER_SEGMENT"], y=seg["EXECUTION_PCT"],
        marker_color=colors,
        text=[f"{v:.1f}%" for v in seg["EXECUTION_PCT"]], textposition="auto",
    ))
    fig3.add_hline(y=100, line_dash="dot", line_color="#fff", annotation_text="100%")
    fig3.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="Realizacja %", height=300,
                       margin=dict(t=20, b=20))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    section("Margin na tonę — Comparison productów")
    info_tip("Zielone słupki = margin dodatnia, czerwone = ujemna — sortowanie rosnące.")
    margin_prod = df.groupby("PRODUCT_NAME")["MARGIN_PLN_T"].mean().reset_index().sort_values("MARGIN_PLN_T")
    clrs = ["#E30613" if v < 0 else "#90EE90" for v in margin_prod["MARGIN_PLN_T"]]
    fig4 = go.Figure(go.Bar(
        x=margin_prod["PRODUCT_NAME"], y=margin_prod["MARGIN_PLN_T"],
        marker_color=clrs,
        text=[f"{v:.0f}" for v in margin_prod["MARGIN_PLN_T"]], textposition="auto",
    ))
    fig4.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="PLN / Tona",
                       height=300, margin=dict(t=20, b=20))
    st.plotly_chart(fig4, use_container_width=True)

# ── Heatmap ────────────────────────────────────────────────────────────────────
section("Map cieplna realizacji — Product × Month")
info_tip("Zielony = realizacja ≥100%, czerwony = znacznie poniżej planu — value w komórce to %.")
df["MONTH"] = pd.to_datetime(df["REPORT_DATE"]).dt.strftime("%Y-%m")
heat = df.groupby(["MONTH","PRODUCT_NAME"])[["VOLUME_ACTUAL_T", plan_col]].sum().reset_index()
heat["PCT"] = (heat["VOLUME_ACTUAL_T"] / heat[plan_col] * 100).fillna(0)
pivot = heat.pivot(index="PRODUCT_NAME", columns="MONTH", values="PCT").fillna(0)
fig5 = px.imshow(pivot, color_continuous_scale=["#E30613","#F5A623","#90EE90"],
                 zmin=70, zmax=115, text_auto=".0f",
                 labels=dict(color="Realizacja %"))
fig5.update_layout(template="plotly_dark", paper_bgcolor="#0e1117",
                   height=250, margin=dict(t=20, b=20),
                   xaxis_title="", yaxis_title="")
st.plotly_chart(fig5, use_container_width=True)

# ── Variance Decomposition — Revenue ─────────────────────────────────────────
section("Dekompozycja odchyleń przychodów — Efekt prices / volumeu / miksu")
info_tip("Waterfall pokazuje ile z różnicy przychodu resulta ze zmian volumeu, ile z prices, a ile z miksu productowego. Czerwone = ujemny wpływ, zielone = dodatni.")

# Per-product aggregation for variance analysis
vd = df.groupby("PRODUCT_NAME").agg(
    vol_act=("VOLUME_ACTUAL_T", "sum"),
    vol_plan=(plan_col, "sum"),
    rev_act=("REVENUE_PLN", "sum"),
    price_act=("PRICE_PLN_T", "mean"),
).reset_index()
# Derive plan price (revenue_actual / vol_actual gives actual price; use avg across all products as reference)
avg_ref_price = vd["rev_act"].sum() / vd["vol_act"].sum() if vd["vol_act"].sum() > 0 else 1

vd["rev_plan"] = vd["vol_plan"] * avg_ref_price
vd["volume_effect"] = (vd["vol_act"] - vd["vol_plan"]) * avg_ref_price
vd["price_effect"] = (vd["price_act"] - avg_ref_price) * vd["vol_act"]
vd["mix_effect"] = vd["rev_act"] - vd["rev_plan"] - vd["volume_effect"] - vd["price_effect"]

vol_eff_total = vd["volume_effect"].sum()
price_eff_total = vd["price_effect"].sum()
mix_eff_total = vd["mix_effect"].sum()
total_var = vol_eff_total + price_eff_total + mix_eff_total

fig_var = go.Figure(go.Waterfall(
    orientation="v",
    measure=["absolute", "relative", "relative", "relative", "total"],
    x=["Revenue Plan", "Efekt volumeu", "Efekt prices", "Efekt miksu", "Revenue Item"],
    y=[vd["rev_plan"].sum() / 1e6, vol_eff_total / 1e6, price_eff_total / 1e6,
       mix_eff_total / 1e6, (vd["rev_plan"].sum() + total_var) / 1e6],
    connector={"line": {"color": "#555"}},
    increasing=dict(marker_color="#90EE90"),
    decreasing=dict(marker_color="#E30613"),
    totals=dict(marker_color="#29B5E8"),
    text=[f"{v:.1f}M" for v in [vd["rev_plan"].sum() / 1e6, vol_eff_total / 1e6,
          price_eff_total / 1e6, mix_eff_total / 1e6, (vd["rev_plan"].sum() + total_var) / 1e6]],
    textposition="outside",
))
fig_var.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                      yaxis_title="PLN mln", height=320, margin=dict(t=20, b=20))
st.plotly_chart(fig_var, use_container_width=True)

# ── Export ────────────────────────────────────────────────────────────────────
col_exp, _ = st.columns([1, 3])
with col_exp:
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download CSV",
        date=csv,
        file_name=f"uc2_hurtowy_{d_from}_{d_to}.csv",
        mime="text/csv",
    )

with st.expander("Surowe data"):
    st.dateframe(df, use_container_width=True)

# ── Macro Context — Snowflake Marketplace Economic Indicators ────────────────
section("Kontekst makroekonomiczny — Snowflake Marketplace")
info_tip("Wskaźniki CPI paliw i PPI rafinerii z Marketplace (Cybersyn/FRED) — czy wzrost przychodów to efekt volumeu, czy inflacji?")

st.markdown(
    "<div style='background:#0a0a1a;border:1px solid #2a2a5a;border-left:4px solid #29B5E8;"
    "border-radius:0 8px 8px 0;padding:10px 18px;margin-bottom:16px;'>"
    "<span style='color:#29B5E8;font-weight:bold;'>WZBOGACENIE MARKETPLACE</span> "
    "<span style='color:#aaa;font-size:13px;'>Wskaźniki ekonomiczne z Snowflake Marketplace (Cybersyn) "
    "— zero-ETL, natychmiastowy access do danych FRED/BLS/EIA.</span>"
    "</div>",
    unsafe_allow_html=True,
)

macro_df = session.sql("""
    SELECT VARIABLE_NAME, INDICATOR_DATE, VALUE, UNIT
    FROM ORLEN_ENGLISH_DEMO.RFP.V_MARKETPLACE_ECONOMIC_INDICATORS
    WHERE INDICATOR_DATE >= '2022-01-01'
      AND (
        VARIABLE_NAME ILIKE '%CPI%fuel oil%Monthly%1982%Not seasonally%'
        OR VARIABLE_NAME ILIKE '%petroleum refiner%Inventories:%Not seasonally%'
        OR VARIABLE_NAME ILIKE '%Industrial Production%Crude processing--gross%Monthly%Seasonally%'
        OR VARIABLE_NAME ILIKE '%Value of Shipments%Petroleum Refineries%Seasonally%'
      )
    ORDER BY INDICATOR_DATE
""").to_pandas()

if not macro_df.empty:
    macro_df["INDICATOR_DATE"] = pd.to_datetime(macro_df["INDICATOR_DATE"])

    col_m1, col_m2 = st.columns(2, gap="medium")

    with col_m1:
        section("CPI paliwa & Value salesy rafinerii (USA)")
        cpi = macro_df[macro_df["VARIABLE_NAME"].str.contains("CPI", case=False)]
        shipments = macro_df[macro_df["VARIABLE_NAME"].str.contains("Value of Shipments", case=False)]

        fig_macro = go.Figure()
        if not cpi.empty:
            fig_macro.add_trace(go.Scatter(
                x=cpi["INDICATOR_DATE"], y=cpi["VALUE"],
                name="CPI: olej opałowy (indeks)", line=dict(color="#E30613", width=2),
            ))
        if not shipments.empty:
            fig_macro.add_trace(go.Scatter(
                x=shipments["INDICATOR_DATE"], y=shipments["VALUE"],
                name="Sales: rafinerie naftowe", yaxis="y2",
                line=dict(color="#29B5E8", width=2, dash="dash"),
            ))
        fig_macro.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis=dict(title="Indeks CPI"),
            yaxis2=dict(title="USD", overlaying="y", side="right") if not shipments.empty else {},
            height=300, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_macro, use_container_width=True)

    with col_m2:
        section("Production przemysłowa — Processsing ropy (USA)")
        ip = macro_df[macro_df["VARIABLE_NAME"].str.contains("Crude processing", case=False)]
        inv = macro_df[macro_df["VARIABLE_NAME"].str.contains("Inventories", case=False)]

        fig_ip = go.Figure()
        if not ip.empty:
            fig_ip.add_trace(go.Scatter(
                x=ip["INDICATOR_DATE"], y=ip["VALUE"],
                name="Production przem.: processing ropy", line=dict(color="#90EE90", width=2),
            ))
        if not inv.empty:
            fig_ip.add_trace(go.Scatter(
                x=inv["INDICATOR_DATE"], y=inv["VALUE"],
                name="Inventories rafinerii", yaxis="y2",
                line=dict(color="#F5A623", width=1.5, dash="dot"),
            ))
        fig_ip.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis=dict(title="Indeks (2017=100)"),
            yaxis2=dict(title="USD", overlaying="y", side="right") if not inv.empty else {},
            height=300, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_ip, use_container_width=True)

    st.caption("Source: Snowflake Marketplace — Cybersyn / FRED / BLS / EIA (zero-ETL)")
else:
    st.info("No data makroekonomicznych z Marketplace — sprawdź accessność bazy SNOWFLAKE_PUBLIC_DATA_FREE.")
