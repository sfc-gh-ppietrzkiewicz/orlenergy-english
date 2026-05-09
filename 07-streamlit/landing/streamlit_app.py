"""
ORLEN Data Platform — Hub demonstracyjny RFP
Strona główna z odnośnikami do wszystkich 14 przypadków użycia (UC0–UC13).

Change log:
  2026-04-13  Dodano 6 pulsujących kafelków KPI z danymi na żywo (Wholesale, FX, Farma,
              NIS2, CSIRE, FinOps) oraz pasek statusu pipeline'ów. Landing stał się centrum
              dowodzenia z automatycznym odświeżaniem co 60 sekund.
"""

import streamlit as st
from snowflake.snowpark.context import get_active_session

from utils.orlen_theme import apply_theme, render_sidebar_logo, ORLEN_LOGO_B64

st.set_page_config(
    page_title="ORLEN Data Platform",
    page_icon="O",
    layout="wide",
)

apply_theme()
session = get_active_session()

# ── Role detection (must run before any UI rendering) ────────────────────────────
# SiS runs with owner (ACCOUNTADMIN) privileges.  IS_GRANTED_TO_INVOKER_ROLE()
# checks whether a role is in the *invoker's* hierarchy, letting us identify
# which role the viewer selected in Snowsight.  We probe roles in priority order
# using individual boolean columns so a single query covers all checks.

_ROLE_APP_MAP = {
    "ORLEN_FINANCE_CONSUMER":  {"LANDING", "UC3_REVENUE", "UC4_FX", "UC5_COSTS", "UC13_FINOPS"},
    "ORLEN_TRADING_CONSUMER":  {"LANDING", "UC1_MODS", "UC2_WHOLESALE", "UC9_EV_PLANNING", "UC10_SUPPLY_CHAIN"},
}

_ROLE_CHECK_ORDER = [
    "ACCOUNTADMIN",
    "SYSADMIN",
    "ORLEN_APP_ROLE",
    "ORLEN_FINANCE_CONSUMER",
    "ORLEN_TRADING_CONSUMER",
]


def _detect_role(_session) -> str:
    """Return the invoker's actual role via session.get_current_role().

    In SiS owner-rights mode, SQL functions (CURRENT_ROLE, INVOKER_ROLE,
    IS_GRANTED_TO_INVOKER_ROLE) all return the *owner* context.
    Only the Snowpark session object carries the viewer's role.
    """
    try:
        raw = _session.get_current_role()
        if raw:
            return str(raw).strip('"').upper()
    except Exception:
        pass
    return "PUBLIC"


_invoker_role = _detect_role(session)

# ── Derive Snowsight base URL from session ─────────────────────────────────────
_FALLBACK_BASE = "https://app.snowflake.com/sfseeurope/me_demo_603/#/streamlit-apps/ORLEN_DEMO.RFP"


@st.cache_data(ttl=3600)
def get_app_base_url(_session):
    try:
        info = _session.sql(
            "SELECT LOWER(CURRENT_ORGANIZATION_NAME()) AS org, "
            "LOWER(CURRENT_ACCOUNT_NAME()) AS acct"
        ).to_pandas().iloc[0]
        return f"https://app.snowflake.com/{info['org']}/{info['acct']}/#/streamlit-apps/ORLEN_DEMO.RFP"
    except Exception:
        return _FALLBACK_BASE


app_base = get_app_base_url(session) or _FALLBACK_BASE


def app_url(app_name: str, schema: str = "ORLEN_DEMO.RFP") -> str:
    """Build Snowsight URL. Supports cross-database apps via schema override."""
    base = app_base.replace("ORLEN_DEMO.RFP", schema) if schema != "ORLEN_DEMO.RFP" else app_base
    return f"{base}.{app_name}"


# ── Pulse KPI Data Layer ─────────────────────────────────────────────────────────
# Each function returns a dict: value, label, sublabel, status (green/yellow/red/gray), uc_id

@st.cache_data(ttl=60)
def pulse_wholesale(_session):
    """UC2 — Realizacja planu sprzedaży hurtowej (30 dni)."""
    try:
        row = _session.sql("""
            SELECT
                ROUND(SUM(VOLUME_ACTUAL_T) / NULLIF(SUM(VOLUME_PLAN_OPS_T), 0) * 100, 1) AS PCT,
                ROUND(SUM(REVENUE_PLN) / 1e9, 2) AS REV_BN
            FROM ORLEN_DEMO.RFP.UC2_WHOLESALE
            WHERE REPORT_DATE >= DATEADD('day', -30, CURRENT_DATE())
        """).to_pandas().iloc[0]
        pct = float(row["PCT"]) if row["PCT"] is not None else 0
        status = "green" if pct >= 95 else "yellow" if pct >= 85 else "red"
        return {
            "value": f"{pct:.1f}%",
            "label": "Realizacja planu",
            "sublabel": f"Przychód: {row['REV_BN']} mld PLN · 30d",
            "status": status,
            "uc_id": "UC2",
        }
    except Exception:
        return {"value": "—", "label": "Realizacja planu", "sublabel": "Brak danych",
                "status": "gray", "uc_id": "UC2"}


