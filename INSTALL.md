# ORLEN Data Platform — Installation & Navigation Guide

## What This Is

A complete, deployable data platform for energy/industrial group analytics on Snowflake.
13 use cases, 8 databases, 54 scheduled tasks, 16 Streamlit apps, 12 external API integrations, ML anomaly detection, Cortex Search (97-doc KB), and full governance (RBAC, masking, RLS).

**Built in:** ~3 weeks (March-April 2026)  
**Account:** Snowflake Enterprise Edition  
**Region:** Any (tested on Azure UAE North)

---

## Quick Start (30-minute deployment)

```bash
# 1. Set your connection
export SF_CONNECTION="your_connection_name"

# 2. Create infrastructure (databases, warehouses, roles, EAIs)
snow sql -c $SF_CONNECTION -f 00-setup/01-databases.sql
snow sql -c $SF_CONNECTION -f 00-setup/03-roles.sql
snow sql -c $SF_CONNECTION -f 00-setup/05-external-access.sql

# 3. Create tables
snow sql -c $SF_CONNECTION -f 02-tables/rfp-tables.sql
snow sql -c $SF_CONNECTION -f 02-tables/sap-landing.sql
snow sql -c $SF_CONNECTION -f 02-tables/csire-tables.sql
snow sql -c $SF_CONNECTION -f 02-tables/domain-tables.sql
snow sql -c $SF_CONNECTION -f 02-tables/geo-tables.sql
snow sql -c $SF_CONNECTION -f 02-tables/dynamic-tables.sql
snow sql -c $SF_CONNECTION -f 02-tables/marketplace-tables.sql

# 4. Create semantic views
snow sql -c $SF_CONNECTION -f 01-schemas/semantic-views.sql

# 5. Create procedures + tasks
snow sql -c $SF_CONNECTION -f 03-procedures/data-generators/daily-generators.sql
snow sql -c $SF_CONNECTION -f 03-procedures/api-loaders/api-loaders.sql
snow sql -c $SF_CONNECTION -f 03-procedures/cdc-simulators/cdc-simulators.sql
snow sql -c $SF_CONNECTION -f 03-procedures/uc7-ml/uc7-ml-procedures.sql
snow sql -c $SF_CONNECTION -f 03-procedures/csire/csire-procedures.sql
snow sql -c $SF_CONNECTION -f 04-tasks/rfp-task-dag.sql
snow sql -c $SF_CONNECTION -f 04-tasks/csire-tasks.sql
snow sql -c $SF_CONNECTION -f 04-tasks/sap-cdc-tasks.sql

# 6. Seed initial data (run generators once)
snow sql -c $SF_CONNECTION -q "CALL ORLEN_ENGLISH_DEMO.RFP.DAILY_GEN_UC1_MODS()"
snow sql -c $SF_CONNECTION -q "CALL ORLEN_ENGLISH_DEMO.RFP.DAILY_GEN_UC2_WHOLESALE()"
# ... (repeat for UC3-UC10, or resume the task DAG)

# 7. Deploy Streamlit apps
cd 07-streamlit && bash download-apps.sh $SF_CONNECTION
# Or PUT manually: snow sql -q "PUT file://./uc1-mods/* @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc1_mods/ OVERWRITE=TRUE AUTO_COMPRESS=FALSE"

# 8. Resume tasks
snow sql -c $SF_CONNECTION -q "ALTER TASK ORLEN_ENGLISH_DEMO.RFP.PSE_MARKET_DAILY_REFRESH RESUME"
# ... (see section below for which tasks to resume)
```

---

## ⚠️ Manual Steps Required

### 1. API Keys / Secrets (2 required, rest are free/no-auth)

| Secret | Where to get it | Registration |
|--------|----------------|--------------|
| `ORLEN_ENGLISH_DEMO.RFP.EIA_API_KEY` | https://www.eia.gov/opendata/register.php | Free, instant |
| `ORLEN_ENGLISH_DEMO.RFP.ENTSOE_API_TOKEN` | https://transparency.entsoe.eu/ | Free, 1-2 days approval |

