"""
UC12 — CSIRE Monitor
Monitor CSIRE — energy market KPIs, PP register, SWI messages

Version : 2.0.0
Created : 2026-04-01
Updated : 2026-04-12
Deployed: ORLEN_ENGLISH_DEMO.RFP.UC12_CSIRE
Stage   : @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/
Date    : ORLEN_ENGLISH_DEMO.CSIRE (KPI_DAILY, PP_MASTER, PROCESS_MESSAGES, BILLING_READINGS, DAILY_PROFILES, DATA_REQUESTS)

Change log
----------
2026-04-01  v1.0  Initial release.
2026-04-12  v2.0  sidebar_manual + info_tip. Polish translations. Performance caching.
2026-04-13  v2.1  Panel konfiguracji alertów SLA (progi, częstotliwość, breach days). Wizualne odznaki statusu. Tabela historii alertów CSIRE_ALERT_LOG.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import (
    apply_theme, render_sidebar_logo, page_header, metric_row, section,
    info_tip, sidebar_manual,
)

st.set_page_config(page_title="UC12 — CSIRE Monitor", page_icon="UC12", layout="wide")
apply_theme()

session = get_active_session()

_SCHEMA = "ORLEN_ENGLISH_DEMO.CSIRE"
_COLORS = ["#E30613", "#29B5E8", "#F5A623", "#71D3DC", "#c41e1e", "#FF6B6B"]

# Polish translations for KPI_TYPE values from CSIRE
_KPI_PL = {
    "COMPLETENESS": "Completeness",
    "TIMELINESS": "Punctuality",
    "CORRECTNESS": "Correctness",
    "DEMAND_GW": "Zapotrzebowanie (GW)",
    "RCE_PLN_MWH": "RCE (PLN/MWh)",
}

# Polish translations for status/flag values displayed on chart axes
_STATUS_PL = {
    "ACCEPTED": "Accepted",
    "CORRECTED": "Corrected",
    "REJECTED": "Rejected",
    "SUBMITTED": "Submitted",
    "VALID": "Correct",
    "INVALID": "Invalid",
    "ESTIMATED": "Szacowane",
    "PENDING": "Pending",
    # Quality flags (DAILY_PROFILES.QUALITY_FLAG single-letter codes)
    "M": "Pomiar",
    "E": "Szacowanie",
    "N": "No data",
    # Response types (DATA_REQUESTS)
    "NOTF_SHARE": "Shared",
    "NOTF_REJECT": "Rejected (request)",
}

# Polish translations for English REQUEST_TYPE values in DATA_REQUESTS
_REQUEST_TYPE_PL = {
    "Billing Date": "Billing date",
    "Consumption Summary": "Consumption Summary",
    "Historical Profile": "Historical profile",
    "Meter Reading": "Odczyt licznika",
    "Switching Date": "Supplier change date",
}

def _translate_kpi(df, col="KPI_TYPE"):
    """Replace English KPI_TYPE codes with Polish labels."""
    if col in df.columns:
        df[col] = df[col].map(lambda v: _KPI_PL.get(v, v))
    return df

def _translate_status(df, col):
    """Replace English status/flag codes with Polish labels."""
    if col in df.columns:
        df[col] = df[col].map(lambda v: _STATUS_PL.get(v, v))
    return df


# ── Cached date loaders ───────────────────────────────────────────────────────

@st.cache_date(ttl=300)
def get_filter_options():
    """Load distinct OSD codes, process codes, and date range for sidebar filters."""
    osds = session.sql(f"SELECT DISTINCT OSD_CODE FROM {_SCHEMA}.KPI_DAILY ORDER BY 1").to_pandas()["OSD_CODE"].tolist()
    processes = session.sql(f"SELECT DISTINCT PROCESS_CODE FROM {_SCHEMA}.KPI_DAILY ORDER BY 1").to_pandas()["PROCESS_CODE"].tolist()
    dates = session.sql(f"SELECT MIN(CALC_DATE) AS mn, MAX(CALC_DATE) AS mx FROM {_SCHEMA}.KPI_DAILY").to_pandas()
    d_min = pd.to_datetime(dates["MN"][0]).date()
    d_max = pd.to_datetime(dates["MX"][0]).date()
    return osds, processes, d_min, d_max


@st.cache_date(ttl=300)
def load_kpi_summary(osds: tuple, processes: tuple, d_from: str, d_to: str):
    """Aggregate KPI values by type — avg value, avg target, compliance count.
    Uses PERIOD_TYPE='1d' to match individual tab defaults."""
    o = "','".join(osds)
    p = "','".join(processes)
    return session.sql(f"""
        SELECT KPI_TYPE,
               AVG(KPI_VALUE) AS AVG_VAL,
               AVG(TARGET_VALUE) AS AVG_TARGET,
               SUM(CASE WHEN IS_COMPLIANT THEN 1 ELSE 0 END) AS COMPLIANT_CNT,
               COUNT(*) AS TOTAL_CNT
        FROM {_SCHEMA}.KPI_DAILY
        WHERE OSD_CODE IN ('{o}') AND PROCESS_CODE IN ('{p}')
          AND PERIOD_TYPE = '1d'
          AND CALC_DATE BETWEEN '{d_from}' AND '{d_to}'
        GROUP BY KPI_TYPE ORDER BY KPI_TYPE
    """).to_pandas()


@st.cache_date(ttl=300)
def load_kpi_trend(osds: tuple, processes: tuple, d_from: str, d_to: str):
    """Daily KPI trend — avg value and target per KPI type for line charts.
    Excludes MARKET process (DEMAND_GW, RCE_PLN_MWH) which use different units."""
    o = "','".join(osds)
    p = "','".join(processes)
    return session.sql(f"""
        SELECT CALC_DATE, KPI_TYPE, AVG(KPI_VALUE) AS KPI_VALUE, AVG(TARGET_VALUE) AS TARGET_VALUE
        FROM {_SCHEMA}.KPI_DAILY
        WHERE OSD_CODE IN ('{o}') AND PROCESS_CODE IN ('{p}')
          AND PROCESS_CODE != 'MARKET'
          AND CALC_DATE BETWEEN '{d_from}' AND '{d_to}'
        GROUP BY CALC_DATE, KPI_TYPE ORDER BY CALC_DATE
    """).to_pandas()


@st.cache_date(ttl=300)
def load_market_kpi(d_from: str, d_to: str):
    """Daily market indicators — DEMAND_GW (GW) and RCE_PLN_MWH (PLN/MWh)."""
    return session.sql(f"""
        SELECT CALC_DATE, KPI_TYPE, KPI_VALUE
        FROM {_SCHEMA}.KPI_DAILY
        WHERE PROCESS_CODE = 'MARKET'
          AND CALC_DATE BETWEEN '{d_from}' AND '{d_to}'
        ORDER BY CALC_DATE, KPI_TYPE
    """).to_pandas()


@st.cache_date(ttl=300)
def load_kpi_by_osd(osds: tuple, processes: tuple, d_from: str, d_to: str):
    """KPI breakdown per OSD operator — avg KPI and compliance % for grouped bars."""
    o = "','".join(osds)
    p = "','".join(processes)
    return session.sql(f"""
        SELECT OSD_CODE, KPI_TYPE,
               AVG(KPI_VALUE) AS AVG_KPI,
               SUM(CASE WHEN IS_COMPLIANT THEN 1 ELSE 0 END)*100.0/NULLIF(COUNT(*),0) AS COMPLIANCE_PCT
        FROM {_SCHEMA}.KPI_DAILY
        WHERE OSD_CODE IN ('{o}') AND PROCESS_CODE IN ('{p}')
          AND CALC_DATE BETWEEN '{d_from}' AND '{d_to}'
        GROUP BY OSD_CODE, KPI_TYPE ORDER BY OSD_CODE, KPI_TYPE
    """).to_pandas()


@st.cache_date(ttl=300)
def load_msg_status(osds: tuple, d_from: str, d_to: str):
    """SWI message timeliness — count by on-time vs overdue status for pie chart."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT WTE_STATUS, COUNT(*) AS CNT
        FROM {_SCHEMA}.PROCESS_MESSAGES
        WHERE SENDER_CODE IN ('{o}') OR RECEIVER_CODE IN ('{o}')
        GROUP BY WTE_STATUS ORDER BY CNT DESC
    """).to_pandas()


@st.cache_date(ttl=300)
def load_msg_by_process(osds: tuple, d_from: str, d_to: str):
    """SWI messages grouped by CSIRE process and timeliness for stacked bars."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT PROCESS_NAME, WTE_STATUS, COUNT(*) AS CNT
        FROM {_SCHEMA}.PROCESS_MESSAGES
        WHERE SENDER_CODE IN ('{o}') OR RECEIVER_CODE IN ('{o}')
        GROUP BY PROCESS_NAME, WTE_STATUS ORDER BY PROCESS_NAME
    """).to_pandas()


@st.cache_date(ttl=300)
def load_billing_timeliness(osds: tuple, d_from: str, d_to: str):
    """Billing readings — CSIRE acceptance status and on-time delivery rate."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT b.CSIRE_STATUS, b.IS_ON_TIME, COUNT(*) AS CNT
        FROM {_SCHEMA}.BILLING_READINGS b
        JOIN {_SCHEMA}.PP_MASTER p ON b.PP_ID = p.PP_ID
        WHERE p.OSD_CODE IN ('{o}')
        GROUP BY b.CSIRE_STATUS, b.IS_ON_TIME ORDER BY b.CSIRE_STATUS
    """).to_pandas()


@st.cache_date(ttl=300)
def load_profile_quality(osds: tuple, d_from: str, d_to: str):
    """Daily load profiles — quality flag distribution (VALID/ESTIMATED/INVALID)."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT d.QUALITY_FLAG, d.IS_ON_TIME, COUNT(*) AS CNT
        FROM {_SCHEMA}.DAILY_PROFILES d
        JOIN {_SCHEMA}.PP_MASTER p ON d.PP_ID = p.PP_ID
        WHERE p.OSD_CODE IN ('{o}')
        GROUP BY d.QUALITY_FLAG, d.IS_ON_TIME ORDER BY d.QUALITY_FLAG
    """).to_pandas()


@st.cache_date(ttl=300)
def load_pp_stats(osds: tuple):
    """Measurement points (PP) — count and avg contracted power by OSD and region."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT OSD_CODE, REGION,
               COUNT(*) AS TOTAL_PP,
               SUM(CASE WHEN IS_ACTIVE THEN 1 ELSE 0 END) AS ACTIVE_PP,
               AVG(CONTRACTED_POWER_KW) AS AVG_POWER_KW
        FROM {_SCHEMA}.PP_MASTER
        WHERE OSD_CODE IN ('{o}')
        GROUP BY OSD_CODE, REGION ORDER BY OSD_CODE, REGION
    """).to_pandas()


@st.cache_date(ttl=300)
def load_date_requests(osds: tuple, d_from: str, d_to: str):
    """Date sharing requests — type, response status, and timeliness for compliance audit."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT DR.REQUEST_TYPE, DR.RESPONSE_TYPE, DR.IS_ON_TIME, COUNT(*) AS CNT
        FROM {_SCHEMA}.DATA_REQUESTS DR
        JOIN {_SCHEMA}.PP_MASTER PP ON DR.PP_ID = PP.PP_ID
        WHERE PP.OSD_CODE IN ('{o}')
        GROUP BY DR.REQUEST_TYPE, DR.RESPONSE_TYPE, DR.IS_ON_TIME
        ORDER BY DR.REQUEST_TYPE
    """).to_pandas()


@st.cache_date(ttl=120)
def load_kpi_detail(osds: tuple, process: str, period: str, kpi_type: str, days_back: int):
    """Detailed KPI date for a specific process/period/type combination."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT CALC_DATE, OSD_CODE,
               ROUND(AVG(KPI_VALUE), 2) AS KPI_VALUE,
               AVG(TARGET_VALUE) AS TARGET_VALUE,
               SUM(CASE WHEN IS_COMPLIANT THEN 1 ELSE 0 END) AS COMPLIANT_CNT,
               COUNT(*) AS TOTAL_CNT
        FROM {_SCHEMA}.KPI_DAILY
        WHERE PROCESS_CODE = '{process}'
          AND PERIOD_TYPE = '{period}'
          AND KPI_TYPE = '{kpi_type}'
          AND OSD_CODE IN ('{o}')
          AND CALC_DATE >= DATEADD('day', -{days_back}, CURRENT_DATE())
        GROUP BY CALC_DATE, OSD_CODE
        ORDER BY CALC_DATE
    """).to_pandas()


@st.cache_date(ttl=120)
def load_kpi_summary_detail(osds: tuple, process: str, period: str, kpi_type: str, days_back: int):
    """Summary stats for a specific KPI."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT
            ROUND(AVG(KPI_VALUE), 2) AS AVG_KPI,
            ROUND(MIN(KPI_VALUE), 2) AS MIN_KPI,
            ROUND(MAX(KPI_VALUE), 2) AS MAX_KPI,
            ROUND(AVG(TARGET_VALUE), 2) AS TARGET,
            COUNT(CASE WHEN IS_COMPLIANT THEN 1 END) AS COMPLIANT_DAYS,
            COUNT(*) AS TOTAL_DAYS
        FROM {_SCHEMA}.KPI_DAILY
        WHERE PROCESS_CODE = '{process}'
          AND PERIOD_TYPE = '{period}'
          AND KPI_TYPE = '{kpi_type}'
          AND OSD_CODE IN ('{o}')
          AND CALC_DATE >= DATEADD('day', -{days_back}, CURRENT_DATE())
    """).to_pandas()


@st.cache_date(ttl=120)
def load_validation_breakdown():
    """Validation status breakdown for process messages."""
    return session.sql(f"""
        SELECT VALIDATION_STATUS,
               COUNT(*) AS CNT,
               ROUND(COUNT(*)::FLOAT / SUM(COUNT(*)) OVER() * 100, 1) AS PCT
        FROM {_SCHEMA}.PROCESS_MESSAGES
        WHERE MSG_TIMESTAMP >= DATEADD('day', -30, CURRENT_DATE())
        GROUP BY VALIDATION_STATUS
        ORDER BY CNT DESC
    """).to_pandas()


@st.cache_date(ttl=120)
def load_profile_status():
    """CSIRE status breakdown for daily profiles."""
    return session.sql(f"""
        SELECT CSIRE_STATUS, COUNT(*) AS CNT
        FROM {_SCHEMA}.DAILY_PROFILES
        WHERE PROFILE_DATE >= DATEADD('day', -30, CURRENT_DATE())
        GROUP BY CSIRE_STATUS
        ORDER BY CNT DESC
    """).to_pandas()


@st.cache_date(ttl=120)
def load_deadline_analysis():
    """On-time vs late delivery of daily profiles."""
    return session.sql(f"""
        SELECT PROFILE_DATE,
               COUNT(*) AS TOTAL,
               COUNT(CASE WHEN IS_ON_TIME THEN 1 END) AS ON_TIME,
               COUNT(CASE WHEN NOT IS_ON_TIME THEN 1 END) AS LATE,
               ROUND(COUNT(CASE WHEN IS_ON_TIME THEN 1 END)::FLOAT / NULLIF(COUNT(*), 0) * 100, 1) AS ON_TIME_PCT
        FROM {_SCHEMA}.DAILY_PROFILES
        WHERE PROFILE_DATE >= DATEADD('day', -30, CURRENT_DATE())
        GROUP BY PROFILE_DATE
        ORDER BY PROFILE_DATE
    """).to_pandas()


@st.cache_date(ttl=120)
def load_pp_detail(osds: tuple):
    """Detailed PP listing."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT PP_ID, PP_NAME, OSD_CODE, SE_CODE, REGION, CITY,
               PL_096_TYP_UKLADU, PL_095_STATUS_PRZYLACZENIA,
               PL_082_STATUS_FIZYCZNY, PL_099_METODA_POMIARU,
               PL_069_OKRES_ROZLICZENIOWY, HAS_LATE_UPDATE,
               TARIFF_GROUP, CONTRACTED_POWER_KW, INSTALLED_DATE, IS_ACTIVE
        FROM {_SCHEMA}.PP_MASTER
        WHERE OSD_CODE IN ('{o}')
        ORDER BY PP_ID
    """).to_pandas()


@st.cache_date(ttl=120)
def load_pp_summary_detail(osds: tuple):
    """PP summary with meter type breakdown."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT
            COUNT(*) AS TOTAL,
            COUNT(CASE WHEN PL_096_TYP_UKLADU IN ('CK0201','CK0202','CK0203') THEN 1 END) AS SMART,
            COUNT(CASE WHEN PL_096_TYP_UKLADU IN ('CK0204','CK0205') THEN 1 END) AS CONVENTIONAL,
            COUNT(CASE WHEN PL_095_STATUS_PRZYLACZENIA = 'E22'
                        AND PL_082_STATUS_FIZYCZNY = 'CK0069'
                        AND PL_096_TYP_UKLADU IN ('CK0201','CK0202','CK0203')
                        AND PL_099_METODA_POMIARU = 'E13' THEN 1 END) AS ELIGIBLE_61,
            COUNT(CASE WHEN HAS_LATE_UPDATE THEN 1 END) AS LATE_UPDATE,
            ROUND(AVG(CONTRACTED_POWER_KW), 1) AS AVG_POWER
        FROM {_SCHEMA}.PP_MASTER
        WHERE OSD_CODE IN ('{o}')
    """).to_pandas()


@st.cache_date(ttl=60)
def load_messages_filtered(osds: tuple, days_back: int, wte_filter: str, val_filter: str):
    """Filtered process messages."""
    o = "','".join(osds)
    conditions = [f"MSG_TIMESTAMP >= DATEADD('day', -{days_back}, CURRENT_DATE())"]
    conditions.append(f"(SENDER_CODE IN ('{o}') OR RECEIVER_CODE IN ('{o}'))")
    if wte_filter != "Wszystkie":
        conditions.append(f"WTE_STATUS = '{wte_filter}'")
    if val_filter != "Wszystkie":
        conditions.append(f"VALIDATION_STATUS = '{val_filter}'")
    where = " AND ".join(conditions)
    return session.sql(f"""
        SELECT MSG_ID, SWI_MSG_CODE, PROCESS_NAME, SENDER_TYPE, SENDER_CODE,
               PP_ID, WTE_STATUS, VALIDATION_STATUS, MSG_TIMESTAMP
        FROM {_SCHEMA}.PROCESS_MESSAGES
        WHERE {where}
        ORDER BY MSG_TIMESTAMP DESC
        LIMIT 100
    """).to_pandas()


@st.cache_date(ttl=60)
def load_msg_stats(osds: tuple, days_back: int, wte_filter: str, val_filter: str):
    """Message summary statistics."""
    o = "','".join(osds)
    conditions = [f"MSG_TIMESTAMP >= DATEADD('day', -{days_back}, CURRENT_DATE())"]
    conditions.append(f"(SENDER_CODE IN ('{o}') OR RECEIVER_CODE IN ('{o}'))")
    if wte_filter != "Wszystkie":
        conditions.append(f"WTE_STATUS = '{wte_filter}'")
    if val_filter != "Wszystkie":
        conditions.append(f"VALIDATION_STATUS = '{val_filter}'")
    where = " AND ".join(conditions)
    return session.sql(f"""
        SELECT
            COUNT(*) AS TOTAL,
            COUNT(CASE WHEN WTE_STATUS = 'On time' THEN 1 END) AS ON_TIME,
            COUNT(CASE WHEN WTE_STATUS = 'Overdue' THEN 1 END) AS OVERDUE,
            COUNT(CASE WHEN VALIDATION_STATUS = 'VALID' THEN 1 END) AS VALID_CNT,
            COUNT(CASE WHEN VALIDATION_STATUS = 'INVALID' THEN 1 END) AS INVALID_CNT
        FROM {_SCHEMA}.PROCESS_MESSAGES
        WHERE {where}
    """).to_pandas()


@st.cache_date(ttl=60)
def load_msg_by_code(osds: tuple, days_back: int, wte_filter: str, val_filter: str):
    """Messages grouped by SWI code and WTE status."""
    o = "','".join(osds)
    conditions = [f"MSG_TIMESTAMP >= DATEADD('day', -{days_back}, CURRENT_DATE())"]
    conditions.append(f"(SENDER_CODE IN ('{o}') OR RECEIVER_CODE IN ('{o}'))")
    if wte_filter != "Wszystkie":
        conditions.append(f"WTE_STATUS = '{wte_filter}'")
    if val_filter != "Wszystkie":
        conditions.append(f"VALIDATION_STATUS = '{val_filter}'")
    where = " AND ".join(conditions)
    by_code = session.sql(f"""
        SELECT SWI_MSG_CODE, PROCESS_NAME, COUNT(*) AS CNT
        FROM {_SCHEMA}.PROCESS_MESSAGES WHERE {where}
        GROUP BY SWI_MSG_CODE, PROCESS_NAME ORDER BY CNT DESC
    """).to_pandas()
    by_wte = session.sql(f"""
        SELECT SWI_MSG_CODE, WTE_STATUS, COUNT(*) AS CNT
        FROM {_SCHEMA}.PROCESS_MESSAGES WHERE {where}
        GROUP BY SWI_MSG_CODE, WTE_STATUS ORDER BY SWI_MSG_CODE
    """).to_pandas()
    return by_code, by_wte


@st.cache_date(ttl=300)
def load_kpi_report(osds: tuple, month_start: str):
    """Monthly KPI report for Reporty tab."""
    o = "','".join(osds)
    osd_cond = f"AND OSD_CODE IN ('{o}')"
    return session.sql(f"""
        SELECT PROCESS_CODE, PERIOD_TYPE, KPI_TYPE,
               ROUND(AVG(KPI_VALUE), 2) AS SREDNIA,
               ROUND(MIN(KPI_VALUE), 2) AS MINIMUM,
               ROUND(MAX(KPI_VALUE), 2) AS MAKSIMUM,
               ROUND(AVG(TARGET_VALUE), 2) AS CEL,
               COUNT(CASE WHEN IS_COMPLIANT THEN 1 END) AS DNI_ZGODNE,
               COUNT(*) AS DNI_RAZEM
        FROM {_SCHEMA}.KPI_DAILY
        WHERE CALC_DATE >= '{month_start}'
          AND CALC_DATE < DATEADD('month', 1, '{month_start}'::DATE)
          {osd_cond}
        GROUP BY PROCESS_CODE, PERIOD_TYPE, KPI_TYPE
        ORDER BY PROCESS_CODE, PERIOD_TYPE, KPI_TYPE
    """).to_pandas()


@st.cache_date(ttl=300)
def load_date_request_report(osds: tuple, month_start: str):
    """Date request report (process 7.2)."""
    o = "','".join(osds)
    return session.sql(f"""
        SELECT
            REQUESTOR_TYPE,
            COUNT(*) AS WNIOSKI,
            COUNT(CASE WHEN RESPONSE_TYPE = 'NOTF_SHARE' THEN 1 END) AS UDOSTEPNIONE,
            COUNT(CASE WHEN RESPONSE_TYPE = 'NOTF_REJECT' THEN 1 END) AS ODRZUCONE,
            COUNT(CASE WHEN REJECTION_REASON_CODE = 'CE205' THEN 1 END) AS BRAK_ZGODY_CE205,
            COUNT(CASE WHEN IS_ON_TIME THEN 1 END) AS NA_CZAS,
            ROUND(COUNT(CASE WHEN IS_ON_TIME THEN 1 END)::FLOAT / NULLIF(COUNT(*), 0) * 100, 1) AS TERMINOWOSC_PCT
        FROM {_SCHEMA}.DATA_REQUESTS
        WHERE REQUEST_TIMESTAMP >= '{month_start}'
          AND REQUEST_TIMESTAMP < DATEADD('month', 1, '{month_start}'::DATE)
        GROUP BY REQUESTOR_TYPE
        ORDER BY WNIOSKI DESC
    """).to_pandas()


# ── Sidebar ────────────────────────────────────────────────────────────────────
osds, processes, date_min, date_max = get_filter_options()

with st.sidebar:
    render_sidebar_logo()
    st.markdown("### CSIRE Monitor")
    st.caption("Central Energy Market Information System")
    st.markdown("---")

    with st.form("filters"):
        sel_osd = st.multiselect("DSO (operator)", osds, default=osds)
        sel_process = st.multiselect("Processs code", processes, default=processes)
        sel_dates = st.date_input("Date range", value=(date_min, date_max),
                                  min_value=date_min, max_value=date_max)
        st.form_submit_button("Apply filters", use_container_width=True)

    st.markdown("---")
    st.caption("Source: CSIRE powerk date")
    st.caption("DSO: ENEA · TAURON · PGE")
    st.markdown("---")
    sidebar_manual([
        {"heading": "Target dashboardu",
         "body": "<p>Compliance monitoring of <b>CSIRE</b> processes (Central Information System for the Energy Market)."
                 "It answers the question: <b>Do DSOs exchange date with OIRE in a timely and complete manner?</b></p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Completeness</b> — % danych dostarczonych vs wymaganych</li>"
                 "<li><b>Punctuality</b> — % komunikatów SWI wysłanych przed deadline</li>"
                 "<li><b>Correctness</b> — % danych bez błędów walidacji</li>"
                  "<li><b>Compatibility</b> — % KPI spełniających próg docelowy URE</li>"
                  "<li><b>Alerts SLA</b> — konfigurowalne progi, wizualne odznaki status, historia naruszeń</li>"
                  "</ul>"},
        {"heading": "How to read charts",
         "body": "<ul>"
                 "<li><b>Trend KPI</b> — linia vs target; spadek pod cel = alert</li>"
                 "<li><b>KPI wg OSD</b> — porównanie operatorów ENEA/TAURON/PGE</li>"
                 "<li><b>Komunikaty SWI</b> — 'Overdue' = breach SLA</li>"
                 "<li><b>Daily profiles</b> — measurement data quality flags</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>OSD</b>, <b>proces CSIRE</b> i <b>zakres dat</b>, "
                 "kliknij <b>Apply filters</b>.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Identyfikacja OSD z ryzykiem niezgodności URE</li>"
                 "<li>Monitoring SLA terminowości komunikatów SWI</li>"
                 "<li>Zarządzanie jakością profili dobowych</li>"
                  "<li>Audyt żądań danych i czasów odpowiedzi</li>"
                  "<li>Proaktywne monitorowanie naruszeń SLA z automatycznym rejestrem w CSIRE_ALERT_LOG</li>"
                  "</ul>"},
    ])

# ── Resolve filters ───────────────────────────────────────────────────────────
if not sel_osd or not sel_process:
    st.warning("Select at least jednego OSD i jeden proces.")
    st.stop()

d_from = sel_dates[0] if isinstance(sel_dates, (tuple, list)) and len(sel_dates) == 2 else date_min
d_to   = sel_dates[1] if isinstance(sel_dates, (tuple, list)) and len(sel_dates) == 2 else date_max
f_osds = tuple(sorted(sel_osd))
f_procs = tuple(sorted(sel_process))
f_from = str(d_from)
f_to   = str(d_to)

# ── Header ────────────────────────────────────────────────────────────────────
page_header("UC12 — CSIRE Monitor", "Compliance of energy market processes - ENEA · TAURON · PGE")

st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Interesariusz</span><br>"
    "<span style='color:#fff;font-weight:bold;font-size:14px;'>Director ds. Rynku Energii</span>"
    "<span style='color:#888;font-size:12px;'> — Compatibility regulacyjna URE · Processy CSIRE</span>"
    "</div>",
    unsafe_allow_html=True,
)

# ── KPIs ──────────────────────────────────────────────────────────────────────
kpi_sum = load_kpi_summary(f_osds, f_procs, f_from, f_to)
_translate_kpi(kpi_sum)

if kpi_sum.empty:
    st.warning("No KPI date for selected filters.")
    st.stop()

pp_stats = load_pp_stats(f_osds)
total_pp = int(pp_stats["TOTAL_PP"].sum()) if not pp_stats.empty else 0
active_pp = int(pp_stats["ACTIVE_PP"].sum()) if not pp_stats.empty else 0

metrics = []
for _, row in kpi_sum.iterrows():
    compliance_pct = (row["COMPLIANT_CNT"] / row["TOTAL_CNT"] * 100) if row["TOTAL_CNT"] > 0 else 0
    target_val = row["AVG_TARGET"]
    # Market KPIs (Zapotrzebowanie, RCE) have no target — show unit instead of cel: nan%
    kpi_label = row["KPI_TYPE"]
    if pd.isna(target_val):
        # For market KPIs, show absolute value without % suffix
        is_demand = "GW" in kpi_label
        is_rce = "RCE" in kpi_label or "PLN" in kpi_label
        if is_demand:
            metrics.append({
                "label": kpi_label,
                "value": f"{row['AVG_VAL']:.1f} GW",
                "delta": "Wed. daily KSE",
                "delta_positive": True,
            })
        elif is_rce:
            metrics.append({
                "label": kpi_label,
                "value": f"{row['AVG_VAL']:.1f} PLN",
                "delta": "Wed. PLN/MWh",
                "delta_positive": True,
            })
        else:
            metrics.append({
                "label": f"{kpi_label} (avg.)",
                "value": f"{row['AVG_VAL']:.1f}",
                "delta": "",
                "delta_positive": True,
            })
    else:
        metrics.append({
            "label": f"{kpi_label} (avg.%)",
            "value": f"{row['AVG_VAL']:.1f}%",
            "delta": f"cel: {target_val:.0f}%",
            "delta_positive": compliance_pct >= 90,
        })

metrics.append({"label": "Measurement points", "value": f"{active_pp}/{total_pp}",
                "delta": "active/total", "delta_positive": True})

metric_row(metrics[:5])
st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB LAYOUT — 7 tabs matching source multi-page app
# ═══════════════════════════════════════════════════════════════════════════════
tab_dash, tab_kompl, tab_term, tab_popr, tab_pp, tab_monitor, tab_reporty = st.tabs([
    "Dashboard", "KPI Completeness", "KPI Timeliness", "KPI Correctness",
    "PP Register", "Message Monitor", "Reporty"
])

# ── TAB 1: DASHBOARD ────────────────────────────────────────────────────────
with tab_dash:
    col1, col2 = st.columns(2, gap="medium")

    with col1:
        section("Trend KPI - Daily average")
        info_tip("The lines show the average daily KPI value. A drop below the target threshold signals an SLA violation.")
        kpi_trend = load_kpi_trend(f_osds, f_procs, f_from, f_to)
        _translate_kpi(kpi_trend)
        if not kpi_trend.empty:
            fig = px.line(kpi_trend, x="CALC_DATE", y="KPI_VALUE", color="KPI_TYPE",
                          color_discrete_sequence=_COLORS)
            for ktype in kpi_trend["KPI_TYPE"].unique():
                target = kpi_trend[kpi_trend["KPI_TYPE"] == ktype]["TARGET_VALUE"].mean()
                if not pd.isna(target):
                    fig.add_hline(y=target, line_dash="dot", line_color="#555",
                                  annotation_text=f"Target {ktype}: {target:.0f}%",
                                  annotation_position="top left",
                                  annotation_font_size=9, annotation_font_color="#888")
            fig.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                              xaxis_title="", yaxis_title="%", height=320,
                              margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12))
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        section("KPI wg operatora (OSD)")
        info_tip("Comparison średniego poziomu KPI między ENEA, TAURON i PGE.")
        kpi_osd = load_kpi_by_osd(f_osds, f_procs, f_from, f_to)
        _translate_kpi(kpi_osd)
        # Exclude market KPIs (KSE) — different units, shown separately below
        kpi_osd = kpi_osd[~kpi_osd["OSD_CODE"].isin(["KSE"])]
        if not kpi_osd.empty:
            fig2 = px.bar(kpi_osd, x="OSD_CODE", y="AVG_KPI", color="KPI_TYPE",
                          barmode="group", color_discrete_sequence=_COLORS,
                          text=kpi_osd["AVG_KPI"].apply(lambda v: f"{v:.1f}%"))
            fig2.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="", yaxis_title="Mediocrea KPI (%)", height=320,
                               margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12))
            fig2.update_traces(textposition="outside", textfont_size=10)
            st.plotly_chart(fig2, use_container_width=True)

    # ── Market indicators (DEMAND_GW, RCE_PLN_MWH) — separate chart ─────────
    market_kpi = load_market_kpi(f_from, f_to)
    if not market_kpi.empty:
        col_m1, col_m2 = st.columns(2, gap="medium")
        demand = market_kpi[market_kpi["KPI_TYPE"] == "DEMAND_GW"]
        rce = market_kpi[market_kpi["KPI_TYPE"] == "RCE_PLN_MWH"]

        with col_m1:
            section("Zapotrzebowanie KSE (GW)")
            info_tip("Mediocree dobowe zapotrzebowanie w Countryowym Systemie Elektroenergetycznym. Source: PSE API.")
            if not demand.empty:
                fig_d = go.Figure()
                fig_d.add_trace(go.Scatter(
                    x=demand["CALC_DATE"], y=demand["KPI_VALUE"],
                    name="Zapotrzebowanie (GW)", fill="tozeroy",
                    line=dict(color="#29B5E8", width=2),
                    fillcolor="rgba(41,181,232,0.15)",
                ))
                fig_d.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                                    xaxis_title="", yaxis_title="GW", height=280,
                                    margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12))
                st.plotly_chart(fig_d, use_container_width=True)

        with col_m2:
            section("Price rozliczeniowa RCE (PLN/MWh)")
            info_tip("Rynkowa price energii elektrycznej — RCE z PSE. Kluczowy wskaźnik costów balanceowania.")
            if not rce.empty:
                fig_r = go.Figure()
                fig_r.add_trace(go.Scatter(
                    x=rce["CALC_DATE"], y=rce["KPI_VALUE"],
                    name="RCE (PLN/MWh)", fill="tozeroy",
                    line=dict(color="#E30613", width=2),
                    fillcolor="rgba(227,6,19,0.15)",
                ))
                fig_r.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                                    xaxis_title="", yaxis_title="PLN/MWh", height=280,
                                    margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12))
                st.plotly_chart(fig_r, use_container_width=True)

    col3, col4 = st.columns(2, gap="medium")

    with col3:
        section("Komunikaty SWI — Status terminowości")
        info_tip("'Overdue' = komunikat po deadline SLA.")
        msg_status = load_msg_status(f_osds, f_from, f_to)
        if not msg_status.empty:
            color_map = {"On time": "#27AE60", "Overdue": "#E30613"}
            fig3 = px.pie(msg_status, names="WTE_STATUS", values="CNT",
                          color="WTE_STATUS", color_discrete_map=color_map)
            fig3.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", height=300,
                               margin=dict(t=20, b=20))
            fig3.update_traces(textinfo="percent+label+value")
            st.plotly_chart(fig3, use_container_width=True)

    with col4:
        section("Messages by CSIRE process")
        info_tip("Rozkład komunikatów SWI wg nazwy process i statusu terminowości.")
        msg_proc = load_msg_by_process(f_osds, f_from, f_to)
        if not msg_proc.empty:
            color_map = {"On time": "#27AE60", "Overdue": "#E30613"}
            fig4 = px.bar(msg_proc, x="PROCESS_NAME", y="CNT", color="WTE_STATUS",
                          color_discrete_map=color_map)
            fig4.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="", yaxis_title="Number of messages", height=300,
                               margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12),
                               xaxis_tickangle=-30)
            st.plotly_chart(fig4, use_container_width=True)

    col5, col6 = st.columns(2, gap="medium")

    with col5:
        section("Billing readings — Status i timeliness")
        info_tip("Accepted, Corrected, Rejected — statusy odczytów rozliczeniowych CSIRE.")
        billing = load_billing_timeliness(f_osds, f_from, f_to)
        if not billing.empty:
            _translate_status(billing, "CSIRE_STATUS")
            billing["IS_ON_TIME"] = billing["IS_ON_TIME"].map({True: "On time", False: "After deadline"})
            fig5 = px.bar(billing, x="CSIRE_STATUS", y="CNT", color="IS_ON_TIME",
                          color_discrete_map={"On time": "#27AE60", "After deadline": "#E30613"},
                          labels={"IS_ON_TIME": "Punctuality", "CNT": "Count"}, barmode="stack")
            fig5.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="Status CSIRE", yaxis_title="Count odczytów", height=300,
                               margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12))
            st.plotly_chart(fig5, use_container_width=True)

    with col6:
        section("Daily profiles — Jakość danych urementch")
        info_tip("Correct, Szacowane, Invalid — flagi jakości profili dobowych.")
        profiles = load_profile_quality(f_osds, f_from, f_to)
        if not profiles.empty:
            _translate_status(profiles, "QUALITY_FLAG")
            profiles["IS_ON_TIME"] = profiles["IS_ON_TIME"].map({True: "On time", False: "After deadline"})
            fig6 = px.bar(profiles, x="QUALITY_FLAG", y="CNT", color="IS_ON_TIME",
                          color_discrete_map={"On time": "#27AE60", "After deadline": "#E30613"},
                          labels={"IS_ON_TIME": "Punctuality", "CNT": "Count"}, barmode="stack")
            fig6.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="Flaga jakości", yaxis_title="Count profili", height=300,
                               margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12))
            st.plotly_chart(fig6, use_container_width=True)

    col7, col8 = st.columns(2, gap="medium")

    with col7:
        section("Measurement points wg regionu i OSD")
        info_tip("Regiony z dużą liczbą PP generują więcej komunikatów CSIRE.")
        if not pp_stats.empty:
            fig7 = px.bar(pp_stats, x="REGION", y="ACTIVE_PP", color="OSD_CODE",
                          color_discrete_sequence=_COLORS, barmode="stack",
                          labels={"ACTIVE_PP": "Aktywne PP"})
            fig7.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="", yaxis_title="Aktywne PP", height=300,
                               margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12),
                               xaxis_tickangle=-30)
            st.plotly_chart(fig7, use_container_width=True)

    with col8:
        section("Data requests — Typeey odpowiedzi")
        info_tip("Shared = NOTF_SHARE, Rejected = NOTF_REJECT.")
        date_req = load_date_requests(f_osds, f_from, f_to)
        if not date_req.empty:
            _translate_status(date_req, "RESPONSE_TYPE")
            date_req["REQUEST_TYPE"] = date_req["REQUEST_TYPE"].map(lambda v: _REQUEST_TYPE_PL.get(v, v))
            req_agg = date_req.groupby(["REQUEST_TYPE", "RESPONSE_TYPE"])["CNT"].sum().reset_index()
            fig8 = px.bar(req_agg, x="REQUEST_TYPE", y="CNT", color="RESPONSE_TYPE",
                          color_discrete_map={"Shared": "#27AE60", "Rejected (request)": "#E30613"},
                          labels={"RESPONSE_TYPE": "Type odpowiedzi", "CNT": "Count"}, barmode="stack")
            fig8.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                               xaxis_title="Type żądania", yaxis_title="Count", height=300,
                               margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.12),
                               xaxis_tickangle=-30)
            st.plotly_chart(fig8, use_container_width=True)

    # ── SLA Alert Configuration ───────────────────────────────────────────────
    st.markdown("---")
    section("Konfiguracja alertów SLA — CSIRE")
    info_tip("Skonfiguruj progi KPI i częstotliwość powiadomień. Status alertu obliczany jest na podstawie ostatnich danych z KPI_DAILY.")

    st.markdown("**Alert thresholds wg typu KPI**")
    alert_col1, alert_col2, alert_col3 = st.columns(3)

    with alert_col1:
        thresh_kompl = st.number_input("Próg Completeness (%)", min_value=50.0, max_value=100.0,
                                        value=95.0, step=0.5, key="thresh_kompl",
                                        help="Alert gdy Completeness < próg przez N dni")
    with alert_col2:
        thresh_term = st.number_input("Próg Punctuality (%)", min_value=50.0, max_value=100.0,
                                       value=95.0, step=0.5, key="thresh_term",
                                       help="Alert gdy Punctuality < próg")
    with alert_col3:
        thresh_popr = st.number_input("Próg Correctness (%)", min_value=50.0, max_value=100.0,
                                       value=98.0, step=0.5, key="thresh_popr",
                                       help="Alert gdy Correctness < próg")

    alert_freq = st.selectbox("Częstotliwość sprawdzania alertów",
                               ["15 min", "1h", "6h", "24h"], index=1,
                               key="alert_freq",
                               help="Jak często Snowflake ALERT sprawdza warunki")
    breach_days = st.number_input("Próg dni naruszenia", min_value=1, max_value=30,
                                   value=3, step=1, key="breach_days",
                                   help="Count kolejnych dni naruszenia progu zanim alert się uruchomi")

    # ── Current Alert Status Badges ───────────────────────────────────────────
    st.markdown("**Aktualny status alertów**")
    try:
        latest_kpi = session.sql(f"""
            SELECT KPI_TYPE,
                   AVG(KPI_VALUE) * 100 AS LATEST_VALUE
            FROM {_SCHEMA}.KPI_DAILY
            WHERE CALC_DATE = (SELECT MAX(CALC_DATE) FROM {_SCHEMA}.KPI_DAILY)
              AND OSD_CODE IN ('{o}')
            GROUP BY KPI_TYPE
        """).to_pandas()
        kpi_values = {row["KPI_TYPE"]: row["LATEST_VALUE"] for _, row in latest_kpi.iterrows()}
    except Exception:
        kpi_values = {}

    thresholds_map = {
        "Completeness": thresh_kompl,
        "Punctuality": thresh_term,
        "Correctness": thresh_popr,
    }

    badge_cols = st.columns(3)
    for i, (kpi_name, threshold) in enumerate(thresholds_map.items()):
        val = kpi_values.get(kpi_name, None)
        if val is not None:
            is_breach = val < threshold
            badge_color = "#E30613" if is_breach else "#90EE90"
            status_text = f"ALERT ({val:.1f}% < {threshold:.1f}%)" if is_breach else f"OK ({val:.1f}%)"
        else:
            badge_color = "#888"
            status_text = "No data"
        badge_cols[i].markdown(
            f"<div style='background:#111;border:2px solid {badge_color};border-radius:8px;"
            f"padding:12px;text-align:center;'>"
            f"<div style='color:{badge_color};font-weight:bold;font-size:15px;'>{status_text}</div>"
            f"<div style='color:#aaa;font-size:12px;margin-top:4px;'>{kpi_name} — Threshold: {threshold:.1f}%</div>"
            f"</div>", unsafe_allow_html=True
        )

    # ── Alert DDL Preview ─────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("Snowflake alert DDL preview (ready for deployment)"):
        freq_map = {"15 min": "1 MINUTE", "1h": "1 HOUR", "6h": "6 HOUR", "24h": "1 DAY"}
        schedule = freq_map.get(alert_freq, "1 HOUR")
        for kpi_name, threshold in thresholds_map.items():
            kpi_key = kpi_name.upper().replace("Ś","S").replace("Ć","C").replace("Ó","O").replace("Ń","N")
            st.code(f"""