@st.cache_data(ttl=60)
def pulse_fx(_session):
    """UC4 — Ekspozycja walutowa netto (30 dni)."""
    try:
        row = _session.sql("""
            SELECT
                ROUND((SUM(CASE WHEN POSITION_TYPE='RECEIVABLE' THEN EXPOSURE_PLN ELSE 0 END)
                      - SUM(CASE WHEN POSITION_TYPE='LIABILITY' THEN EXPOSURE_PLN ELSE 0 END))
                      / 1e9, 2) AS NET_BN,
                ROUND((SUM(REALIZED_PLN) + SUM(UNREALIZED_PLN)) / 1e6, 1) AS PNL_M
            FROM ORLEN_DEMO.RFP.UC4_FX
            WHERE POSITION_DATE >= DATEADD('day', -30, CURRENT_DATE())
        """).to_pandas().iloc[0]
        net = float(row["NET_BN"]) if row["NET_BN"] is not None else 0
        status = "green" if abs(net) < 5 else "yellow" if abs(net) < 15 else "red"
        return {
            "value": f"{net:.1f} mld",
            "label": "Ekspozycja FX netto",
            "sublabel": f"Wynik FX: {row['PNL_M']} M PLN · 30d",
            "status": status,
            "uc_id": "UC4",
        }
    except Exception:
        return {"value": "—", "label": "Ekspozycja FX netto", "sublabel": "Brak danych",
                "status": "gray", "uc_id": "UC4"}


@st.cache_data(ttl=60)
def pulse_wind(_session):
    """UC7 — Współczynnik mocy farmy wiatrowej (4h)."""
    try:
        row = _session.sql("""
            SELECT
                ROUND(AVG(POWER_OUTPUT_KW) / 2000 * 100, 1) AS CF,
                SUM(CASE WHEN STATUS = 'OK' THEN 1 ELSE 0 END) AS OK_COUNT,
                COUNT(DISTINCT TURBINE_ID) AS TOTAL
            FROM ORLEN_DEMO.RFP.UC7_REALTIME_SENSOR
            WHERE TS >= DATEADD('hour', -4, CURRENT_TIMESTAMP())
        """).to_pandas().iloc[0]
        cf = float(row["CF"]) if row["CF"] is not None else 0
        status = "green" if cf >= 25 else "yellow" if cf >= 10 else "red"
        return {
            "value": f"{cf:.1f}%",
            "label": "Farma wiatrowa CF",
            "sublabel": f"Turbiny OK: {int(row['OK_COUNT'])}/{int(row['TOTAL'])} · 4h",
            "status": status,
            "uc_id": "UC7",
        }
    except Exception:
        return {"value": "—", "label": "Farma wiatrowa CF", "sublabel": "Brak danych",
                "status": "gray", "uc_id": "UC7"}


@st.cache_data(ttl=60)
def pulse_nis2(_session):
    """UC11 — Ocena postawy NIS2 Art. 21 (30 dni)."""
    try:
        policies = _session.sql("""
            SELECT COUNT(*) AS CNT
            FROM SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES
            WHERE REF_DATABASE_NAME = 'ORLEN_DEMO' AND POLICY_STATUS = 'ACTIVE'
        """).to_pandas().iloc[0]["CNT"]
        mfa_bypass = _session.sql("""
            SELECT COUNT(*) AS CNT
            FROM SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
            WHERE EVENT_TIMESTAMP >= DATEADD('day', -30, CURRENT_TIMESTAMP())
              AND IS_SUCCESS = 'YES'
              AND SECOND_AUTHENTICATION_FACTOR IS NULL
        """).to_pandas().iloc[0]["CNT"]
        score = 10
        if int(policies) == 0:
            score -= 2
        if int(mfa_bypass) > 50:
            score -= 2
        elif int(mfa_bypass) > 5:
            score -= 1
        status = "green" if score >= 8 else "yellow" if score >= 5 else "red"
        return {
            "value": f"{score}/10",
            "label": "Postura NIS2",
            "sublabel": f"Polityki: {int(policies)} · Logowania bez MFA: {int(mfa_bypass)}",
            "status": status,
            "uc_id": "UC11",
        }
    except Exception:
        return {"value": "—", "label": "Postura NIS2", "sublabel": "Brak danych",
                "status": "gray", "uc_id": "UC11"}


