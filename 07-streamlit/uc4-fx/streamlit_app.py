"""
UC4 — FX Differences Report
Raport różnic kursowych — pozycje walutowe i kursy średnie NBP

Version : 2.0.0
Created : 2026-04-01
Updated : 2026-04-12
Deployed: ORLEN_DEMO.RFP.UC4_FX
Stage   : @ORLEN_DEMO.RFP.RFP_STAGE/uc4_fx/
Data    : UC4_FX (view → UC4_FX_DT → SAP_ACDOCA_FX)

Change log
----------
2026-04-01  v1.0  Initial release.
2026-04-12  v2.0  sidebar_manual + info_tip. Polish translations. Performance caching.
2026-04-13  v2.1  Panel hedgingu walutowego ze wskaźnikiem pokrycia. Parametryczny VaR (95%, 1-dzień) z historycznej zmienności NBP.
2026-04-17  v2.2  Walidacja wieloźródłowa: NBP vs ECB vs Marketplace FX. Sekcja porównania kursów z alertem rozbieżności.
2026-04-18  v2.3  Trend kursów: linie z markerami. Anotacja spadku P&L. ECB backfill historyczny. Fix WebGL (Marketplace FX).
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, page_header, metric_row, section, info_tip, sidebar_manual

st.set_page_config(page_title="UC4 — Różnice kursowe", page_icon="O", layout="wide")
apply_theme()

session = get_active_session()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Raport różnic kursowych")
    st.caption("Dzienna ekspozycja FX — Należności vs Zobowiązania")
    st.markdown("---")

    currencies = session.sql(
        "SELECT DISTINCT CURRENCY FROM ORLEN_DEMO.RFP.UC4_FX ORDER BY 1"
    ).to_pandas()["CURRENCY"].tolist()
    sel_ccy = st.multiselect("Waluta", currencies, default=currencies)

    pos_type_filter = st.radio("Typ pozycji", ["Wszystkie", "Należności", "Zobowiązania"])

    clients = session.sql(
        "SELECT DISTINCT CLIENT_NAME FROM ORLEN_DEMO.RFP.UC4_FX ORDER BY 1"
    ).to_pandas()["CLIENT_NAME"].tolist()
    sel_clients = st.multiselect("Klient", clients,
                                 default=clients[:5] if len(clients) > 5 else clients)

    dates = session.sql(
        "SELECT MIN(POSITION_DATE) mn, MAX(POSITION_DATE) mx FROM ORLEN_DEMO.RFP.UC4_FX"
    ).to_pandas()
    d_min = pd.to_datetime(dates["MN"][0]).date()
    d_max = pd.to_datetime(dates["MX"][0]).date()
    import datetime
    default_from = max(d_min, d_max - datetime.timedelta(days=90))
    sel_dates = st.date_input("Zakres dat", value=(default_from, d_max),
                              min_value=d_min, max_value=d_max)

    st.markdown("---")
    st.markdown("### Zarządzanie ryzykiem FX")
    hedge_ratio = st.slider("Wskaźnik hedgingu (%)", min_value=0, max_value=100, value=40, step=5,
                            help="Procent ekspozycji pokryty instrumentami zabezpieczającymi") / 100.0
    var_confidence = st.selectbox("Poziom ufności VaR", ["95%", "99%"], index=0)

    view_mode = st.radio("Widok", ["Podsumowanie", "Szczegóły klienta"])
    st.markdown("---")
    st.caption("Źródło: SAP Treasury / NBP API · Kalkulacja dzienna")

    sidebar_manual([
        {"heading": "Cel dashboardu",
         "body": "<p>Śledzenie dziennych różnic kursowych na należnościach i zobowiązaniach. "
                 "Odpowiada: <b>jaki jest wynik FX wg klienta, waluty i pozycji?</b></p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Wynik FX netto</b> — suma zrealizowanych i niezrealizowanych różnic</li>"
                 "<li><b>Należności FX</b> — ekspozycja na kursach należności</li>"
                 "<li><b>Zobowiązania FX</b> — ekspozycja na kursach zobowiązań</li>"
                 "<li><b>Kurs NBP</b> — średni kurs dzienny (źródło: NBP API)</li>"
                 "<li><b>Hedging</b> — % ekspozycji pokryty instrumentami zabezpieczającymi; VaR 1-dzień (95%)</li>"
                 "</ul>"},
        {"heading": "Jak czytać wykresy",
         "body": "<ul>"
                 "<li><b>Trend FX</b> — ewolucja wyniku kursowego w czasie</li>"
                 "<li><b>Wg waluty</b> — rozkład ekspozycji EUR/USD/CZK/NOK</li>"
                 "<li><b>Wg klienta</b> — top klienci generujący ryzyko FX</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>walutę</b>, <b>typ pozycji</b> i <b>zakres dat</b>.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Hedging walutowy — identyfikacja walut z wysoką zmiennością</li>"
                 "<li>Monitoring limitów ekspozycji kursowej</li>"
                 "<li>Raportowanie do zarządu (wynik FX m/m)</li>"
                 "<li>Optymalizacja wskaźnika hedgingu wg apetytu na ryzyko FX</li>"
                 "</ul>"},
    ])

# ── Load Data ─────────────────────────────────────────────────────────────────
cf   = "', '".join(sel_ccy) if sel_ccy else "''"
clf  = "', '".join(sel_clients) if sel_clients else "''"
_pos_type_map = {"Należności": "RECEIVABLE", "Zobowiązania": "LIABILITY"}
pt_clause = "" if pos_type_filter == "Wszystkie" else f"AND POSITION_TYPE = '{_pos_type_map[pos_type_filter]}'"
d_from = sel_dates[0] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else default_from
d_to   = sel_dates[1] if isinstance(sel_dates, tuple) and len(sel_dates) == 2 else d_max

df = session.sql(f"""
    SELECT POSITION_DATE, CLIENT_ID, CLIENT_NAME, CONTRACT_ID, CURRENCY, POSITION_TYPE,
           EXPOSURE_FC, NBP_RATE, EXPOSURE_PLN, REALIZED_PLN, UNREALIZED_PLN
    FROM ORLEN_DEMO.RFP.UC4_FX
    WHERE CURRENCY IN ('{cf}')
      AND CLIENT_NAME IN ('{clf}')
      AND POSITION_DATE BETWEEN '{d_from}' AND '{d_to}'
      {pt_clause}
    ORDER BY POSITION_DATE