CREATE OR REPLACE ALERT ORLEN_ENGLISH_DEMO.RFP.CSIRE_ALERT_{kpi_key[:5]}
  WAREHOUSE = ORLEN_WH
  SCHEDULE = 'USING CRON 0 */{schedule.split()[0] if 'HOUR' in schedule else '*/15'} * * * UTC'
  IF (EXISTS (
    SELECT 1
    FROM ORLEN_ENGLISH_DEMO.CSIRE.KPI_DAILY
    WHERE KPI_TYPE = '{kpi_name}'
      AND CALC_DATE >= DATEADD('DAY', -{breach_days}, CURRENT_DATE())
    HAVING AVG(KPI_VALUE) * 100 < {threshold}
  ))
  THEN
    INSERT INTO ORLEN_ENGLISH_DEMO.RFP.CSIRE_ALERT_LOG
      (ALERT_TIME, KPI_TYPE, THRESHOLD_PCT, TRIGGERED_VALUE, BREACH_DAYS)
    SELECT CURRENT_TIMESTAMP(), '{kpi_name}', {threshold}, AVG(KPI_VALUE)*100, {breach_days}
    FROM ORLEN_ENGLISH_DEMO.CSIRE.KPI_DAILY
    WHERE KPI_TYPE = '{kpi_name}'
      AND CALC_DATE >= DATEADD('DAY', -{breach_days}, CURRENT_DATE());
