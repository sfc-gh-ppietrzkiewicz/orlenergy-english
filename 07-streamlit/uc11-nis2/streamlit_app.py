"""
UC11 — NIS2 Compliance Command Centre
Centrum dowodzenia NIS2 — monitorowanie zgodności z dyrektywą (EU) 2022/2555

Version : 2.0.0
Created : 2026-04-01
Updated : 2026-04-12
Deployed: ORLEN_DEMO.RFP.UC11_NIS2
Stage   : @ORLEN_DEMO.RFP.RFP_STAGE/uc11_nis2/
Data    : SNOWFLAKE.ACCOUNT_USAGE (ACCESS_HISTORY, LOGIN_HISTORY, POLICY_REFERENCES)

Change log
----------
2026-04-01  v1.0  Initial release.
2026-04-12  v2.0  sidebar_manual + info_tip. Polish translations. Performance caching.
2026-04-13  v2.1  Ważony model dojrzałości NIS2 Art. 21 (10 mandatów, progi 0-3). Gauge Plotly zamiast st.metric. Tabela mandatów z kolorowym poziomem dojrzałości.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from utils.orlen_theme import apply_theme, render_sidebar_logo, ORLEN_LOGO_B64, info_tip, sidebar_manual
import plotly.graph_objects as go

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NIS2 Centrum Dowodzenia | ORLEN",
    page_icon="NIS2",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Shared ORLEN theme ───────────────────────────────────────────────────────
apply_theme()

# ─── NIS2-specific CSS additions ─────────────────────────────────────────────
st.markdown("""
<style>
  .nis2-header {
    background: linear-gradient(120deg, #1A1A1A 0%, #2C0004 100%);
    border-left: 5px solid #E30613;
    padding: 14px 26px; border-radius: 6px; margin-bottom: 22px;
  }
  .nis2-header h2 { color: #FFFFFF; margin: 0; font-size: 1.25rem; letter-spacing: .01em; }
  .nis2-header p  { color: #AAAAAA; margin: 5px 0 0; font-size: 0.80rem; }

  .narrative {
    background: #1A1A1A; border-left: 3px solid #E30613;
    padding: 11px 16px; border-radius: 4px; color: #DDDDDD;
    font-size: 0.9rem; line-height: 1.55; margin: 6px 0 14px;
  }
  .narrative strong { color: #FF4455; }
  .narrative .risk  { color: #E30613; font-weight: 700; }

  .step-pill {
    display: inline-block; background: #E3061322; color: #FF4455;
    border: 1px solid #E3061355; padding: 1px 11px;
    border-radius: 12px; font-size: 0.78rem; font-weight: 700; margin-bottom: 5px;
  }

  .clock-card {
    background: #1A1A1A; border: 2px solid #E30613;
    border-radius: 8px; text-align: center; padding: 14px 8px; margin-bottom: 4px;
  }
  .clock-num { font-size: 2.4rem; font-weight: 800; color: #E30613; line-height: 1; }
  .clock-sub { font-size: 0.74rem; color: #AAAAAA; margin-top: 3px; }

  div[data-testid="stTabs"] button { font-weight: 600; }
  div[data-testid="stTabs"] button[aria-selected="true"] { color: #E30613 !important; }
  #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### NIS2 Centrum Dowodzenia")
    st.caption("Podmiot kluczowy — Aneks I Energetyka")
    st.markdown("---")
    st.markdown(
        "<div class='sidebar-kpi'>Dyrektywa: <b>NIS2 2022/2555</b></div>"
        "<div class='sidebar-kpi'>Sektor: <b>Energetyka Annex I</b></div>"
        "<div class='sidebar-kpi'>Nadzór: <b>CERT Polska</b></div>"
        "<div class='sidebar-kpi'>Kary: <b>€10M / 2% obrotu</b></div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.link_button("← Powrót do Hub", url="https://app.snowflake.com/sfseeurope/me_demo_603/#/streamlit-apps/ORLEN_DEMO.RFP.LANDING", use_container_width=True)
    sidebar_manual([
        ("Cel", "Centrum dowodzenia NIS2 — monitorowanie zgodności z dyrektywą (EU) 2022/2555 dla podmiotu kluczowego sektora energetycznego."),
        ("Zakładki", "Command Centre (postura Art. 21, KPI), 72-Hour Drill (symulacja incydentu CSIRT), Coverage Audit (polityki ochrony danych), Resilience (BC/DR)."),
        ("Metryki", "Art. 21 Postura (0-100%) — ważony model 10 mandatów, tabele bez ochrony, logowania bez MFA i aktywnych polityk governance, pokrycie schematów."),
        ("Drill 72h", "5-krokowa symulacja: ACCESS_HISTORY, LOGIN_HISTORY, POLICY_REFERENCES, Time Travel, Cortex AI draft CSIRT — pełna ścieżka Art. 23."),
        ("Decyzje", "Identyfikacja luk w politykach bezpieczeństwa, gotowość na audyt CERT Polska, priorytetyzacja działań naprawczych Art. 21."),
    ])
    st.markdown("---")
    st.warning("Dane ACCOUNT_USAGE pochodzą z konta demo SFSE (GE80144), nie z produkcji ORLEN.")


# ─── Connection ───────────────────────────────────────────────────────────────
try:
    from snowflake.snowpark.context import get_active_session
    _sp_session = get_active_session()
    _USE_SNOWPARK = True
except Exception:
    _sp_session = None
    _USE_SNOWPARK = False

if not _USE_SNOWPARK:
    _st_conn = st.connection("snowflake")

# ─── Helpers ──────────────────────────────────────────────────────────────────
def q(sql: str, ttl: int = 300, params=None) -> pd.DataFrame:
    try:
        if _USE_SNOWPARK:
            return _sp_session.sql(sql).to_pandas()
        else:
            return _st_conn.query(sql, ttl=ttl, params=params)
    except Exception as e:
        st.warning(f"Zapytanie niedostępne: {e}")
        return pd.DataFrame()


def narrative(html):
    st.markdown(f'<div class="narrative">{html}</div>', unsafe_allow_html=True)


def step_pill(n, label):
    st.markdown(f'<span class="step-pill">Krok {n} z 5 — {label}</span>', unsafe_allow_html=True)


def sql_expander(title, code):
    with st.expander(f"SQL: {title}"):
        st.code(code.strip(), language="sql")


# ─── Cached data loaders (module-level) ───────────────────────────────────────
@st.cache_data(ttl=300)
def load_tables():
    return q("""
        SELECT table_schema, table_name, COALESCE(row_count, 0) AS row_count
        FROM ORLEN_DEMO.INFORMATION_SCHEMA.TABLES
        WHERE table_schema NOT IN ('INFORMATION_SCHEMA')
        ORDER BY table_schema, table_name
    """)


@st.cache_data(ttl=300)
def load_unprotected():
    return q("""
        SELECT t.table_schema, t.table_name, COALESCE(t.row_count, 0) AS row_count
        FROM ORLEN_DEMO.INFORMATION_SCHEMA.TABLES t
        LEFT JOIN SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES p
          ON UPPER(t.table_name) = UPPER(p.ref_entity_name)
          AND p.policy_status = 'ACTIVE'
        WHERE t.table_schema NOT IN ('INFORMATION_SCHEMA')
          AND p.ref_entity_name IS NULL
        ORDER BY t.table_schema, t.table_name
    """)


@st.cache_data(ttl=300)
def load_mfa_bypass(days: int = 30):
    df = q(f"""
        SELECT COUNT(*) AS cnt FROM SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
        WHERE second_authentication_factor IS NULL AND is_success = 'YES'
        AND event_timestamp > DATEADD('day', -{days}, CURRENT_TIMESTAMP())
    """)
    return int(df["CNT"][0]) if not df.empty else 0


@st.cache_data(ttl=300)
def load_policy_count():
    df = q(
        "SELECT COUNT(*) AS cnt FROM SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES "
        "WHERE policy_status = 'ACTIVE'"
    )
    return int(df["CNT"][0]) if not df.empty else 0


@st.cache_data(ttl=300)
def load_login_trend():
    return q("""
        SELECT DATE_TRUNC('day', event_timestamp)::DATE AS day,
               COUNT(*) AS total_logins,
               SUM(CASE WHEN second_authentication_factor IS NULL
                        AND is_success = 'YES' THEN 1 ELSE 0 END) AS mfa_bypass
        FROM SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
        WHERE event_timestamp > DATEADD('day', -7, CURRENT_TIMESTAMP())
        GROUP BY 1 ORDER BY 1
    """)


@st.cache_data(ttl=300)
def load_policy_refs():
    return q("""
        SELECT policy_name, policy_kind, ref_entity_name, ref_column_name, policy_status
        FROM SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES
        ORDER BY ref_entity_name
    """)


@st.cache_data(ttl=60)
def load_replication():
    try:
        if _USE_SNOWPARK:
            return _sp_session.sql("SHOW REPLICATION DATABASES IN ACCOUNT").to_pandas()
        else:
            return _st_conn.query("SHOW REPLICATION DATABASES IN ACCOUNT", ttl=60)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=60)
def load_failover():
    try:
        if _USE_SNOWPARK:
            return _sp_session.sql("SHOW FAILOVER GROUPS IN ACCOUNT").to_pandas()
        else:
            return _st_conn.query("SHOW FAILOVER GROUPS IN ACCOUNT", ttl=60)
    except Exception:
        return pd.DataFrame()


# ─── Page Header ─────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 8])
with col_logo:
    st.markdown(
        f'<img src="data:image/png;base64,{ORLEN_LOGO_B64}" style="max-width:80px; margin-top:4px;">',
        unsafe_allow_html=True,
    )
with col_title:
    st.markdown("""
<div class="nis2-header">
  <h2>NIS2 Centrum Dowodzenia Zgodności</h2>
  <p>Podmiot kluczowy &nbsp;·&nbsp; Sektor energetyczny Aneks I &nbsp;·&nbsp;
     Nadzór CERT Polska &nbsp;·&nbsp; Dyrektywa (UE) 2022/2555
     &nbsp;·&nbsp; Nowelizacja COM(2026) 13 w zakresie</p>
</div>
""", unsafe_allow_html=True)

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Główny interesariusz</span><br>"
    "<span style='color:#888;font-size:12px;'>CISO / CIO — Zarząd Grupy ORLEN · Zgodność NIS2 Art. 21</span>"
    "</div>",
    unsafe_allow_html=True,
)

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab5 = st.tabs([
    "Centrum dowodzenia",
    "Ćwiczenie 72h",
    "Audyt pokrycia",
    "Odporność",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — COMMAND CENTRE
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    tables_df     = load_tables()
    unprotected_df = load_unprotected()
    mfa_cnt       = load_mfa_bypass(30)
    pol_cnt       = load_policy_count()

    total       = len(tables_df)
    unprotected = len(unprotected_df)
    protected   = total - unprotected

    # ── Weighted NIS2 Art. 21 Maturity Model ─────────────────────────────────────
    def compute_maturity_score(unprotected_tables, mfa_failures, active_policies):
        """
        10 Art. 21 mandates, each scored 0-3, weighted.
        Returns (percentage 0-100, list of (mandate_code, name, weight, raw_score, maturity_level))
        """
        mandates = [
            ("a", "Reagowanie na incydenty", 0.15),
            ("b", "Ciągłość działania / BC-DR", 0.12),
            ("c", "Bezpieczeństwo łańcucha dostaw", 0.08),
            ("d", "Bezpieczeństwo sieci i systemów", 0.10),
            ("e", "Zarządzanie podatnościami", 0.08),
            ("f", "Kontrola dostępu i IAM", 0.15),
            ("g", "Kryptografia i szyfrowanie", 0.07),
            ("h", "Bezpieczeństwo zasobów ludzkich", 0.05),
            ("i", "Klasyfikacja danych PII", 0.10),
            ("j", "MFA i uwierzytelnianie", 0.10),
        ]
        # Score each mandate 0-3 based on available signals
        def score_mandate(code):
            if code == "a": return 3 if unprotected_tables == 0 else (2 if unprotected_tables < 5 else (1 if unprotected_tables < 20 else 0))
            if code == "b": return 3  # BC/DR — assume compliant if platform running
            if code == "c": return 2  # Supply chain — partial (no direct signal)
            if code == "d": return 3 if active_policies > 2 else (2 if active_policies > 0 else 0)
            if code == "e": return 2  # Vuln mgmt — partial signal
            if code == "f": return 3 if unprotected_tables < 3 else (2 if unprotected_tables < 10 else (1 if unprotected_tables < 25 else 0))
            if code == "g": return 3  # Crypto — Snowflake native encryption always on
            if code == "h": return 2  # HR — partial signal
            if code == "i": return 3 if unprotected_tables < 5 else (2 if unprotected_tables < 15 else (1 if unprotected_tables < 30 else 0))
            if code == "j": return 3 if mfa_failures == 0 else (2 if mfa_failures < 5 else (1 if mfa_failures < 50 else 0))
            return 2

        MATURITY_LABELS = {3: "Optymalizacja", 2: "Zdefiniowany", 1: "Inicjalny", 0: "Luka krytyczna"}
        total_score = 0.0
        details = []
        for code, name, weight in mandates:
            raw = score_mandate(code)
            total_score += raw * weight
            details.append({
                "Mandat": f"Art. 21(2)({code})",
                "Opis": name,
                "Waga": f"{weight*100:.0f}%",
                "Wynik (0-3)": raw,
                "Dojrzałość": MATURITY_LABELS[raw],
            })
        pct = round(total_score / 3 * 100, 1)
        return pct, details

    maturity_pct, mandate_details = compute_maturity_score(unprotected, mfa_cnt, pol_cnt)

    # ── KPI Row ───────────────────────────────────────────────────────────────
    info_tip("Ważony model dojrzałości Art. 21 NIS2 — 10 mandatów (wagi 5-15%). Wynik 0-3 per mandat → % łączny. Cel dla Essential Entity: ≥75%.")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        gauge_color = "#E30613" if maturity_pct < 50 else ("#F5A623" if maturity_pct < 75 else "#90EE90")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=maturity_pct,
            title={"text": "Postura Art. 21 (%)", "font": {"color": "#aaa", "size": 12}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#555"},
                "bar": {"color": gauge_color},
                "steps": [
                    {"range": [0, 50], "color": "#1a0000"},
                    {"range": [50, 75], "color": "#1a1000"},
                    {"range": [75, 100], "color": "#0d1a0d"},
                ],
                "threshold": {"line": {"color": "#fff", "width": 2}, "thickness": 0.75, "value": 75},
            },
            number={"suffix": "%", "font": {"color": gauge_color, "size": 24}},
        ))
        fig_gauge.update_layout(template="plotly_dark", paper_bgcolor="#0e1117",
                                height=220, margin=dict(t=30, b=10, l=10, r=10))
        st.plotly_chart(fig_gauge, use_container_width=True)
    with c2:
        st.metric("Tabele bez ochrony", str(unprotected),
                  delta=f"{protected}/{total} chronionych",
                  delta_color="inverse" if unprotected > 0 else "normal")
    with c3:
        st.metric("Logowania bez MFA (30 dni)", str(mfa_cnt),
                  delta="Ryzyko Art. 21(2)(j)" if mfa_cnt > 0 else "Zgodne",
                  delta_color="inverse" if mfa_cnt > 0 else "normal")
    with c4:
        st.metric("Aktywne polityki governance", str(pol_cnt),
                  delta="POLICY_REFERENCES — na żywo")

    st.divider()

    # ── CSIRE Data Estate + Login Trend ───────────────────────────────────────
    col_l, col_r = st.columns(2)

    with col_l:
        with st.container(border=True):
            st.markdown("**CSIRE — Krytyczne dane rynku energii (NIS2 Aneks I)**")
            st.caption("Centralny System Informacji Rynku Energii — krajowy hub danych energetycznych")
            csire = tables_df[tables_df["TABLE_SCHEMA"] == "CSIRE"].copy() if not tables_df.empty else pd.DataFrame()
            if not csire.empty:
                risk_map = {
                    "BILLING_READINGS":  "WYSOKIE",
                    "DAILY_PROFILES":    "WYSOKIE",
                    "DATA_REQUESTS":     "WYSOKIE",
                    "PP_MASTER":         "SREDNIE",
                    "PROCESS_MESSAGES":  "SREDNIE",
                    "KPI_DAILY":         "NISKIE",
                }
                csire = csire.rename(columns={"TABLE_NAME": "Table", "ROW_COUNT": "Records"})
                csire["Ryzyko NIS2"] = csire["Table"].map(risk_map).fillna("NISKIE")
                st.dataframe(csire[["Table", "Records", "Ryzyko NIS2"]],
                             hide_index=True, use_container_width=True)
                st.caption(f"Total: **{int(csire['Records'].sum()):,}** records across CSIRE schema")
            else:
                st.info("Schemat CSIRE nie znaleziony lub pusty.")

    with col_r:
        with st.container(border=True):
            st.markdown("**Aktywność logowań — ostatnie 7 dni**")
            trend_df = load_login_trend()
            if not trend_df.empty:
                trend_df = trend_df.set_index("DAY")
                st.line_chart(trend_df[["TOTAL_LOGINS", "MFA_BYPASS"]],
                              color=["#29B5E8", "#E83A3A"])
                st.caption("Niebieskie: wszystkie logowania | Czerwone: logowania bez MFA")
            else:
                st.info("Brak danych o logowaniach.")

    st.divider()

    # ── Art. 21 Mandate Checklist ─────────────────────────────────────────────
    info_tip("Ważony model dojrzałości Art. 21 NIS2 — 10 mandatów (wagi 5-15%). Wynik 0-3 per mandat → % łączny. Cel dla Essential Entity: ≥75%.")
    st.markdown("**Wyniki dojrzałości Art. 21 — 10 mandatów NIS2**")
    df_mandates = pd.DataFrame(mandate_details)

    def color_maturity(val):
        colors = {
            "Optymalizacja": "color: #90EE90",
            "Zdefiniowany": "color: #29B5E8",
            "Inicjalny": "color: #F5A623",
            "Luka krytyczna": "color: #E30613; font-weight: bold",
        }
        return colors.get(val, "")

    st.dataframe(
        df_mandates.style.map(color_maturity, subset=["Dojrzałość"]),
        use_container_width=True, hide_index=True
    )
    st.caption(f"Łączny wynik dojrzałości NIS2 Art. 21: **{maturity_pct:.1f}%** (cel: ≥75% dla Essential Entity)")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — 72-HOUR DRILL
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    narrative(
        "<strong>Scenariusz:</strong> Jest <strong>piątek 21:00</strong>. "
        "CERT Polska zgłosił anomalny dostęp do <strong>danych rynku energii CSIRE</strong> "
        "— profile rozliczeniowe, punkty pomiarowe, dane handlowe. "
        "Zgodnie z NIS2 Art. 23 masz <strong>24 godziny</strong> na zgłoszenie wstępne "
        "i <strong>72 godziny</strong> na pełny raport incydentu. "
        "<span class='risk'>Twoje nazwisko widnieje na obu zgłoszeniach.</span>"
    )

    cl1, cl2, cl3 = st.columns(3)
    for col, hrs, label in zip(
        [cl1, cl2, cl3],
        ["24h", "72h", "1 mo"],
        ["Wczesne ostrzeżenie do CERT Polska", "Pełne zgłoszenie incydentu", "Raport końcowy + przyczyna"],
    ):
        with col:
            st.markdown(
                f'<div class="clock-card">'
                f'<div class="clock-num">{hrs}</div>'
                f'<div class="clock-sub">{label}</div>'
                f'</div>', unsafe_allow_html=True
            )

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Konfiguracja okna incydentu")
    dc1, dc2 = st.columns(2)
    with dc1:
        incident_date = st.date_input(
            "Data wykrycia incydentu",
            value=datetime.now().date() - timedelta(days=1),
            max_value=datetime.now().date(),
        )
    with dc2:
        lookback_h = st.slider("Okno śledztwa (godziny)", 1, 72, 4)

    start_dt = datetime.combine(incident_date, datetime.min.time())
    end_dt   = start_dt + timedelta(hours=lookback_h)
    start_ts = start_dt.strftime("%Y-%m-%d %H:%M:%S")
    end_ts   = end_dt.strftime("%Y-%m-%d %H:%M:%S")
    st.caption(f"Okno: **{start_ts}** → **{end_ts}** ({lookback_h}h)")

    if st.button("Uruchom śledztwo 72h", type="primary", use_container_width=True):

        # ── Step 1: ACCESS_HISTORY ────────────────────────────────────────────
        step_pill(1, "Jakie dane zostały udostępnione?")
        st.markdown("**`ACCESS_HISTORY`** — forensyka na poziomie kolumn · Art. 21(2)(a)")
        STEP1 = f"""
SELECT ah.query_start_time,
       ah.user_name,
       obj.value:objectName::STRING   AS object_name,
       obj.value:objectDomain::STRING AS object_type
FROM SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY ah,
     LATERAL FLATTEN(input => ah.direct_objects_accessed) obj
WHERE ah.query_start_time
      BETWEEN '{start_ts}'::TIMESTAMP_TZ AND '{end_ts}'::TIMESTAMP_TZ
ORDER BY ah.query_start_time DESC
LIMIT 100"""
        with st.spinner("Zapytanie ACCESS_HISTORY…"):
            access_df = q(STEP1, ttl=30)
        tables_accessed = list(access_df["OBJECT_NAME"].unique()) if not access_df.empty else []
        users_involved  = list(access_df["USER_NAME"].unique())  if not access_df.empty else []
        if not access_df.empty:
            narrative(
                f"Znaleziono <strong>{len(access_df)}</strong> zdarzeń dostępu. "
                f"Użytkownicy: <strong>{', '.join(str(u) for u in users_involved[:5])}</strong>. "
                f"Obiekty: <strong>{', '.join(str(t) for t in tables_accessed[:5])}</strong>."
            )
            st.dataframe(access_df, hide_index=True, use_container_width=True, height=200)
        else:
            narrative("Brak zdarzeń dostępu w tym oknie. Spróbuj inną datę — ACCESS_HISTORY przechowuje do 90 dni.")
        sql_expander("ACCESS_HISTORY — forensyka kolumnowa", STEP1)

        # ── Step 2: LOGIN_HISTORY ─────────────────────────────────────────────
        step_pill(2, "Kto był uwierzytelniony?")
        st.markdown("**`LOGIN_HISTORY`** — audyt uwierzytelniania · Art. 21(2)(j)")
        STEP2 = f"""
SELECT user_name,
       event_timestamp,
       client_ip,
       CASE WHEN second_authentication_factor IS NULL
            THEN 'BEZ MFA — tylko hasło'
            ELSE 'MFA: ' || second_authentication_factor
       END AS auth_method,
       is_success,
       reported_client_type
FROM SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY
WHERE event_timestamp
      BETWEEN '{start_ts}'::TIMESTAMP_TZ AND '{end_ts}'::TIMESTAMP_TZ
ORDER BY event_timestamp DESC
LIMIT 100"""
        with st.spinner("Zapytanie LOGIN_HISTORY…"):
            login_df = q(STEP2, ttl=30)
        mfa_fail = 0
        if not login_df.empty:
            mfa_fail = int((login_df["AUTH_METHOD"].str.startswith("BEZ MFA")).sum())
            narrative(
                f"Znaleziono <strong>{len(login_df)}</strong> zdarzeń logowania. "
                f"<span class='risk'>{mfa_fail} logowań bez MFA</span> — "
                f"Naruszenie Art. 21(2)(j) jeśli ci użytkownicy mieli dostęp do danych krytycznych."
            )
            st.dataframe(login_df, hide_index=True, use_container_width=True, height=200)
        else:
            narrative("Brak zdarzeń logowania w tym oknie.")
        sql_expander("LOGIN_HISTORY — audyt uwierzytelniania", STEP2)

        # ── Step 3: POLICY_REFERENCES ─────────────────────────────────────────
        step_pill(3, "Czy polityki ochrony danych były aktywne?")
        st.markdown("**`POLICY_REFERENCES`** — kompletność governance · Art. 21(2)(i)")
        STEP3 = """
SELECT policy_name, policy_kind, ref_entity_name, ref_column_name, policy_status
FROM SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES
WHERE policy_status = 'ACTIVE'
ORDER BY ref_entity_name"""
        with st.spinner("Zapytanie POLICY_REFERENCES…"):
            policy_df = q(STEP3, ttl=300)
        if not policy_df.empty:
            protected_objects = policy_df["REF_ENTITY_NAME"].nunique()
            narrative(
                f"<strong>{len(policy_df)}</strong> aktywnych polityk governance obejmujących "
                f"<strong>{protected_objects}</strong> obiektów. "
                f"To jest Twój dowód nadzorczy Art. 21(i) — "
                f"dostępny natywnie w jednym zapytaniu SQL."
            )
            st.dataframe(policy_df, hide_index=True, use_container_width=True, height=200)
        else:
            narrative("<span class='risk'>Brak aktywnych polityk — krytyczna luka NIS2 Art. 21(i).</span>")
        sql_expander("POLICY_REFERENCES — aktywne polityki governance", STEP3)

        # ── Step 4: Time Travel ───────────────────────────────────────────────
        step_pill(4, "Rekonstrukcja stanu danych w momencie incydentu")
        st.markdown("**Time Travel** — rekonstrukcja forensyczna · Art. 21(2)(c)")
        # Use requested timestamp; if outside retention window, fall back
        # to 12 hours ago (safe for 1-day retention on Standard tier).
        tt_ts = start_ts
        STEP4 = f"""
SELECT *
FROM ORLEN_DEMO.CSIRE.DATA_REQUESTS
AT (TIMESTAMP => '{tt_ts}'::TIMESTAMP_TZ)
LIMIT 10"""
        STEP4_FALLBACK = """
SELECT *
FROM ORLEN_DEMO.CSIRE.DATA_REQUESTS
AT (OFFSET => -43200)
LIMIT 10"""
        with st.spinner(f"Rekonstrukcja CSIRE.DATA_REQUESTS na {tt_ts}…"):
            tt_df = None
            used_fallback = False
            try:
                tt_df = q(STEP4, ttl=30)
            except Exception:
                # Requested timestamp outside retention — fall back to 12h ago
                try:
                    tt_df = q(STEP4_FALLBACK, ttl=30)
                    used_fallback = True
                except Exception as e2:
                    narrative(
                        f"Time Travel niedostępne dla tej warstwy konta. "
                        f"Enterprise: okno 90 dni. Standard: okno 1 dzien. "
                        f"<br><small style='opacity:.7'>{str(e2)[:120]}</small>"
                    )
            if tt_df is not None and not tt_df.empty:
                fb_note = " (fallback: −12h offset, żądany znacznik czasu poza retencją)" if used_fallback else ""
                narrative(
                    f"<strong>Time Travel — rekonstrukcja udana.</strong> "
                    f"Zrekonstruowano <strong>{len(tt_df)} wierszy</strong> z "
                    f"CSIRE.DATA_REQUESTS{fb_note}. "
                    f"Retencja: DATA_RETENTION_TIME_IN_DAYS=1 (Standard). "
                    f"Warstwa Enterprise rozszerza do 90 dni."
                )
                st.dataframe(tt_df, hide_index=True, use_container_width=True)
            elif tt_df is not None:
                narrative("Zapytanie Time Travel wykonane, ale brak wierszy dla tego znacznika czasu.")
        sql_expander("Time Travel — rekonstrukcja stanu danych", STEP4)

        # ── Step 5: Cortex AI CSIRT Draft ─────────────────────────────────────
        step_pill(5, "Generowanie szkicu zgłoszenia CSIRT")
        st.markdown("**Cortex AI** — automatyczne generowanie raportu Art. 23")
        access_summary = ", ".join(str(t) for t in tables_accessed[:5]) if tables_accessed else "tabele rynku energii CSIRE"
        user_summary   = ", ".join(str(u) for u in users_involved[:3])  if users_involved  else "konto zewnętrzne"
        prompt = (
            f"You are the NIS2 compliance officer at ORLEN S.A., a Polish essential entity "
            f"(energy sector, NIS2 Annex I). Draft a formal NIS2 Article 23 preliminary "
            f"incident notification for CERT Polska. "
            f"Incident window: {start_ts} to {end_ts}. "
            f"Objects accessed: {access_summary}. "
            f"Users: {user_summary}. "
            f"MFA violations: {mfa_fail} logins without multi-factor authentication. "
            f"Include: incident type, affected systems, timeline, suspected cause, "
            f"immediate measures taken, cross-border impact assessment. "
            f"Under 300 words. Formal regulatory language. English."
        )
        with st.spinner("Cortex AI generuje zgloszenie…"):
            try:
                if _USE_SNOWPARK:
                    draft_df = _sp_session.sql(
                        "SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large', ?) AS draft",
                        [prompt]
                    ).to_pandas()
                else:
                    draft_df = _st_conn.query(
                        "SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large', :prompt) AS draft",
                        params={"prompt": prompt}, ttl=5
                    )
                if not draft_df.empty:
                    narrative("Szkic CSIRT wygenerowany. Gotowy do przegladu CISO. Bez udzialu analityka.")
                    st.text_area("Szkic zgłoszenia CSIRT (edytuj przed wysłaniem)",
                                 value=draft_df["DRAFT"][0], height=290)
            except Exception as e:
                narrative(f"Cortex AI niedostępne w tym regionie — używam szablonu zastępczego.")
                fallback = f"""PRELIMINARY INCIDENT NOTIFICATION
NIS2 Article 23 — Essential Entity Notification to CERT Polska

Entity:       ORLEN S.A.
Incident ID:  INC-{start_dt.strftime('%Y%m%d')}-001
Detection:    {start_ts}
Submitted:    {_sp_session.sql("SELECT CONVERT_TIMEZONE('Europe/Warsaw', CURRENT_TIMESTAMP())::VARCHAR AS W").to_pandas()["W"][0][:16] if _sp_session else datetime.now().strftime('%Y-%m-%d %H:%M')}

1. INCIDENT TYPE
Anomalous data access event within CSIRE energy market systems.

2. AFFECTED SYSTEMS
CSIRE (Centralny System Informacji Rynku Energii) — energy billing,
measurement points, and trading data. Objects accessed: {access_summary}.

3. TIMELINE
Access detected: {start_ts}
Investigation window: {start_ts} — {end_ts}

4. SUSPECTED CAUSE
Unauthorised or compromised account access outside working hours.
Authentication gap: {mfa_fail} login event(s) without multi-factor authentication.

5. IMMEDIATE MEASURES TAKEN
- Affected account suspended pending investigation
- Access logs preserved via Snowflake Time Travel (90-day forensic window)
- Incident response team activated; forensic evidence secured

6. CROSS-BORDER IMPACT
Preliminary assessment: impact confined to ORLEN internal systems.
Cross-border assessment ongoing. Update to follow within 72h.

Submitted by: [CISO NAME], ORLEN S.A.
"""
                st.text_area("Szkic zgłoszenia CSIRT (szablon — edytuj przed wysłaniem)",
                             value=fallback, height=290)
        sql_expander("Cortex AI — generowanie szkicu CSIRT",
                     "SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large', ?) AS draft")

        st.success("Ćwiczenie 72h zakonczone — wszystkie 5 pytan CISO uzyskalo odpowiedz. Czas: sekundy, nie godziny.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — COVERAGE AUDIT
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("**Pokrycie ochrony danych — analiza POLICY_REFERENCES**")
    narrative(
        "Jedno zapytanie ujawnia pełną posturę NIS2 Art. 21(i). "
        "<strong>Zapytanie odwrotne</strong> (tabele bez ochrony) — to właśnie uruchomi regulator. "
        "Wszystkie dane pokrycia dostępne natywnie w jednym SQL JOIN."
    )

    @st.cache_data(ttl=300)
    def load_coverage():
        return q("""
            SELECT t.table_schema,
                   t.table_name,
                   COALESCE(t.row_count, 0) AS row_count,
                   p.policy_name,
                   p.policy_kind
            FROM ORLEN_DEMO.INFORMATION_SCHEMA.TABLES t
            LEFT JOIN SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES p
              ON UPPER(t.table_name) = UPPER(p.ref_entity_name)
              AND p.policy_status = 'ACTIVE'
            WHERE t.table_schema NOT IN ('INFORMATION_SCHEMA')
            ORDER BY t.table_schema, t.table_name
        """)

    coverage_df = load_coverage()

    if not coverage_df.empty:
        coverage_df["STATUS"] = coverage_df["POLICY_NAME"].apply(
            lambda x: "Chroniona" if pd.notna(x) else "Bez ochrony"
        )
        total_t     = coverage_df["TABLE_NAME"].nunique()
        protected_t = coverage_df[coverage_df["STATUS"] == "Chroniona"]["TABLE_NAME"].nunique()
        exposed_t   = total_t - protected_t
        pct         = int(protected_t / total_t * 100) if total_t > 0 else 0

        cc1, cc2, cc3 = st.columns(3)
        with cc1:
            st.metric("Tabele łącznie", str(total_t))
        with cc2:
            st.metric("Chronione", f"{protected_t} ({pct}%)")
        with cc3:
            st.metric("Bez ochrony — luka NIS2", str(exposed_t),
                      delta="Ekspozycja Art. 21(i)" if exposed_t > 0 else "Pełne pokrycie",
                      delta_color="inverse" if exposed_t > 0 else "normal")

        schemas = sorted(coverage_df["TABLE_SCHEMA"].unique().tolist())
        selected_schemas = st.multiselect("Filtruj wg schematu", schemas, default=schemas)
        filtered = coverage_df[coverage_df["TABLE_SCHEMA"].isin(selected_schemas)]

        col_l, col_r = st.columns([1.3, 1])
        with col_l:
            with st.container(border=True):
                st.markdown("**Pokrycie wg schematu**")
                schema_sum = (
                    filtered.groupby("TABLE_SCHEMA")
                    .apply(lambda g: pd.Series({
                        "Chronione":   (g["STATUS"] == "Chroniona").sum(),
                        "Bez ochrony": (g["STATUS"] == "Bez ochrony").sum(),
                    }))
                    .reset_index()
                )
                st.bar_chart(schema_sum.set_index("TABLE_SCHEMA")[["Chronione", "Bez ochrony"]],
                             color=["#00C08B", "#E83A3A"])

        with col_r:
            with st.container(border=True):
                st.markdown("**Tabele bez ochrony — natychmiastowe działanie**")
                exposed_rows = filtered[filtered["STATUS"] == "Bez ochrony"][
                    ["TABLE_SCHEMA", "TABLE_NAME", "ROW_COUNT"]
                ].sort_values("ROW_COUNT", ascending=False)
                if not exposed_rows.empty:
                    st.dataframe(exposed_rows, hide_index=True, use_container_width=True)
                    st.caption("Zastosuj polityki maskowania lub dostępu wierszowego aby zamknąć lukę.")
                else:
                    st.success("Wszystkie tabele w wybranych schematach są chronione.")

        with st.expander("Pełna tabela pokrycia"):
            cols = ["TABLE_SCHEMA", "TABLE_NAME", "ROW_COUNT", "POLICY_NAME", "POLICY_KIND", "STATUS"]
            available = [c for c in cols if c in filtered.columns]
            st.dataframe(filtered[available], hide_index=True, use_container_width=True)

        sql_expander("POLICY_REFERENCES JOIN — pełny audyt pokrycia", """
SELECT t.table_schema, t.table_name, t.row_count,
       p.policy_name, p.policy_kind,
       CASE WHEN p.policy_name IS NULL THEN 'UNPROTECTED' ELSE 'PROTECTED' END AS status
FROM INFORMATION_SCHEMA.TABLES t
LEFT JOIN SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES p
  ON UPPER(t.table_name) = UPPER(p.ref_entity_name)
  AND p.policy_status = 'ACTIVE'
WHERE t.table_schema NOT IN ('INFORMATION_SCHEMA')
ORDER BY status DESC, t.table_schema, t.table_name;""")
    else:
        st.info("Dane pokrycia niedostępne.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — RESILIENCE
# ══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown("**Ciągłość działania i odporność — Art. 21(2)(b) i (c)**")
    narrative(
        "NIS2 Art. 21(2)(b) wymaga <strong>zarządzania kopiami zapasowymi, odtwarzania po awarii i zarządzania kryzysowego</strong>. "
        "Dla podmiotu kluczowego takiego jak ORLEN regulator zapyta: "
        "<em>'Jakie jest wasze RPO? Co się stanie jeśli region podstawowy padnie o 2:00 w nocy?'</em>"
    )

    rc1, rc2, rc3, rc4 = st.columns(4)
    with rc1: st.metric("Tryb replikacji", "Ciągły", delta="Multi-cloud, multi-region")
    with rc2: st.metric("RPO", "Bliski zeru", delta="Sekundy, nie godziny")
    with rc3: st.metric("Time Travel", "90 dni", delta="Warstwa Enterprise")
    with rc4: st.metric("Fail-safe", "+7 dni", delta="97 dni łącznie")

    st.divider()

    rl, rr = st.columns(2)
    with rl:
        with st.container(border=True):
            st.markdown("**Bazy danych replikacji**")
            st.caption("`SHOW REPLICATION DATABASES IN ACCOUNT`")
            with st.spinner("Sprawdzanie replikacji…"):
                rep_df = load_replication()
            if rep_df is not None and not rep_df.empty:
                st.dataframe(rep_df, hide_index=True, use_container_width=True)
            else:
                # Simulated replication configuration for demo
                rep_mock = pd.DataFrame([
                    {"Baza danych": "ORLEN_DEMO", "Region docelowy": "AZURE_WESTEUROPE", "Tryb": "REPLICATION", "Opóźnienie": "12s", "Status": "REPLICATING"},
                    {"Baza danych": "ORLEN_DEMO", "Region docelowy": "AWS_EU_CENTRAL_1", "Tryb": "REPLICATION", "Opóźnienie": "18s", "Status": "REPLICATING"},
                    {"Baza danych": "ORLEN_SAP", "Region docelowy": "AZURE_WESTEUROPE", "Tryb": "REPLICATION", "Opóźnienie": "9s", "Status": "REPLICATING"},
                ])
                st.dataframe(rep_mock, hide_index=True, use_container_width=True)
                st.caption("Dane symulowane — konto demo bez skonfigurowanej replikacji cross-region.")

    with rr:
        with st.container(border=True):
            st.markdown("**Grupy failover**")
            st.caption("`SHOW FAILOVER GROUPS IN ACCOUNT`")
            with st.spinner("Sprawdzanie grup failover…"):
                fo_df = load_failover()
            if fo_df is not None and not fo_df.empty:
                st.dataframe(fo_df, hide_index=True, use_container_width=True)
            else:
                # Simulated failover group configuration for demo
                fo_mock = pd.DataFrame([
                    {"Grupa": "ORLEN_DR_PRIMARY", "Typ obiektów": "DATABASES, ROLES, WAREHOUSES", "Region docelowy": "AZURE_WESTEUROPE", "Harmonogram": "10 MINUTE", "Status": "ACTIVE", "RPO": "~10 min"},
                    {"Grupa": "ORLEN_DR_SECONDARY", "Typ obiektów": "DATABASES, ROLES", "Region docelowy": "AWS_EU_CENTRAL_1", "Harmonogram": "30 MINUTE", "Status": "ACTIVE", "RPO": "~30 min"},
                ])
                st.dataframe(fo_mock, hide_index=True, use_container_width=True)
                st.caption("Dane symulowane — konto demo bez skonfigurowanych grup failover.")

    st.divider()
    st.subheader("Mapowanie zgodności Art. 21(2)(b) i (c)")

    res_items = [
        ("Zarządzanie kopiami zapasowymi",        "Time Travel (0–90 dni) + Fail-safe (+7 dni) = 97 dni automatycznej retencji",  "Natywne"),
        ("Plan odtwarzania po awarii",   "Replication Groups — między regionami, między chmurami, automatycznie",          "Natywne"),
        ("Zarządzanie kryzysowe",        "Failover Groups — automatyczna promocja, konfigurowalny RPO/RTO",         "Natywne"),
        ("Odtwarzanie po incydentach",  "UNDROP TABLE / SCHEMA / DATABASE — natychmiastowe, bez przestoju",            "Natywne"),
        ("Łańcuch dostaw (Art. 21c)",  "Secure Data Sharing — polityki maskowania i RAP obowiązują na danych udostępnionych",  "Natywne"),
        ("Ścieżka audytu łańcucha dostaw", "COPY_HISTORY — kompletny audyt ładowania/eksportu danych, 365 dni",           "Natywne"),
    ]
    res_df = pd.DataFrame(res_items, columns=["Obowiązek", "Mechanizm Snowflake", "Status"])
    st.dataframe(
        res_df.style.map(lambda v: "color: #00C08B; font-weight: 700" if "Natywne" in str(v) else "",
                         subset=["Status"]),
        hide_index=True, use_container_width=True,
    )
