"""UC6 - Upstream Operations Report
E&P mining, resources, CAPEX/OPEX with double presentation: functional currency vs PLN.
Multi-currency asset portfolio reporting: Czech Republic (CZK), Poland (PLN), Estonia (EUR).
Stakeholder: Vice President of Upstream · Multi-currency E&P reporting.

Changelog
----------
2026-04-17 v2.0 Enrichment with SODIR (Norwegian Petroleum Directorate) date - tab"Norweskie pola (SODIR)"with actual production of the Gina Krog field (ORLEN Upstream Norway 41.3%) + benchmark vs UC6 ​​portfolio.
2026-04-18 v2.1 Change of the field from Troldhaugen to Gina Krog (ORLEN asset), adding annotation about ORLEN's share."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, page_header, metric_row, section, info_tip, sidebar_manual

st.set_page_config(page_title="UC6 — Report operacyjny Upstream", page_icon="O", layout="wide")
apply_theme()

session = get_active_session()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Operacje Upstream")
    st.caption("Zasoby węglowodorowe — E&P")
    st.markdown("---")

    biz_lines = session.sql(
        "SELECT DISTINCT BUSINESS_LINE FROM ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM ORDER BY 1"
    ).to_pandas()["BUSINESS_LINE"].tolist()
    sel_biz = st.multiselect(
        "Linia biznesowa",
        biz_lines, default=biz_lines
    )

    countries = session.sql(
        "SELECT DISTINCT COUNTRY FROM ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM ORDER BY 1"
    ).to_pandas()["COUNTRY"].tolist()
    sel_country = st.multiselect("Country", countries, default=countries)

    asset_types = session.sql(
        "SELECT DISTINCT ASSET_TYPE FROM ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM ORDER BY 1"
    ).to_pandas()["ASSET_TYPE"].tolist()
    sel_asset = st.multiselect("Type aktywa", asset_types, default=asset_types)

    currency_display = st.radio("Currency prezentacji", [
        "USD (reportowa)", "PLN (grupowa)", "Currency funkcjonalna (lokalna)"
    ])

    dates = session.sql(
        "SELECT MIN(QUARTER_DATE) mn, MAX(QUARTER_DATE) mx FROM ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM"
    ).to_pandas()
    d_min = pd.to_datetime(dates["MN"][0]).date()
    d_max = pd.to_datetime(dates["MX"][0]).date()
    sel_dates = st.date_input("Zakres quarterów", value=(d_min, d_max),
                              min_value=d_min, max_value=d_max)
    st.markdown("---")
    st.caption("Source: ORLEN Upstream SCADA · HFM · Słowniki Excel")
    sidebar_manual([
        ("Cel", "Multi-currency operational reporting of the Upstream segment - mining, 2P resources, CAPEX/OPEX by assets converted into PLN, USD or functional currency."),
        ("Metryki", "Production (boe/d), 2P resources (mmboe), total CAPEX, revenues in the selected currency, EBITDA margin."),
        ("Wykresy", "CAPEX vs OPEX by country, 2P resources by asset type, quarterly mining trend, leaderboard by field."),
        ("Filtry", "Linia biznesowa, country, typ aktywa, currency prezentacji (USD/PLN/lokalna), zakres dat quarterlych."),
        ("Decyzje", "Identification of assets with low productivity, optimization of CAPEX allocation, comparison of margins between countries."),
    ])

# Currency column selector
if currency_display == "PLN (grupowa)":
    rev_col, ebitda_col = "REVENUE_PLN", "EBITDA_PLN"
    cur_label, cur_unit = "PLN", "PLN"
elif currency_display == "Currency funkcjonalna (lokalna)":
    rev_col, ebitda_col = "REVENUE_FC", "EBITDA_FC"
    cur_label, cur_unit = "FC", "currency lokalna"
else:
    rev_col, ebitda_col = "REVENUE_MUSD", "EBITDA_MUSD"
    cur_label, cur_unit = "USD", "$M"

# ── Load Date ──────────────────────────────────────────────────────────────────
biz_f     = "', '".join(sel_biz) if sel_biz else "''"
country_f = "', '".join(sel_country) if sel_country else "''"
asset_f   = "', '".join(sel_asset) if sel_asset else "''"
d_from    = sel_dates[0] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else d_min
d_to      = sel_dates[1] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else d_max

df = session.sql(f"""
    SELECT QUARTER_DATE, COUNTRY, FIELD_NAME, BUSINESS_LINE, ASSET_TYPE,
           PRODUCTION_BOED, RESERVES_2P_MMBOE,
           REVENUE_MUSD, CAPEX_MUSD, OPEX_USD_BOE, EBITDA_MUSD,
           REVENUE_PLN, EBITDA_PLN,
           REVENUE_FC, EBITDA_FC, FUNCTIONAL_CURRENCY
    FROM ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM
    WHERE BUSINESS_LINE IN ('{biz_f}')
      AND COUNTRY IN ('{country_f}')
      AND ASSET_TYPE IN ('{asset_f}')
      AND QUARTER_DATE BETWEEN '{d_from}' AND '{d_to}'
    ORDER BY QUARTER_DATE