""", language="sql")

    # ── Alert History ─────────────────────────────────────────────────────────
    st.markdown("**CSIRE alert history**")
    try:
        df_alert_log = session.sql("""
            SELECT ALERT_TIME, KPI_TYPE, THRESHOLD_PCT, TRIGGERED_VALUE, BREACH_DAYS
            FROM ORLEN_ENGLISH_DEMO.RFP.CSIRE_ALERT_LOG
            ORDER BY ALERT_TIME DESC
            LIMIT 50
        """).to_pandas()
        if df_alert_log.empty:
            st.info("Brak historii alertów. Tabela CSIRE_ALERT_LOG jest pusta (żaden alert nie został jeszcze wyzwolony).")
        else:
            st.dateframe(df_alert_log, use_container_width=True, hide_index=True)
    except Exception:
        st.info("Tabela CSIRE_ALERT_LOG nie istnieje. Wdróż DDL alertów aby zacząć rejestrować historię.")


# ── TAB 2: KPI COMPLETENESS ───────────────────────── ─────────────────────────
with tab_kompl:
    section("KPI Completeness (Completeness [%])")
    info_tip("Completeness [%] = Kp / Kwp × 100% — stosunek dostarczonych komunikatów do wymaganych.")

    kc1, kc2, kc3 = st.columns(3)
    with kc1:
        k_process = st.selectbox("Process", ["6.1", "6.2", "7.2"], key="compl_proc")
    with kc2:
        k_period = st.selectbox("Period", ["1d", "5d", "1m", "6m"], key="compl_period")
    with kc3:
        k_days = st.slider("Day range", 7, 180, 30, key="compl_days")

    k_summary = load_kpi_summary_detail(f_osds, k_process, k_period, "COMPLETENESS", k_days)
    if not k_summary.empty and k_summary["TOTAL_DAYS"].iloc[0] > 0:
        r = k_summary.iloc[0]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Mediocrea Completeness [%]", f"{r['AVG_KPI']:.1f}%")
        m2.metric("Min / Max", f"{r['MIN_KPI']:.1f}% / {r['MAX_KPI']:.1f}%")
        m3.metric("Cel", f"{r['TARGET']:.1f}%")
        comp_rate = r["COMPLIANT_DAYS"] / r["TOTAL_DAYS"] * 100
        m4.metric("Compatibility", f"{comp_rate:.0f}%", delta=f"{int(r['COMPLIANT_DAYS'])}/{int(r['TOTAL_DAYS'])} dni")

    st.markdown("---")
    section(f"Trend Kompletności — Process {k_process} ({k_period})")
    k_trend = load_kpi_detail(f_osds, k_process, k_period, "COMPLETENESS", k_days)
    if not k_trend.empty:
        fig_k = px.line(k_trend, x="CALC_DATE", y="KPI_VALUE", color="OSD_CODE", markers=True,
                        color_discrete_sequence=_COLORS)
        target_v = k_trend["TARGET_VALUE"].iloc[0] if "TARGET_VALUE" in k_trend.columns else 95
        fig_k.add_hline(y=target_v, line_dash="dash", line_color="#E30613", opacity=0.6,
                        annotation_text=f"Target {target_v:.0f}%")
        fig_k.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                            yaxis_title="Completeness [%] [%]", xaxis_title="", height=350,
                            margin=dict(t=20, b=20), legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig_k, use_container_width=True)

    if k_process == "6.1":
        st.markdown("---")
        section("Processs Details 6.1 — Profile Dobowe")
        st.markdown("""| Attribute | Required value |
        |---------|-----------------|
        | PL-096 System type | CK0201, CK0202, CK0203 (VOC) |
        | PL-095 Connection status | E22 (Connected) |
        | PL-082 Physical status | CK0069 (Attached) |
        | PL-099 Measurement method | E13 |""")
        pp_det = load_pp_summary_detail(f_osds)
        if not pp_det.empty:
            st.info(f"Qualifying MPs: **{int(pp_det['ELIGIBLE_61'].iloc[0])}**")


# ── TABLE 3: TIMELINESS KPI ───────────────────────── ─────────────────────────
with tab_term:
    section("KPI Timeliness (Timeliness [%])")
    info_tip("Timeliness [%] = Tp / Twp × 100% — stosunek komunikatów dostarczonych terminowo do wszystkich.")

    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        t_process = st.selectbox("Process", ["6.1", "6.2", "7.2", "PROC"], key="time_proc")
    with tc2:
        t_period = st.selectbox("Period", ["1d", "5d", "1m", "6m"], key="time_period")
    with tc3:
        t_days = st.slider("Day range", 7, 180, 30, key="time_days")

    t_summary = load_kpi_summary_detail(f_osds, t_process, t_period, "TIMELINESS", t_days)
    if not t_summary.empty and t_summary["TOTAL_DAYS"].iloc[0] > 0:
        r = t_summary.iloc[0]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Mediocrea Timeliness [%]", f"{r['AVG_KPI']:.1f}%")
        m2.metric("Min / Max", f"{r['MIN_KPI']:.1f}% / {r['MAX_KPI']:.1f}%")
        m3.metric("Cel", f"{r['TARGET']:.1f}%")
        comp_rate = r["COMPLIANT_DAYS"] / r["TOTAL_DAYS"] * 100
        m4.metric("Compatibility", f"{comp_rate:.0f}%", delta=f"{int(r['COMPLIANT_DAYS'])}/{int(r['TOTAL_DAYS'])} dni")

    st.markdown("---")
    section(f"Trend Terminowości — Process {t_process} ({t_period})")
    t_trend = load_kpi_detail(f_osds, t_process, t_period, "TIMELINESS", t_days)
    if not t_trend.empty:
        fig_t = px.line(t_trend, x="CALC_DATE", y="KPI_VALUE", color="OSD_CODE", markers=True,
                        color_discrete_sequence=_COLORS)
        target_v = t_trend["TARGET_VALUE"].iloc[0] if "TARGET_VALUE" in t_trend.columns else 90
        fig_t.add_hline(y=target_v, line_dash="dash", line_color="#E30613", opacity=0.6,
                        annotation_text=f"Target {target_v:.0f}%")
        fig_t.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                            yaxis_title="Timeliness [%] [%]", xaxis_title="", height=350,
                            margin=dict(t=20, b=20), legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig_t, use_container_width=True)

    st.markdown("---")
    section("Deadline analysis — Daily profiles (6.1)")
    deadline = load_deadline_analysis()
    if not deadline.empty:
        fig_dl = px.bar(deadline, x="PROFILE_DATE", y=["ON_TIME", "LATE"], barmode="stack",
                        color_discrete_map={"ON_TIME": "#27AE60", "LATE": "#E30613"})
        fig_dl.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                             yaxis_title="Number of messages", xaxis_title="", height=280,
                             margin=dict(t=20, b=20), legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig_dl, use_container_width=True)


# ── TAB 4: KPI POPRAWNOŚĆ ───────────────────────────────────────────────────
with tab_popr:
    section("KPI Correctness (Correctness [%])")
    info_tip("Correctness [%] = P / Pw × 100% — stosunek poprawnych (zwalidowanych) komunikatów do wszystkich przesłanych.")

    pc1, pc2, pc3 = st.columns(3)
    with pc1:
        p_process = st.selectbox("Process", ["6.1"], key="corr_proc")
    with pc2:
        p_period = st.selectbox("Period", ["1d", "1m", "6m"], key="corr_period")
    with pc3:
        p_days = st.slider("Day range", 7, 180, 30, key="corr_days")

    p_summary = load_kpi_summary_detail(f_osds, p_process, p_period, "CORRECTNESS", p_days)
    if not p_summary.empty and p_summary["TOTAL_DAYS"].iloc[0] > 0:
        r = p_summary.iloc[0]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Mediocrea Correctness [%]", f"{r['AVG_KPI']:.1f}%")
        m2.metric("Min / Max", f"{r['MIN_KPI']:.1f}% / {r['MAX_KPI']:.1f}%")
        m3.metric("Cel", f"{r['TARGET']:.1f}%")
        comp_rate = r["COMPLIANT_DAYS"] / r["TOTAL_DAYS"] * 100
        m4.metric("Compatibility", f"{comp_rate:.0f}%", delta=f"{int(r['COMPLIANT_DAYS'])}/{int(r['TOTAL_DAYS'])} dni")

    st.markdown("---")
    section(f"Trend Poprawności — Process {p_process} ({p_period})")
    p_trend = load_kpi_detail(f_osds, p_process, p_period, "CORRECTNESS", p_days)
    if not p_trend.empty:
        fig_p = px.line(p_trend, x="CALC_DATE", y="KPI_VALUE", color="OSD_CODE", markers=True,
                        color_discrete_sequence=_COLORS)
        target_v = p_trend["TARGET_VALUE"].iloc[0] if "TARGET_VALUE" in p_trend.columns else 92
        fig_p.add_hline(y=target_v, line_dash="dash", line_color="#E30613", opacity=0.6,
                        annotation_text=f"Target {target_v:.0f}%")
        fig_p.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                            yaxis_title="Correctness [%] [%]", xaxis_title="", height=350,
                            margin=dict(t=20, b=20), legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig_p, use_container_width=True)

    st.markdown("---")
    col_va, col_vb = st.columns(2)
    with col_va:
        section("Walidacja komunikatów SWI")
        validation = load_validation_breakdown()
        if not validation.empty:
            _translate_status(validation, "VALIDATION_STATUS")
            fig_val = px.pie(validation, names="VALIDATION_STATUS", values="CNT",
                             color="VALIDATION_STATUS",
                             color_discrete_map={"Correct": "#27AE60", "Invalid": "#E30613", "Pending": "#F5A623"})
            fig_val.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", height=280,
                                  margin=dict(t=20, b=20))
            st.plotly_chart(fig_val, use_container_width=True)
    with col_vb:
        section("Status profili dobowych w CSIRE")
        prof_status = load_profile_status()
        if not prof_status.empty:
            _translate_status(prof_status, "CSIRE_STATUS")
            fig_ps = px.bar(prof_status, x="CSIRE_STATUS", y="CNT", color="CSIRE_STATUS",
                            color_discrete_map={"Accepted": "#27AE60", "Corrected": "#F5A623",
                                                "Rejected": "#E30613", "Submitted": "#29B5E8"})
            fig_ps.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                                 showlegend=False, yaxis_title="Count", xaxis_title="Status CSIRE",
                                 height=280, margin=dict(t=20, b=20))
            st.plotly_chart(fig_ps, use_container_width=True)


# ── TAB 5: REJESTR PP ───────────────────────────────────────────────────────
with tab_pp:
    section("Rejestr Punktów Measurement (PP)")
    info_tip("Przegląd i filtrowanie punktów urementch zarejestrowanych w CSIRE.")

    pp_sum = load_pp_summary_detail(f_osds)
    if not pp_sum.empty:
        r = pp_sum.iloc[0]
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Razem PP", int(r["TOTAL"]))
        c2.metric("Meteri LZO", int(r["SMART"]))
        c3.metric("Conventional", int(r["CONVENTIONAL"]))
        c4.metric("Kwalifikujące 6.1", int(r["ELIGIBLE_61"]))
        c5.metric("HasLateUpdate", int(r["LATE_UPDATE"]))

    st.markdown("---")
    section("Lista PP")
    pp_date = load_pp_detail(f_osds)
    if not pp_date.empty:
        st.dateframe(
            pp_date, use_container_width=True, hide_index=True,
            column_config={
                "PP_ID": st.column_config.TextColumn("ID PP", width="small"),
                "OSD_CODE": st.column_config.TextColumn("OSD", width="small"),
                "PL_096_TYP_UKLADU": st.column_config.TextColumn("Type układu"),
                "PL_095_STATUS_PRZYLACZENIA": st.column_config.TextColumn("Status przył."),
                "PL_082_STATUS_FIZYCZNY": st.column_config.TextColumn("Status fiz."),
                "HAS_LATE_UPDATE": st.column_config.CheckboxColumn("Delay"),
                "CONTRACTED_POWER_KW": st.column_config.NumberColumn("Power [kW]", format="%.1f"),
                "INSTALLED_DATE": st.column_config.DateColumn("Date inst."),
                "IS_ACTIVE": st.column_config.CheckboxColumn("Aktywny"),
            },
        )
        st.caption(f"Wyświetlono {len(pp_date)} PP")
    else:
        st.warning("Brak PP spełniających kryteria filtrowania.")

    with st.expander("Legenda typów układów urementch"):
        st.markdown("""| Code | Description |
        |-----|------|
        | CK0201 | VOC full (remote reading, full functionality) |
        | CK0202 | VOC partial with contactor |
        | CK0203 | VOC partial without contactor |
        | CK0204 | Conventional (no remote reading) |
        | CK0205 | Conventional old |

        **Note:** Until June 30, 2026, conventional meters (CK0204, CK0205) are exempt from the obligation
        reporting daily profiles (HasLateUpdate = TRUE).""")


# ── TAB 6: MESSAGE MONITOR ─────────────────────── ───────────────────────
with tab_monitor:
    section("Message Monitor SWI")
    info_tip("Przepływ komunikatów w Standardzie Wymiany Informacji (SWI v5.3).")

    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        m_wte = st.selectbox("Status WTE", ["Wszystkie", "On time", "Overdue"], key="msg_wte")
    with mc2:
        _VAL_PL_TO_DB = {"Wszystkie": "Wszystkie", "Correct": "VALID", "Invalid": "INVALID", "Pending": "PENDING"}
        m_val_label = st.selectbox("Walidacja", list(_VAL_PL_TO_DB.keys()), key="msg_val")
        m_val = _VAL_PL_TO_DB[m_val_label]
    with mc3:
        m_days = st.slider("Day range", 1, 180, 30, key="msg_days")

    stats = load_msg_stats(f_osds, m_days, m_wte, m_val)
    if not stats.empty:
        r = stats.iloc[0]
        s1, s2, s3, s4, s5 = st.columns(5)
        s1.metric("Razem", int(r["TOTAL"]))
        s2.metric("On time", int(r["ON_TIME"]))
        s3.metric("Overdue", int(r["OVERDUE"]), delta=f"-{int(r['OVERDUE'])}", delta_color="inverse")
        s4.metric("Poprawne", int(r["VALID_CNT"]))
        s5.metric("Niepoprawne", int(r["INVALID_CNT"]), delta=f"-{int(r['INVALID_CNT'])}", delta_color="inverse")

    st.markdown("---")
    col_ma, col_mb = st.columns(2)

    with col_ma:
        section("Volume wg kodu SWI")
        by_code, by_wte = load_msg_by_code(f_osds, m_days, m_wte, m_val)
        if not by_code.empty:
            fig_mc = px.bar(by_code, x="SWI_MSG_CODE", y="CNT", color="SWI_MSG_CODE",
                            hover_date=["PROCESS_NAME"], color_discrete_sequence=_COLORS)
            fig_mc.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                                 showlegend=False, yaxis_title="Count", xaxis_title="SWI Code",
                                 height=300, margin=dict(t=20, b=20))
            st.plotly_chart(fig_mc, use_container_width=True)

    with col_mb:
        section("WTE status by code")
        if not by_wte.empty:
            fig_mw = px.bar(by_wte, x="SWI_MSG_CODE", y="CNT", color="WTE_STATUS",
                            barmode="group", color_discrete_map={"On time": "#27AE60", "Overdue": "#E30613"})
            fig_mw.update_layout(template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#111",
                                 yaxis_title="Count", xaxis_title="SWI Code", height=300,
                                 margin=dict(t=20, b=20), legend=dict(orientation="h", y=-0.15))
            st.plotly_chart(fig_mw, use_container_width=True)

    st.markdown("---")
    section("Recent messages")
    messages = load_messages_filtered(f_osds, m_days, m_wte, m_val)
    if not messages.empty:
        _translate_status(messages, "VALIDATION_STATUS")
        st.dateframe(
            messages, use_container_width=True, hide_index=True,
            column_config={
                "MSG_ID": st.column_config.NumberColumn("ID", width="small"),
                "SWI_MSG_CODE": st.column_config.TextColumn("SWI Code"),
                "PROCESS_NAME": st.column_config.TextColumn("Process"),
                "WTE_STATUS": st.column_config.TextColumn("WTE"),
                "VALIDATION_STATUS": st.column_config.TextColumn("Walidacja"),
                "MSG_TIMESTAMP": st.column_config.DatetimeColumn("Czas", format="YYYY-MM-DD HH:mm"),
            },
        )

    with st.expander("Aktorzy CSIRE"):
        st.markdown("""| Actor | Description |
        |-------|------|
        | **OIRE** | Energy Market Information Operator (PSE S.A.) |
        | **OSD** | Distribution System Operator |
        | **OSE** | Power System Operator |
        | **SE** | Energy Seller |
        | **POB** | Entity Responsible for Balancing |
        | **UU** | Authorized User (with the recipient's consent) |""")


# ── TAB 7: RAPORTY ──────────────────────────────────────────────────────────
with tab_reporty:
    section("Reporty CSIRE")
    info_tip("Generowanie reportów regulacyjnych i operacyjnych z możliwością pobrania CSV.")

    from datetime import datetime

    report_type = st.selectbox("Wybierz report", [
        "Report KPI monthly",
        "Message report 7.2",
    ], key="report_type")

    report_month = st.date_input("Month reportowy", value=datetime.today().replace(day=1), key="rpt_month")
    month_start = report_month.replace(day=1).strftime("%Y-%m-%d")

    st.markdown("---")

    if report_type == "Report KPI monthly":
        section(f"Report KPI — {report_month.strftime('%B %Y')}")
        st.markdown(f"**OSD:** {', '.join(f_osds)} | **Legal basis:** Regulation MKiŚ z 10.01.2022")

        kpi_report = load_kpi_report(f_osds, month_start)
        if not kpi_report.empty:
            _translate_kpi(kpi_report)
            st.dateframe(
                kpi_report, use_container_width=True, hide_index=True,
                column_config={
                    "PROCESS_CODE": "Process", "PERIOD_TYPE": "Period", "KPI_TYPE": "KPI",
                    "SREDNIA": st.column_config.NumberColumn("Mediocrea [%]", format="%.2f"),
                    "MINIMUM": st.column_config.NumberColumn("Min [%]", format="%.2f"),
                    "MAKSIMUM": st.column_config.NumberColumn("Max [%]", format="%.2f"),
                    "CEL": st.column_config.NumberColumn("Target [%]", format="%.2f"),
                    "DNI_ZGODNE": "Dni zgodne", "DNI_RAZEM": "Dni razem",
                },
            )
            csv = kpi_report.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", date=csv,
                               file_name=f"kpi_report_{report_month.strftime('%Y%m')}.csv",
                               mime="text/csv", type="primary")
        else:
            st.info("No KPI date for the selected month.")

    elif report_type == "Message report 7.2":
        section(f"Report uaccessniania danych (7.2) — {report_month.strftime('%B %Y')}")

        req_report = load_date_request_report(f_osds, month_start)
        if not req_report.empty:
            st.dateframe(req_report, use_container_width=True, hide_index=True)
            csv = req_report.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", date=csv,
                               file_name=f"date_requests_72_{report_month.strftime('%Y%m')}.csv",
                               mime="text/csv", type="primary")
        else:
            st.info("No 7.2 request date for the selected month.")

    st.markdown("---")
    try:
        _now_w = session.sql("SELECT CONVERT_TIMEZONE('Europe/Warsaw', CURRENT_TIMESTAMP())::VARCHAR AS W").to_pandas()["W"][0][:16]
    except Exception:
        _now_w = datetime.now().strftime('%Y-%m-%d %H:%M')
    st.caption(f"""Report generated: {_now_w} (Europe/Warsaw) |
    System: CSIRE Monitor v2.0 |
    Operator: PSE S.A. (OIRE) |
    Legal basis: Energy Law, Regulation of the Ministry of Environmental Protection of January 10, 2022 |
    Standard: SWI v5.3""")


# ── Footer ───────────────────────────────────────────────────────────────────
with st.expander("Data source i zakres"):
    st.markdown("""
    **Source:** CSIRE powerk date (OIRE process simulation)  
    **Operatorzy (OSD):** ENEA, TAURON, PGE  
    **Processses:** 6.1 (exchange of measurement date), 6.2 (settlements), 7.2 (date sharing)  
    **Tables:** KPI_DAILY (8,643 records), PP_MASTER (500 PP), PROCESS_MESSAGES (3,000), BILLING_READINGS (5,880), DAILY_PROFILES (43,260), DATA_REQUESTS (2,000)  
    **Application:** SLA monitoring of CSIRE processes, audit of the timeliness of SWI messages, quality management of OSD measurement date
    """)