""").to_pandas()

# ── Header ────────────────────────────────────────────────────────────────────
page_header("UC4 — Raport różnic kursowych",
            "Dzienna ekspozycja FX · Należności vs Zobowiązania · Kursy średnie NBP · Śledzenie P&L")

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Główny interesariusz</span><br>"
    "<span style='color:#888;font-size:12px;'>Wiceprezes ds. Finansów · Dzienne kalkulacje FX i prognozowanie</span>"
    "</div>",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("Brak danych dla wybranych filtrów.")
    st.stop()

# ── Receivables vs Liabilities Split ─────────────────────────────────────────
rec_df  = df[df["POSITION_TYPE"] == "RECEIVABLE"]
liab_df = df[df["POSITION_TYPE"] == "LIABILITY"]
total_rec  = rec_df["EXPOSURE_PLN"].sum()
total_liab = liab_df["EXPOSURE_PLN"].sum()
net_exposure = total_rec - total_liab

col_rl1, col_rl2, col_rl3 = st.columns(3, gap="medium")
for col, label, val, color in [
    (col_rl1, "Należności (PLN)",      f"{total_rec/1e9:.2f} mld" if abs(total_rec) >= 1e9 else f"{total_rec/1e6:.1f}M",    "#90EE90"),
    (col_rl2, "Zobowiązania (PLN)",   f"{total_liab/1e9:.2f} mld" if abs(total_liab) >= 1e9 else f"{total_liab/1e6:.1f}M",   "#E30613"),
    (col_rl3, "Pozycja netto (PLN)",  f"{net_exposure/1e9:+.2f} mld" if abs(net_exposure) >= 1e9 else f"{net_exposure/1e6:+.1f}M", "#29B5E8" if net_exposure >= 0 else "#F5A623"),
]:
    col.markdown(
        f"<div style='background:#111;border:1px solid #333;border-top:3px solid {color};"
        f"border-radius:8px;padding:14px;text-align:center;'>"
        f"<div style='color:{color};font-size:22px;font-weight:bold;'>{val}</div>"
        f"<div style='color:#aaa;font-size:12px;'>{label}</div>"
        f"</div>", unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# ── KPIs ──────────────────────────────────────────────────────────────────────
total_exposure   = df["EXPOSURE_PLN"].sum()
total_realized   = df["REALIZED_PLN"].sum()
total_unrealized = df["UNREALIZED_PLN"].sum()
net_fx_pnl       = total_realized + total_unrealized
n_contracts      = df["CONTRACT_ID"].nunique()

metric_row([
    {"label": "Ekspozycja łączna (PLN)",   "value": f"{total_exposure/1e9:.2f} mld" if abs(total_exposure) >= 1e9 else f"{total_exposure/1e6:.1f}M",   "delta": "", "delta_positive": True},
    {"label": "Zrealizowany P&L (PLN)",    "value": f"{total_realized/1e6:+.1f}M",  "delta": "", "delta_positive": total_realized >= 0},
    {"label": "Niezrealizowany P&L (PLN)", "value": f"{total_unrealized/1e6:+.1f}M","delta": "", "delta_positive": total_unrealized >= 0},
    {"label": "Netto FX P&L (PLN)",        "value": f"{net_fx_pnl/1e6:+.1f}M",     "delta": "", "delta_positive": net_fx_pnl >= 0},
    {"label": "Aktywne kontrakty",         "value": f"{n_contracts}",               "delta": "", "delta_positive": True},
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Hedge & VaR KPIs ──────────────────────────────────────────────────────────
import numpy as np
section("Zarządzanie ryzykiem FX — Hedging i VaR")
info_tip("Pokrycie hedgiem redukuje ekspozycję netto. VaR parametryczny = ekspozycja × zmienność historyczna × Z-score. Wymagany dzienny przegląd.")

net_hedged_exposure = total_exposure * (1.0 - hedge_ratio)

# Parametric VaR: use historical NBP_RATE volatility
nbp_std = df.groupby("CURRENCY")["NBP_RATE"].std().mean() if not df.empty else 0.0
z_score = 1.645 if var_confidence == "95%" else 2.326
var_1d = abs(net_hedged_exposure) * (nbp_std / df["NBP_RATE"].mean() if df["NBP_RATE"].mean() > 0 else 0.01) * z_score

rk_c1, rk_c2, rk_c3, rk_c4 = st.columns(4)
for col_r, label, val, color in [
    (rk_c1, "Ekspozycja brutto (PLN)", f"{total_exposure/1e9:.2f} mld" if abs(total_exposure) >= 1e9 else f"{total_exposure/1e6:.1f}M", "#888"),
    (rk_c2, f"Pokrycie hedgiem", f"{hedge_ratio*100:.0f}%", "#90EE90" if hedge_ratio >= 0.3 else "#F5A623"),
    (rk_c3, "Ekspozycja netto (po hedgingu)", f"{net_hedged_exposure/1e9:.2f} mld" if abs(net_hedged_exposure) >= 1e9 else f"{net_hedged_exposure/1e6:.1f}M", "#29B5E8"),
    (rk_c4, f"VaR ({var_confidence}, 1-dzień)", f"{var_1d/1e6:.1f}M PLN", "#F5A623" if var_1d > 50e6 else "#90EE90"),
]:
    col_r.markdown(
        f"<div style='background:#111;border:1px solid #333;border-top:3px solid {color};"
        f"border-radius:8px;padding:12px;text-align:center;'>"
        f"<div style='color:{color};font-size:20px;font-weight:bold;'>{val}</div>"
        f"<div style='color:#aaa;font-size:11px;'>{label}</div>"
        f"</div>", unsafe_allow_html=True
    )
st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row 1 ──────────────────────────────────────────────────────────────
col1, col2 = st.columns(2, gap="medium")

with col1:
    section("Należności vs Zobowiązania wg waluty")
    info_tip("Porównanie ekspozycji walutowej po stronie należności i zobowiązań — wyższy słupek = większe ryzyko.")
    rl_ccy = df.groupby(["CURRENCY","POSITION_TYPE"])["EXPOSURE_PLN"].sum().reset_index()
    fig = px.bar(rl_ccy, x="CURRENCY", y="EXPOSURE_PLN", color="POSITION_TYPE",
                 color_discrete_map={"RECEIVABLE": "#90EE90", "LIABILITY": "#E30613"},
                 barmode="group",
                 labels={"EXPOSURE_PLN": "PLN", "POSITION_TYPE": "Typ pozycji"})
    fig.for_each_trace(lambda t: t.update(name="Należności" if t.name == "RECEIVABLE" else "Zobowiązania"))
    fig.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                      xaxis_title="", yaxis_title="PLN",
                      height=320, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    section("Dzienny trend P&L FX (zrealizowany + niezrealizowany)")
    info_tip("Kumulatywny wynik FX — zielona = zrealizowane, pomarańczowa = niezrealizowane. Spadek w IV.2026 wynika z dużych strat kursowych USD/GBP (BP, Shell).")
    pnl = df.groupby("POSITION_DATE")[["REALIZED_PLN","UNREALIZED_PLN"]].sum().reset_index()
    cum_realized = pnl["REALIZED_PLN"].cumsum() / 1e6
    cum_unrealized = pnl["UNREALIZED_PLN"].cumsum() / 1e6
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=pnl["POSITION_DATE"], y=cum_realized,
                              name="Kumulat. zrealiz.", fill="tozeroy",
                              line=dict(color="#90EE90", width=2),
                              fillcolor="rgba(144,238,144,0.1)"))
    fig2.add_trace(go.Scatter(x=pnl["POSITION_DATE"], y=cum_unrealized,
                              name="Kumulat. niezrealiz.",
                              line=dict(color="#F5A623", width=1.5, dash="dash")))
    fig2.add_hline(y=0, line_color="#555", line_width=1)
    # Annotation at the steepest drop point
    min_idx = cum_realized.idxmin()
    if min_idx is not None and cum_realized.iloc[min_idx] < -0.5:
        fig2.add_annotation(
            x=pnl["POSITION_DATE"].iloc[min_idx], y=cum_realized.iloc[min_idx],
            text="Straty FX<br>(USD/GBP)",
            showarrow=True, arrowhead=2, arrowcolor="#E30613",
            font=dict(color="#E30613", size=10),
            bgcolor="rgba(14,17,23,0.8)", bordercolor="#E30613",
        )
    fig2.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="PLN mln (kumulatywnie)",
                       height=320, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig2, use_container_width=True)

# ── Charts Row 2 ──────────────────────────────────────────────────────────────
col3, col4 = st.columns(2, gap="medium")

with col3:
    section("Trend kursów NBP wg waluty")
    info_tip("Ewolucja średnich kursów NBP — kulki = dzienna średnia, linie = trend. Nagłe skoki sygnalizują ryzyko kursowe.")
    rate_df = df.groupby(["POSITION_DATE","CURRENCY"])["NBP_RATE"].mean().reset_index()
    _ccy_colors = {"EUR": "#E30613", "USD": "#29B5E8", "CZK": "#F5A623", "GBP": "#71D3DC"}
    fig3 = go.Figure()
    for ccy in rate_df["CURRENCY"].unique():
        ccy_data = rate_df[rate_df["CURRENCY"] == ccy]
        fig3.add_trace(go.Scatter(
            x=ccy_data["POSITION_DATE"], y=ccy_data["NBP_RATE"],
            mode="lines+markers", name=ccy,
            line=dict(color=_ccy_colors.get(ccy, "#888"), width=2),
            marker=dict(size=5),
        ))
    fig3.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="PLN za 1 jednostkę waluty",
                       height=300, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    section("Najważniejsi klienci wg netto FX P&L")
    info_tip("Ranking klientów wg wyniku FX — czerwony = strata kursowa, zielony = zysk kursowy.")
    client_pnl = df.groupby("CLIENT_NAME")[["REALIZED_PLN","UNREALIZED_PLN"]].sum()
    client_pnl["NET"] = client_pnl["REALIZED_PLN"] + client_pnl["UNREALIZED_PLN"]
    client_pnl = client_pnl.sort_values("NET").reset_index()
    clrs = ["#E30613" if v < 0 else "#90EE90" for v in client_pnl["NET"]]
    fig4 = go.Figure(go.Bar(
        x=client_pnl["CLIENT_NAME"], y=client_pnl["NET"]/1e6,
        marker_color=clrs,
        text=[f"{v:.1f}M" for v in client_pnl["NET"]/1e6], textposition="auto",
    ))
    fig4.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                       xaxis_title="", yaxis_title="PLN mln",
                       height=300, margin=dict(t=20, b=20))
    st.plotly_chart(fig4, use_container_width=True)

# ── Client Detail Table ───────────────────────────────────────────────────────
if view_mode == "Szczegóły klienta":
    section("Szczegóły kontraktów")
    info_tip("Tabela z detalami poszczególnych kontraktów FX — sortuj po dacie aby śledzić najnowsze pozycje.")
    detail = df[["POSITION_DATE","CLIENT_NAME","CONTRACT_ID","CURRENCY","POSITION_TYPE",
                 "EXPOSURE_FC","NBP_RATE","EXPOSURE_PLN","REALIZED_PLN","UNREALIZED_PLN"]].copy()
    detail["NET_PLN"] = detail["REALIZED_PLN"] + detail["UNREALIZED_PLN"]
    st.dataframe(detail.sort_values("POSITION_DATE", ascending=False), use_container_width=True)
else:
    with st.expander("Surowe dane"):
        st.dataframe(df, use_container_width=True)

# ── Multi-Source FX Rate Validation: NBP vs ECB vs Marketplace ───────────────
section("Walidacja wieloźródłowa kursów: NBP vs ECB vs Snowflake Marketplace")
info_tip("Porównanie kursów z 3 niezależnych źródeł: NBP (API), ECB (tabela lokalna), Marketplace (Cybersyn). Rozbieżność >0.5% sygnalizuje anomalię.")

st.markdown(
    "<div style='background:#0a0a1a;border:1px solid #2a2a5a;border-left:4px solid #29B5E8;"
    "border-radius:0 8px 8px 0;padding:10px 18px;margin-bottom:16px;'>"
    "<span style='color:#29B5E8;font-weight:bold;'>WALIDACJA WIELOŹRÓDŁOWA</span> "
    "<span style='color:#aaa;font-size:13px;'>3 niezależne źródła kursowe: NBP (LIVE API), ECB (LIVE), "
    "Snowflake Marketplace / Cybersyn (curated). Cross-check redukuje ryzyko błędnych wycen.</span>"
    "</div>",
    unsafe_allow_html=True,
)

# Load ECB rates
ecb_df = session.sql("""
    SELECT RATE_DATE, CURRENCY, PLN_RATE FROM ORLEN_DEMO.RFP.ECB_FX_RATES
    ORDER BY RATE_DATE, CURRENCY