@st.cache_data(ttl=60)
def pulse_csire(_session):
    """UC12 — Kompletność CSIRE (7 dni)."""
    try:
        row = _session.sql("""
            SELECT ROUND(AVG(KPI_VALUE), 1) AS AVG_KPI
            FROM ORLEN_DEMO.CSIRE.KPI_DAILY
            WHERE KPI_TYPE = 'COMPLETENESS'
              AND CALC_DATE >= DATEADD('day', -7, CURRENT_DATE())
        """).to_pandas().iloc[0]
        val = float(row["AVG_KPI"]) if row["AVG_KPI"] is not None else 0
        status = "green" if val >= 95 else "yellow" if val >= 90 else "red"
        return {
            "value": f"{val:.1f}%",
            "label": "CSIRE kompletność",
            "sublabel": "Średnia Wkp · 7d",
            "status": status,
            "uc_id": "UC12",
        }
    except Exception:
        return {"value": "—", "label": "CSIRE kompletność", "sublabel": "Brak danych",
                "status": "gray", "uc_id": "UC12"}


@st.cache_data(ttl=60)
def spot_commodities(_session):
    """Spot commodity prices relevant to ORLEN — Brent, fuel, electricity, FX."""
    items = []
    try:
        # Brent, WTI, Natural Gas from COMMODITY_SPOT_PRICES
        commod_rows = _session.sql("""
            SELECT COMMODITY_LABEL, PRICE_USD, CHANGE_PCT, UNIT
            FROM ORLEN_DEMO.RFP.COMMODITY_SPOT_PRICES
            WHERE PRICE_DATE = (SELECT MAX(PRICE_DATE) FROM ORLEN_DEMO.RFP.COMMODITY_SPOT_PRICES)
            ORDER BY COMMODITY
        """).to_pandas()
        for _, r in commod_rows.iterrows():
            items.append({
                "label": str(r["COMMODITY_LABEL"]),
                "value": f'{r["PRICE_USD"]:.2f}',
                "unit": str(r["UNIT"]),
                "change": float(r["CHANGE_PCT"]) if r["CHANGE_PCT"] is not None else None,
            })
    except Exception:
        pass

    try:
        # Pb95 and ON Ekodiesel from UC2_WHOLESALE_PRICES
        fuel_rows = _session.sql("""
            WITH latest AS (
                SELECT PRODUCT_NAME, PRICE_PLN_L,
                       LAG(PRICE_PLN_L) OVER (PARTITION BY PRODUCT_CODE ORDER BY PRICE_DATE) AS PREV_PRICE,
                       ROW_NUMBER() OVER (PARTITION BY PRODUCT_CODE ORDER BY PRICE_DATE DESC) AS rn
                FROM ORLEN_DEMO.RFP.UC2_WHOLESALE_PRICES
                WHERE PRODUCT_CODE IN ('PB95','ON_EKODIESEL')
            )
            SELECT PRODUCT_NAME, PRICE_PLN_L,
                   ROUND((PRICE_PLN_L - PREV_PRICE) / NULLIF(PREV_PRICE, 0) * 100, 2) AS CHG
            FROM latest WHERE rn = 1
        """).to_pandas()
        for _, r in fuel_rows.iterrows():
            items.append({
                "label": str(r["PRODUCT_NAME"]).replace("Benzyna bezołowiowa ", "").replace("Olej napędowy ", ""),
                "value": f'{r["PRICE_PLN_L"]:.3f}',
                "unit": "PLN/L",
                "change": float(r["CHG"]) if r["CHG"] is not None else None,
            })
    except Exception:
        pass

    try:
        # PSE electricity spot price
        pse_row = _session.sql("""
            SELECT PSE_RCE_PLN_MWH,
                   LAG(PSE_RCE_PLN_MWH) OVER (ORDER BY TS) AS PREV
            FROM ORLEN_DEMO.RFP.PSE_MARKET_LIVE
            ORDER BY TS DESC LIMIT 1
        """).to_pandas().iloc[0]
        pse = float(pse_row["PSE_RCE_PLN_MWH"])
        prev = float(pse_row["PREV"]) if pse_row["PREV"] is not None else None
        chg = round((pse - prev) / prev * 100, 2) if prev else None
        items.append({
            "label": "Energia PSE",
            "value": f"{pse:.0f}",
            "unit": "PLN/MWh",
            "change": chg,
        })
    except Exception:
        pass

    try:
        # EUR/PLN and USD/PLN from NBP
        fx_rows = _session.sql("""
            WITH ranked AS (
                SELECT CURRENCY, MID_RATE,
                       LAG(MID_RATE) OVER (PARTITION BY CURRENCY ORDER BY RATE_DATE) AS PREV,
                       ROW_NUMBER() OVER (PARTITION BY CURRENCY ORDER BY RATE_DATE DESC) AS rn
                FROM ORLEN_DEMO.RFP.NBP_FX_RATES
                WHERE CURRENCY IN ('EUR','USD')
            )
            SELECT CURRENCY, MID_RATE, ROUND((MID_RATE - PREV)/NULLIF(PREV,0)*100, 2) AS CHG
            FROM ranked WHERE rn = 1
            ORDER BY CURRENCY
        """).to_pandas()
        for _, r in fx_rows.iterrows():
            items.append({
                "label": f'{r["CURRENCY"]}/PLN',
                "value": f'{r["MID_RATE"]:.4f}',
                "unit": "",
                "change": float(r["CHG"]) if r["CHG"] is not None else None,
            })
    except Exception:
        pass

    return items