""").to_pandas()

# ── Header ─────────────────────────────────────────────────────────────────────
page_header(
    "UC6 — Report operacyjny Upstream",
    "Wielowalutowe reportowanie E&P — Wydobycie, zasoby 2P, CAPEX/OPEX wg aktywów"
)

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Key stakeholder</span><br>"
    "<span style='color:#888;font-size:12px;'>VP ds. Upstream · Wielowalutowe reportowanie E&P</span>"
    "</div>",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No date available for selected filters.")
    st.stop()

# Functional-currency info box
if currency_display == "Currency funkcjonalna (lokalna)":
    fc_desc = ", ".join(
        [f"{r['COUNTRY']}: {r['FUNCTIONAL_CURRENCY']}"
         for _, r in df[["COUNTRY","FUNCTIONAL_CURRENCY"]].drop_duplicates().iterrows()]
    )
    st.info(f"Functional currencies by asset: {fc_desc}")

# ── Helper: smart formatting ──────────────────────────────────────────────────
def _fmt(val, signed=False):
    """Format value as mld (>=1B) or M (<1B)."""
    if abs(val) >= 1e9:
        return f"{val/1e9:+.2f} mld" if signed else f"{val/1e9:.2f} mld"
    return f"{val/1e6:+.1f}M" if signed else f"{val/1e6:.1f}M"

# ── KPIs ───────────────────────────────────────────────────────────────────────
total_prod    = df["PRODUCTION_BOED"].sum()
total_2p      = df["RESERVES_2P_MMBOE"].sum()
total_capex   = df["CAPEX_MUSD"].sum()  # always in MUSD
total_rev     = df[rev_col].sum()
total_ebitda  = df[ebitda_col].sum()
ebitda_margin = (total_ebitda / total_rev * 100) if total_rev != 0 else 0

metric_row([
    {"label": "Wydobycie (boe/d)",       "value": f"{total_prod:,.0f}", "delta": "", "delta_positive": True},
    {"label": "Zasoby 2P (mmboe)",       "value": f"{total_2p:.1f}",   "delta": "", "delta_positive": True},
    {"label": "Total CAPEX ($)",         "value": f"{total_capex/1e3:.2f} mld" if total_capex >= 1e3 else f"{total_capex:.1f}M",
     "delta": "", "delta_positive": True},
    {"label": f"Przychody ({cur_label})", "value": _fmt(total_rev), "delta": "", "delta_positive": True},
    {"label": "EBITDA margin",            "value": f"{ebitda_margin:.1f}%", "delta": "", "delta_positive": ebitda_margin > 0},
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row 1 ──────────────────────────────────────────────────────────────
col1, col2 = st.columns(2, gap="medium")

with col1:
    section("CAPEX vs OPEX/boe wg countryu")
    info_tip("Comparison łącznych nakładów inwestycyjnych (CAPEX) z jednostkowym costem operacyjnym (OPEX/boe) w podziale na countrye.")
    country_agg = df.groupby("COUNTRY").agg({
        "CAPEX_MUSD": "sum", "OPEX_USD_BOE": "mean"
    }).reset_index().sort_values("CAPEX_MUSD", ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=country_agg["COUNTRY"], x=country_agg["CAPEX_MUSD"],
        orientation="h", name="CAPEX ($M)", marker_color="#E30613",
        text=[f"{v:.1f}M" for v in country_agg["CAPEX_MUSD"]], textposition="auto",
    ))
    fig.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                      xaxis_title="$M", yaxis_title="",
                      height=320, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    section("Zasoby 2P wg typu aktywa")
    info_tip("Rozkład potwierdzonych i prawdopodobnych zasobów (2P) w podziale na typ aktywa — gas, oil, mixed.")
    asset_res = df.groupby("ASSET_TYPE")["RESERVES_2P_MMBOE"].sum().reset_index()
    asset_res = asset_res.sort_values("RESERVES_2P_MMBOE", ascending=True)
    fig2 = go.Figure(go.Bar(
        y=asset_res["ASSET_TYPE"], x=asset_res["RESERVES_2P_MMBOE"],
        orientation="h", marker_color="#29B5E8",
        text=[f"{v:.1f}" for v in asset_res["RESERVES_2P_MMBOE"]], textposition="auto",
    ))
    fig2.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="mmboe", yaxis_title="",
                       height=320, margin=dict(t=20, b=20))
    st.plotly_chart(fig2, use_container_width=True)

# ── Production Trend ──────────────────────────────────────────────────────────
section("Trend wydobycia kwartalnego wg countryu")
info_tip("Wykres warstwowy pokazujący ewolucję wydobycia w czasie z podziałem na countrye — identyfikacja trendów spadkowych lub wzrostowych.")
prod_q = df.groupby(["QUARTER_DATE","COUNTRY"])["PRODUCTION_BOED"].sum().reset_index()
fig3 = px.area(prod_q, x="QUARTER_DATE", y="PRODUCTION_BOED", color="COUNTRY",
               template="plotly_dark", height=320,
               labels={"QUARTER_DATE": "", "PRODUCTION_BOED": "boe/d"})
fig3.update_layout(paper_bgcolor="#0e1117", plot_bgcolor="#111",
                   xaxis_title="", yaxis_title="boe/d",
                   margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig3, use_container_width=True)

# ── Field-level table ─────────────────────────────────────────────────────────
section("Podsumowanie resultów wg aktywów")
info_tip("Tabela szczegółowa z resultami finansowymi i operacyjnymi dla każdego pola — służy do porównań i benchmarkingu aktywów.")
field_summary = df.groupby(["FIELD_NAME","COUNTRY","ASSET_TYPE"]).agg({
    "PRODUCTION_BOED": "mean",
    "RESERVES_2P_MMBOE": "last",
    rev_col: "sum",
    "CAPEX_MUSD": "sum",
    "OPEX_USD_BOE": "mean",
    ebitda_col: "sum",
}).reset_index()
field_summary.columns = [
    "Aktywo", "Country", "Type", "Wydobycie (boe/d)",
    "Zasoby 2P", f"Przychody ({cur_label})",
    "CAPEX ($M)", "OPEX ($/boe)", f"EBITDA ({cur_label})"
]
st.dateframe(
    field_summary.style.format({
        "Wydobycie (boe/d)": "{:,.0f}",
        "Zasoby 2P": "{:.1f}",
        f"Przychody ({cur_label})": "{:,.1f}",
        "CAPEX ($M)": "{:.1f}",
        "OPEX ($/boe)": "{:.1f}",
        f"EBITDA ({cur_label})": "{:,.1f}",
    }),
    use_container_width=True
)

# ── SODIR — Norwegian Petroleum Directorate — Real Production Date ───────────
import numpy as np

section("Norweskie pola — Data SODIR (Norwegian Petroleum Directorate)")
info_tip("Actual production date from the Norwegian Petroleum Directorate (Sodir) - Gina Krog field. ORLEN Upstream Norway holds 41.3% of shares (operator: Equinor). Source: SODIR register (public date).")

st.markdown(
    "<div style='background:#0a1a0a;border:1px solid #2a5a2a;border-left:4px solid #90EE90;"
    "border-radius:0 8px 8px 0;padding:10px 18px;margin-bottom:16px;'>"
    "<span style='color:#90EE90;font-weight:bold;'>LIVE DATA</span> "
    "<span style='color:#aaa;font-size:13px;'>Production z rejestru Sodir (dawniej NPD) — "
    "official Norwegian government date, updated monthly.</span>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    "<div style='background:#1a0a0a;border:1px solid #5a2a2a;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:10px 18px;margin-bottom:16px;'>"
    "<span style='color:#E30613;font-weight:bold;'>BENCHMARK ZEWNĘTRZNY</span> "
    "<span style='color:#aaa;font-size:13px;'>Pole <b>Gina Krog</b> — Morze Północne, blok 15/5. "
    "Operator: Equinor Energy AS (58.7%). <b>ORLEN Upstream Norway: 41.3% shares.</b>"
    "Production od 2017 r. Pole w fazie plateau gasowego, spadek produkcji ropy. "
    "Hub Sleipner — ~30% produkcji ORLEN w Norwegii.</span>"
    "</div>",
    unsafe_allow_html=True,
)

npd_df = session.sql("""
    SELECT REPORT_MONTH, FIELD_NAME, COUNTRY,
           OIL_NET_MILL_SM3, GAS_NET_BILL_SM3, WATER_MILL_SM3,
           OIL_GROSS_MILL_SM3, NGL_GROSS_MILL_SM3, COND_GROSS_MILL_SM3,
           SOURCE
    FROM ORLEN_ENGLISH_DEMO.RFP.NPD_PRODUCTION
    ORDER BY REPORT_MONTH
