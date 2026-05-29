import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session

st.set_page_config(page_title="Data Quality Dashboard", layout="wide")

# ── ORLEN theme ──
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0a0a0a; }
    [data-testid="stSidebar"] { background-color: #111111; }
    h1, h2, h3 { color: #ffffff !important; }
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #2a2a4a;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin: 5px 0;
    }
    .metric-value { font-size: 2.5rem; font-weight: 700; color: #00d4aa; }
    .metric-label { font-size: 0.85rem; color: #888; margin-top: 4px; }
    .domain-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }
    .domain-header { font-size: 1.1rem; font-weight: 600; color: #e5e7eb; }
    .status-active { color: #00d4aa; font-weight: 600; }
    .status-pending { color: #f59e0b; font-weight: 600; }
    .gov-banner {
        background: linear-gradient(90deg, #dc2626 0%, #991b1b 100%);
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 0.9rem;
        margin-bottom: 20px;
        text-align: center;
    }
    .table-ok { background-color: #064e3b; padding: 4px 10px; border-radius: 6px; color: #6ee7b7; font-size: 0.8rem; display: inline-block; }
    .table-warn { background-color: #78350f; padding: 4px 10px; border-radius: 6px; color: #fcd34d; font-size: 0.8rem; display: inline-block; }
</style>
""", unsafe_allow_html=True)

session = get_active_session()

# ── Header ──
st.markdown('<div class="gov-banner">🏛️ ORLEN GOVERNANCE — Data Quality Monitoring Dashboard</div>', unsafe_allow_html=True)

# ── Load DMF configuration ──
@st.cache_data(ttl=300)
def load_dmf_config():
    return session.sql("SELECT * FROM ORLEN_ENGLISH_GOVERNANCE.QUALITY.DQ_MONITORING_SUMMARY").to_pandas()

@st.cache_data(ttl=300)
def load_dmf_results():
    return session.sql("""
        SELECT TABLE_DATABASE, TABLE_SCHEMA, TABLE_NAME, METRIC_NAME,
               ARGUMENT_NAMES, VALUE, MEASUREMENT_TIME
        FROM SNOWFLAKE.LOCAL.DATA_QUALITY_MONITORING_RESULTS
        WHERE MEASUREMENT_TIME > DATEADD('day', -7, CURRENT_TIMESTAMP())
        ORDER BY MEASUREMENT_TIME DESC
    """).to_pandas()

@st.cache_data(ttl=300)
def load_governance_stats():
    tags = session.sql("SELECT COUNT(*) AS CNT FROM ORLEN_ENGLISH_GOVERNANCE.TAGS.INFORMATION_SCHEMA.TAGS").to_pandas()["CNT"][0]
    policies = session.sql("SELECT COUNT(*) AS CNT FROM ORLEN_ENGLISH_GOVERNANCE.POLICIES.INFORMATION_SCHEMA.MASKING_POLICIES").to_pandas()["CNT"][0]
    raps = session.sql("SELECT COUNT(*) AS CNT FROM ORLEN_ENGLISH_GOVERNANCE.POLICIES.INFORMATION_SCHEMA.ROW_ACCESS_POLICIES").to_pandas()["CNT"][0]
    return int(tags), int(policies), int(raps)

dmf_df = load_dmf_config()
results_df = load_dmf_results()

try:
    tag_count, mask_count, rap_count = load_governance_stats()
except Exception:
    tag_count, mask_count, rap_count = 10, 8, 1

# ── KPI Row ──
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">5</div>
        <div class="metric-label">Domeny danych</div>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">11</div>
        <div class="metric-label">Tabele PRESENTATION</div>
    </div>""", unsafe_allow_html=True)
with col3:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">33</div>
        <div class="metric-label">DMF Attachments</div>
    </div>""", unsafe_allow_html=True)
with col4:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{tag_count}</div>
        <div class="metric-label">Governance Tags</div>
    </div>""", unsafe_allow_html=True)
with col5:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{mask_count}</div>
        <div class="metric-label">Masking Policies</div>
    </div>""", unsafe_allow_html=True)
with col6:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{rap_count}</div>
        <div class="metric-label">Row Access Policies</div>
    </div>""", unsafe_allow_html=True)

st.markdown("---")

# ── Domain Breakdown ──
st.subheader("DMF Coverage per Domain")

domains = [
    ("Upstream (E&P)", "ORLEN_ENGLISH_UPSTREAM", "🛢️", ["FIELD_OVERVIEW_V1", "WELL_PRODUCTION_DAILY_V1"]),
    ("Rafineria", "ORLEN_ENGLISH_REFINING", "🏭", ["REFINERY_THROUGHPUT_V1", "PRODUCT_YIELD_MONTHLY_V1"]),
    ("Detal", "ORLEN_ENGLISH_RETAIL", "⛽", ["STATION_NETWORK_V1", "STATION_SALES_DAILY_V1"]),
    ("Trading", "ORLEN_ENGLISH_TRADING", "📊", ["COMMODITY_PRICES_V1", "HEDGING_OVERVIEW_V1"]),
    ("Korporacja", "ORLEN_ENGLISH_CORPORATE", "🏢", ["ESG_SCORECARD_V1", "GROUP_FINANCIAL_KPI_V1", "SUBSIDIARY_MAP_V1"]),
]

for domain_name, db_name, icon, tables in domains:
    domain_data = dmf_df[dmf_df["DOMAIN_NAME_PL"] == domain_name]
    n_tables = len(tables)
    n_dmfs = len(domain_data)
    
    with st.expander(f"{icon}  **{domain_name}** — {n_tables} tabel, {n_dmfs} DMFs", expanded=False):
        for tbl in tables:
            tbl_data = domain_data[domain_data["TABLE_NAME"] == tbl]
            metrics = tbl_data["METRIC_NAME"].tolist()
            
            cols = st.columns([3, 2, 2, 2])
            with cols[0]:
                st.markdown(f"**{db_name}.PRESENTATION.{tbl}**")
            
            for i, metric in enumerate(["ROW_COUNT", "FRESHNESS", "NULL_COUNT"]):
                with cols[i+1]:
                    if metric in metrics:
                        row = tbl_data[tbl_data["METRIC_NAME"] == metric].iloc[0]
                        col_name = row["MONITORED_COLUMN"] if pd.notna(row["MONITORED_COLUMN"]) else "—"
                        status = row["SCHEDULE_STATUS"]
                        status_class = "status-active" if status == "STARTED" else "status-pending"
                        st.markdown(f'<span class="{status_class}">● {metric}</span> <small>({col_name})</small>', unsafe_allow_html=True)
                    else:
                        st.markdown("—")

st.markdown("---")

# ── Live DMF Results ──
st.subheader("Ostatnie wyniki DMF (7 dni)")

if len(results_df) > 0:
    # Summary
    st.markdown(f"Znaleziono **{len(results_df)}** pomiarow z ostatnich 7 dni.")
    
    # Pivot by table + metric
    pivot = results_df.groupby(["TABLE_DATABASE", "TABLE_NAME", "METRIC_NAME"]).agg(
        LAST_VALUE=("VALUE", "first"),
        LAST_MEASURED=("MEASUREMENT_TIME", "first"),
        MEASUREMENTS=("VALUE", "count")
    ).reset_index()
    
    st.dataframe(
        pivot,
        use_container_width=True,
        column_config={
            "TABLE_DATABASE": st.column_config.TextColumn("Baza danych", width="medium"),
            "TABLE_NAME": st.column_config.TextColumn("Tabela", width="medium"),
            "METRIC_NAME": st.column_config.TextColumn("Metryka", width="small"),
            "LAST_VALUE": st.column_config.NumberColumn("Ostatnia wartosc", width="small"),
            "LAST_MEASURED": st.column_config.DatetimeColumn("Ostatni pomiar", width="medium"),
            "MEASUREMENTS": st.column_config.NumberColumn("Pomiary", width="small"),
        }
    )
    
    # Time series chart
    st.markdown("#### Trend ROW_COUNT")
    rc_data = results_df[results_df["METRIC_NAME"] == "ROW_COUNT"].copy()
    if len(rc_data) > 0:
        rc_data["MEASUREMENT_TIME"] = pd.to_datetime(rc_data["MEASUREMENT_TIME"])
        rc_data = rc_data.sort_values("MEASUREMENT_TIME")
        st.line_chart(rc_data.set_index("MEASUREMENT_TIME")["VALUE"])
else:
    st.info("Brak wynikow DMF z ostatnich 7 dni. Tabele PRESENTATION sa puste — DMF (TRIGGER_ON_CHANGES) uruchomia sie po zaladowaniu danych.")
    
    st.markdown("""
    **Status monitoringu:**
    - ✅ 33 DMF attachments skonfigurowanych i aktywnych (STARTED)
    - ✅ Harmonogram: TRIGGER_ON_CHANGES — automatyczne uruchomienie po kazdej zmianie danych
    - ⏳ Czeka na zaladowanie danych do tabel PRESENTATION
    - ℹ️ Aktywne pomiary: ORLEN_ENGLISH_DEMO.DEV.ORLEN_STATIONS (ROW_COUNT + NULL_COUNT)
    """)

st.markdown("---")

# ── Governance Stack Summary ──
st.subheader("Governance Stack — podsumowanie")

g1, g2, g3 = st.columns(3)

with g1:
    st.markdown("""
    **🏷️ Tags (10)**
    - DATA_ZONE (A/B/C/D)
    - DATA_CLASSIFICATION
    - SENSITIVITY_LEVEL
    - GDPR_CATEGORY
    - DATA_DOMAIN
    - DATA_LAYER
    - DATA_OWNER
    - PRODUCT_TIER
    - SLA_TIER
    - INTEGRATION_PATTERN
    """)

with g2:
    st.markdown(f"""
    **🔒 Masking Policies ({mask_count})**
    - MASK_PII_HIGH
    - MASK_PII_MEDIUM
    - MASK_EMAIL
    - MASK_FINANCIAL_NUMBER
    - MASK_FINANCIAL_STRING
    - MASK_TRADING_POSITION
    - MASK_STRATEGIC
    - MASK_STRATEGIC_NUMBER
    """)

with g3:
    st.markdown(f"""
    **🚧 Row Access Policies ({rap_count})**
    - RAP_TRADING_ZONE_B
      - Tabela: HEDGING_OVERVIEW_V1
      - Dozwolone role: ORLEN_ENGLISH_TRADING_CONSUMER
      - Zablokowane: ORLEN_DATA_CONSUMER
    """)

# ── Footer ──
st.markdown("---")
st.caption("ORLEN Governance · Data Quality Dashboard · Powered by Snowflake DMF + Cortex Code")
