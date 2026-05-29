# ORLEN Data Platform — Architecture

## Design Principles

1. **Domain-Driven Databases** — Each business domain (Refining, Retail, Trading, Upstream, Corporate) has its own database with CURATED + PRESENTATION schemas
2. **Central Governance** — ORLEN_ENGLISH_GOVERNANCE database holds tags, policies, and DQ metrics centrally
3. **Internal Marketplace** — ORLEN_ENGLISH_MARKETPLACE provides cross-domain data products with SLA and versioning
4. **Live External Data** — 12 External Access Integrations pull from 8+ public APIs (no vendor lock-in)
5. **SAP CDC Simulation** — Realistic Change Data Capture from SAP ERP modules (FAGLFLEXA, VBRP, ACDOCA_FX, COEP)
6. **ML Native** — Anomaly detection models retrained weekly on Snowflake ML
7. **Agent Architecture** — UC0 uses Cortex Complete to route questions across 13 domain use cases + Cortex Search over 97 KB documents

## Data Flow

```
EXTERNAL APIs (8+)          SAP CDC SIMULATOR          SYNTHETIC GENERATORS
    │                            │                          │
    ▼                            ▼                          ▼
ORLEN_ENGLISH_DEMO.RFP.*          ORLEN_ENGLISH_DEMO.SAP_LANDING.*   ORLEN_ENGLISH_DEMO.RFP.UC*
(live prices, FX,          (FAGLFLEXA, VBRP,          (daily generated
 events, weather)           ACDOCA_FX, COEP)           domain data)
    │                            │                          │
    └────────────────────────────┼──────────────────────────┘
                                 ▼
                    DOMAIN DATABASES (CURATED → PRESENTATION)
                    ORLEN_ENGLISH_CORPORATE, _REFINING, _RETAIL, _TRADING, _UPSTREAM
                                 │
                                 ▼
                    ORLEN_ENGLISH_MARKETPLACE.PRODUCTS.* (certified data products)
                                 │
                                 ▼
                    STREAMLIT APPS (UC0-UC13 + Landing + DQ Dashboard)
```

## Task DAG (Scheduled Pipelines)

```
06:00 Warsaw — Root task (SELECT 1)
├── UC1 MODS generator
├── UC2 Wholesale generator  
├── UC3 Revenue (SAP FAGLFLEXA CDC)
├── UC4 FX (real NBP rates)
├── UC5 Costs (SAP COEP CDC)
├── UC6 Upstream (quarterly)
├── UC7 Market (synthetic gap-fill)
├── UC7 Sensor (96 readings/turbine)
├── UC7 Weather (24h forecast)
└── UC10 Supply chain disruptions

05:00 — UC7 Sensor injection (every minute during active hours)
05:30 — UC7 Weather injection
06:30 — Open-Meteo weather refresh (LIVE)
08:00 — PSE energy market refresh (LIVE)
10:00 — NBP FX rates (LIVE)
10:00 — ORLEN wholesale prices (LIVE, Mon-Fri)
13:30 — ENTSO-E day-ahead prices (LIVE)
17:00 — ECB FX rates (LIVE, Mon-Fri)
17:30 — ORLEN stock price (LIVE, Mon-Fri)
Hourly — Commodity spot prices (LIVE)
Hourly — UC7 Anomaly Detection (ML)
Weekly — UC7 ML Model Retrain (Sunday 02:00)
Weekly — Calibration Check (Monday 07:00)
Monthly — EIA Petroleum (1st)
Monthly — NPD Production (3rd)
```

## Cortex AI Components

| Component | Purpose |
|-----------|---------|
| Cortex Complete (mistral-large2) | UC0 Agent routing, executive briefings |
| Cortex Search (arctic-embed) | 97-document KB for RAG |
| Cortex Translate | Polish ↔ English for news signals |
| ML FORECAST | UC7 energy price forecasting |
| ML ANOMALY_DETECTION | UC7 turbine health monitoring |

## Security Model

- 5 domain-specific roles (ORLEN_ENGLISH_REFINING_CONSUMER, etc.)
- Row-level security on domain databases
- Column masking on PII and financial amounts
- Object tags for classification (SENSITIVITY, DOMAIN, REFRESH_FREQUENCY)
- All external access via whitelisted network rules (no open egress)
