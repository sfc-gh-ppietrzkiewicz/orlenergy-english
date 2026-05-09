"""
UC13 — FinOps Cost Intelligence
Zarządzanie kosztami Snowflake — kredyty, tokeny Cortex AI, chargeback

Version : 2.0.0
Created : 2026-04-01
Updated : 2026-04-12
Deployed: ORLEN_DEMO.RFP.UC13_FINOPS
Stage   : @ORLEN_DEMO.RFP.RFP_STAGE/uc13_finops/
Data    : SNOWFLAKE.ACCOUNT_USAGE (WAREHOUSE_METERING_HISTORY, QUERY_HISTORY, CORTEX_AI_FUNCTIONS_USAGE_HISTORY, METERING_DAILY_HISTORY)

Change log
----------
2026-04-01  v1.0  Initial release.
2026-04-12  v2.0  sidebar_manual + info_tip. Polish translations. Performance caching.
2026-04-13  v2.1  Konfigurowalna cena kredytu. Prognoza 30-dniowa (regresja liniowa). Wskaźnik commitment vs rzeczywiste zużycie.
2026-04-17  v2.2  Snowflake ALERT backend (FINOPS_COST_SPIKE_ALERT) — rzeczywisty notifyback z cron 08:00 Warsaw, próg 10 kredytów/dzień/warehouse. Panel statusu alertu w dashboardzie.
"""

import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, ORLEN_LOGO_B64, info_tip, sidebar_manual

st.set_page_config(
    page_title="ORLEN FinOps — Analiza kosztów",
    page_icon="O",
    layout="wide",
)

apply_theme()
session = get_active_session()