""").to_pandas()

if npd_df.empty:
    st.info("No data SODIR.")
else:
    npd_df["REPORT_MONTH"] = pd.to_datetime(npd_df["REPORT_MONTH"])
    # Convert Sm3 to boe (1 Sm3 oil ≈ 6.29 boe; 1 bill Sm3 gas = 6.29e9 boe / 1e9 = 6.29 boe)
    npd_df["OIL_NET_BOE"] = npd_df["OIL_NET_MILL_SM3"] * 1e6 * 6.29
    npd_df["TOTAL_GROSS_SM3"] = (
        npd_df["OIL_GROSS_MILL_SM3"].fillna(0)
        + npd_df["NGL_GROSS_MILL_SM3"].fillna(0)
        + npd_df["COND_GROSS_MILL_SM3"].fillna(0)
    )

    col_n1, col_n2, col_n3, col_n4 = st.columns(4)
    total_oil_net = npd_df["OIL_NET_MILL_SM3"].sum()
    latest_month = npd_df["REPORT_MONTH"].max()
    n_months = len(npd_df)
    latest_oil = npd_df.loc[npd_df["REPORT_MONTH"] == latest_month, "OIL_NET_MILL_SM3"].sum()

    col_n1.metric("Pole", npd_df["FIELD_NAME"].iloc[0])
    col_n2.metric("Łączna production netto", f"{total_oil_net:.3f} mln Sm³")
    col_n3.metric("Last month", latest_month.strftime("%Y-%m"))
    col_n4.metric("Months of date", str(n_months))

    col_s1, col_s2 = st.columns(2, gap="medium")

    with col_s1:
        section("Monthly net oil production (million Sm³)")
        fig_npd = go.Figure()
        fig_npd.add_trace(go.Bar(
            x=npd_df["REPORT_MONTH"], y=npd_df["OIL_NET_MILL_SM3"],
            name="Oil netto", marker_color="#90EE90",
            text=[f"{v:.4f}" for v in npd_df["OIL_NET_MILL_SM3"]],
            textposition="auto",
        ))
        if npd_df["WATER_MILL_SM3"].sum() > 0:
            fig_npd.add_trace(go.Scatter(
                x=npd_df["REPORT_MONTH"], y=npd_df["WATER_MILL_SM3"],
                name="Woda (mln Sm³)", yaxis="y2",
                line=dict(color="#29B5E8", width=1.5, dash="dot"),
            ))
        fig_npd.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis=dict(title="mln Sm³"),
            yaxis2=dict(title="Woda (mln Sm³)", overlaying="y", side="right") if npd_df["WATER_MILL_SM3"].sum() > 0 else {},
            height=320, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_npd, use_container_width=True)

    with col_s2:
        section("Production brutto — Oil + NGL + Kondensat")
        fig_gross = go.Figure()
        for col_name, label, color in [
            ("OIL_GROSS_MILL_SM3", "Oil brutto", "#E30613"),
            ("NGL_GROSS_MILL_SM3", "NGL", "#F5A623"),
            ("COND_GROSS_MILL_SM3", "Kondensat", "#29B5E8"),
        ]:
            vals = npd_df[col_name].fillna(0)
            if vals.sum() > 0:
                fig_gross.add_trace(go.Bar(
                    x=npd_df["REPORT_MONTH"], y=vals,
                    name=label, marker_color=color,
                ))
        fig_gross.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            barmode="stack", yaxis_title="mln Sm³",
            height=320, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_gross, use_container_width=True)

    # Gas production chart — Gina Krog is primarily a gas field
    gas_date = npd_df[npd_df["GAS_NET_BILL_SM3"].notna() & (npd_df["GAS_NET_BILL_SM3"] > 0)]
    if not gas_date.empty:
        section("Miesięczna sales gasu netto (mld Sm³)")
        fig_gas = go.Figure()
        fig_gas.add_trace(go.Bar(
            x=gas_date["REPORT_MONTH"], y=gas_date["GAS_NET_BILL_SM3"],
            name="Gas netto", marker_color="#F5A623",
            text=[f"{v:.3f}" for v in gas_date["GAS_NET_BILL_SM3"]],
            textposition="auto",
        ))
        fig_gas.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis_title="mld Sm³", height=320, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_gas, use_container_width=True)

    # Benchmark: SODIR monthly production vs UC6 quarterly average for Norway context
    section("Benchmark: Production SODIR vs portfolio UC6")
    info_tip("Comparison rzeczywistej produkcji Gina Krog (SODIR, ORLEN 41,3%) ze średnią kwartalną portfolioa UC6. Data SODIR stanowią zewnętrzny benchmark publiczny.")

    # Aggregate NPD to quarterly for comparison
    npd_df["QUARTER"] = npd_df["REPORT_MONTH"].dt.to_period("Q").dt.to_timestamp()
    npd_q = npd_df.groupby("QUARTER").agg(
        OIL_NET=("OIL_NET_BOE", "mean"),  # avg daily equivalent in quarter
    ).reset_index()
    npd_q["OIL_NET_BOED"] = npd_q["OIL_NET"] / 30  # rough monthly→daily

    # UC6 quarterly total
    uc6_q = df.groupby("QUARTER_DATE")["PRODUCTION_BOED"].sum().reset_index()
    uc6_q["QUARTER_DATE"] = pd.to_datetime(uc6_q["QUARTER_DATE"])

    fig_bench = go.Figure()
    fig_bench.add_trace(go.Bar(
        x=uc6_q["QUARTER_DATE"], y=uc6_q["PRODUCTION_BOED"],
        name="UC6 portfolio (syntetyczny)", marker_color="#E30613", opacity=0.7,
    ))
    fig_bench.add_trace(go.Scatter(
        x=npd_q["QUARTER"], y=npd_q["OIL_NET_BOED"],
        name="Gina Krog SODIR (rzeczywisty, benchmark)", mode="lines+markers",
        line=dict(color="#90EE90", width=3),
        marker=dict(size=8),
    ))
    fig_bench.update_layout(
        template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
        yaxis_title="boe/d", height=320, margin=dict(t=20, b=20),
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_bench, use_container_width=True)

    # External benchmark annotation
    st.markdown(
        "<div style='background:#111;border:1px solid #333;border-radius:8px;padding:10px 18px;margin-top:8px;'>"
        "<span style='color:#90EE90;'>📊</span> "
        "<span style='color:#aaa;font-size:12px;'>"
        "<b>Gina Krog</b> — zewnętrzny benchmark publiczny z rejestru SODIR (Norwegian Offshore Directorate). "
        "Data rzeczywiste, nie syntetyczne. ORLEN Upstream Norway posiada 41,3% udziałów w polu. "
        "Hub Sleipner odpowiada za ~30% całkowitej produkcji ORLEN w Norwegii (>40 mln boe/year)."
        "</span></div>",
        unsafe_allow_html=True,
    )

    with st.expander("Surowe data SODIR"):
        st.dateframe(npd_df.drop(columns=["OIL_NET_BOE","TOTAL_GROSS_SM3","QUARTER"], errors="ignore"), use_container_width=True)