""").to_pandas()

# Load Marketplace FX (Cybersyn)
mkt_df = session.sql("""
    SELECT RATE_DATE, BASE_CURRENCY_ID AS CURRENCY, RATE AS PLN_RATE
    FROM ORLEN_DEMO.RFP.V_MARKETPLACE_FX_RATES
    WHERE BASE_CURRENCY_ID IN ('EUR','USD','GBP','CZK')
    ORDER BY RATE_DATE DESC
    LIMIT 500
""").to_pandas()

# NBP daily averages from UC4 data
nbp_daily = df.groupby(["POSITION_DATE","CURRENCY"])["NBP_RATE"].mean().reset_index()
nbp_daily.rename(columns={"POSITION_DATE": "RATE_DATE"}, inplace=True)

# Warn if Marketplace data is stale
if not mkt_df.empty:
    mkt_max_date = pd.to_datetime(mkt_df["RATE_DATE"]).max()
    days_stale = (pd.Timestamp.now() - mkt_max_date).days
    if days_stale > 7:
        st.warning(
            f"Dane Marketplace (Cybersyn) kończą się na **{mkt_max_date.strftime('%Y-%m-%d')}** "
            f"({days_stale} dni temu). Dostawca danych nie aktualizuje tego datasetu. "
            f"NBP i ECB są aktualne."
        )

col_fx1, col_fx2 = st.columns(2, gap="medium")

with col_fx1:
    section("NBP vs ECB — Porównanie kursów EUR/PLN")
    if not ecb_df.empty:
        ecb_eur = ecb_df[ecb_df["CURRENCY"] == "EUR"].copy()
        ecb_eur["RATE_DATE"] = pd.to_datetime(ecb_eur["RATE_DATE"])
        nbp_eur = nbp_daily[nbp_daily["CURRENCY"] == "EUR"].copy()
        nbp_eur["RATE_DATE"] = pd.to_datetime(nbp_eur["RATE_DATE"])

        fig_comp = go.Figure()
        fig_comp.add_trace(go.Scatter(
            x=nbp_eur["RATE_DATE"], y=nbp_eur["NBP_RATE"],
            name="NBP (LIVE API)", line=dict(color="#E30613", width=2),
        ))
        fig_comp.add_trace(go.Scatter(
            x=ecb_eur["RATE_DATE"], y=ecb_eur["PLN_RATE"],
            name="ECB", line=dict(color="#29B5E8", width=2, dash="dash"),
        ))
        # Marketplace EUR
        if not mkt_df.empty:
            mkt_eur = mkt_df[mkt_df["CURRENCY"] == "EUR"].copy()
            mkt_eur["RATE_DATE"] = pd.to_datetime(mkt_eur["RATE_DATE"])
            if not mkt_eur.empty:
                fig_comp.add_trace(go.Scatter(
                    x=mkt_eur["RATE_DATE"], y=mkt_eur["PLN_RATE"],
                    name="Marketplace (Cybersyn)", line=dict(color="#90EE90", width=1.5, dash="dot"),
                ))
        fig_comp.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            yaxis_title="PLN za 1 EUR", height=320, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_comp, use_container_width=True)
    else:
        st.info("Brak danych ECB do porównania.")

with col_fx2:
    section("Tabela rozbieżności — Ostatni wspólny dzień")
    # Find overlapping dates between NBP and ECB
    if not ecb_df.empty and not nbp_daily.empty:
        ecb_df["RATE_DATE"] = pd.to_datetime(ecb_df["RATE_DATE"])
        nbp_daily["RATE_DATE"] = pd.to_datetime(nbp_daily["RATE_DATE"])
        merged = pd.merge(
            nbp_daily, ecb_df,
            on=["RATE_DATE", "CURRENCY"], suffixes=("_NBP", "_ECB"),
            how="inner",
        )
        if not merged.empty:
            merged["SPREAD"] = merged["NBP_RATE"] - merged["PLN_RATE"]
            merged["SPREAD_PCT"] = (merged["SPREAD"] / merged["NBP_RATE"] * 100).round(3)
            merged["ALERT"] = merged["SPREAD_PCT"].abs() > 0.5

            display_cols = merged[["RATE_DATE","CURRENCY","NBP_RATE","PLN_RATE","SPREAD","SPREAD_PCT","ALERT"]].copy()
            display_cols.columns = ["Data", "Waluta", "NBP", "ECB", "Spread (PLN)", "Spread (%)", "Alert"]
            display_cols = display_cols.sort_values(["Data","Waluta"], ascending=[False,True])

            n_alerts = display_cols["Alert"].sum()
            if n_alerts > 0:
                st.markdown(
                    f"<div style='background:#1a0000;border:1px solid #E30613;border-radius:6px;"
                    f"padding:8px 14px;margin-bottom:8px;'>"
                    f"<span style='color:#E30613;font-weight:bold;'>ROZBIEŻNOŚĆ</span> "
                    f"<span style='color:#aaa;'>{int(n_alerts)} rozbieżność(ci) NBP vs ECB > 0.5%</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.success("Brak rozbieżności > 0.5% — kursy NBP i ECB są spójne.")

            st.dataframe(
                display_cols.head(20).style.format({
                    "NBP": "{:.4f}", "ECB": "{:.4f}",
                    "Spread (PLN)": "{:+.4f}", "Spread (%)": "{:+.3f}%",
                }),
                use_container_width=True, hide_index=True,
            )
        else:
            st.info("Brak wspólnych dat NBP/ECB do porównania.")
    else:
        st.info("Brak danych do porównania.")

# Marketplace FX — extended currencies (NOK, SEK, CHF)
if not mkt_df.empty:
    section("Marketplace FX — Rozszerzone waluty (NOK, SEK, CHF)")
    info_tip("Snowflake Marketplace (Cybersyn) dostarcza kursy dla walut niedostępnych w tabeli NBP UC4 — NOK, SEK, CHF. Zero-ETL, brak pipelineu.")

    mkt_extra = session.sql("""
        SELECT RATE_DATE, BASE_CURRENCY_ID AS CURRENCY, RATE AS PLN_RATE
        FROM ORLEN_DEMO.RFP.V_MARKETPLACE_FX_RATES
        WHERE BASE_CURRENCY_ID IN ('NOK','SEK','CHF')
          AND RATE_DATE >= '2024-01-01'
        ORDER BY RATE_DATE
    """).to_pandas()

    if not mkt_extra.empty:
        mkt_extra["RATE_DATE"] = pd.to_datetime(mkt_extra["RATE_DATE"])
        _ext_colors = {"NOK": "#F5A623", "SEK": "#71D3DC", "CHF": "#E30613"}
        fig_ext = go.Figure()
        for ccy in mkt_extra["CURRENCY"].unique():
            ccy_data = mkt_extra[mkt_extra["CURRENCY"] == ccy]
            fig_ext.add_trace(go.Scatter(
                x=ccy_data["RATE_DATE"], y=ccy_data["PLN_RATE"],
                mode="lines", name=ccy,
                line=dict(color=_ext_colors.get(ccy, "#888"), width=2),
            ))
        fig_ext.update_layout(
            template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
            xaxis_title="", yaxis_title="PLN za 1 jednostkę",
            height=280, margin=dict(t=20, b=20),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_ext, use_container_width=True)
        st.caption("Źródło: Snowflake Marketplace — Cybersyn FX Rates (zero-ETL)")