```sql
-- After registration, set your keys:
CREATE OR REPLACE SECRET ORLEN_ENGLISH_DEMO.RFP.EIA_API_KEY
  TYPE = GENERIC_STRING SECRET_STRING = '<your_eia_key>';

CREATE OR REPLACE SECRET ORLEN_ENGLISH_DEMO.RFP.ENTSOE_API_TOKEN
  TYPE = GENERIC_STRING SECRET_STRING = '<your_entsoe_token>';
```

**All other APIs require NO authentication:**
- NBP (Polish central bank FX) — public
- PSE (Polish energy system operator) — public
- Open-Meteo (weather) — public, no key
- ECB (European Central Bank FX) — public
- GDELT (geopolitical events) — public
- Yahoo Finance (commodity prices, stock) — public
- e-petrol.pl (wholesale fuel prices) — public scrape
- Sodir/NPD (Norwegian petroleum) — public
- OpenStreetMap Overpass (EV stations, geo) — public

### 2. Geospatial Data Population

Geo data is loaded via API procedures (not file downloads):

```sql
-- EV charging stations from OpenStreetMap (~3 min)
CALL ORLEN_ENGLISH_DEMO.DEV.FETCH_EV_ALL();

-- Road network from GUGiK BDot10k (~30-60 min, 7.6 GB)
-- Only needed for UC9 (EV site planning) and BDot10k Explorer
CALL ORLEN_ENGLISH_DEMO.DROGI.LOAD_ALL_VOIVODESHIPS();
```

See `09-seed-data/geo/README.md` for full population guide.

### 3. Snowflake Marketplace Datasets (optional, enhances UCs)

These Marketplace listings add real-world context to several UCs:

| Listing | Used by | Purpose |
|---------|---------|---------|
| **Cybersyn — US Economics** | UC2 | FRED macro indicators (CPI, GDP) for wholesale context |
| **Climate Watch (WRI)** | UC7 | CO2 emission factors for ESG calculations |
| **Knoema — World Data Atlas** | UC1 | Global petroleum supply/demand benchmarks |

To install: Snowsight → Data Products → Marketplace → Search → Get (free)

### 4. Warehouse Creation

```sql
CREATE WAREHOUSE IF NOT EXISTS ORLEN_DEV
  WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;
```

### 5. Network Rules Verification

After creating EAIs, verify connectivity:
```sql
-- Test NBP (should return JSON)
CALL ORLEN_ENGLISH_DEMO.RFP.UC4_REFRESH_NBP_RATES(CURRENT_DATE(), CURRENT_DATE());

-- Test PSE (should return market data)
CALL ORLEN_ENGLISH_DEMO.RFP.UC7_REFRESH_PSE_MARKET(1);

-- Test Open-Meteo (should return weather)
CALL ORLEN_ENGLISH_DEMO.RFP.UC7_REFRESH_OPENMETEO_WEATHER(1, 0);
```

---

## Project Navigation

### By Layer (deploy in this order)

```
00-setup/           ← Databases, roles, EAIs, secrets (FIRST)
01-schemas/         ← Semantic views, views
02-tables/          ← All table DDLs (base + dynamic + geo)
03-procedures/      ← Stored procedures (generators, loaders, ML)
04-tasks/           ← Scheduled task DAGs
05-ml-models/       ← Anomaly detection models (AFTER data exists)
06-cortex-search/   ← KB search service (AFTER KB table populated)
07-streamlit/       ← All 16 Streamlit apps
08-governance/      ← Tags, masking, RLS, DQ metrics
09-seed-data/       ← Initial data + geo population guide
10-native-app/      ← App package (optional)
```

### By Use Case