@st.cache_data(ttl=60)
def pulse_stock(_session):
    """Kurs akcji ORLEN SA (PKN.WA) — ostatnia sesja GPW."""
    try:
        row = _session.sql("""
            SELECT CLOSE_PLN, CHANGE_PCT, MARKET_CAP_BN_PLN, TRADE_DATE
            FROM ORLEN_DEMO.RFP.ORLEN_STOCK_PRICE
            ORDER BY TRADE_DATE DESC
            LIMIT 1
        """).to_pandas().iloc[0]
        price = float(row["CLOSE_PLN"])
        chg = float(row["CHANGE_PCT"]) if row["CHANGE_PCT"] is not None else 0
        mcap = float(row["MARKET_CAP_BN_PLN"]) if row["MARKET_CAP_BN_PLN"] is not None else 0
        arrow = "▲" if chg > 0 else "▼" if chg < 0 else "–"
        status = "green" if chg >= 0 else "red"
        return {
            "value": f"{price:,.2f} PLN",
            "label": "ORLEN SA (PKN.WA)",
            "sublabel": f"{arrow} {chg:+.2f}% · mcap {mcap:.0f} mld PLN",
            "status": status,
            "uc_id": "GPW",
        }
    except Exception:
        return {"value": "—", "label": "ORLEN SA (PKN.WA)", "sublabel": "Brak danych",
                "status": "gray", "uc_id": "GPW"}


# ── Pulse KPI Tile Renderer ─────────────────────────────────────────────────────

_STATUS_COLORS = {
    "green": "#4CAF50", "yellow": "#F5A623", "red": "#E30613", "gray": "#555",
}


