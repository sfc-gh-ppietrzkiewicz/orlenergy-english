# ORLEN RFP Hub — Data Provenance & Lineage Wiki

**Prepared by**: Chief Data Officer, GK ORLEN Data Platform Engineering  
**Platform**: Snowflake — `SFSEEUROPE_ME_DEMO_603` (account `GE80144`, Azure UAE North)  
**Databases**: `ORLEN_ENGLISH_DEMO` · `UC7_MOBILE` · `SNOWFLAKE_PUBLIC_DATA_FREE`  
**Warehouse**: `ORLEN_DEV`  
**Last full audit**: 2026-04-17  
**Wiki version**: 3.0 (clean rebuild)

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Data Authenticity Matrix](#2-data-authenticity-matrix)
3. [Data Freshness Dashboard](#3-data-freshness-dashboard)
4. [Platform Architecture](#4-platform-architecture)
5. [Schema Inventory](#5-schema-inventory)
6. [UC0 — ORLEN Agent Hub](#6-uc0--orlen-agent-hub)
7. [UC1 — MODS: Global Petroleum Market](#7-uc1--mods-global-petroleum-market)
8. [UC2 — Wholesale Fuel Volume](#8-uc2--wholesale-fuel-volume)
9. [UC3 — IFRS 10+15 Revenue Consolidation](#9-uc3--ifrs-1015-revenue-consolidation)
10. [UC4 — FX Differences (Treasury)](#10-uc4--fx-differences-treasury)
11. [UC5 — Project Skylane Cost Consolidation](#11-uc5--project-skylane-cost-consolidation)
12. [UC6 — Upstream Operations (E&P)](#12-uc6--upstream-operations-ep)
13. [UC7 — Wind Farm Operations (Kobylnica)](#13-uc7--wind-farm-operations-kobylnica)
14. [UC8 — Retail Analytics & HLD](#14-uc8--retail-analytics--hld)
15. [UC9 — EV Site Planning](#15-uc9--ev-site-planning)
16. [UC10 — Supply Chain Resilience](#16-uc10--supply-chain-resilience)
17. [UC11 — NIS2 Compliance](#17-uc11--nis2-compliance)
18. [UC12 — CSIRE Monitor](#18-uc12--csire-monitor)
19. [UC13 — FinOps Cost Intelligence](#19-uc13--finops-cost-intelligence)
20. [ORLEN Hub Landing Page](#20-orlen-hub-landing-page)
21. [Snowflake Marketplace Integration](#21-snowflake-marketplace-integration)
22. [External API Feeds & Network Rules](#22-external-api-feeds--network-rules)
23. [Task Orchestration](#23-task-orchestration)
24. [Governance Tags & RBAC](#24-governance-tags--rbac)
25. [ML Models & Cortex Services](#25-ml-models--cortex-services)
26. [Impact Analysis](#26-impact-analysis)
27. [Data Quality & Calibration](#27-data-quality--calibration)
28. [Governance Gap Register](#28-governance-gap-register)
29. [Appendix A: Calibration Sources](#appendix-a-calibration-sources)
30. [Appendix B: Streamlit Application Registry](#appendix-b-streamlit-application-registry)

---

## 1. Executive Summary

This document is the single authoritative reference for every dataset, pipeline, model, and service powering the ORLEN RFP Hub on Snowflake. It answers the three questions a CDO must answer instantly:

1. **Where does this number come from?** — lineage from source to dashboard
2. **Is this real data or a simulation?** — provenance classification
3. **If simulated — how faithful is the model?** — calibration methodology

### Platform Scale (as of 2026-04-17)

| Metric | Count |
|--------|-------|
| Databases | 3 (`ORLEN_ENGLISH_DEMO`, `UC7_MOBILE`, `SNOWFLAKE_PUBLIC_DATA_FREE`) |
| Schemas (user) | 6 (`RFP`, `SAP_LANDING`, `CSIRE`, `EV_SITE_FINDER`, `APP`, `UC7_MOBILE.APP`) |
| Base tables | 62 (31 RFP + 10 SAP + 6 CSIRE + 11 EV + 4 APP) |
| Views | 19 (RFP) |
| Dynamic Tables | 4 (UC2, UC3, UC4, UC5) |
| Stored procedures (user) | 20 |
| Scheduled tasks | 36 (all STARTED) |
| Streamlit apps | 27 (18 ORLEN Hub + 9 other projects) |
| Cortex Search services | 1 (`ORLEN_KB_SEARCH`, 90 documents) |
| ML models | 2 (anomaly detection: turbine + farm level) |
| Marketplace views | 365 (Snowflake Public Data Free) |
| Curated Marketplace views | 5 (OWID, FX, FRED, Climate Watch, ECB) |
| External Access Integrations | 12 |
| Network rules | 6 |
| Governance tags | 6 custom tag definitions |
| Masking policies | 5 (3 financial, 1 trading, 1 client/vendor) |
| RBAC roles | 4 ORLEN-specific |
| Total rows (RFP schema) | ~694K |
| Live API feeds | 10 distinct sources |

### Use Case Map

| UC | Name | Domain | Data Type | Stakeholder |
|----|------|--------|-----------|-------------|
| UC0 | ORLEN Agent Hub | AI/Knowledge | STATIC | CDO |
| UC1 | MODS Petroleum Report | Downstream | SYNTHETIC | VP Downstream |
| UC2 | Wholesale Fuel Volume | Downstream | SYNTHETIC + LIVE | VP Downstream |
| UC3 | IFRS Revenue Consolidation | Finance | SYNTHETIC | VP Finance |
| UC4 | FX Differences | Treasury | SYNTHETIC + LIVE | VP Finance |
| UC5 | Project Skylane Costs | Finance | SYNTHETIC | VP Finance |
| UC6 | Upstream E&P | Upstream | SYNTHETIC | VP Upstream |
| UC7 | Wind Farm Kobylnica | Energy | HYBRID (LIVE+SYNTH) | VP Energy |
| UC8 | Retail Analytics | Consumers | SYNTHETIC | VP Consumers |
| UC9 | EV Site Planning | Geo/Spatial | SYNTHETIC | VP Consumers |
| UC10 | Supply Chain Resilience | Downstream | HYBRID (LIVE+SYNTH) | VP Downstream |
| UC11 | NIS2 Compliance | Compliance | SYNTHETIC | CISO |
| UC12 | CSIRE Monitor | Compliance | HYBRID (LIVE KPIs) | VP Energy |
| UC13 | FinOps Cost Intelligence | Platform | LIVE (Snowflake) | CDO |
| GPW | ORLEN Stock Price | Finance | LIVE | VP Finance |
| MKT | Marketplace (OWID/FX/FRED/ECB) | Multi | LIVE | CDO |

---

## 2. Data Authenticity Matrix

Every table in the Hub is classified into one of three provenance tiers:

| Tier | Label | Meaning | Icon |
|------|-------|---------|------|
| L | **LIVE** | Real external data, refreshed by scheduled tasks via public APIs or Marketplace | :green_circle: |
| S | **SYNTHETIC** | Generated data, calibrated against public ORLEN disclosures | :orange_circle: |
| H | **HYBRID** | Base is synthetic, enriched/overwritten with live feeds | :yellow_circle: |

### Full Classification

| Table | Schema | Tier | Source | Rows | Refresh |
|-------|--------|------|--------|------|---------|
| `UC1_MODS` | RFP | S | IEA MODS model | 7,589 | Monthly (1st) |
| `UC2_WHOLESALE_DT` | RFP | S | SAP VBRP → DT | 92,304 | Daily 06:00 + DT 1h |
| `UC2_WHOLESALE_PRICES` | RFP | L | e-petrol.pl scrape | 160 | Daily 10:00 Mon-Fri |
| `UC3_REVENUE_DT` | RFP | S | SAP FAGLFLEXA → DT | 1,000 | Daily 06:10 + DT 1h |
| `UC4_FX_DT` | RFP | S | SAP ACDOCA_FX → DT | 5,904 | Daily 06:05 + DT 1h |
| `UC4_FX_BACKUP` | RFP | S | Snapshot | 6,008 | Daily via gen |
| `UC5_COSTS_DT` | RFP | S | SAP COEP → DT | 4,724 | Daily 06:15 + DT 1h |
| `UC5_COSTS_BACKUP` | RFP | S | Snapshot | 2,160 | Static |
| `UC6_UPSTREAM` | RFP | S | ORLEN AR model | 56 | Quarterly (1st) |
| `UC7_WIND_SENSOR` | RFP | S | AVEVA PI model | 35,424 | Daily 05:00 |
| `UC7_REALTIME_SENSOR` | RFP | H | SCADA mock + live | 394,758 | 1 minute |
| `UC7_WEATHER` | RFP | H | Synthetic + Open-Meteo | 1,318 | Daily merge |
| `UC7_WEATHER_FORECAST` | RFP | H | Synthetic + Open-Meteo | 44,151 | Daily merge |
| `UC7_MARKET` | RFP | H | Synthetic gap-fill + PSE live | 2,358 | Daily 05:10 + PSE 08:00 |
| `UC7_ANOMALY_LOG` | RFP | H | ML model output | 1,691 | Hourly :30 |
| `NBP_FX_RATES` | RFP | L | api.nbp.pl | 2,304 | Daily 10:00 |
| `ECB_FX_RATES` | RFP | L | data-api.ecb.europa.eu | 80 | Daily 17:00 Mon-Fri |
| `PSE_MARKET_LIVE` | RFP | L | api.raporty.pse.pl | 2,257 | Daily 08:00 |
| `ENTSOE_DA_PRICES` | RFP | L | transparency.entsoe.eu | 692 | Daily 13:30 |
| `GDELT_SUPPLY_EVENTS` | RFP | L | api.gdeltproject.org | 63 | Every 6 hours |
| `NPD_PRODUCTION` | RFP | L | factpages.sodir.no | 54 | Monthly (3rd) |
| `ORLEN_STOCK_PRICE` | RFP | L | Yahoo Finance (PKN.WA) | 22 | Daily 17:30 Mon-Fri |
| `UC10_SUPPLY_DISRUPTIONS` | RFP | H | Curated + GDELT | 63 | Daily via gen + GDELT |
| `UC10_SHIPPING_ROUTES` | RFP | S | Risk model | 20 | Static |
| `UC10_ALTERNATIVE_SUPPLIERS` | RFP | S | Diversification model | 20 | Static |
| `UC10_MARKETPLACE_CATALOG` | RFP | S | Manual curation | 10 | Static |
| `RFP_KNOWLEDGE_BASE` | RFP | S | Curated docs | 90 | Manual |
| `CALIBRATION_CHECK_LOG` | RFP | L | Procedure output | 9 | Weekly Mon 07:00 |
| `COLUMN_CLASSIFICATIONS` | RFP | L | Snowflake CLASSIFY | 84 | Manual |
| `CSIRE_ALERT_LOG` | RFP | S | Alert engine | 0 | On event |
| `SAP_VBRP` | SAP_LANDING | S | CDC simulation | 370,670 | Daily 06:00 |
| `SAP_ACDOCA_FX` | SAP_LANDING | S | CDC simulation | 24,109 | Daily 06:05 |
| `SAP_FAGLFLEXA` | SAP_LANDING | S | CDC simulation | 24,796 | Daily 06:10 |
| `SAP_COEP` | SAP_LANDING | S | CDC simulation | 12,736 | Daily 06:15 |
| `SAP_*_MAPPING` (5 tables) | SAP_LANDING | S | Manual config | 7–891 | Static |
| `KPI_DAILY` | CSIRE | H | Synthetic KPI + LIVE PSE | 10,061 | Daily 06:30 |
| `PP_MASTER` | CSIRE | S | 500 metering points | 500 | Static |
| `BILLING_READINGS` | CSIRE | S | Gaussian walk model | 5,970 | Static |
| `DAILY_PROFILES` | CSIRE | S | Diurnal model | 43,260 | Static |
| `DATA_REQUESTS` | CSIRE | S | SLA simulation | 2,060 | Static |
| `PROCESS_MESSAGES` | CSIRE | S | SWI flow model | 3,090 | Static |
| `H3_SCORED` | EV_SITE_FINDER | S | Composite scoring | 2,154 | Static |
| `POIS` | EV_SITE_FINDER | S | BDOT10k model | 4,749 | Static |
| `LANDUSE` | EV_SITE_FINDER | S | BDOT10k model | 9,599 | Static |
| `PARKING` | EV_SITE_FINDER | S | BDOT10k model | 6,488 | Static |
| `SUBSTATIONS` | EV_SITE_FINDER | S | PSE grid model | 387 | Static |
| `V_OWID_ENERGY_EMISSIONS` | RFP (view) | L | Marketplace → OWID | 24,516 | Marketplace managed |
| `V_MARKETPLACE_FX_RATES` | RFP (view) | L | Marketplace → FX | 13,671 | Marketplace managed |
| `V_MARKETPLACE_ECONOMIC_INDICATORS` | RFP (view) | L | Marketplace → FRED | 2,672 | Marketplace managed |
| `V_MARKETPLACE_CLIMATE_WATCH` | RFP (view) | L | Marketplace → WRI | 22,986 | Marketplace managed |
| `V_MARKETPLACE_ECB_INDICATORS` | RFP (view) | L | Marketplace → ECB | 304,761 | Marketplace managed |

**Summary**: 10 LIVE tables, ~15 HYBRID, ~37 SYNTHETIC. The Hub is primarily a demonstration platform with an expanding layer of real external data feeds.

---

## 3. Data Freshness Dashboard

Snapshot taken 2026-04-17. Age = days since latest record relative to today.

| Table | Latest Record | Age (days) | Status |
|-------|--------------|------------|--------|
| `ORLEN_STOCK_PRICE` | 2026-04-17 | 0 | :green_circle: Fresh |
| `UC2_WHOLESALE_PRICES` | 2026-04-17 | 0 | :green_circle: Fresh |
| `GDELT_SUPPLY_EVENTS` | 2026-04-17 | 0 | :green_circle: Fresh |
| `UC10_SUPPLY_DISRUPTIONS` | 2026-04-17 | 0 | :green_circle: Fresh |
| `UC7_REALTIME_SENSOR` | 2026-04-17 | 0 | :green_circle: Fresh |
| `ENTSOE_DA_PRICES` | 2026-04-17 | 0 | :green_circle: Fresh |
| `PSE_MARKET_LIVE` | 2026-04-18 | -1 | :green_circle: Ahead (forecast) |
| `UC7_MARKET` | 2026-04-18 | -1 | :green_circle: Ahead (forecast) |
| `UC7_WEATHER` | 2026-04-19 | -2 | :green_circle: Ahead (forecast) |
| `ECB_FX_RATES` | 2026-04-16 | 1 | :green_circle: Fresh (weekday lag) |
| `NBP_FX_RATES` | 2026-04-16 | 1 | :green_circle: Fresh (weekday lag) |
| `UC2_WHOLESALE_DT` | 2026-04-16 | 1 | :green_circle: Fresh |
| `UC4_FX_DT` | 2026-04-16 | 1 | :green_circle: Fresh |
| `UC5_COSTS_DT` | 2026-04-16 | 1 | :green_circle: Fresh |
| `UC7_WIND_SENSOR` | 2026-04-16 | 1 | :green_circle: Fresh |
| `UC7_ANOMALY_LOG` | 2026-04-16 | 1 | :green_circle: Fresh |
| `UC3_REVENUE_DT` | 2026-04-01 | 16 | :yellow_circle: Monthly grain |
| `NPD_PRODUCTION` | 2026-01-01 | 106 | :yellow_circle: Monthly publication lag |
| `UC1_MODS` | 2025-12-01 | 137 | :yellow_circle: Monthly grain, last gen Dec |
| `UC6_UPSTREAM` | 2024-10-01 | 563 | :red_circle: Quarterly, stale |
| `CSIRE.KPI_DAILY` | 2026-04-18 | -1 | :green_circle: Fresh |
| `CSIRE.BILLING_READINGS` | 2026-05-06 | — | :green_circle: Pre-generated |
| `CSIRE.DAILY_PROFILES` | 2026-04-03 | 14 | :yellow_circle: Static batch |

**Freshness SLA**: Live feeds target D+0 to D+1. Synthetic generators run daily at 05:00–06:30 Warsaw. Dynamic Tables refresh hourly.

---

## 4. Platform Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL DATA SOURCES                         │
│                                                                  │
│  NBP API  ·  ECB SDMX  ·  PSE API  ·  ENTSO-E  ·  Open-Meteo  │
│  EIA.gov  ·  GDELT  ·  Sodir/NPD  ·  e-petrol.pl  ·  Yahoo Fin│
│  Snowflake Marketplace (365 views)                               │
├──────────────────────────┬──────────────────────────────────────┤
│                          │                                       │
│  ┌───────────────────┐   │   ┌────────────────────────────────┐ │
│  │  SAP_LANDING       │   │   │  External Access Integrations  │ │
│  │  (CDC simulation)  │   │   │  12 EAIs + 6 Network Rules     │ │
│  │  VBRP · ACDOCA     │   │   │  + 2 Secrets (EIA, ENTSO-E)   │ │
│  │  FAGLFLEXA · COEP  │   │   └────────────┬───────────────────┘ │
│  │  + 6 mapping tbls  │   │                │                     │
│  └────────┬──────────┘   │   ┌─────────────▼─────────────────┐  │
│           │               │   │  ORLEN_ENGLISH_DEMO.RFP               │  │
│           │               │   │  31 tables · 19 views          │  │
│  ┌────────▼──────────┐   │   │  4 Dynamic Tables (1h lag)     │  │
│  │  Dynamic Tables    │   │   │  20 stored procedures          │  │
│  │  UC2 · UC3 · UC4   │   │   │  36 scheduled tasks            │  │
│  │  UC5 (all 1h lag)  │   │   │  5 Marketplace curated views   │  │
│  └───────────────────┘   │   └────────────┬───────────────────┘  │
│                          │                │                       │
│  ┌───────────────────┐   │   ┌────────────▼───────────────────┐  │
│  │  CSIRE (6 tables)  │   │   │  18 Streamlit Apps (SiS)      │  │
│  │  EV_SITE_FINDER    │   │   │  1 Cortex Search Service      │  │
│  │  (11 tables)       │   │   │  2 Anomaly Detection models   │  │
│  │  UC7_MOBILE.APP    │   │   │  6 Governance Tags             │  │
│  │  (5 tables)        │   │   │  4 ORLEN RBAC roles            │  │
│  │                     │   │   │  5 Masking Policies            │  │
│  │                     │   │   │  1 Snowflake ALERT             │  │
│  └───────────────────┘   │   └────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow Patterns

1. **SAP CDC → Dynamic Table → View → Streamlit** (UC2, UC3, UC4, UC5)
   - SAP landing tables receive daily synthetic CDC inserts via Tasks
   - Dynamic Tables with 1-hour lag aggregate raw CDC into analytical grain
   - Compatibility views sit atop DTs for backward-compatible column names
   - Streamlit apps query views

2. **External API → Stored Procedure → Table → Streamlit** (NBP, ECB, PSE, ENTSO-E, EIA, GDELT, NPD, e-petrol, Yahoo Finance)
   - Python UDFs with External Access Integrations call public APIs
   - Scheduled Tasks invoke procedures on cron schedules
   - Results land in dedicated LIVE tables

3. **Marketplace → Shared Database → Curated View** (OWID, FX, FRED, Climate Watch, ECB indicators)
   - `SNOWFLAKE_PUBLIC_DATA_FREE` installed from listing `GZTSZ290BV255`
   - 5 curated views in `ORLEN_ENGLISH_DEMO.RFP` filter to ORLEN-relevant subsets

4. **Synthetic Generator → Table → Streamlit** (UC1, UC6, UC7 sensor, UC10)
   - Daily Tasks insert random-walk rows calibrated to public financials
   - No external dependencies; purely internal simulation

---

## 5. Schema Inventory

### ORLEN_ENGLISH_DEMO.RFP — Primary Analytics Schema

**31 base tables** (694K+ rows total):

| Table | Rows | Bytes | Provenance | Domain |
|-------|------|-------|------------|--------|
| UC1_MODS | 7,589 | 137 KB | SYNTHETIC | Downstream |
| UC2_WHOLESALE_DT | 92,304 | 2.4 MB | SYNTHETIC (DT) | Downstream |
| UC2_WHOLESALE_BACKUP | 93,204 | 3.4 MB | SYNTHETIC | Downstream |
| UC2_WHOLESALE_PRICES | 160 | 5 KB | LIVE | Downstream |
| UC3_REVENUE_DT | 1,000 | 69 KB | SYNTHETIC (DT) | Finance |
| UC4_FX_DT | 5,904 | 211 KB | SYNTHETIC (DT) | Treasury |
| UC4_FX_BACKUP | 6,008 | 268 KB | SYNTHETIC | Treasury |
| UC5_COSTS_DT | 4,724 | 143 KB | SYNTHETIC (DT) | Finance |
| UC5_COSTS_BACKUP | 2,160 | 69 KB | SYNTHETIC | Finance |
| UC6_UPSTREAM | 56 | 9 KB | SYNTHETIC | Upstream |
| UC7_WIND_SENSOR | 35,424 | 456 KB | SYNTHETIC | Energy |
| UC7_REALTIME_SENSOR | 394,758 | 54.8 MB | HYBRID | Energy |
| UC7_WEATHER | 1,318 | 46 KB | HYBRID | Energy |
| UC7_WEATHER_FORECAST | 44,151 | 3.7 MB | HYBRID | Energy |
| UC7_MARKET | 2,358 | 45 KB | HYBRID | Energy |
| UC7_ANOMALY_LOG | 1,691 | 56 KB | HYBRID (ML) | Energy |
| NBP_FX_RATES | 2,304 | 33 KB | LIVE | Finance |
| ECB_FX_RATES | 80 | 3 KB | LIVE | Finance |
| PSE_MARKET_LIVE | 2,257 | 47 KB | LIVE | Energy |
| ENTSOE_DA_PRICES | 692 | 15 KB | LIVE | Energy |
| GDELT_SUPPLY_EVENTS | 63 | 14 KB | LIVE | Supply Chain |
| NPD_PRODUCTION | 54 | 7 KB | LIVE | Upstream |
| ORLEN_STOCK_PRICE | 22 | 5 KB | LIVE | Finance |
| UC10_SUPPLY_DISRUPTIONS | 63 | 14 KB | HYBRID | Supply Chain |
| UC10_SHIPPING_ROUTES | 20 | 7 KB | SYNTHETIC | Supply Chain |
| UC10_ALTERNATIVE_SUPPLIERS | 20 | 7 KB | SYNTHETIC | Supply Chain |
| UC10_MARKETPLACE_CATALOG | 10 | 7 KB | SYNTHETIC | Supply Chain |
| RFP_KNOWLEDGE_BASE | 90 | 73 KB | STATIC | AI |
| CALIBRATION_CHECK_LOG | 9 | 3 KB | LIVE | Platform |
| COLUMN_CLASSIFICATIONS | 84 | 103 KB | LIVE | Governance |
| CSIRE_ALERT_LOG | 0 | 0 | — | Compliance |

**19 views**:

| View | Purpose |
|------|---------|
| UC2_WHOLESALE | Compatibility view on UC2_WHOLESALE_DT |
| UC3_REVENUE | Compatibility view on UC3_REVENUE_DT (entity-level) |
| UC3_REVENUE_CONSOLIDATED | Consolidated GK ORLEN revenue with IC eliminations |
| UC4_FX | Compatibility view on UC4_FX_DT |
| UC5_COSTS | Compatibility view on UC5_COSTS_DT |
| UC7_FARM_HOURLY | Hourly farm-level aggregation of sensor data |
| UC7_AD_FARM_TRAINING_V | ML training features — farm level |
| UC7_AD_FARM_FIT_V | ML fit subset — farm level (excludes last 24h) |
| UC7_AD_FARM_DETECT_V | ML inference input — farm level (last 24h) |
| UC7_AD_TURBINE_TRAINING_V | ML training features — per turbine |
| UC7_AD_TURBINE_FIT_V | ML fit subset — per turbine |
| UC7_AD_TURBINE_DETECT_V | ML inference input — per turbine |
| UC7_ANOMALY_DASHBOARD_V | Human-readable anomaly dashboard (last 7 days) |
| SUPPLY_CHAIN_DISRUPTION_V | Unified disruption intelligence (UC10 + GDELT + EIA) |
| V_OWID_ENERGY_EMISSIONS | Marketplace → OWID energy + emissions (10 countries, 2000-2025) |
| V_MARKETPLACE_FX_RATES | Marketplace → FX rates (7 PLN pairs, since 2020) |
| V_MARKETPLACE_ECONOMIC_INDICATORS | Marketplace → FRED petroleum/CPI/fuel |
| V_MARKETPLACE_CLIMATE_WATCH | Marketplace → WRI GHG by sector (5 entities) |
| V_MARKETPLACE_ECB_INDICATORS | Marketplace → ECB CPI + property prices (6 countries) |

**4 Dynamic Tables** (all 1-hour target lag, FULL refresh, warehouse `ORLEN_DEV`):

| DT | Lineage | Rows | SAP Source |
|----|---------|------|------------|
| UC2_WHOLESALE_DT | SAP_VBRP → SAP_UC2_MAPPING → DT | 92,304 | VBRP (billing items) |
| UC3_REVENUE_DT | SAP_FAGLFLEXA → SAP_UC3_MAPPING → SAP_COMPANY_CODE_MAPPING → DT | 1,000 | FAGLFLEXA (G/L actuals) |
| UC4_FX_DT | SAP_ACDOCA_FX → SAP_UC4_MAPPING → DT | 5,904 | ACDOCA (universal journal) |
| UC5_COSTS_DT | SAP_COEP → SAP_UC5_MAPPING → DT | 4,724 | COEP (CO line items) |

### ORLEN_ENGLISH_DEMO.SAP_LANDING — CDC Simulation Layer

**10 tables** (432K+ rows total):

| Table | Rows | Bytes | Description |
|-------|------|-------|-------------|
| SAP_VBRP | 370,670 | 7.8 MB | SD billing items — wholesale fuel sales |
| SAP_ACDOCA_FX | 24,109 | 1.0 MB | Universal Journal FX — treasury positions |
| SAP_FAGLFLEXA | 24,796 | 800 KB | G/L actuals — multi-entity (7 company codes) |
| SAP_FAGLFLEXA_STANDARD_BACKUP | 6,697 | 247 KB | Pre-multi-entity backup |
| SAP_COEP | 12,736 | 561 KB | CO line items — cost center actuals/budgets |
| SAP_UC2_MAPPING | 36 | 5 KB | Material → product/segment mapping |
| SAP_UC3_MAPPING | 88 | 6 KB | G/L account → IFRS 15 segment mapping |
| SAP_UC4_MAPPING | 8 | 3 KB | Customer → FX position mapping |
| SAP_UC5_MAPPING | 891 | 18 KB | Cost center → category/vendor mapping |
| SAP_COMPANY_CODE_MAPPING | 7 | 3 KB | Company code → legal entity (1000-6000 + IC00) |

All SAP tables follow a CDC simulation pattern: daily Tasks INSERT new rows with `CDC_OPERATION='I'` and `CDC_TIMESTAMP=CURRENT_TIMESTAMP()`. Dynamic Tables filter `WHERE CDC_OPERATION != 'D'`.

### ORLEN_ENGLISH_DEMO.CSIRE — Energy Market Regulation

**6 tables** (64.9K rows total):

| Table | Rows | Description |
|-------|------|-------------|
| KPI_DAILY | 10,061 | CSIRE compliance KPIs (completeness, timeliness, accuracy) — HYBRID: synthetic KPIs + LIVE PSE demand/price rows |
| PP_MASTER | 500 | Metering point register (ENEA/PGE/TAURON OSD simulation) |
| DAILY_PROFILES | 43,260 | 24h energy consumption profiles per PP (diurnal model) |
| BILLING_READINGS | 5,970 | Settlement meter readings (Gaussian walk on URE averages) |
| DATA_REQUESTS | 2,060 | Data request SLA compliance records (CSIRE process 7.2) |
| PROCESS_MESSAGES | 3,090 | SWI message flow monitor |

### ORLEN_ENGLISH_DEMO.EV_SITE_FINDER — EV Charging Site Selection

**11 tables** (33.5K rows total):

| Table | Rows | Description |
|-------|------|-------------|
| H3_SCORED | 2,154 | Composite site suitability scores per H3 hex (res 8) |
| H3_GRID | 2,154 | H3 hex geometry |
| POIS | 4,749 | Points of interest from BDOT10k |
| LANDUSE | 9,599 | Land use classification from BDOT10k |
| PARKING | 6,488 | Parking areas from BDOT10k |
| SUBSTATIONS | 387 | Electrical substations (110kV+) |
| POWER_LINES | 242 | High-voltage power line segments |
| SCORE_DEMAND | 2,154 | Demand sub-score (0-30 pts, 33% weight) |
| SCORE_GRID | 2,154 | Grid infrastructure sub-score (0-25 pts, 28%) |
| SCORE_COMPETITION | 2,154 | Competition sub-score (0-20 pts, 22%) |
| SCORE_ZONING | 2,154 | Zoning compatibility sub-score (0-15 pts, 17%) |

Scoring model: max 90 points. Tier thresholds: HIGH >= 65, MEDIUM >= 40, LOW < 40. Auto-exclusion: conservation, water, protected forest.

### ORLEN_ENGLISH_DEMO.APP — Supporting Data

**4 tables**: `H3_PLOT_NUMBERS` (571), `PROTECTED_AREAS_GEOJSON` (5,092), `SESSION_HEX` (3), `VOIVODSHIP_METRICS` (16).

### UC7_MOBILE.APP — Mobile Wind Farm App

**5 tables** (113K rows total):

| Table | Rows | Description |
|-------|------|-------------|
| UC7_WIND_SENSOR | 12,960 | Mobile-optimized sensor subset |
| UC7_REALTIME_SENSOR | 2,160 | Mobile-optimized SCADA subset |
| UC7_WEATHER_FORECAST | 88,841 | Full forecast copy for mobile |
| UC7_MARKET | 961 | Market data copy for mobile |
| UC7_ACCELEROMETER_EVENTS | 8,174 | Device accelerometer data (mobile-native) |

---

## 6. UC0 — ORLEN Agent Hub

**App**: `UC0_ORLEN_AGENT` (Streamlit in Snowflake)  
**Provenance**: STATIC (curated knowledge base)  
**Domain**: AI / Knowledge Management

### Data Assets

| Asset | Type | Details |
|-------|------|---------|
| `RFP_KNOWLEDGE_BASE` | Table | 90 documents, 73 KB |
| `ORLEN_KB_SEARCH` | Cortex Search Service | arctic-embed-m-v1.5, incremental refresh, 1-day lag |

### Lineage

```
Curated docs (PDF/DOCX) → manual ingestion → RFP_KNOWLEDGE_BASE → ORLEN_KB_SEARCH → UC0_ORLEN_AGENT
```

The Cortex Search service indexes `CONTENT_TEXT` with attributes `TITLE`, `CATEGORY`, `UC_TAGS`, `SOURCE_URL`. Embedding model: `snowflake-arctic-embed-m-v1.5`.

---

## 7. UC1 — MODS: Global Petroleum Market

**App**: `UC1_MODS`  
**Provenance**: SYNTHETIC  
**Stakeholder**: Marek Sitarski, VP Downstream  
**Tags**: `UC_TAG=UC1`, `COST_CENTER_TAG=DOWNSTREAM`

### Data Assets

| Table | Rows | Grain | Key Columns |
|-------|------|-------|-------------|
| `UC1_MODS` | 7,589 | Monthly × Country × Product Group | SUPPLY_KBPD, DEMAND_KBPD, NET_IMPORTS_KBPD, STOCKS_MBBLS, DAYS_FORWARD_COVER |

### Lineage & Refresh

```
Procedure: DAILY_GEN_UC1_MODS()
Schedule:  DAILY_DATA_GEN_ROOT → DAILY_DATA_GEN_UC1 (daily 06:00)
           + DAILY_DATA_UC1_MODS (monthly 1st, 07:00)
Method:    Random walk ±2% on previous month's values
```

### Calibration

Data models the IEA Monthly Oil Data Service. Calibrated against publicly available IEA country-level petroleum supply/demand data. Key metrics: OECD supply ~30K kbpd, global demand ~100K kbpd, forward cover ~55-65 days.

### Freshness

Latest `REPORT_DATE`: 2025-12-01 (137 days ago). Monthly generator runs on 1st of month; needs a manual trigger or next monthly cycle to generate 2026 data.

---

## 8. UC2 — Wholesale Fuel Volume

**App**: `UC2_WHOLESALE`  
**Provenance**: SYNTHETIC (DT) + LIVE (prices)  
**Stakeholder**: Marek Sitarski, VP Downstream  
**Tags**: `UC_TAG=UC2`, `COST_CENTER_TAG=DOWNSTREAM`

### Data Assets

| Table | Rows | Grain | Provenance |
|-------|------|-------|------------|
| `UC2_WHOLESALE_DT` | 92,304 | Daily × Product × Segment | SYNTHETIC (Dynamic Table) |
| `UC2_WHOLESALE_BACKUP` | 93,204 | Same | SYNTHETIC (snapshot) |
| `UC2_WHOLESALE_PRICES` | 160 | Daily × Product | LIVE (e-petrol.pl) |
| `UC2_WHOLESALE` (view) | — | — | DT wrapper |

### Lineage

```
SAP_LANDING.SAP_VBRP (CDC)
  + SAP_LANDING.SAP_UC2_MAPPING (product/segment map)
  ──▶ UC2_WHOLESALE_DT (Dynamic Table, 1h lag)
        ──▶ UC2_WHOLESALE (view)
             ──▶ UC2_WHOLESALE Streamlit app

e-petrol.pl HTML
  ──▶ LOAD_ORLEN_WHOLESALE_PRICES() [EAI: ORLEN_ENGLISH_DEMO_LIVEDATA_EAI]
       ──▶ UC2_WHOLESALE_PRICES
```

### Live Feed: e-petrol.pl Wholesale Prices

- **Source**: www.e-petrol.pl HTML table scrape
- **Products**: Pb95, Pb98, ON Ekodiesel, ON Arktyczny 2, Ekoterm Plus
- **Schedule**: Mon-Fri 10:00 Warsaw (`TASK_ORLEN_WHOLESALE_DAILY`)
- **EAI**: `ORLEN_ENGLISH_DEMO_LIVEDATA_EAI`
- **Auth**: None (public page)

### DT Definition

Aggregates `SAP_VBRP` billing items by date, product code (via mapping), and customer segment. Computes `VOLUME_ACTUAL_T`, `VOLUME_PLAN_OPS_T`, `VOLUME_PLAN_FIN_T`, `PRICE_PLN_T`, `MARGIN_PLN_T`, `REVENUE_PLN`.

### Calibration

Synthetic VBRP models ORLEN Paliwa SA subsidiary wholesale fuel distribution, 2019-2025. Revenue segmentation follows subsidiary reporting (not consolidated GK ORLEN). Volumes calibrated to ORLEN Annual Report downstream segment disclosures.

---

## 9. UC3 — IFRS 10+15 Revenue Consolidation

**App**: `UC3_REVENUE`  
**Provenance**: SYNTHETIC  
**Stakeholder**: Robert Jedrzejczyk, VP Finance  
**Tags**: `UC_TAG=UC3`, `COST_CENTER_TAG=FINANCE`

### Data Assets

| Table | Rows | Grain |
|-------|------|-------|
| `UC3_REVENUE_DT` | 1,000 | Monthly × Company × Segment × Obligation |
| `UC3_REVENUE` (view) | — | Entity-level (no IC elimination) |
| `UC3_REVENUE_CONSOLIDATED` (view) | — | Full consolidation with IC eliminations |

### Lineage

```
SAP_LANDING.SAP_FAGLFLEXA (G/L actuals, 7 entities)
  + SAP_LANDING.SAP_UC3_MAPPING (HKONT→IFRS15 segment)
  + SAP_LANDING.SAP_COMPANY_CODE_MAPPING (RBUKRS→legal entity)
  ──▶ UC3_REVENUE_DT (Dynamic Table, 1h lag)
        ──▶ UC3_REVENUE (entity view)
        ──▶ UC3_REVENUE_CONSOLIDATED (group view)
```

### Entity Model

7 company codes: 1000 (ORLEN SA), 2000 (ORLEN Paliwa), 3000 (ORLEN Lietuva), 4000 (ORLEN Unipetrol), 5000 (ORLEN Deutschland), 6000 (Energa), IC00 (IC eliminations).

### Calibration

Models GK ORLEN consolidated revenue per IFRS 10 (consolidation) + IFRS 15 (revenue from contracts). Revenue, contract assets, contract liabilities, and deferred revenue are computed per obligation type. IC eliminations subtract intercompany transactions. Calibrated to ORLEN Group 2023 Annual Report (~280B PLN consolidated revenue).

---

## 10. UC4 — FX Differences (Treasury)

**App**: `UC4_FX`  
**Provenance**: SYNTHETIC (DT) + LIVE (NBP rates)  
**Stakeholder**: Robert Jedrzejczyk, VP Finance  
**Tags**: `UC_TAG=UC4`, `COST_CENTER_TAG=FINANCE`

### Data Assets

| Table | Rows | Provenance |
|-------|------|------------|
| `UC4_FX_DT` | 5,904 | SYNTHETIC (Dynamic Table) |
| `UC4_FX_BACKUP` | 6,008 | SYNTHETIC |
| `NBP_FX_RATES` | 2,304 | LIVE (api.nbp.pl) |
| `UC4_FX` (view) | — | DT wrapper |

### Lineage

```
SAP_LANDING.SAP_ACDOCA_FX (treasury FX entries)
  + SAP_LANDING.SAP_UC4_MAPPING (customer→position map)
  ──▶ UC4_FX_DT (Dynamic Table, 1h lag)
        ──▶ UC4_FX (view)

api.nbp.pl/api/exchangerates/
  ──▶ UC4_REFRESH_NBP_RATES(from_date, to_date) [EAI: ORLEN_ENGLISH_DEMO_NBP_EAI]
       ──▶ NBP_FX_RATES
```

### Live Feed: NBP Exchange Rates

- **Source**: National Bank of Poland public API (api.nbp.pl)
- **Currencies**: EUR, USD, GBP, CZK (statutory mid-rates)
- **Schedule**: Daily 10:00 Warsaw (`UC4_NBP_DAILY_REFRESH`)
- **Auth**: None

### Calibration

FX exposure scaled to ~10B PLN net (per ORLEN 2023 AR FX sensitivity note: EUR net ~1.5-2.0B EUR = ~7-9B PLN). Positions: RECEIVABLE/LIABILITY by client. SPOT, REALIZED, UNREALIZED P&L categories.

---

## 11. UC5 — Project Skylane Cost Consolidation

**App**: `UC5_COSTS`  
**Provenance**: SYNTHETIC  
**Stakeholder**: Robert Jedrzejczyk, VP Finance  
**Tags**: `UC_TAG=UC5`, `COST_CENTER_TAG=FINANCE`

### Data Assets

| Table | Rows | Provenance |
|-------|------|------------|
| `UC5_COSTS_DT` | 4,724 | SYNTHETIC (Dynamic Table) |
| `UC5_COSTS_BACKUP` | 2,160 | SYNTHETIC |
| `UC5_COSTS` (view) | — | DT wrapper |

### Lineage

```
SAP_LANDING.SAP_COEP (CO line items)
  + SAP_LANDING.SAP_UC5_MAPPING (cost center→category/vendor)
  ──▶ UC5_COSTS_DT (Dynamic Table, 1h lag)
        ──▶ UC5_COSTS (view)
```

### Calibration

Models multi-ERP cost consolidation across SAP_PL, SAP_CZ, SAP_DE, Oracle EBS. Categories: consulting, legal, marketing, sponsoring & PR. CAPEX/OPEX split. Budget vs actual vs commitment (WRTTP 01/04/06). Project Skylane = finance transformation context.

---

## 12. UC6 — Upstream Operations (E&P)

**App**: `UC6_UPSTREAM`  
**Provenance**: SYNTHETIC  
**Stakeholder**: Ireneusz Prugar, VP Upstream  
**Tags**: `UC_TAG=UC6`, `COST_CENTER_TAG=UPSTREAM_EP`

### Data Assets

| Table | Rows | Grain |
|-------|------|-------|
| `UC6_UPSTREAM` | 56 | Quarterly × Field × Country |

### Lineage

```
Procedure: DAILY_GEN_UC6_UPSTREAM()
Schedule:  Quarterly (1st of Jan/Apr/Jul/Oct, 07:00)
Method:    Random walk ±5% on production/revenue, ±1% on reserves
```

### Profile

Fields across Poland, Czech Republic, Estonia. Metrics: PRODUCTION_BOED, RESERVES_2P_MMBOE, CAPEX_MUSD, OPEX_USD_BOE, REVENUE (in USD, functional currency, and PLN). Business lines: EP Poland, EP Czech, EP Baltics.

### Freshness

Latest `QUARTER_DATE`: 2024-10-01 (563 days stale). Quarterly generator only runs on quarter boundaries — needs manual trigger or next Q1 2026 cycle.

---

## 13. UC7 — Wind Farm Operations (Kobylnica)

**App**: `UC7_WIND_FARM`  
**Provenance**: HYBRID (most complex data pipeline in the Hub)  
**Stakeholder**: Tomasz Staszak, VP Energy  
**Tags**: `UC_TAG=UC7`, `COST_CENTER_TAG=ENERGY_RENEWABLES`

### Data Assets

| Table | Rows | Provenance | Grain |
|-------|------|------------|-------|
| `UC7_WIND_SENSOR` | 35,424 | SYNTHETIC | 15-min × 18 turbines |
| `UC7_REALTIME_SENSOR` | 394,758 | HYBRID | 1-min × 18 turbines (SCADA mock) |
| `UC7_WEATHER` | 1,318 | HYBRID | Hourly (synthetic + Open-Meteo) |
| `UC7_WEATHER_FORECAST` | 44,151 | HYBRID | Hourly, 14 columns incl. power factor |
| `UC7_MARKET` | 2,358 | HYBRID | Hourly (synthetic gap-fill + PSE live) |
| `PSE_MARKET_LIVE` | 2,257 | LIVE | Hourly PSE RCE/KSE |
| `UC7_ANOMALY_LOG` | 1,691 | HYBRID (ML) | Per detection event |

### Views (7)

| View | Purpose |
|------|---------|
| `UC7_FARM_HOURLY` | Hourly farm-level sensor aggregation |
| `UC7_AD_FARM_TRAINING_V` | Farm ML training features |
| `UC7_AD_FARM_FIT_V` | Farm fit subset (excl. last 24h) |
| `UC7_AD_FARM_DETECT_V` | Farm inference input (last 24h) |
| `UC7_AD_TURBINE_TRAINING_V` | Per-turbine ML training features |
| `UC7_AD_TURBINE_FIT_V` | Per-turbine fit subset |
| `UC7_AD_TURBINE_DETECT_V` | Per-turbine inference input |
| `UC7_ANOMALY_DASHBOARD_V` | Human-readable anomaly display (7 days) |

### Live Feeds

| Source | Table | Schedule | EAI |
|--------|-------|----------|-----|
| api.raporty.pse.pl | PSE_MARKET_LIVE + UC7_MARKET | Daily 08:00 | ORLEN_ENGLISH_DEMO_PSE_EAI |
| transparency.entsoe.eu | ENTSOE_DA_PRICES | Daily 13:30 | ORLEN_ENGLISH_DEMO_ENTSOE_EAI |
| api.open-meteo.com | UC7_WEATHER + UC7_WEATHER_FORECAST | Daily 06:30 | ORLEN_ENGLISH_DEMO_OPENMETEO_EAI |

### ML Models

| Model | Type | Target | Retrain | Version |
|-------|------|--------|---------|---------|
| `UC7_AD_TURBINE_MODEL` | SNOWFLAKE.ML.ANOMALY_DETECTION | POWER_WIND_RATIO per turbine | Weekly (Sun 02:00) | 21.0 |
| `UC7_AD_FARM_MODEL` | SNOWFLAKE.ML.ANOMALY_DETECTION | POWER_VS_EXPECTED (farm) | Weekly (Sun 02:00) | 21.0 |

### Lineage (Full)

```
┌──────────────────────┐     ┌────────────────────┐
│ SYNTHETIC generators │     │ LIVE API feeds      │
│ UC7_INJECT_SENSOR    │     │ PSE  → PSE_MARKET   │
│ UC7_INJECT_WEATHER   │     │ ENTSO-E → ENTSOE_DA │
│ DAILY_GEN_UC7_*      │     │ Open-Meteo → WEATHER│
└──────────┬───────────┘     └──────────┬──────────┘
           │                            │
     ┌─────▼──────────────────────▼─────────┐
     │         UC7 Core Tables               │
     │  REALTIME_SENSOR · WIND_SENSOR        │
     │  WEATHER · WEATHER_FORECAST · MARKET  │
     └──────────────┬───────────────────────┘
                    │
        ┌───────────▼────────────┐
        │  Training/Detect Views │
        │  (farm + turbine)      │
        └───────────┬────────────┘
                    │
        ┌───────────▼────────────┐
        │  ML Anomaly Detection  │
        │  (hourly :30)          │
        └───────────┬────────────┘
                    │
        ┌───────────▼────────────┐
        │  UC7_ANOMALY_LOG       │
        │  UC7_ANOMALY_DASHBOARD │
        └───────────┬────────────┘
                    │
        ┌───────────▼────────────┐
        │  UC7_WIND_FARM app     │
        │  UC7_MOBILE app        │
        └────────────────────────┘
```

### Farm Specifications

- **Location**: Kobylnica (54.38°N, 17.04°E), Pomerania, Poland
- **Capacity**: 36 MW (18 turbines × 2 MW each)
- **Turbine IDs**: T01–T18
- **Sensor fields**: wind speed, direction, temperature, power output, status (OK/WARNING/MAINT/FAULT)
- **Status distribution**: ~92% OK, ~5% WARNING, ~2% MAINT, ~1% FAULT

---

## 14. UC8 — Retail Analytics & HLD

**App**: `UC8_RETAIL_HLD`  
**Provenance**: SYNTHETIC  
**Tags**: `UC_TAG=UC8`, `COST_CENTER_TAG=CONSUMERS_PRODUCTS`

Retail station analytics (fuel sales, convenience store performance). Data generated synthetically; no dedicated tables in the current schema — the app operates on computed datasets or may source from a prior load. This is a presentation-only use case.

---

## 15. UC9 — EV Site Planning

**App**: `UC9_EV_PLANNING`  
**Provenance**: SYNTHETIC  
**Tags**: `UC_TAG=UC9`, `COST_CENTER_TAG=GEO_SPATIAL`

### Data Assets

All tables in `ORLEN_ENGLISH_DEMO.EV_SITE_FINDER` (11 tables, 33.5K rows). See [Schema Inventory](#orlen_demoev_site_finder--ev-charging-site-selection) for full listing.

### Lineage

```
BDOT10k (GUGiK topographic database)
  → POIS + LANDUSE + PARKING (spatial features)
PSE grid data
  → SUBSTATIONS + POWER_LINES (infrastructure)
OpenChargeMap
  → SCORE_COMPETITION (existing EV stations)
All sub-scores
  → H3_SCORED (composite site suitability)
```

### Scoring Model

Four weighted dimensions (max 90 pts):
1. **DEMAND** (0-30, 33%): POI density + parking capacity
2. **GRID** (0-25, 28%): proximity to 110kV+ substations
3. **COMPETITION** (0-20, 22%): inverse of nearby EV chargers within 2km
4. **ZONING** (0-15, 17%): land-use compatibility

H3 resolution 8 hexagons. Auto-exclusion for conservation areas, water bodies, protected forests.

### Supporting Apps

- `BDOT10K_EXPLORER` (ORLEN_ENGLISH_DEMO.APP) — map viewer for geoportal data
- `NIS2_COMMAND_CENTRE` (ORLEN_ENGLISH_DEMO.APP) — separate use case, shares the APP schema

---

## 16. UC10 — Supply Chain Resilience

**App**: `UC10_SUPPLY_CHAIN`  
**Provenance**: HYBRID  
**Tags**: `UC_TAG=UC10`, `COST_CENTER_TAG=DOWNSTREAM`

### Data Assets

| Table | Rows | Provenance |
|-------|------|------------|
| `UC10_SUPPLY_DISRUPTIONS` | 63 | HYBRID (curated events + GDELT) |
| `UC10_SHIPPING_ROUTES` | 20 | SYNTHETIC (risk model) |
| `UC10_ALTERNATIVE_SUPPLIERS` | 20 | SYNTHETIC (diversification) |
| `UC10_MARKETPLACE_CATALOG` | 10 | SYNTHETIC (manual curation) |
| `GDELT_SUPPLY_EVENTS` | 63 | LIVE (GDELT API) |
| `SUPPLY_CHAIN_DISRUPTION_V` (view) | — | Unified: UC10 + GDELT + EIA |

### Lineage

```
GDELT API (api.gdeltproject.org)
  ──▶ LOAD_GDELT_EVENTS() [EAI: ORLEN_ENGLISH_DEMO_LIVEDATA_EAI]
       ──▶ GDELT_SUPPLY_EVENTS
            + UC10_SUPPLY_DISRUPTIONS
            + EIA petroleum data
            ──▶ SUPPLY_CHAIN_DISRUPTION_V (unified view)
```

### GDELT Feed

- **Schedule**: Every 6 hours (`TASK_GDELT_EVENTS`)
- **Auth**: None (free public API)
- **Query**: Supply chain disruption events (oil, pipeline, embargo, sanctions, shipping) filtered to ORLEN-relevant geographies

---

## 17. UC11 — NIS2 Compliance

**App**: `UC11_NIS2`  
**Provenance**: SYNTHETIC  
**Tags**: `UC_TAG=UC11`, `COST_CENTER_TAG=COMPLIANCE_CYBER`

NIS2 Directive (EU 2022/2555) compliance command centre. Visualizes cybersecurity posture, incident readiness, and OT/IT risk. Data is synthetic — no dedicated base tables; the app generates compliance scores and timelines from configuration.

---

## 18. UC12 — CSIRE Monitor

**App**: `UC12_CSIRE`  
**Provenance**: HYBRID  
**Tags**: `UC_TAG=UC12`, `COST_CENTER_TAG=COMPLIANCE_CYBER`

### Data Assets

All tables in `ORLEN_ENGLISH_DEMO.CSIRE` (6 tables, 64.9K rows). See [Schema Inventory](#orlen_democsire--energy-market-regulation).

### Lineage

```
SYNTHETIC generators (static batch load)
  → PP_MASTER, BILLING_READINGS, DAILY_PROFILES
  → DATA_REQUESTS, PROCESS_MESSAGES

LIVE PSE API
  → UC7_REFRESH_PSE_MARKET()
     → KPI_DAILY (DEMAND_GW, RCE_PLN_MWH rows are LIVE)

SYNTHETIC KPI generator
  → DAILY_DATA_CSIRE_KPI task (daily 06:30)
     → KPI_DAILY (compliance KPIs are SYNTHETIC Gaussian walk on URE targets)

CSIRE_ALERT_LOG ← alert engine (currently empty)
```

### Key KPIs

- **Completeness** (Kompletnosc): % of meter readings received vs expected
- **Timeliness** (Terminowosc): % of submissions within SLA deadline
- **Accuracy** (Poprawnosc): % of readings passing validation
- **Target values**: Per URE regulatory standards (e.g., >99% timeliness)

### OSD Coverage

Simulates 3 distribution system operators: ENEA, PGE, TAURON.

---

## 19. UC13 — FinOps Cost Intelligence

**App**: `UC13_FINOPS`  
**Provenance**: LIVE (Snowflake account metadata)  
**Tags**: `UC_TAG=UC13`, `COST_CENTER_TAG=PLATFORM`

Queries Snowflake `ACCOUNT_USAGE` views directly. No dedicated base tables — the app reads:
- `SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY`
- `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`
- `SNOWFLAKE.ACCOUNT_USAGE.STORAGE_USAGE`

All data is LIVE from the Snowflake platform.

### FINOPS_COST_SPIKE_ALERT

Native Snowflake ALERT object for automated cost spike detection:

| Property | Value |
|----------|-------|
| Name | `FINOPS_COST_SPIKE_ALERT` |
| Warehouse | `ORLEN_DEV` |
| Schedule | `USING CRON 0 8 * * * Europe/Warsaw` (daily 08:00 CET) |
| Condition | `SUM(CREDITS_USED) > 10` over last 24h from `WAREHOUSE_METERING_HISTORY` |
| Action | `SYSTEM$LOG_TRACE('FinOps: daily credit usage exceeded 10-credit threshold')` |
| State | `STARTED` |

The UC13 Streamlit app displays alert state and execution history from `ALERT_HISTORY()`.

---

## 20. ORLEN Hub Landing Page

**App**: `LANDING` (title: "ORLEN Hub")  
**Deploy**: `@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/landing/streamlit_app.py`

### Pulse KPI Tiles (6)

| Tile | Key | Source Table | Status Color Logic |
|------|-----|-------------|-------------------|
| Wholesale Volume | UC2 | UC2_WHOLESALE_DT | Green if vol > plan |
| FX Rates | UC4 | NBP_FX_RATES | Green if |change| < 1% |
| Wind Farm | UC7 | UC7_WIND_SENSOR | Green if turbines OK > 90% |
| NIS2 Posture | UC11 | Computed | Green if score > 80 |
| CSIRE | UC12 | CSIRE.KPI_DAILY | Green if compliant |
| ORLEN Stock | GPW | ORLEN_STOCK_PRICE | Green if change >= 0% |

### Stock Price Tile (Replacing Former FinOps KPI)

The landing page pulse function `pulse_stock()` queries `ORLEN_STOCK_PRICE` and displays:
- Close price in PLN
- Daily % change with arrow indicator (▲/▼)
- Market cap in billions PLN

### RBAC Filtering

| Role | Visible KPIs |
|------|-------------|
| `ORLEN_FINANCE_CONSUMER` | UC4 (FX), GPW (Stock) |
| `ORLEN_ENGLISH_TRADING_CONSUMER` | UC2 (Wholesale) |
| Default (all other roles) | All 6 tiles |

---

## 21. Snowflake Marketplace Integration

### Installed Listing

| Listing | ID | Database | Views |
|---------|----|---------| ------|
| Snowflake Public Data (Free) | `GZTSZ290BV255` | `SNOWFLAKE_PUBLIC_DATA_FREE` | 365 |

Installed 2026-04-17. Legal terms accepted via `SYSTEM$ACCEPT_LEGAL_TERMS('DATA_EXCHANGE_LISTING', 'GZTSZ290BV255')`.

This is the consolidated successor to the former Cybersyn Foundations listing (Cybersyn shut down Q4 2024). All data now published by Snowflake under the "Snowflake Public Data (Free)" listing.

### Curated Views in ORLEN_ENGLISH_DEMO.RFP

| View | Source Dataset | Rows | Date Range | ORLEN Relevance |
|------|---------------|------|-----------|-----------------|
| `V_OWID_ENERGY_EMISSIONS` | Our World in Data | 24,516 | 2000-2025 | Energy transition benchmarking (10 countries, 109 variables) |
| `V_MARKETPLACE_FX_RATES` | FX Rates Timeseries | 13,671 | 2020-2026 | 7 PLN currency pairs (USD, EUR, GBP, NOK, CZK, SEK, CHF) |
| `V_MARKETPLACE_ECONOMIC_INDICATORS` | FRED Economic Data | 2,672 | 2020-2025 | Petroleum refinery, CPI, PPI, industrial production |
| `V_MARKETPLACE_CLIMATE_WATCH` | Climate Watch (WRI) | 22,986 | 2000-2025 | GHG emissions by sector (Poland + 4 peer entities) |
| `V_MARKETPLACE_ECB_INDICATORS` | ECB Statistical Data | 304,761 | 2020-2025 | CPI + residential property prices (6 European countries) |

### Marketplace Stock Coverage Note

The `STOCK_PRICE_TIMESERIES` view in the Marketplace only covers US exchanges (NASDAQ, NYSE, NYSE ARCA). PKN.WA (Warsaw Stock Exchange) is **not available**. Yahoo Finance API remains the sole source for ORLEN stock data.

### Enrichment Wiring into Use Cases

Marketplace and external government data are actively wired into Streamlit apps as supplementary data layers:

| Source | View / Table | Wired Into | Purpose |
|--------|-------------|-----------|---------|
| Norwegian Petroleum Directorate (SODIR) | `NPD_PRODUCTION` | **UC6 Upstream** | Norwegian field-level oil/NGL/condensate/water production; benchmark vs UC6 portfolio |
| ECB Statistical Data Warehouse | `ECB_FX_RATES` | **UC4 FX** | Multi-source FX rate validation: NBP vs ECB vs Marketplace (spread >0.5% alert) |
| Snowflake Marketplace FX | `V_MARKETPLACE_FX_RATES` | **UC4 FX** | Extended currency coverage (NOK, SEK, CHF) + third validation source |
| Snowflake Marketplace FRED | `V_MARKETPLACE_ECONOMIC_INDICATORS` | **UC2 Wholesale** | Macro context: CPI fuel oil, petroleum refinery shipments, industrial production |
| Snowflake Marketplace Climate Watch | `V_MARKETPLACE_CLIMATE_WATCH` | **UC7 Wind Farm** | ESG tab: GHG emissions by country, Poland vs Norway decarbonization trajectory, avoided emissions calculator |

This enrichment pattern follows zero-ETL — no pipeline needed for Marketplace views; SODIR and ECB data are fetched via live API tasks.

---

## 22. External API Feeds & Network Rules

### External Access Integrations (12)

| EAI | Purpose | Network Rule | Secrets |
|-----|---------|-------------|---------|
| `ORLEN_ENGLISH_DEMO_LIVEDATA_EAI` | EIA, ECB, GDELT, Sodir, e-petrol, Yahoo Finance | `LIVEDATA_NETWORK_RULE` | `EIA_API_KEY` |
| `ORLEN_ENGLISH_DEMO_NBP_EAI` | NBP FX rates | `NBP_API_NETWORK_RULE` | None |
| `ORLEN_ENGLISH_DEMO_PSE_EAI` | PSE electricity market | `PSE_NETWORK_RULE` | None |
| `ORLEN_ENGLISH_DEMO_ENTSOE_EAI` | ENTSO-E day-ahead prices | `ENTSOE_NETWORK_RULE` | `ENTSOE_API_TOKEN` |
| `ORLEN_ENGLISH_DEMO_OPENMETEO_EAI` | Open-Meteo weather | `OPENMETEO_NETWORK_RULE` | None |
| `ORLEN_ENGLISH_DEMO_OSM_EAI` | OpenStreetMap Overpass API | — | None |
| `ORLEN_ENGLISH_DEMO_GUGIK_EAI` | GUGiK ULDK parcel API | — | None |
| `ORLEN_ENGLISH_DEMO_GEOPORTAL_EAI` | Polish Geoportal services | — | None |
| `OSM_TILES_EAI` | OSM tile server (Leaflet maps) | — | None |
| `EV_EXPLORER_EAI` | EV Explorer: Snowflake API + OSM | — | None |
| `UC7_MOBILE_SNOWFLAKE_EAI` | Mobile app Snowflake access | — | None |
| `PYPI_ACCESS_INTEGRATION` | PyPI package downloads | `PYPI_NETWORK_RULE` | None |

### Network Rules (6)

| Rule | Type | Hosts |
|------|------|-------|
| `LIVEDATA_NETWORK_RULE` | HOST_PORT/EGRESS | `api.eia.gov:443`, `data-api.ecb.europa.eu:443`, `api.gdeltproject.org:443`, `factpages.sodir.no:443`, `www.e-petrol.pl:443`, `query1.finance.yahoo.com:443` |
| `NBP_API_NETWORK_RULE` | HOST_PORT/EGRESS | `api.nbp.pl:443` |
| `PSE_NETWORK_RULE` | HOST_PORT/EGRESS | `api.raporty.pse.pl:443` |
| `ENTSOE_NETWORK_RULE` | HOST_PORT/EGRESS | `transparency.entsoe.eu:443` (2 entries) |
| `OPENMETEO_NETWORK_RULE` | HOST_PORT/EGRESS | `api.open-meteo.com:443` |
| `PYPI_NETWORK_RULE` | HOST_PORT/EGRESS | PyPI + Anaconda repos (4 entries) |

### Secrets (2)

| Secret | Type | Used By | Note |
|--------|------|---------|------|
| `EIA_API_KEY` | GENERIC_STRING | `LOAD_EIA_PETROLEUM` | Free US EIA registration |
| `ENTSOE_API_TOKEN` | GENERIC_STRING | `LOAD_ENTSOE_DA_PRICES` | ENTSO-E transparency portal token |

### Live API Feed Summary

| Source | Host | Auth | Data | Schedule | Procedure |
|--------|------|------|------|----------|-----------|
| NBP | api.nbp.pl | None | PLN FX mid-rates | Daily 10:00 | `UC4_REFRESH_NBP_RATES` |
| ECB | data-api.ecb.europa.eu | None | EUR FX rates (SDMX) | Mon-Fri 17:00 | `LOAD_ECB_FX_RATES` |
| PSE | api.raporty.pse.pl | None | RCE prices, KSE load, wind gen | Daily 08:00 | `UC7_REFRESH_PSE_MARKET` |
| ENTSO-E | transparency.entsoe.eu | Token | Day-ahead prices Poland | Daily 13:30 | `LOAD_ENTSOE_DA_PRICES` |
| Open-Meteo | api.open-meteo.com | None | Hourly weather + forecast | Daily 06:30 | `UC7_REFRESH_OPENMETEO_WEATHER` |
| EIA | api.eia.gov | API key | Petroleum supply/demand | Monthly 1st 10:00 | `LOAD_EIA_PETROLEUM` |
| GDELT | api.gdeltproject.org | None | Geopolitical events | Every 6h | `LOAD_GDELT_EVENTS` |
| Sodir/NPD | factpages.sodir.no | None | Norwegian field production | Monthly 3rd 06:00 | `LOAD_NPD_PRODUCTION` |
| e-petrol | www.e-petrol.pl | None | Wholesale fuel prices | Mon-Fri 10:00 | `LOAD_ORLEN_WHOLESALE_PRICES` |
| Yahoo Finance | query1.finance.yahoo.com | None | PKN.WA stock price | Mon-Fri 17:30 | `LOAD_ORLEN_STOCK_PRICE` |

---

## 23. Task Orchestration

### Task Tree

**36 tasks, all STARTED**, executing on warehouse `ORLEN_DEV`.

#### Root DAG — Synthetic Data Generation (daily 06:00 Warsaw)

```
DAILY_DATA_GEN_ROOT (CRON 0 6 * * *)
  ├── DAILY_DATA_GEN_UC1    → CALL DAILY_GEN_UC1_MODS()
  ├── DAILY_DATA_GEN_UC2    → CALL DAILY_GEN_UC2_WHOLESALE()
  ├── DAILY_DATA_GEN_UC3    → CALL DAILY_GEN_UC3_REVENUE()
  ├── DAILY_DATA_GEN_UC4    → CALL DAILY_GEN_UC4_FX()
  ├── DAILY_DATA_GEN_UC5    → CALL DAILY_GEN_UC5_COSTS()
  ├── DAILY_DATA_GEN_UC6    → CALL DAILY_GEN_UC6_UPSTREAM()
  ├── DAILY_DATA_GEN_UC7_SENSOR  → CALL DAILY_GEN_UC7_SENSOR()
  ├── DAILY_DATA_GEN_UC7_WEATHER → CALL DAILY_GEN_UC7_WEATHER()
  ├── DAILY_DATA_GEN_UC7_MARKET  → CALL DAILY_GEN_UC7_MARKET()
  └── DAILY_DATA_GEN_UC10   → CALL DAILY_GEN_UC10_SUPPLY()
```

#### Standalone Synthetic Tasks

| Task | Schedule | Purpose |
|------|----------|---------|
| `DAILY_DATA_UC1_MODS` | Monthly 1st 07:00 | IEA MODS monthly data |
| `DAILY_DATA_UC2_WHOLESALE` | Daily 06:00 | SAP VBRP CDC insert |
| `DAILY_DATA_UC3_REVENUE` | Daily 06:10 | SAP FAGLFLEXA CDC insert |
| `DAILY_DATA_UC4_FX` | Daily 06:05 | SAP ACDOCA_FX CDC insert |
| `DAILY_DATA_UC5_COSTS` | Daily 06:15 | SAP COEP CDC insert |
| `DAILY_DATA_UC6_UPSTREAM` | Quarterly 1st 07:00 | EP financials |
| `DAILY_DATA_UC7_SENSOR` | Daily 05:00 | 96 readings/turbine |
| `DAILY_DATA_UC7_WEATHER` | Daily 05:05 | 24 hourly weather records |
| `DAILY_DATA_UC7_MARKET` | Daily 05:10 | Synthetic gap-fill (skips PSE hours) |
| `DAILY_DATA_CSIRE_KPI` | Daily 06:30 | CSIRE compliance KPIs |

#### Real-time Injection (1 minute)

```
UC7_REALTIME_INJECTION (1 MINUTE interval)
  └── UC7_WEATHER_INJECTION (predecessor)
```

Simulates SCADA sensor data stream — 18 turbines, 1-minute resolution. Creates ~26K rows/day.

#### Live API Refresh Tasks

| Task | Schedule | Procedure |
|------|----------|-----------|
| `UC4_NBP_DAILY_REFRESH` | Daily 10:00 | `UC4_REFRESH_NBP_RATES(-3d, today)` |
| `PSE_MARKET_DAILY_REFRESH` | Daily 08:00 | `UC7_REFRESH_PSE_MARKET(7)` |
| `ENTSOE_DAILY_REFRESH` | Daily 13:30 | `LOAD_ENTSOE_DA_PRICES(2)` |
| `OPENMETEO_DAILY_REFRESH` | Daily 06:30 | `UC7_REFRESH_OPENMETEO_WEATHER(7, 3)` |
| `TASK_ECB_FX_DAILY` | Mon-Fri 17:00 | `LOAD_ECB_FX_RATES(7)` |
| `TASK_EIA_PETROLEUM_MONTHLY` | Monthly 1st 10:00 | `LOAD_EIA_PETROLEUM(6)` |
| `TASK_GDELT_EVENTS` | Every 6h | `LOAD_GDELT_EVENTS(7)` |
| `TASK_NPD_PRODUCTION_MONTHLY` | Monthly 3rd 06:00 | `LOAD_NPD_PRODUCTION()` |
| `TASK_ORLEN_WHOLESALE_DAILY` | Mon-Fri 10:00 | `LOAD_ORLEN_WHOLESALE_PRICES()` |
| `TASK_ORLEN_STOCK_DAILY` | Mon-Fri 17:30 | `LOAD_ORLEN_STOCK_PRICE()` |

#### ML & Monitoring Tasks

| Task | Schedule | Purpose |
|------|----------|---------|
| `UC7_ANOMALY_DETECTION_HOURLY` | Every hour :30 | Run turbine + farm anomaly detection |
| `UC7_ANOMALY_RETRAIN_WEEKLY` | Sunday 02:00 | Retrain both AD models on fit views |
| `WEEKLY_CALIBRATION_CHECK` | Monday 07:00 UTC | Compare AVG(key_metric) against wiki ranges |

---

## 24. Governance Tags & RBAC

### Custom Tags (6)

| Tag | Allowed Values | Purpose |
|-----|---------------|---------|
| `UC_TAG` | UC0–UC13 | Use case identification |
| `COST_CENTER_TAG` | DOWNSTREAM, FINANCE, TREASURY, UPSTREAM_EP, ENERGY_RENEWABLES, RETAIL_CONSUMERS, CONSUMERS_PRODUCTS, COMPLIANCE_CYBER, AI_KNOWLEDGE, PLATFORM, GEO_SPATIAL | Business owner mapping |
| `DOMAIN_TAG` | DOWNSTREAM, FINANCE, ENERGY, UPSTREAM, CONSUMERS_PRODUCTS, COMPLIANCE, AI, PLATFORM, GEO | Data mesh domain |
| `PROVENANCE_TAG` | LIVE, SYNTHETIC, HYBRID | Data origin classification |
| `REFRESH_CADENCE_TAG` | REAL_TIME, HOURLY, DAILY, WEEKLY, MONTHLY, QUARTERLY, STATIC | SLA expectation |
| `DATA_PRODUCT_TAG` | 14 values (ORLEN_PETROLEUM_MARKET through ORLEN_KNOWLEDGE_BASE) | Internal Marketplace listing name |

### RBAC Roles (4)

| Role | Type | Purpose | Users |
|------|------|---------|-------|
| `ORLEN_APP_ROLE` | Read-only | Streamlit app access | 2 |
| `ORLEN_DATA_CONSUMER` | Consumer | READ on all CERTIFIED/PUBLIC data products | 0 (3 child roles) |
| `ORLEN_FINANCE_CONSUMER` | Elevated | CONFIDENTIAL financial KPIs | 0 (inherits DATA_CONSUMER) |
| `ORLEN_ENGLISH_TRADING_CONSUMER` | Elevated | CONFIDENTIAL trading data | 0 (inherits DATA_CONSUMER) |

### Classification Results

`COLUMN_CLASSIFICATIONS` table contains 84 classification results from `SYSTEM$CLASSIFY` across ORLEN_ENGLISH_DEMO tables. PII/sensitive column identification for governance compliance.

### Masking Policies (5)

| Policy | Data Type | Exempt Roles | Applied To |
|--------|-----------|-------------|-----------|
| `MASK_CLIENT_NAME` | VARCHAR | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER | UC4_FX → CLIENT_NAME |
| `MASK_VENDOR_NAME` | VARCHAR | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER | UC5_COSTS → VENDOR_NAME |
| `MASK_FINANCIAL_AMOUNT` | NUMBER(27,2) | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER | UC3_REVENUE (4 cols), UC4_FX (3 cols), UC5_COSTS (3 cols), UC6_UPSTREAM (2 cols) |
| `MASK_FINANCIAL_AMOUNT_FLOAT` | FLOAT | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER | UC6_UPSTREAM → REVENUE_MUSD, EBITDA_MUSD |
| `MASK_TRADING_AMOUNT` | NUMBER(27,2) | ACCOUNTADMIN, ORLEN_ENGLISH_TRADING_CONSUMER, ORLEN_FINANCE_CONSUMER | UC2_WHOLESALE → PRICE_PLN_T, MARGIN_PLN_T, REVENUE_PLN |

**Total masked columns**: 18 across 5 use-case tables (UC2–UC6).

Masking logic: non-exempt roles see `NULL` for VARCHAR policies and `0.00` / `0.0` for numeric policies. Exempt roles see original values. Policy assignment uses `IS_ROLE_IN_SESSION()` for role hierarchy awareness.

---

## 25. ML Models & Cortex Services

### Anomaly Detection Models (2)

| Model | Schema | Target Column | Series | Version | Retrain |
|-------|--------|--------------|--------|---------|---------|
| `UC7_AD_TURBINE_MODEL` | RFP | `POWER_WIND_RATIO` | Per `TURBINE_ID` | 21.0 | Weekly Sun 02:00 |
| `UC7_AD_FARM_MODEL` | RFP | `POWER_VS_EXPECTED` | Single series | 21.0 | Weekly Sun 02:00 |

Both are `SNOWFLAKE.ML.ANOMALY_DETECTION` models. Training data sourced from `*_FIT_V` views (excludes last 24h for holdout). Detection runs hourly on `*_DETECT_V` views (last 24h only). Results logged to `UC7_ANOMALY_LOG`.

### Cortex Search Service (1)

| Service | Embedding Model | Source | Documents | Refresh |
|---------|----------------|--------|-----------|---------|
| `ORLEN_KB_SEARCH` | `snowflake-arctic-embed-m-v1.5` | `RFP_KNOWLEDGE_BASE` | 90 | Incremental, 1-day lag |

Attributes: TITLE, CATEGORY, UC_TAGS, SOURCE_URL. Serves the UC0 ORLEN Agent chatbot.

---

## 26. Impact Analysis

### Dependency Matrix — What Breaks if a Source Goes Down?

| Source | Affected Tables | Affected Apps | Severity |
|--------|----------------|---------------|----------|
| SAP VBRP (CDC) | UC2_WHOLESALE_DT → UC2_WHOLESALE → Landing(UC2) | UC2_WHOLESALE, LANDING | HIGH |
| SAP FAGLFLEXA (CDC) | UC3_REVENUE_DT → UC3_REVENUE, UC3_REVENUE_CONSOLIDATED | UC3_REVENUE | HIGH |
| SAP ACDOCA_FX (CDC) | UC4_FX_DT → UC4_FX → Landing(UC4) | UC4_FX, LANDING | HIGH |
| SAP COEP (CDC) | UC5_COSTS_DT → UC5_COSTS | UC5_COSTS | MEDIUM |
| api.nbp.pl | NBP_FX_RATES → UC4_FX_DT (rates) | UC4_FX, LANDING | HIGH |
| api.raporty.pse.pl | PSE_MARKET_LIVE → UC7_MARKET, CSIRE KPI_DAILY | UC7, UC12, LANDING | HIGH |
| api.open-meteo.com | UC7_WEATHER, UC7_WEATHER_FORECAST → AD models | UC7_WIND_FARM | MEDIUM |
| transparency.entsoe.eu | ENTSOE_DA_PRICES | UC7_WIND_FARM | LOW (token pending) |
| query1.finance.yahoo.com | ORLEN_STOCK_PRICE → Landing(GPW) | LANDING | MEDIUM |
| www.e-petrol.pl | UC2_WHOLESALE_PRICES | UC2_WHOLESALE | MEDIUM |
| api.gdeltproject.org | GDELT_SUPPLY_EVENTS → SUPPLY_CHAIN_DISRUPTION_V | UC10_SUPPLY_CHAIN | LOW |
| Marketplace listing | V_OWID/FX/FRED/CLIMATE/ECB views | Agent, analytical | LOW |

### Dynamic Table Cascade

If a SAP landing table stops receiving CDC inserts, the corresponding Dynamic Table will keep serving stale data (last successful refresh). There is no automatic staleness alert — the `WEEKLY_CALIBRATION_CHECK` task catches drift on Monday mornings.

### Landing Page Impact

The landing page depends on 6 independent data sources. Each pulse tile has an `except Exception` fallback returning `"—"` status. A single source failure degrades one tile, not the entire page.

---

## 27. Data Quality & Calibration

### Weekly Calibration Check

`CALIBRATION_CHECK_WEEKLY` procedure runs every Monday 07:00 UTC. It queries `AVG(key_metric)` per use case, compares against documented ranges, and logs drift >15% to `CALIBRATION_CHECK_LOG`.

Current log: 9 entries (since 2026-04-14).

### Calibration Sources by Use Case

| UC | Calibration Reference | Key Metric | Expected Range |
|----|-----------------------|------------|---------------|
| UC1 | IEA MODS public data | SUPPLY_KBPD (OECD) | 28-32K kbpd |
| UC2 | ORLEN AR downstream segment | Daily fuel volume | ~3,000-5,000 t/day |
| UC3 | ORLEN Group AR 2023 | Monthly revenue | ~23B PLN/month |
| UC4 | ORLEN AR FX sensitivity | Net FX exposure | ~10B PLN total |
| UC5 | Project Skylane scope | Monthly costs | Low tens of M PLN |
| UC6 | ORLEN AR upstream segment | Production | ~15-20K boed |
| UC7 | 36 MW wind farm reference | Power output | 0-2000 kW/turbine |
| UC7 | Open-Meteo actual weather | Wind speed | 3-15 m/s (Baltic coast) |
| UC10 | Reuters/Bloomberg events | Disruption count | 3-10 active events |

### Data Quality Framework

- **DQ_DASHBOARD** Streamlit app: 33 DMFs across 11 presentation tables in 5 domain databases
- **Column classification**: 84 columns classified via `SYSTEM$CLASSIFY`
- **Anomaly detection**: Hourly automated ML checks on wind farm sensor data

---

## 28. Governance Gap Register

| # | Gap | Risk | Recommendation |
|---|-----|------|----------------|
| G1 | UC6_UPSTREAM 563 days stale | Quarterly generator not triggered since 2024-Q4 | Run `DAILY_GEN_UC6_UPSTREAM()` manually or wait for 2026-Q3 trigger |
| G2 | UC1_MODS 137 days stale | Monthly generator last produced Dec 2025 data | Trigger DAILY_DATA_UC1_MODS or wait for monthly cycle |
| G3 | ENTSOE token pending | ENTSOE_DA_PRICES loads synthetic fallback data | Obtain token from ENTSO-E transparency portal |
| G4 | No alerting on feed failures | Live API task failures only visible in task history | Implement notification integration on task failure |
| G5 | Marketplace FX rates lag | V_MARKETPLACE_FX_RATES max date 2026-01-16 | Marketplace data update cadence outside our control |
| G6 | No row-level security on SAP landing | SAP_LANDING tables accessible to ACCOUNTADMIN only | Implement RLS policies for multi-tenant access |
| G7 | Backup tables not pruned | UC2/UC4/UC5 backups grow unbounded | Implement retention policy (e.g., 90-day window) |
| G8 | Mobile DB data drift | UC7_MOBILE.APP tables may diverge from RFP source | Implement cross-DB sync validation |
| G9 | Static EV/CSIRE data | EV_SITE_FINDER and most CSIRE tables are static batches | Acceptable for demo; document refresh plan for production |
| ~~G10~~ | ~~No PII masking policies active~~ | **CLOSED** — 5 masking policies active, 18 columns masked across UC2–UC6 | See §24 Masking Policies |

---

## Appendix A: Calibration Sources

| Source | URL | Data Used | Access |
|--------|-----|-----------|--------|
| ORLEN Group Annual Report 2023 | orlen.pl (investor relations) | Revenue, FX sensitivity, segment breakdown | Public |
| IEA Monthly Oil Data Service | iea.org | Supply/demand benchmarks | Public summaries |
| URE (Energy Regulatory Office) | ure.gov.pl | CSIRE KPI targets, metering standards | Public |
| NBP (National Bank of Poland) | api.nbp.pl | Official PLN exchange rates | Public API |
| ECB Statistical Data Warehouse | data-api.ecb.europa.eu | Euro area indicators | Public API (SDMX) |
| PSE (Polish Power Grid) | api.raporty.pse.pl | RCE prices, KSE system data | Public API |
| ENTSO-E Transparency | transparency.entsoe.eu | Day-ahead electricity prices | API (token required) |
| Open-Meteo | api.open-meteo.com | Historical + forecast weather | Free API |
| EIA (US Energy Information Admin) | api.eia.gov | Petroleum supply/demand | Free API (key required) |
| GDELT Project | api.gdeltproject.org | Geopolitical events | Free API |
| Norwegian Offshore Directorate | factpages.sodir.no | NCS field production | Public data |
| e-petrol.pl | www.e-petrol.pl | Polish wholesale fuel prices | Public web |
| Yahoo Finance | query1.finance.yahoo.com | PKN.WA stock price | Free API |
| Snowflake Public Data (Free) | Marketplace listing GZTSZ290BV255 | OWID, FX, FRED, Climate Watch, ECB | Free listing |
| BDOT10k / GUGiK | geoportal.gov.pl | Topographic data (POI, land use) | Public |
| OpenChargeMap | openchargemap.org | EV charging station locations | Public |

---

## Appendix B: Streamlit Application Registry

### ORLEN Hub Apps (18 in ORLEN_ENGLISH_DEMO)

| App | Schema | Title | UC | Notes |
|-----|--------|-------|----|-------|
| `LANDING` | RFP | ORLEN Hub | — | 6 live pulse KPIs, navigation hub |
| `UC0_ORLEN_AGENT` | RFP | UC0 ORLEN Analyst | UC0 | Cortex Search chatbot |
| `UC1_MODS` | RFP | — | UC1 | IEA petroleum report |
| `UC2_WHOLESALE` | RFP | UC2 - Wholesale Volume | UC2 | Fuel sales analysis |
| `UC3_REVENUE` | RFP | — | UC3 | IFRS 15 revenue consolidation |
| `UC4_FX` | RFP | UC4 - FX Differences | UC4 | Treasury FX positions |
| `UC5_COSTS` | RFP | UC5 - Cost Report | UC5 | Multi-ERP cost consolidation |
| `UC6_UPSTREAM` | RFP | — | UC6 | E&P quarterly financials |
| `UC7_WIND_FARM` | RFP | UC7 Wind Farm Monitor | UC7 | Real-time sensor + AD |
| `UC8_RETAIL_HLD` | RFP | — | UC8 | Retail analytics |
| `UC9_EV_PLANNING` | RFP | — | UC9 | EV site selection map |
| `UC10_SUPPLY_CHAIN` | RFP | — | UC10 | Disruption intelligence |
| `UC11_NIS2` | RFP | UC11 - NIS2 Command Centre | UC11 | Cybersecurity posture |
| `UC12_CSIRE` | RFP | UC12 - CSIRE Monitor | UC12 | Energy regulation compliance |
| `UC13_FINOPS` | RFP | UC13 - FinOps Cost Intelligence | UC13 | Snowflake cost analytics |
| `DQ_DASHBOARD` | RFP | Data Quality Dashboard | — | 33 DMFs, 11 tables, 5 DBs |
| `IMPORT_TEST` | RFP | Import Test | — | Development/testing |
| `ROLE_DEBUG` | RFP | Role Debug | — | RBAC debugging utility |

### Other Apps (9)

| App | Database | Title |
|-----|----------|-------|
| `UC7_WIND_FARM` | UC7_MOBILE | Mobile wind farm monitoring |
| `CSIRE_MONITOR` | ORLEN_ENGLISH_DEMO.CSIRE | CSIRE Monitor (direct) |
| `BDOT10K_EXPLORER` | ORLEN_ENGLISH_DEMO.APP | BDOT10k geoportal viewer |
| `NIS2_COMMAND_CENTRE` | ORLEN_ENGLISH_DEMO.APP | NIS2 standalone |
| `DBK_FLEET_PORTAL` | DBK.APP | Fleet intelligence |
| `DBK_LANDING` | DBK.APP | DBK hub |
| `DRILLING_OPS_DASHBOARD` | DRILLING_OPS_DB | Drilling operations |
| `IPA_DEMO` | IPA.APP | Intelligent Production Assistant |
| `PV2X0R2BXTMWD3XO` | ORLEN_ENGLISH_DEMO.DEV | Overture test (dev) |

---

*End of Wiki. Version 3.0 — full rebuild from Snowflake ground truth, 2026-04-17.*