| UC | Streamlit App | Key Tables | Key Procedures | Live API |
|----|--------------|------------|----------------|----------|
| UC0 | `uc0-agent/` | AGENT_ARTIFACTS, RFP_KNOWLEDGE_BASE | — (uses Cortex Complete inline) | — |
| UC1 | `uc1-mods/` | UC1_MODS | DAILY_GEN_UC1_MODS | EIA (monthly) |
| UC2 | `uc2-wholesale/` | UC2_WHOLESALE_DT, SAP_VBRP | DAILY_GEN_UC2_WHOLESALE, LOAD_ORLEN_WHOLESALE_PRICES | e-petrol.pl (daily) |
| UC3 | `uc3-revenue/` | UC3_REVENUE_DT, SAP_FAGLFLEXA | DAILY_GEN_UC3_REVENUE | — |
| UC4 | `uc4-fx/` | UC4_FX_DT, SAP_ACDOCA_FX, NBP_FX_RATES | DAILY_GEN_UC4_FX, UC4_REFRESH_NBP_RATES, LOAD_ECB_FX_RATES | NBP + ECB (daily) |
| UC5 | `uc5-costs/` | UC5_COSTS, SAP_COEP | DAILY_GEN_UC5_COSTS | — |
| UC6 | `uc6-upstream/` | UC6_UPSTREAM, NPD_PRODUCTION | DAILY_GEN_UC6_UPSTREAM, LOAD_NPD_PRODUCTION | NPD/Sodir (monthly) |
| UC7 | `uc7-wind-farm/` | UC7_WIND_SENSOR, UC7_MARKET, UC7_WEATHER | UC7_REFRESH_PSE_MARKET, UC7_REFRESH_OPENMETEO_WEATHER, UC7_DETECT_ANOMALIES | PSE + ENTSO-E + Open-Meteo (daily) |
| UC8 | `uc8-retail/` | — (reference architecture) | — | — |
| UC9 | `uc9-ev/` | EV_CHARGING_STATIONS, H3_SCORED | FETCH_EV_ALL | OSM (on-demand) |
| UC10 | `uc10-supply/` | UC10_SUPPLY_DISRUPTIONS, GDELT_SUPPLY_EVENTS | DAILY_GEN_UC10_SUPPLY, LOAD_GDELT_EVENTS | GDELT (hourly) |
| UC11 | `uc11-nis2/` | LOGIN_HISTORY (Snowflake native) | — | — (uses ACCOUNT_USAGE) |
| UC12 | `uc12-csire/` | KPI_DAILY, DAILY_PROFILES, PP_MASTER | DAILY_GEN_* (CSIRE schema) | PSE (for market KPIs) |
| UC13 | `uc13-finops/` | WAREHOUSE_METERING_HISTORY (native) | — | — (uses ACCOUNT_USAGE) |

### By Data Source

| Source | Type | Frequency | UCs Affected | Procedure |
|--------|------|-----------|--------------|-----------|
| **NBP** | FX rates | Daily 10:00 | UC4 | `UC4_REFRESH_NBP_RATES` |
| **PSE** | Energy prices (RCE, KSE) | Daily 08:00 | UC7, UC12 | `UC7_REFRESH_PSE_MARKET` |
| **ENTSO-E** | Day-ahead prices | Daily 13:30 | UC7 | `LOAD_ENTSOE_DA_PRICES` |
| **Open-Meteo** | Wind/weather | Daily 06:30 | UC7 | `UC7_REFRESH_OPENMETEO_WEATHER` |
| **ECB** | EUR/PLN rates | Daily 17:00 | UC4 | `LOAD_ECB_FX_RATES` |
| **Yahoo Finance** | Brent, WTI, Gas, Stock | Hourly | UC2, UC6 | `LOAD_COMMODITY_SPOT_PRICES`, `LOAD_ORLEN_STOCK_PRICE` |
| **e-petrol.pl** | Wholesale fuel prices | Daily 10:00 | UC2 | `LOAD_ORLEN_WHOLESALE_PRICES` |
| **EIA** | US petroleum supply/demand | Monthly 1st | UC1 | `LOAD_EIA_PETROLEUM` |
| **NPD/Sodir** | Norway field production | Monthly 3rd | UC6 | `LOAD_NPD_PRODUCTION` |
| **GDELT** | Geopolitical events | Hourly | UC10 | `LOAD_GDELT_EVENTS` |
| **OSM Overpass** | EV stations, POIs | On-demand | UC9 | `FETCH_EV_ALL` |
| **GUGiK** | Road network, BDot10k | On-demand | UC9, Explorer | `LOAD_ALL_VOIVODESHIPS` |
| **SAP CDC** | FAGLFLEXA, VBRP, ACDOCA_FX, COEP | Synthetic (daily) | UC2-UC5 | `CDC_SIMULATE_*` |

### By Component Type