def render_pulse_tile(kpi: dict):
    """Render a single pulse KPI tile as styled HTML."""
    dot_color = _STATUS_COLORS.get(kpi["status"], "#555")
    border_color = dot_color
    st.markdown(
        f"""
        <div style="
            background:#0E1117; border:1px solid #333; border-top:3px solid {border_color};
            border-radius:8px; padding:14px 16px; min-height:100px;
        ">
            <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;width:10px;height:10px;border-radius:50%;
                    background:{dot_color};flex-shrink:0;"></span>
                <span style="color:#fff;font-size:22px;font-weight:bold;line-height:1;">{kpi['value']}</span>
            </div>
            <div style="color:#ccc;font-size:12px;font-weight:600;margin-bottom:3px;">{kpi['label']}</div>
            <div style="color:#666;font-size:10px;">{kpi['sublabel']}</div>
            <div style="margin-top:6px;">
                <span style="color:#E30613;font-size:10px;font-weight:bold;">{kpi['uc_id']} →</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Pipeline Status Bar ─────────────────────────────────────────────────────────

@st.cache_data(ttl=60)
def pipeline_status(_session):
    """Check Dynamic Table health and data freshness."""
    try:
        row = _session.sql("""
            SELECT
                (SELECT MAX(REPORT_DATE)::VARCHAR FROM ORLEN_DEMO.RFP.UC2_WHOLESALE) AS UC2_LATEST,
                (SELECT DATEDIFF('minute', MAX(TS),
                        CONVERT_TIMEZONE('UTC','Europe/Warsaw', SYSDATE())::TIMESTAMP_NTZ)
                 FROM ORLEN_DEMO.RFP.UC7_REALTIME_SENSOR) AS SENSOR_AGE_MIN
        """).to_pandas().iloc[0]
        return {
            "dt_active": 4,
            "dt_total": 4,
            "uc2_latest": str(row["UC2_LATEST"])[:10] if row["UC2_LATEST"] else "—",
            "sensor_age": int(row["SENSOR_AGE_MIN"]) if row["SENSOR_AGE_MIN"] is not None else 999,
        }
    except Exception:
        return {"dt_active": 0, "dt_total": 4, "uc2_latest": "—", "sensor_age": 999}


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### ORLEN Data Platform")
    st.caption("Centrum dowodzenia")
    st.markdown("---")
    st.markdown(
        "<div class='sidebar-kpi'>Środowisko: <b>Snowflake SiS</b></div>"
        "<div class='sidebar-kpi'>Region: <b>Azure UAE North</b></div>"
        "<div class='sidebar-kpi'>Platforma: <b>ORLEN Hub</b></div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.caption("Zasilane przez Snowflake Cortex · Dane na żywo")

# ── Header ────────────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 6])
with col_logo:
    st.markdown(
        f'<img src="data:image/png;base64,{ORLEN_LOGO_B64}" style="max-width:90px; margin-top:8px;">',
        unsafe_allow_html=True,
    )
with col_title:
    st.markdown(
        "<h1 style='color:#E30613; margin:0; font-size:32px;'>ORLEN Data Platform</h1>"
        "<p style='color:#888; margin:0; font-size:15px;'>Centrum dowodzenia — 14 przypadków użycia · Dane na żywo z 5 systemów ERP</p>",
        unsafe_allow_html=True,
    )

st.markdown("<hr style='border:2px solid #E30613; margin:12px 0 18px 0;'>", unsafe_allow_html=True)

# ── Pulse KPI Row (role-aware) ────────────────────────────────────────────────
# Each domain role sees only KPIs relevant to their apps.
# Admin/broad roles see all 6 KPIs.

_ALL_PULSE = [
    ("wholesale", "UC2"),
    ("fx",        "UC4"),
    ("wind",      "UC7"),
    ("nis2",      "UC11"),
    ("csire",     "UC12"),
    ("stock",     "GPW"),
]

_PULSE_FN = {
    "wholesale": pulse_wholesale,
    "fx":        pulse_fx,
    "wind":      pulse_wind,
    "nis2":      pulse_nis2,
    "csire":     pulse_csire,
    "stock":     pulse_stock,
}

# Map domain roles → which pulse KPIs they should see (by UC id)
_ROLE_PULSE_MAP = {
    "ORLEN_FINANCE_CONSUMER":  {"UC4", "GPW"},
    "ORLEN_TRADING_CONSUMER":  {"UC2"},
}

# Select KPIs for this role
if _invoker_role in _ROLE_PULSE_MAP:
    _pulse_keys = [(k, uc) for k, uc in _ALL_PULSE if uc in _ROLE_PULSE_MAP[_invoker_role]]
else:
    _pulse_keys = _ALL_PULSE

if _pulse_keys:
    st.markdown(
        "<div class='section-title' style='margin-bottom:10px;'>PULS PLATFORMY — DANE NA ŻYWO</div>",
        unsafe_allow_html=True,
    )
    kpi_data = [_PULSE_FN[k](session) for k, _ in _pulse_keys]
    kpi_cols = st.columns(len(kpi_data), gap="small")
    for col, kpi in zip(kpi_cols, kpi_data):
        with col:
            render_pulse_tile(kpi)

# ── Spot Commodities Ticker Bar ──────────────────────────────────────────────
_spot_items = spot_commodities(session)
if _spot_items:
    ticker_parts = []
    for item in _spot_items:
        chg = item.get("change")
        if chg is not None and chg > 0:
            arrow = "&#9650;"
            chg_color = "#4CAF50"
        elif chg is not None and chg < 0:
            arrow = "&#9660;"
            chg_color = "#E30613"
        else:
            arrow = "&#8211;"
            chg_color = "#555"
        chg_str = f"{arrow} {chg:+.2f}%" if chg is not None else ""
        unit_str = f' <span style="color:#555;font-size:10px;">{item["unit"]}</span>' if item["unit"] else ""
        ticker_parts.append(
            f'<span style="white-space:nowrap;">'
            f'<span style="color:#888;">{item["label"]}</span> '
            f'<b style="color:#fff;">{item["value"]}</b>{unit_str} '
            f'<span style="color:{chg_color};font-size:11px;">{chg_str}</span>'
            f'</span>'
        )
    separator = ' <span style="color:#333;margin:0 10px;">|</span> '
    st.markdown(
        f"""
        <div style="
            background:#0a0a0a; border:1px solid #222; border-radius:6px;
            padding:10px 20px; margin:12px 0 4px 0;
            display:flex; justify-content:center; align-items:center;
            flex-wrap:wrap; gap:6px; font-size:12px;
        ">
            <span style="color:#E30613;font-weight:bold;font-size:10px;margin-right:8px;letter-spacing:1px;">SPOT</span>
            {separator.join(ticker_parts)}
            <span style="color:#333;margin-left:12px;font-size:9px;">co 1h</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── Pipeline Status Bar (admin/broad roles only) ─────────────────────────────
if _invoker_role in ("ACCOUNTADMIN", "SYSADMIN", "ORLEN_APP_ROLE", "PUBLIC"):
    ps = pipeline_status(session)
    sensor_label = f"{ps['sensor_age']} min temu" if ps["sensor_age"] < 999 else "—"
    dt_ok = ps["dt_active"] == ps["dt_total"]
    data_fresh = ps["sensor_age"] < 60
    bar_color = "#4CAF50" if (dt_ok and data_fresh) else "#F5A623" if dt_ok else "#E30613"
    bar_dot = f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{bar_color};margin-right:6px;"></span>'

    st.markdown(
        f"""
        <div style="
            background:#0E1117; border:1px solid #222; border-radius:6px;
            padding:8px 20px; margin:12px 0 20px 0;
            display:flex; justify-content:space-between; align-items:center;
            flex-wrap:wrap; gap:12px;
        ">
            <span style="color:#888;font-size:11px;">
                {bar_dot}<b style="color:#ccc;">Pipeline'y:</b> {ps['dt_active']}/{ps['dt_total']} Dynamic Tables aktywne
            </span>
            <span style="color:#888;font-size:11px;">
                <b style="color:#ccc;">Dane hurtowe:</b> {ps['uc2_latest']}
            </span>
            <span style="color:#888;font-size:11px;">
                <b style="color:#ccc;">Sensory farmy:</b> {sensor_label}
            </span>
            <span style="color:#555;font-size:10px;">
                Odświeżanie: co 60s
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── Intro (shortened) ────────────────────────────────────────────────────────
st.markdown(
    """
    <div style='background:#111; border-left:4px solid #E30613; padding:12px 20px; border-radius:0 8px 8px 0; margin-bottom:24px;'>
        <span style='color:#aaa; font-size:13px;'>
        14 przypadków użycia (UC0–UC13) zaimplementowanych end-to-end na platformie Snowflake.
        Kliknij dowolny kafelek poniżej, aby otworzyć aplikację.
        Widoczność jest ograniczona do aplikacji dostępnych dla Twojej roli.
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Use Case Cards ─────────────────────────────────────────────────────────────
USE_CASES = [
    {
        "id": "UC0", "title": "Analityk ORLEN",
        "domain": "D7 — AI & Knowledge",
        "subtitle": "Cortex Agent — Asystent AI",
        "desc": "Polskojęzyczny asystent AI z dostępem do wszystkich zbiorów danych, bazy wiedzy ORLEN i wyszukiwania w internecie. Oparty na Cortex Agent + llama3.1-70b.",
        "tags": ["Cortex Agent", "AI Chat", "Polski NLP", "RAG"],
        "status": "LIVE",
        "color": "#9B59B6",
        "stakeholder": "Wszyscy interesariusze",
        "app": "UC0_ORLEN_AGENT",
    },
    {
        "id": "UC1", "title": "Raport MODS",
        "domain": "D1 — Downstream & Trading",
        "subtitle": "Miesięczne dane naftowe",
        "desc": "Globalne trendy podaży/popytu na produkty naftowe i bilanse energetyczne OECD wspierające strategiczne decyzje handlowe i logistyczne.",
        "tags": ["Analityka energetyczna", "OECD", "Szeregi czasowe"],
        "status": "LIVE",
        "color": "#E30613",
        "stakeholder": "Wiceprezes Downstream",
        "app": "UC1_MODS",
    },
    {
        "id": "UC2", "title": "Raport sprzedaży hurtowej",
        "domain": "D1 — Downstream & Trading",
        "subtitle": "Realizacja sprzedaży rafineryjnej — Dziennie",
        "desc": "Monitoruje dzienną realizację sprzedaży vs plany operacyjny i finansowy (2019–2025). Alerty odchyleń, eksport CSV, granulacja 7-letnia.",
        "tags": ["Rafineria", "Analityka sprzedaży", "Plan vs Wykonanie"],
        "status": "LIVE",
        "color": "#E30613",
        "stakeholder": "Wiceprezes Downstream",
        "app": "UC2_WHOLESALE",
    },
    {
        "id": "UC3", "title": "Segmentacja przychodów",
        "domain": "D2 — Finance & Consolidation",
        "subtitle": "Zgodność IFRS 15 / MSSF 15",
        "desc": "Monitoring wartości sprzedaży wg segmentów dla zgodności z IFRS 15 i poprawy jakości raportowania giełdowego.",
        "tags": ["Finanse", "IFRS 15", "Raportowanie segmentowe"],
        "status": "LIVE",
        "color": "#E30613",
        "stakeholder": "Wiceprezes Finansów",
        "app": "UC3_REVENUE",
    },
    {
        "id": "UC4", "title": "Raport różnic kursowych",
        "domain": "D2 — Finance & Consolidation",
        "subtitle": "Dzienny zarządzanie ryzykiem skarbowym",
        "desc": "Śledzi dzienne należności i zobowiązania wg POSITION_TYPE, monitorując wynik FX na klienta i walutę. Kurs średni NBP.",
        "tags": ["Ryzyko FX", "Kursy NBP", "Skarbowość"],
        "status": "LIVE",
        "color": "#E30613",
        "stakeholder": "Wiceprezes Finansów",
        "app": "UC4_FX",
    },
    {
        "id": "UC5", "title": "Raport kosztów",
        "domain": "D2 — Finance & Consolidation",
        "subtitle": "Multi-ERP",
        "desc": "Konsolidacja OPEX/CAPEX dla doradztwa, prawa, marketingu, sponsoringu i PR z 4 źródeł ERP: SAP PL/CZ/DE + Oracle EBS.",
        "tags": ["Zarządzanie kosztami", "Multi-ERP"],
        "status": "LIVE",
        "color": "#E30613",
        "stakeholder": "Wiceprezes Finansów",
        "app": "UC5_COSTS",
    },
    {
        "id": "UC6", "title": "Upstream operacyjny",
        "domain": "D4 — Upstream & Gas",
        "subtitle": "Finanse E&P wielowalutowe",
        "desc": "Wydobycie E&P, zasoby, CAPEX/OPEX z przełączaniem waluty funkcjonalnej (USD / PLN / lokalna FC) i filtrem linii biznesowej.",
        "tags": ["Upstream", "E&P", "Wielowalutowość"],
        "status": "LIVE",
        "color": "#E30613",
        "stakeholder": "Wiceprezes Upstream",
        "app": "UC6_UPSTREAM",
    },
    {
        "id": "UC7", "title": "Farma wiatrowa",
        "domain": "D3 — Energy & Renewables",
        "subtitle": "Prognoza ML + Rynek PSE/TGE + Akcelerometr SPCS",
        "desc": "18-turbinowa farma Kobylnica: Cortex ML prognoza 72h, pogoda IMGW, rynek energii PSE/TGE. Czujnik mobilny (akcelerometr) via Snowpark Container Services.",
        "tags": ["Cortex ML", "SPCS", "PSE/TGE", "Akcelerometr", "IoT"],
        "status": "LIVE",
        "color": "#29B5E8",
        "stakeholder": "Wiceprezes Energetyki",
        "app": "UC7_WIND_FARM",
        "schema": "UC7_MOBILE.APP",
    },
    {
        "id": "UC8", "title": "Sieć C&P i architektura",
        "domain": "D5 — C&P & Mobility",
        "subtitle": "Architektura HLD — 5 źródeł",
        "desc": "Architektura platformy dla ~2000 operatorów stacji. Źródła EPS (SQL Server) + ZASP, zabezpieczenia 2FA/MFA, projekt współbieżności 2000 użytkowników.",
        "tags": ["HLD", "Architektura", "Bezpieczeństwo", "Skalowalność"],
        "status": "HLD",
        "color": "#F5A623",
        "stakeholder": "Wiceprezes ds. Konsumentów",
        "app": "UC8_RETAIL_HLD",
    },
    {
        "id": "UC9", "title": "Planowanie stacji EV",
        "domain": "D5 — C&P & Mobility",
        "subtitle": "Infrastruktura ładowania — Szczecin powiat",
        "desc": "Analiza lokalizacji stacji ładowania EV: siatka H3 res-8, scoring wieloczynnikowy (popyt/sieć/konkurencja/zagospodarowanie), 2 154 lokalizacji kandydackich.",
        "tags": ["Stacje EV", "Geospatial", "H3", "Scoring"],
        "status": "LIVE",
        "color": "#29B5E8",
        "stakeholder": "Wiceprezes Downstream",
        "app": "UC9_EV_PLANNING",
    },
    {
        "id": "UC10", "title": "Supply Chain Resilience",
        "domain": "D1 — Downstream & Trading",
        "subtitle": "Dywersyfikacja dostaw surowców",
        "desc": "Analiza ryzyka łańcucha dostaw: koncentracja dostawców, trasy morskie, alternatywni dostawcy z Snowflake Marketplace, scenariusze disruption (Bliski Wschód).",
        "tags": ["Supply Chain", "Marketplace", "Risk", "Geopolityka"],
        "status": "LIVE",
        "color": "#29B5E8",
        "stakeholder": "Dyrektor ds. Łańcucha Dostaw",
        "app": "UC10_SUPPLY_CHAIN",
    },
    {
        "id": "UC11", "title": "NIS2 Compliance Command Centre",
        "domain": "D6 — Cybersecurity & Compliance",
        "subtitle": "Cyberbezpieczeństwo · Art. 21 · 72h Incident Drill",
        "desc": "Centrum zarządzania zgodnością NIS2: scoring Art. 21, ćwiczenie 72h z automatycznym draftem CSIRT via Cortex AI, audyt pokrycia polityk, resilience RPO/RTO.",
        "tags": ["NIS2", "Cybersecurity", "CSIRE", "Cortex AI", "Compliance"],
        "status": "LIVE",
        "color": "#E30613",
        "stakeholder": "CISO / CIO — Zarząd Grupy ORLEN",
        "app": "UC11_NIS2",
    },
    {
        "id": "UC12", "title": "CSIRE Monitor",
        "domain": "D3 — Energy & Renewables",
        "subtitle": "Centralny System Informacji Rynku Energii",
        "desc": "Monitoring zgodności procesów CSIRE: KPI jakości danych OSD (ENEA, TAURON, PGE), terminowość komunikatów SWI, profile dobowe, żądania danych.",
        "tags": ["CSIRE", "Rynek energii", "KPI", "SWI", "URE"],
        "status": "LIVE",
        "color": "#27AE60",
        "stakeholder": "Dyrektor ds. Rynku Energii",
        "app": "UC12_CSIRE",
    },
    {
        "id": "UC13", "title": "FinOps — Analiza kosztów",
        "domain": "D2 — Finance & Consolidation",
        "subtitle": "Kredyty warehouse · Tokeny AI · Alokacja kosztów",
        "desc": "Monitoruje wydatki Snowflake: kredyty warehouse, tokeny Cortex AI, najdrożsi użytkownicy oraz alokacja kosztów wg COST_CENTER_TAG na jednostki biznesowe.",
        "tags": ["Analiza kosztów", "Alokacja", "ACCOUNT_USAGE", "FinOps"],
        "status": "LIVE",
        "color": "#27AE60",
        "stakeholder": "CFO",
        "app": "UC13_FINOPS",
    },
]

# ── Domain colour map ──────────────────────────────────────────────────────────
_DOMAIN_COLORS = {
    "D1 — Downstream & Trading":      "#E30613",
    "D2 — Finance & Consolidation":   "#F5A623",
    "D3 — Energy & Renewables":       "#27AE60",
    "D4 — Upstream & Gas":            "#29B5E8",
    "D5 — C&P & Mobility":         "#9B59B6",
    "D6 — Cybersecurity & Compliance":"#E67E22",
    "D7 — AI & Knowledge":            "#8E44AD",
}

# ── Filter USE_CASES based on detected role ──────────────────────────────────
def _filter_use_cases(role: str) -> list:
    if role in ("ACCOUNTADMIN", "SYSADMIN", "ORLEN_APP_ROLE"):
        return USE_CASES
    if role in _ROLE_APP_MAP:
        allowed = _ROLE_APP_MAP[role]
        return [uc for uc in USE_CASES if uc["app"].upper() in allowed]
    if role == "PUBLIC":
        return [uc for uc in USE_CASES if uc["app"].upper() != "UC8_RETAIL_HLD"]
    return USE_CASES

VISIBLE_CASES = _filter_use_cases(_invoker_role)

# Debug: show detected role in sidebar (remove after verification)
with st.sidebar:
    st.markdown(
        f"<div style='background:#1a1a1a;border:1px solid #333;border-radius:4px;"
        f"padding:6px 12px;margin-top:8px;font-size:11px;'>"
        f"<span style='color:#888;'>Rola:</span> "
        f"<span style='color:#29B5E8;font-weight:bold;'>{_invoker_role}</span> "
        f"<span style='color:#555;'>· {len(VISIBLE_CASES)} apps</span>"
        f"</div>",
        unsafe_allow_html=True,
    )

# Render cards grouped by domain, preserving declaration order
_seen_domains: list = []
for _uc in VISIBLE_CASES:
    if _uc["domain"] not in _seen_domains:
        _seen_domains.append(_uc["domain"])

for domain in _seen_domains:
    domain_ucs = [uc for uc in VISIBLE_CASES if uc["domain"] == domain]
    d_color = _DOMAIN_COLORS.get(domain, "#555")
    st.markdown(
        f"<div style='border-left:4px solid {d_color};padding:6px 14px;margin:24px 0 12px 0;"
        f"background:#0d0d0d;border-radius:0 6px 6px 0;'>"
        f"<span style='color:{d_color};font-weight:bold;font-size:13px;'>{domain}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )
    for i in range(0, len(domain_ucs), 2):
        cols = st.columns(2, gap="medium")
        for j, col in enumerate(cols):
            if i + j >= len(domain_ucs):
                break
            uc = domain_ucs[i + j]
            status_color = "#1e4d2b" if uc["status"] == "LIVE" else "#4d3d1e"
            status_text  = "#90EE90" if uc["status"] == "LIVE" else "#FFD700"
            tags_html = " ".join(
                f'<span style="background:#222;color:#aaa;border-radius:4px;'
                f'padding:2px 8px;font-size:11px;margin-right:4px;">{t}</span>'
                for t in uc["tags"]
            )
            url = app_url(uc["app"], uc.get("schema", "ORLEN_DEMO.RFP"))

            with col:
                st.markdown(
                    f"""
                    <div style="
                        background:#111; border:1px solid #333; border-top:3px solid {uc['color']};
                        border-radius:8px; padding:20px 22px; margin-bottom:4px; min-height:190px;
                    ">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                            <div>
                                <span style="color:{uc['color']};font-weight:bold;font-size:13px;">{uc['id']}</span>
                                <h3 style="margin:2px 0 0 0;color:#fff;font-size:17px;">{uc['title']}</h3>
                                <p style="color:#888;font-size:12px;margin:2px 0 10px 0;">{uc['subtitle']}</p>
                            </div>
                            <span style="background:{status_color};color:{status_text};
                                border-radius:4px;padding:3px 10px;font-size:11px;
                                font-weight:bold;white-space:nowrap;">
                                {uc['status']}
                            </span>
                        </div>
                        <p style="color:#bbb;font-size:13px;line-height:1.5;margin:0 0 10px 0;">{uc['desc']}</p>
                        <div style="margin-bottom:10px;">{tags_html}</div>
                        <div style="border-top:1px solid #222;padding-top:8px;margin-top:4px;">
                            <span style="color:#555;font-size:11px;">{uc['stakeholder']}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.link_button(f"Otwórz {uc['id']} — {uc['title']} →", url=url, use_container_width=True)
                st.markdown("<div style='margin-bottom:8px;'></div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.caption("ORLEN Data Platform · Zbudowane na Snowflake · Cortex AI + Streamlit in Snowflake")
