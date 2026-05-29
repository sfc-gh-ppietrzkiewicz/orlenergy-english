# ORLEN Agent & AI Configuration

## UC0 — ORLEN Analyst Agent

The UC0 agent is a Streamlit app (`uc0_orlen_agent/streamlit_app.py`) that:
1. Accepts natural language questions
2. Routes to the appropriate domain via Cortex Complete classification
3. Queries the relevant semantic view or table
4. Returns formatted response with Cortex Complete

### Agent Routing Pattern (from UC0 code):
```
User question → Cortex Complete (classify into UC1-UC13)
             → Route to semantic view (SV_UC1_MODS, etc.)
             → Query via Cortex Analyst or direct SQL
             → Format response via Cortex Complete
             → Cache for 5 minutes (st.session_state)
```

### Cortex Search (RAG):
- Service: `ORLEN_ENGLISH_DEMO.RFP.ORLEN_KB_SEARCH`
- Documents: 97 (from RFP_KNOWLEDGE_BASE table)
- Embedding: snowflake-arctic-embed-m-v1.5
- Attributes: TITLE, CATEGORY, UC_TAGS, SOURCE_URL
- Refresh: 1 day lag (incremental)

## Semantic Views (Cortex Analyst interface)

16 semantic views provide natural language access to data:

| Semantic View | UC | Domain |
|---|---|---|
| SV_UC1_MODS | UC1 | Petroleum supply/demand |
| SV_UC2_WHOLESALE | UC2 | Wholesale fuel sales |
| SV_UC3_REVENUE | UC3 | IFRS 15 revenue |
| SV_UC4_FX | UC4 | FX differences |
| SV_UC5_COSTS | UC5 | Operating costs |
| SV_UC6_UPSTREAM | UC6 | E&P production |
| SV_UC7_WIND | UC7 | Wind farm + energy market |
| SV_UC9_EV | UC9 | EV station planning |
| SV_UC10_SUPPLY | UC10 | Supply chain |
| SV_UC11_NIS2 | UC11 | Cybersecurity |
| SV_UC12_CSIRE | UC12 | Energy market CSIRE |
| SV_UC13_FINOPS | UC13 | FinOps |
| EV_CHARGING_INFRASTRUCTURE | — | EV network (BI) |
| EV_SITE_SCORING | — | Site scoring (BI) |
| ORLEN_STATION_NETWORK | — | Station network (BI) |
| ROAD_TRAFFIC_ANALYSIS | — | Traffic data (BI) |

## ML Models

| Model | Type | Schedule | Purpose |
|---|---|---|---|
| UC7_AD_TURBINE_MODEL | ANOMALY_DETECTION | Weekly retrain | Per-turbine power anomaly |
| UC7_AD_FARM_MODEL | ANOMALY_DETECTION | Weekly retrain | Farm-level aggregate anomaly |

## Alerts

- UC13 FinOps: `FINOPS_COST_SPIKE_ALERT` (daily 08:00, >10 credits threshold)

-- No Cortex Agents found (UC0 uses inline CORTEX.COMPLETE routing)
-- Cortex Analyst: used via semantic views (no separate service object)

-- Views in ORLEN_ENGLISH_DEMO.RFP (used by agents + ML):
18 row(s) returned.

TABLE_SCHEMA,TABLE_NAME

RFP,SUPPLY_CHAIN_DISRUPTION_V
RFP,UC2_WHOLESALE
RFP,UC3_REVENUE
RFP,UC3_REVENUE_CONSOLIDATED
RFP,UC4_FX
RFP,UC7_AD_FARM_DETECT_V
RFP,UC7_AD_FARM_FIT_V
RFP,UC7_AD_FARM_TRAINING_V
RFP,UC7_AD_TURBINE_DETECT_V
RFP,UC7_AD_TURBINE_FIT_V
RFP,UC7_AD_TURBINE_TRAINING_V
RFP,UC7_ANOMALY_DASHBOARD_V
RFP,UC7_FARM_HOURLY
RFP,V_MARKETPLACE_CLIMATE_WATCH
RFP,V_MARKETPLACE_ECB_INDICATORS
RFP,V_MARKETPLACE_ECONOMIC_INDICATORS
RFP,V_MARKETPLACE_FX_RATES
RFP,V_OWID_ENERGY_EMISSIONS