| Component | Location | Count |
|-----------|----------|-------|
| Streamlit apps | `07-streamlit/` | 16 |
| Semantic views | `01-schemas/semantic-views.sql` | 16 |
| Scheduled tasks | `04-tasks/` | 54 |
| Stored procedures | `03-procedures/` | 40+ |
| Base tables | `02-tables/` | 80+ |
| Dynamic tables | `02-tables/dynamic-tables.sql` | 4 |
| External Access Integrations | `00-setup/05-external-access.sql` | 12 |
| ML models | `05-ml-models/` | 2 |
| Cortex Search | `06-cortex-search/` | 1 (97 docs) |
| SPCS container | `uc7-spcs-accelerator/` | 1 |
| Internal Marketplace | `internal_marketplace/` | 2 SQL files |
| PowerPoint decks | `docs/decks/` | 2 |

---

## Task Resume Order (after initial seed)

Resume in this order to avoid dependency issues:

```sql
-- Phase 1: Live API refreshes (independent, no predecessors)
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.UC4_NBP_DAILY_REFRESH RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.PSE_MARKET_DAILY_REFRESH RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.ENTSOE_DAILY_REFRESH RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.OPENMETEO_DAILY_REFRESH RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.TASK_ECB_FX_DAILY RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.TASK_COMMODITY_SPOT_HOURLY RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.TASK_ORLEN_WHOLESALE_DAILY RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.TASK_ORLEN_STOCK_DAILY RESUME;

-- Phase 2: Daily data generation (populates UC tables)
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_UC3_REVENUE RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_UC4_FX RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_UC2_WHOLESALE RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_UC7_SENSOR RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_UC7_WEATHER RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_UC7_MARKET RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_UC10_SUPPLY RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.DAILY_DATA_CSIRE_KPI RESUME;

-- Phase 3: ML + analytics (needs data from Phase 2)
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.UC7_ANOMALY_DETECTION_HOURLY RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.UC7_ANOMALY_RETRAIN_WEEKLY RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.WEEKLY_CALIBRATION_CHECK RESUME;

-- Phase 4: CSIRE simulator (optional — generates smart meter data)
ALTER TASK ORLEN_ENGLISH_DEMO.CSIRE.DAILY_DATA_GEN_ROOT RESUME;
```

---

## Verification Checklist

After deployment, verify each layer:

- [ ] `SHOW DATABASES LIKE 'ORLEN%'` → 8 databases
- [ ] `SHOW TASKS IN DATABASE ORLEN_ENGLISH_DEMO` → 54 tasks (suspended OK)
- [ ] `SHOW STREAMLITS IN DATABASE ORLEN_ENGLISH_DEMO` → 13+ apps
- [ ] `SELECT COUNT(*) FROM ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE` → 97 docs
- [ ] `CALL ORLEN_ENGLISH_DEMO.RFP.UC4_REFRESH_NBP_RATES(CURRENT_DATE(), CURRENT_DATE())` → "Loaded X rates"
- [ ] `CALL ORLEN_ENGLISH_DEMO.RFP.UC7_REFRESH_PSE_MARKET(1)` → "Loaded X rows"
- [ ] Open Landing app → all 13 UC tiles visible
- [ ] Open UC0 Agent → ask "What is ORLEN revenue?" → gets answer from KB

---

## Known Specifics / Gotchas

1. **ENTSO-E rate limits:** Max 400 requests/day. The daily task uses 1 request. Don't call manually >10x.
2. **e-petrol.pl scraping:** HTML table parsing — may break if they redesign. Check `LOAD_ORLEN_WHOLESALE_PRICES` if data stops.
3. **PSE API:** Occasionally returns 503 during maintenance (weekends). Task retries next day.
4. **Yahoo Finance:** Unofficial API — no SLA. If commodities stop loading, check query1.finance.yahoo.com status.
5. **GDELT:** Large JSON responses. Hourly task was suspended (rate limits). Resume cautiously.
6. **BDot10k download:** Takes 30-60 min and uses ~50 GB temp stage space. Clean up after with `REMOVE @ORLEN_ENGLISH_DEMO.DROGI.UPLOAD/`.
7. **ML models:** Need >50 hours of sensor data before training. Run UC7 sensor task for 3+ days first.
8. **Dynamic tables:** Need source tables populated before they can compute. If showing 0 rows, check upstream.
9. **UC11 (NIS2):** Reads from `SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY` — needs ACCOUNTADMIN or IMPORTED PRIVILEGES on SNOWFLAKE db.
10. **UC13 (FinOps):** Same — needs ACCOUNT_USAGE access for warehouse metering data.