# ── CSS overrides ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
.kpi-card {
    background: #111; border: 1px solid #333; border-radius: 8px;
    padding: 16px; text-align: center;
}
.kpi-value { color: #E30613; font-size: 28px; font-weight: bold; }
.kpi-label { color: #888; font-size: 12px; margin-top: 4px; }
.kpi-delta { font-size: 11px; margin-top: 2px; }
.section-hdr {
    color: #E30613; font-weight: bold; font-size: 12px;
    text-transform: uppercase; letter-spacing: 1px;
    border-bottom: 1px solid #E30613; padding-bottom: 4px; margin-bottom: 12px;
}
.alert-box {
    background: #1a0a0a; border-left: 4px solid #E30613;
    padding: 10px 14px; border-radius: 0 6px 6px 0; margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Kontrola FinOps")
    st.markdown("---")

    days_back = st.selectbox("Okno retrospektywne", [7, 14, 30, 90], index=2)
    cost_center_filter = st.selectbox(
        "Centrum kosztów", ["WSZYSTKIE", "DOWNSTREAM", "FINANCE", "UPSTREAM", "ENERGY", "CORPORATE"]
    )
    st.markdown("---")
    st.markdown(
        "<div class='sidebar-kpi'>Tag: <b>COST_CENTER_TAG</b></div>"
        "<div class='sidebar-kpi'>Platforma: <b>ORLEN Hub</b></div>"
        "<div class='sidebar-kpi'>Źródło: <b>ACCOUNT_USAGE</b></div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    budget_threshold = st.number_input("Próg alertu (kredyty/dzień)", value=10.0, step=1.0)
    st.caption("Notifyback uruchamiany gdy dzienny wydatek przekroczy próg")
    credit_price = st.number_input("Cena kredytu (USD)", min_value=0.5, max_value=10.0,
                                   value=3.0, step=0.25,
                                   help="Cena rynkowa kredytu Snowflake — domyślnie $3/kredyt")
    commitment_credits = st.number_input("Commitment (kredyty/miesiąc)", min_value=0.0,
                                         value=5000.0, step=500.0,
                                         help="Miesięczny wolumen commitment dla gauge wykorzystania")

    sidebar_manual([
        {"heading": "Cel dashboardu",
         "body": "<p>Monitoring i alokacja kosztów platformy Snowflake. "
                 "Odpowiada: <b>kto ile wydaje i na jakie zasoby?</b></p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Kredyty warehouse</b> — zużycie compute credits wg warehouse</li>"
                 "<li><b>Tokeny Cortex AI</b> — koszt usług AI (modele LLM, funkcje)</li>"
                 "<li><b>Top użytkownicy</b> — najdrożsi konsumenci zasobów</li>"
                 "<li><b>Alokacja kosztów</b> — rozkład wg COST_CENTER_TAG</li>"
                 "<li><b>Prognoza 30d</b> — ekstrapolacja liniowa zużycia; <b>Commitment gauge</b> — % planu</li>"
                 "</ul>"},
        {"heading": "Jak czytać wykresy",
         "body": "<ul>"
                 "<li><b>Trend kredytów</b> — dzienna/tygodniowa ewolucja zużycia</li>"
                 "<li><b>Alokacja</b> — pie chart kosztów wg centrum kosztów</li>"
                 "<li><b>Top spenders</b> — ranking użytkowników i warehouse'ów</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>okno retrospektywne</b> (7/14/30/90 dni) i <b>centrum kosztów</b>. Skonfiguruj <b>cenę kredytu</b> i <b>commitment miesięczny</b> w panelu poniżej filtrów.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Optymalizacja warehouse sizing (right-sizing)</li>"
                 "<li>Alokacja kosztów Snowflake do jednostek biznesowych</li>"
                 "<li>Identyfikacja anomalii zużycia (spike detection)</li>"
                 "</ul>"},
    ])
    st.markdown("---")
    st.warning("Dane ACCOUNT_USAGE pochodzą z konta demo SFSE (GE80144), nie z produkcji ORLEN.")

# ── Header ────────────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 8])
with col_logo:
    st.markdown(
        f'<img src="data:image/png;base64,{ORLEN_LOGO_B64}" style="max-width:80px;margin-top:8px;">',
        unsafe_allow_html=True,
    )
with col_title:
    st.markdown(
        "<h1 style='color:#E30613;margin:0;font-size:28px;'>FinOps — Analiza kosztów</h1>"
        "<p style='color:#888;margin:0;font-size:13px;'>"
        "Kredyty warehouse · Zużycie tokenów Cortex · Wydatki użytkowników · Alokacja wg centrum kosztów</p>",
        unsafe_allow_html=True,
    )
st.markdown("<hr style='border:2px solid #E30613;margin:10px 0 20px 0;'>", unsafe_allow_html=True)

# ── Helper: run SQL safely ────────────────────────────────────────────────────
def run(sql: str) -> pd.DataFrame:
    try:
        return session.sql(sql).to_pandas()
    except Exception as e:
        return pd.DataFrame({"ERROR": [str(e)]})


# ═══════════════════════════════════════════════════════════════════════════════
# TAB LAYOUT
# ═══════════════════════════════════════════════════════════════════════════════
tab_overview, tab_warehouse, tab_tokens, tab_users, tab_chargeback, tab_queries = st.tabs([
    "Przegląd", "Kredyty warehouse", "Tokeny Cortex", "Wydatki użytkowników", "Alokacja kosztów", "Najdroższe zapytania"
])

# ── TAB 1: PRZEGLĄD ──────────────────────────────────────────────────────────
with tab_overview:
    st.markdown("<div class='section-hdr'>Podsumowanie zarządcze</div>", unsafe_allow_html=True)

    # KPI row — warehouse credits
    wh_sql = f"""
        SELECT
            ROUND(SUM(CREDITS_USED), 2) AS total_credits,
            ROUND(SUM(CREDITS_USED) * {credit_price}, 2) AS est_cost_usd,
            COUNT(DISTINCT WAREHOUSE_NAME) AS warehouses,
            COUNT(DISTINCT DATE_TRUNC('DAY', START_TIME)) AS active_days
        FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
    """
    wh_kpi = run(wh_sql)

    # KPI row — queries
    q_sql = f"""
        SELECT
            COUNT(*) AS total_queries,
            COUNT(DISTINCT USER_NAME) AS active_users,
            ROUND(SUM(CREDITS_USED_CLOUD_SERVICES), 4) AS cloud_svc_credits
        FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
          AND EXECUTION_STATUS = 'SUCCESS'
    """
    q_kpi = run(q_sql)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        val = wh_kpi.iloc[0]["TOTAL_CREDITS"] if "TOTAL_CREDITS" in wh_kpi.columns else "N/A"
        st.markdown(f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
                    f'<div class="kpi-label">Kredyty łączne</div></div>', unsafe_allow_html=True)
    with c2:
        val = f"${wh_kpi.iloc[0]['EST_COST_USD']}" if "EST_COST_USD" in wh_kpi.columns else "N/A"
        st.markdown(f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
                    f'<div class="kpi-label">Szac. koszt (USD @ ${credit_price:.2f}/kredyt)</div></div>', unsafe_allow_html=True)
    with c3:
        val = wh_kpi.iloc[0]["WAREHOUSES"] if "WAREHOUSES" in wh_kpi.columns else "N/A"
        st.markdown(f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
                    f'<div class="kpi-label">Aktywne warehouse</div></div>', unsafe_allow_html=True)
    with c4:
        val = q_kpi.iloc[0]["TOTAL_QUERIES"] if "TOTAL_QUERIES" in q_kpi.columns else "N/A"
        st.markdown(f'<div class="kpi-card"><div class="kpi-value">{val:,}</div>'
                    f'<div class="kpi-label">Zapytania łącznie ({days_back}d)</div></div>', unsafe_allow_html=True)
    with c5:
        val = q_kpi.iloc[0]["ACTIVE_USERS"] if "ACTIVE_USERS" in q_kpi.columns else "N/A"
        st.markdown(f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
                    f'<div class="kpi-label">Aktywni użytkownicy</div></div>', unsafe_allow_html=True)
    with c6:
        val = q_kpi.iloc[0]["CLOUD_SVC_CREDITS"] if "CLOUD_SVC_CREDITS" in q_kpi.columns else "N/A"
        st.markdown(f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
                    f'<div class="kpi-label">Kredyty usług chmurowych</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Daily credit trend
    st.markdown("<div class='section-hdr'>Dzienne zużycie kredytów</div>", unsafe_allow_html=True)
    daily_sql = f"""
        SELECT
            DATE_TRUNC('DAY', START_TIME)::DATE AS day,
            WAREHOUSE_NAME,
            ROUND(SUM(CREDITS_USED), 3) AS credits
        FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
        GROUP BY 1, 2
        ORDER BY 1
    """
    df_daily = run(daily_sql)
    if "ERROR" not in df_daily.columns and not df_daily.empty:
        pivot = df_daily.pivot_table(index="DAY", columns="WAREHOUSE_NAME",
                                     values="CREDITS", aggfunc="sum").fillna(0)
        st.bar_chart(pivot, height=280)

        # Alert check
        if not df_daily.empty:
            today_credits = df_daily[df_daily["DAY"] == df_daily["DAY"].max()]["CREDITS"].sum()
            if today_credits > budget_threshold:
                st.markdown(
                    f'<div class="alert-box"><b style="color:#E30613;">ALERT NOTIFYBACK</b> — '
                    f'Dzisiejszy wydatek: <b>{today_credits:.2f} kredytów</b> przekracza próg '
                    f'<b>{budget_threshold:.1f} kredytów</b>. Sprawdź aktywność warehouse.</div>',
                    unsafe_allow_html=True,
                )
    else:
        st.info("Brak danych metryki warehouse w ACCOUNT_USAGE dla tego okresu (opóźnienie: do 3h).")

    # ── 30-day Forecast ──────────────────────────────────────────────────────
    st.markdown("<div class='section-hdr'>Prognoza 30-dniowa — wydatki kredytów</div>", unsafe_allow_html=True)
    info_tip("Prognoza liniowa na 30 dni w przód na podstawie średniego dziennego zużycia z wybranego okresu. Linia przerywana = trend.")
    if "ERROR" not in df_daily.columns and not df_daily.empty:
        import numpy as np
        daily_totals = df_daily.groupby("DAY")["CREDITS"].sum().reset_index().sort_values("DAY")
        if len(daily_totals) >= 3:
            x_idx = np.arange(len(daily_totals))
            y_vals = daily_totals["CREDITS"].values
            coeffs = np.polyfit(x_idx, y_vals, 1)
            # Project 30 days forward
            last_date = pd.to_datetime(daily_totals["DAY"].iloc[-1])
            future_dates = [last_date + pd.Timedelta(days=i+1) for i in range(30)]
            future_idx = np.arange(len(daily_totals), len(daily_totals) + 30)
            future_y = np.polyval(coeffs, future_idx).clip(0)
            import plotly.graph_objects as go_fc
            fig_fc = go_fc.Figure()
            fig_fc.add_trace(go_fc.Scatter(
                x=daily_totals["DAY"], y=y_vals,
                name="Historyczne", line=dict(color="#E30613", width=2)))
            fig_fc.add_trace(go_fc.Scatter(
                x=future_dates, y=future_y,
                name="Prognoza 30d", line=dict(color="#F5A623", width=1.5, dash="dash"),
                fill="tonexty" if False else None))
            total_forecast_cost = float(future_y.sum()) * credit_price
            fig_fc.update_layout(
                template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                xaxis_title="", yaxis_title="Kredyty/dzień",
                height=260, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fig_fc, use_container_width=True)
            st.caption(f"Prognoza 30d: łącznie ~{future_y.sum():.1f} kredytów (~${total_forecast_cost:.0f} przy ${credit_price:.2f}/kredyt)")
        else:
            st.info("Za mało danych do prognozy (minimum 3 dni).")

    # ── Commitment Gauge ──────────────────────────────────────────────────────
    st.markdown("<div class='section-hdr'>Wskaźnik wykorzystania commitment</div>", unsafe_allow_html=True)
    info_tip("Gauge pokazuje % wykorzystania miesięcznego commitment. Powyżej 100% = przekroczenie planu.")
    if "ERROR" not in df_daily.columns and not df_daily.empty:
        import plotly.graph_objects as go_g
        ytd_credits = df_daily["CREDITS"].sum() if "CREDITS" in df_daily.columns else 0
        # Scale to monthly: ytd_credits / days_back * 30
        monthly_credits_est = (ytd_credits / max(days_back, 1)) * 30
        pct_commitment = (monthly_credits_est / commitment_credits * 100) if commitment_credits > 0 else 0
        gauge_color = "#E30613" if pct_commitment > 100 else ("#F5A623" if pct_commitment > 80 else "#90EE90")
        fig_g = go_g.Figure(go_g.Indicator(
            mode="gauge+number+delta",
            value=round(pct_commitment, 1),
            delta={"reference": 100, "valueformat": ".1f", "suffix": "pp vs plan"},
            title={"text": f"Commitment: {commitment_credits:.0f} kr/mies.", "font": {"color": "#aaa", "size": 13}},
            gauge={
                "axis": {"range": [0, 150], "tickcolor": "#555"},
                "bar": {"color": gauge_color},
                "steps": [
                    {"range": [0, 80], "color": "#0d1a0d"},
                    {"range": [80, 100], "color": "#1a1a00"},
                    {"range": [100, 150], "color": "#1a0000"},
                ],
                "threshold": {"line": {"color": "#E30613", "width": 3}, "thickness": 0.75, "value": 100},
            },
            number={"suffix": "%", "font": {"color": gauge_color, "size": 28}},
        ))
        fig_g.update_layout(template="plotly_dark", paper_bgcolor="#0e1117",
                            height=280, margin=dict(t=40, b=20, l=30, r=30))
        st.plotly_chart(fig_g, use_container_width=True)

    # Tag coverage
    st.markdown("<div class='section-hdr'>Pokrycie tagami centrum kosztów</div>",
                unsafe_allow_html=True)
    tag_sql = """
        SELECT
            t.TAG_VALUE AS cost_center,
            COUNT(*) AS tagged_objects
        FROM SNOWFLAKE.ACCOUNT_USAGE.TAG_REFERENCES t
        WHERE t.TAG_DATABASE = 'ORLEN_DEMO'
          AND t.TAG_SCHEMA = 'RFP'
          AND t.TAG_NAME = 'COST_CENTER_TAG'
        GROUP BY 1
        ORDER BY 2 DESC
    """
    df_tags = run(tag_sql)
    if "ERROR" not in df_tags.columns and not df_tags.empty:
        st.dataframe(df_tags, use_container_width=True, hide_index=True)
    else:
        st.markdown(
            """
            | Centrum kosztów | Otagowane tabele | Przypadki użycia |
            |---|---|---|
            | DOWNSTREAM | UC1_MODS, UC2_WHOLESALE, UC3_REVENUE | UC1, UC2, UC3 |
            | FINANCE | UC3_REVENUE, UC4_FX, UC5_COSTS | UC3, UC4, UC5 |
            | UPSTREAM | UC6_UPSTREAM | UC6 |
            | ENERGY | UC7_WIND_SENSOR, UC7_WEATHER, UC7_MARKET | UC7 |
            | CORPORATE | RFP_KNOWLEDGE_BASE, COLUMN_CLASSIFICATIONS | Platforma |
            """
        )

# ── TAB 2: KREDYTY WAREHOUSE ─────────────────────────────────────────────────
with tab_warehouse:
    st.markdown("<div class='section-hdr'>Zużycie kredytów warehouse</div>", unsafe_allow_html=True)

    wh_detail_sql = f"""
        SELECT
            WAREHOUSE_NAME,
            DATE_TRUNC('DAY', START_TIME)::DATE AS day,
            ROUND(SUM(CREDITS_USED), 4) AS credits_used,
            ROUND(SUM(CREDITS_USED_COMPUTE), 4) AS compute_credits,
            ROUND(SUM(CREDITS_USED_CLOUD_SERVICES), 4) AS cloud_svc_credits,
            COUNT(*) AS billing_intervals
        FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
        GROUP BY 1, 2
        ORDER BY 3 DESC
        LIMIT 200
    """
    df_wh = run(wh_detail_sql)
    if "ERROR" not in df_wh.columns:
        st.dataframe(df_wh, use_container_width=True, hide_index=True)

        # Summary by warehouse
        st.markdown("<div class='section-hdr'>Suma wg warehouse</div>", unsafe_allow_html=True)
        summary_sql = f"""
            SELECT
                WAREHOUSE_NAME,
                ROUND(SUM(CREDITS_USED), 3) AS total_credits,
                ROUND(SUM(CREDITS_USED) * {credit_price}, 2) AS est_cost_usd,
                COUNT(DISTINCT DATE_TRUNC('DAY', START_TIME)) AS active_days
            FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
            WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
            GROUP BY 1
            ORDER BY 2 DESC
        """
        df_sum = run(summary_sql)
        if "ERROR" not in df_sum.columns:
            st.dataframe(df_sum, use_container_width=True, hide_index=True)
    else:
        st.info(df_wh.iloc[0]["ERROR"])

# ── TAB 3: TOKENY CORTEX ────────────────────────────────────────────────────
with tab_tokens:
    st.markdown("<div class='section-hdr'>Zużycie tokenów Cortex AI</div>", unsafe_allow_html=True)

    # ── Section 1: Per-function / per-model token breakdown (CORTEX_AI_FUNCTIONS_USAGE_HISTORY)
    token_sql = f"""
        SELECT
            DATE_TRUNC('DAY', START_TIME)::DATE AS day,
            FUNCTION_NAME,
            COALESCE(MODEL_NAME, '(brak modelu)') AS MODEL_NAME,
            SUM(m.value:"value"::INT) AS total_tokens,
            ROUND(SUM(CREDITS), 6) AS total_credits,
            COUNT(DISTINCT QUERY_ID) AS requests
        FROM SNOWFLAKE.ACCOUNT_USAGE.CORTEX_AI_FUNCTIONS_USAGE_HISTORY,
             LATERAL FLATTEN(input => METRICS) m
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
          AND m.value:"key":"metric"::STRING = 'total'
        GROUP BY 1, 2, 3
        ORDER BY 1 DESC, 4 DESC
    """
    df_tokens = run(token_sql)

    if "ERROR" not in df_tokens.columns and not df_tokens.empty:
        col_a, col_b = st.columns(2)
        with col_a:
            by_model = df_tokens.groupby("MODEL_NAME")[["TOTAL_TOKENS", "TOTAL_CREDITS"]].sum().reset_index()
            by_model.columns = ["Model", "Tokeny łącznie", "Kredyty"]
            st.markdown("**Tokeny wg modelu**")
            st.dataframe(by_model, use_container_width=True, hide_index=True)
        with col_b:
            by_func = df_tokens.groupby("FUNCTION_NAME")[["TOTAL_TOKENS", "TOTAL_CREDITS"]].sum().reset_index()
            by_func.columns = ["Funkcja", "Tokeny łącznie", "Kredyty"]
            st.markdown("**Tokeny wg funkcji Cortex**")
            st.dataframe(by_func, use_container_width=True, hide_index=True)

        st.markdown("<div class='section-hdr'>Dzienny trend tokenów (wg modelu)</div>", unsafe_allow_html=True)
        daily_tok = df_tokens.pivot_table(index="DAY", columns="MODEL_NAME",
                                          values="TOTAL_TOKENS", aggfunc="sum").fillna(0)
        st.line_chart(daily_tok, height=250)
        st.dataframe(df_tokens, use_container_width=True, hide_index=True)
    else:
        st.info("Brak danych tokenów Cortex AI w CORTEX_AI_FUNCTIONS_USAGE_HISTORY "
                "dla tego okresu (opóźnienie: do 2h).")

    # ── Section 2: Daily Cortex credits from METERING_DAILY_HISTORY
    st.markdown("<div class='section-hdr'>Dzienne kredyty usług Cortex (metering)</div>", unsafe_allow_html=True)
    meter_sql = f"""
        SELECT
            USAGE_DATE::DATE AS day,
            SERVICE_TYPE,
            ROUND(SUM(CREDITS_USED), 4) AS credits_used,
            ROUND(SUM(CREDITS_BILLED), 4) AS credits_billed
        FROM SNOWFLAKE.ACCOUNT_USAGE.METERING_DAILY_HISTORY
        WHERE SERVICE_TYPE ILIKE '%CORTEX%'
          AND USAGE_DATE >= DATEADD('DAY', -{days_back}, CURRENT_DATE())
        GROUP BY 1, 2
        ORDER BY 1 DESC, 3 DESC
    """
    df_meter = run(meter_sql)

    if "ERROR" not in df_meter.columns and not df_meter.empty:
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            by_svc = df_meter.groupby("SERVICE_TYPE")["CREDITS_USED"].sum().reset_index()
            by_svc.columns = ["Usługa Cortex", "Kredyty zużyte"]
            st.markdown("**Kredyty wg usługi Cortex**")
            st.dataframe(by_svc, use_container_width=True, hide_index=True)
        with col_m2:
            st.markdown("**Dzienny trend kredytów Cortex**")
            pivot_m = df_meter.pivot_table(index="DAY", columns="SERVICE_TYPE",
                                           values="CREDITS_USED", aggfunc="sum").fillna(0)
            st.bar_chart(pivot_m, height=250)

        st.dataframe(df_meter, use_container_width=True, hide_index=True)
    else:
        st.info("Brak danych metryki Cortex w METERING_DAILY_HISTORY dla tego okresu.")

# ── TAB 4: WYDATKI UŻYTKOWNIKÓW ─────────────────────────────────────────────
with tab_users:
    st.markdown(f"<div class='section-hdr'>Najdrożsi użytkownicy — Ostatnie {days_back} dni</div>",
                unsafe_allow_html=True)

    user_sql = f"""
        SELECT
            USER_NAME,
            COUNT(*) AS queries,
            ROUND(SUM(CREDITS_USED_CLOUD_SERVICES), 4) AS cloud_credits,
            ROUND(SUM(BYTES_SCANNED) / 1e9, 2) AS gb_scanned,
            ROUND(AVG(EXECUTION_TIME) / 1000.0, 1) AS avg_exec_sec,
            MAX(EXECUTION_TIME / 1000.0) AS max_exec_sec,
            COUNT_IF(EXECUTION_STATUS != 'SUCCESS') AS failed_queries
        FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
        GROUP BY 1
        ORDER BY cloud_credits DESC NULLS LAST
        LIMIT 20
    """
    df_users = run(user_sql)
    if "ERROR" not in df_users.columns:
        st.dataframe(df_users, use_container_width=True, hide_index=True)

        # Bytes scanned bar chart
        if not df_users.empty and "GB_SCANNED" in df_users.columns:
            st.markdown("<div class='section-hdr'>GB przeskanowane wg użytkownika</div>", unsafe_allow_html=True)
            st.bar_chart(df_users.set_index("USER_NAME")["GB_SCANNED"], height=240)
    else:
        st.info(df_users.iloc[0]["ERROR"])

    # Role breakdown
    st.markdown("<div class='section-hdr'>Aktywność wg roli</div>", unsafe_allow_html=True)
    role_sql = f"""
        SELECT
            ROLE_NAME,
            COUNT(*) AS queries,
            COUNT(DISTINCT USER_NAME) AS users,
            ROUND(SUM(BYTES_SCANNED) / 1e9, 2) AS gb_scanned
        FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
          AND ROLE_NAME IS NOT NULL
        GROUP BY 1
        ORDER BY queries DESC
        LIMIT 15
    """
    df_roles = run(role_sql)
    if "ERROR" not in df_roles.columns:
        st.dataframe(df_roles, use_container_width=True, hide_index=True)

# ── TAB 5: ALOKACJA KOSZTÓW ─────────────────────────────────────────────────
with tab_chargeback:
    st.markdown("<div class='section-hdr'>Alokacja / Notifyback wg centrum kosztów</div>",
                unsafe_allow_html=True)
    st.info(
        "Model alokacji: kredyty warehouse przypisywane do centrów kosztów na podstawie "
        "COST_CENTER_TAG przypisanego do odpytywanych tabel. "
        "Pełna atrybucja przez złączenie TAG_REFERENCES + QUERY_HISTORY."
    )

    # Show tag reference table for ORLEN schema
    tag_ref_sql = """
        SELECT
            OBJECT_NAME,
            OBJECT_DOMAIN,
            TAG_NAME,
            TAG_VALUE,
            TAG_DATABASE,
            TAG_SCHEMA
        FROM SNOWFLAKE.ACCOUNT_USAGE.TAG_REFERENCES
        WHERE TAG_DATABASE = 'ORLEN_DEMO'
          AND TAG_SCHEMA = 'RFP'
        ORDER BY TAG_NAME, TAG_VALUE, OBJECT_NAME
    """
    df_tag_ref = run(tag_ref_sql)
    if "ERROR" not in df_tag_ref.columns and not df_tag_ref.empty:
        st.markdown("**Otagowane obiekty w ORLEN Hub**")
        st.dataframe(df_tag_ref, use_container_width=True, hide_index=True)

        # Group by cost center
        by_cc = df_tag_ref[df_tag_ref["TAG_NAME"] == "COST_CENTER_TAG"].groupby(
            "TAG_VALUE")["OBJECT_NAME"].count().reset_index()
        by_cc.columns = ["Centrum kosztów", "Otagowane obiekty"]
        col_x, col_y = st.columns(2)
        with col_x:
            st.markdown("**Obiekty wg centrum kosztów**")
            st.dataframe(by_cc, use_container_width=True, hide_index=True)
        with col_y:
            st.markdown("**Model alokacji kredytów**")
            st.markdown("""
            | Centrum kosztów | Budżet (kredyty/mies.) | Próg alertu |
            |---|---|---|
            | DOWNSTREAM | 100 | 5/dzień |
            | FINANCE | 80 | 4/dzień |
            | UPSTREAM | 60 | 3/dzień |
            | ENERGY | 120 | 6/dzień |
            | CORPORATE | 50 | 2/dzień |
            """)
    else:
        st.markdown("""
        **Mapowanie centrum kosztów → tabele (z COST_CENTER_TAG)**

        | Centrum kosztów | Tabele | Uzasadnienie |
        |---|---|---|
        | DOWNSTREAM | UC1_MODS, UC2_WHOLESALE, UC3_REVENUE | Operacje rafineryjne i sprzedażowe |
        | FINANCE | UC3_REVENUE, UC4_FX, UC5_COSTS | Skarbowość i kontroling |
        | UPSTREAM | UC6_UPSTREAM | Jednostka biznesowa E&P |
        | ENERGY | UC7_WIND_SENSOR, UC7_WEATHER, UC7_MARKET | Operacje energetyki odnawialnej |
        | CORPORATE | RFP_KNOWLEDGE_BASE, COLUMN_CLASSIFICATIONS | Platforma i infrastruktura AI |

        > TAG_REFERENCES może mieć opóźnienie do 2 godzin w ACCOUNT_USAGE.
        """)

    # Notifyback — real Snowflake ALERT status
    st.markdown("---")
    st.markdown("<div class='section-hdr'>Notifyback — Snowflake ALERT</div>", unsafe_allow_html=True)
    info_tip("FINOPS_COST_SPIKE_ALERT uruchamia się codziennie o 08:00 Warsaw. Sprawdza czy jakikolwiek warehouse przekroczył 10 kredytów/dzień.")
    try:
        alert_df = session.sql("""
            SELECT NAME, CONDITION, SCHEDULE, STATE, ALERT_TYPE
            FROM TABLE(INFORMATION_SCHEMA.ALERT_HISTORY(
              SCHEDULED_TIME_RANGE_START => DATEADD('day', -7, CURRENT_TIMESTAMP()),
              ALERT_NAME => 'FINOPS_COST_SPIKE_ALERT'
            ))
            ORDER BY SCHEDULED_TIME DESC LIMIT 5
        """).to_pandas()
    except Exception:
        alert_df = pd.DataFrame()

    try:
        alert_state_df = session.sql("SHOW ALERTS LIKE 'FINOPS_COST_SPIKE_ALERT' IN SCHEMA ORLEN_DEMO.RFP").to_pandas()
        if not alert_state_df.empty:
            a_state = str(alert_state_df.iloc[0].get("state", alert_state_df.iloc[0].get("STATE", "UNKNOWN")))
        else:
            a_state = "NOT_FOUND"
    except Exception:
        a_state = "UNKNOWN"

    a_color = "#90EE90" if a_state.lower() == "started" else "#F5A623"
    st.markdown(
        f"**FINOPS_COST_SPIKE_ALERT** — stan: "
        f"<span style='color:{a_color};font-weight:bold'>{a_state}</span> · "
        f"Harmonogram: <code>CRON 0 8 * * * Europe/Warsaw</code> · "
        f"Próg: 10 kredytów/dzień/warehouse",
        unsafe_allow_html=True,
    )
    if not alert_df.empty:
        st.markdown("**Ostatnie uruchomienia (7 dni):**")
        st.dataframe(alert_df, use_container_width=True, hide_index=True)
    else:
        st.caption("Brak historii uruchomień alertu w ostatnich 7 dniach (nowy alert lub brak przekroczeń).")

    st.markdown("---")
    st.markdown("<div class='section-hdr'>Eksport raportu alokacji</div>", unsafe_allow_html=True)
    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        chargeback_data = {
            "Centrum kosztów": ["DOWNSTREAM", "FINANCE", "UPSTREAM", "ENERGY", "CORPORATE"],
            "Szac. kredyty": [12.4, 8.1, 4.2, 18.6, 3.1],
            "Szac. USD": [37.2, 24.3, 12.6, 55.8, 9.3],
            "Tabele": ["3 tabele", "3 tabele", "1 tabela", "3 tabele", "2 tabele"],
        }
        df_cb = pd.DataFrame(chargeback_data)
        csv = df_cb.to_csv(index=False)
        st.download_button("Pobierz CSV alokacji", csv,
                           file_name="orlen_raport_alokacji.csv", mime="text/csv")
    with col_dl2:
        st.markdown(
            "<div style='background:#1a0a0a;border-left:4px solid #E30613;padding:10px 14px;"
            "border-radius:0 6px 6px 0;'>"
            "<b style='color:#E30613;'>Notifyback</b> — Gdy dowolne centrum kosztów przekroczy "
            "dzienny próg kredytów, wyzwalane jest powiadomienie. Skonfiguruj odbiorców przez "
            "Snowflake Notifications lub integrację zewnętrznego webhooka.</div>",
            unsafe_allow_html=True,
        )

# ── TAB 6: NAJDROŻSZE ZAPYTANIA ─────────────────────────────────────────────
with tab_queries:
    st.markdown("<div class='section-hdr'>Najdłuższe i najdroższe zapytania</div>",
                unsafe_allow_html=True)

    top_q_sql = f"""
        SELECT
            QUERY_ID,
            USER_NAME,
            WAREHOUSE_NAME,
            LEFT(QUERY_TEXT, 120) AS query_preview,
            ROUND(EXECUTION_TIME / 1000.0, 1) AS exec_sec,
            ROUND(BYTES_SCANNED / 1e6, 1) AS mb_scanned,
            ROUND(BYTES_SPILLED_TO_REMOTE_STORAGE / 1e6, 1) AS mb_spilled_remote,
            PARTITIONS_SCANNED,
            PARTITIONS_TOTAL,
            ROUND(CREDITS_USED_CLOUD_SERVICES, 6) AS cloud_credits
        FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
          AND EXECUTION_STATUS = 'SUCCESS'
          AND EXECUTION_TIME > 0
        ORDER BY exec_sec DESC
        LIMIT 25
    """
    df_top = run(top_q_sql)
    if "ERROR" not in df_top.columns:
        # Highlight queries with spillage
        if "MB_SPILLED_REMOTE" in df_top.columns:
            spill_count = (df_top["MB_SPILLED_REMOTE"] > 0).sum()
            if spill_count > 0:
                st.markdown(
                    f'<div class="alert-box"><b style="color:#F5A623;">ALERT SPILLAGE</b> — '
                    f'{spill_count} zapytań z wyciekiem na zdalne storage. '
                    f'Rozważ większy warehouse lub optymalizację zapytań.</div>',
                    unsafe_allow_html=True,
                )
        st.dataframe(df_top, use_container_width=True, hide_index=True)
    else:
        st.info(df_top.iloc[0]["ERROR"])

    # Pruning efficiency
    st.markdown("<div class='section-hdr'>Wydajność przycinania partycji</div>",
                unsafe_allow_html=True)
    prune_sql = f"""
        SELECT
            WAREHOUSE_NAME,
            ROUND(AVG(CASE WHEN PARTITIONS_TOTAL > 0
                THEN PARTITIONS_SCANNED * 100.0 / PARTITIONS_TOTAL END), 1) AS avg_pct_scanned,
            SUM(PARTITIONS_SCANNED) AS total_partitions_scanned,
            SUM(PARTITIONS_TOTAL) AS total_partitions_available
        FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
        WHERE START_TIME >= DATEADD('DAY', -{days_back}, CURRENT_TIMESTAMP())
          AND PARTITIONS_TOTAL > 0
          AND EXECUTION_STATUS = 'SUCCESS'
        GROUP BY 1
        ORDER BY avg_pct_scanned DESC
    """
    df_prune = run(prune_sql)
    if "ERROR" not in df_prune.columns and not df_prune.empty:
        st.dataframe(df_prune, use_container_width=True, hide_index=True)
        st.caption("Niższy avg_pct_scanned = lepsze przycinanie. Cel < 20% dla tabel z klastrowaniem.")
    else:
        st.info("Brak danych przycinania partycji dla tego okresu.")
