# ORLEN Data Platform — Complete Deployment Package

## Overview

Full-stack data platform for GK ORLEN (PKN ORLEN S.A.) built on Snowflake.
13 use cases spanning refining, trading, retail, upstream, energy, and corporate finance.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│  EXTERNAL SOURCES (Live APIs)                                        │
│  NBP (FX) | PSE (energy) | ENTSO-E (prices) | Open-Meteo (weather) │
│  EIA (petroleum) | ECB (FX) | GDELT (events) | Yahoo (commodities)  │
└────────────────────────────┬────────────────────────────────────────┘
                             │ External Access Integrations
┌────────────────────────────▼────────────────────────────────────────┐
│  ORLEN_ENGLISH_DEMO (Main)                                                   │
│  ├── SAP_LANDING: CDC simulator (FAGLFLEXA, VBRP, ACDOCA_FX, COEP) │
│  ├── RFP: 36 tables (UC1-UC13 data + live prices + KB)             │
│  ├── CSIRE: Energy market regulation (smart meter, KPIs)            │
│  └── Other: DROGI, EV, APP, DEV (geospatial + EV planning)         │
├─────────────────────────────────────────────────────────────────────┤
│  DOMAIN DATABASES (5)                                                │
│  ORLEN_ENGLISH_CORPORATE | ORLEN_ENGLISH_REFINING | ORLEN_ENGLISH_RETAIL                    │
│  ORLEN_ENGLISH_TRADING | ORLEN_ENGLISH_UPSTREAM                                      │
├─────────────────────────────────────────────────────────────────────┤
│  ORLEN_ENGLISH_GOVERNANCE: Tags, policies, DQ metrics                        │
│  ORLEN_ENGLISH_MARKETPLACE: Data products catalog + Iceberg export           │
└─────────────────────────────────────────────────────────────────────┘
```

## Use Cases

| UC | Domain | Description | Data Source |
|----|--------|-------------|-------------|
| UC0 | Cross-domain | ORLEN Analyst (Agent AI — routes to UC1-UC13) | All artifacts |
| UC1 | Trading | IEA MODS oil supply/demand report | Synthetic + EIA |
| UC2 | Trading | Wholesale fuel sales (SAP VBRP) | SAP CDC + e-petrol |
| UC3 | Corporate | Revenue consolidation (IFRS 15, multi-entity) | SAP FAGLFLEXA |
| UC4 | Corporate | FX differences (real NBP rates) | SAP ACDOCA_FX + NBP |
| UC5 | Corporate | Operating costs (multi-ERP consolidation) | SAP COEP |
| UC6 | Upstream | E&P field production (Norway NPD/Sodir) | NPD + synthetic |
| UC7 | Energy | Wind farm operations (ML anomaly detection) | Sensor + PSE + ENTSO-E + weather |
| UC8 | Retail | Station network architecture (HLD) | Reference architecture |
| UC9 | Retail | EV charging station site planning | Geoportal + OSM |
| UC10 | Supply Chain | Disruption monitoring + resilience | GDELT + synthetic |
| UC11 | Cybersecurity | NIS2 compliance monitoring | Synthetic |
| UC12 | Energy | CSIRE smart meter data exchange | Synthetic (PSE response) |
| UC13 | FinOps | Snowflake cost intelligence | Account usage views |

## Prerequisites

- Snowflake account (Enterprise edition recommended for masking/RLS)
- Warehouse: ORLEN_DEV (X-SMALL sufficient for demo)
- API keys: EIA (free), ENTSO-E (free). All other APIs are public/no-auth.

## Deployment

```bash
# 1. Create databases + warehouses + roles
snow sql -f 00-setup/01-databases.sql
snow sql -f 00-setup/05-external-access.sql

# 2. Create tables
snow sql -f 02-tables/rfp-tables.sql
snow sql -f 02-tables/sap-landing.sql
snow sql -f 02-tables/csire-tables.sql
snow sql -f 02-tables/domain-tables.sql

# 3. Create procedures
snow sql -f 03-procedures/data-generators/daily-generators.sql
snow sql -f 03-procedures/api-loaders/api-loaders.sql
snow sql -f 03-procedures/cdc-simulators/cdc-simulators.sql
snow sql -f 03-procedures/uc7-ml/uc7-ml-procedures.sql
snow sql -f 03-procedures/csire/csire-procedures.sql

# 4. Create tasks (all start SUSPENDED)
snow sql -f 04-tasks/rfp-task-dag.sql
snow sql -f 04-tasks/csire-tasks.sql
snow sql -f 04-tasks/sap-cdc-tasks.sql

# 5. Seed data
snow sql -f 09-seed-data/initial-seed.sql

# 6. Create ML models (after seed data)
snow sql -f 05-ml-models/uc7-anomaly-detection.sql

# 7. Create Cortex Search
snow sql -f 06-cortex-search/search-service.sql

# 8. Deploy Streamlit apps
# See 07-streamlit/download-apps.sh for GET commands
# Then PUT each app to its stage

# 9. Resume tasks
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.PSE_MARKET_DAILY_REFRESH RESUME;
ALTER TASK ORLEN_ENGLISH_DEMO.RFP.OPENMETEO_DAILY_REFRESH RESUME;
-- (resume others as needed)
```

## Live Data Refresh Schedule

| Task | Schedule | Source |
|------|----------|--------|
| Commodity spots | Hourly | Yahoo Finance |
| PSE energy prices | Daily 08:00 | PSE API |
| ENTSO-E prices | Daily 13:30 | ENTSO-E |
| NBP FX rates | Daily 10:00 | NBP API |
| ECB FX rates | Daily 17:00 | ECB |
| Open-Meteo weather | Daily 06:30 | Open-Meteo |
| ORLEN wholesale | Daily 10:00 Mon-Fri | e-petrol.pl |
| ORLEN stock | Daily 17:30 Mon-Fri | Yahoo Finance |
| EIA petroleum | Monthly 1st | EIA |
| NPD production | Monthly 3rd | Sodir |
| GDELT events | Hourly | GDELT Project |
| UC7 sensors | Every minute | Synthetic |
| UC7 anomaly detection | Hourly | ML model |
| UC7 model retrain | Weekly Sunday 02:00 | ML retrain |
| UC data gen | Daily 06:00 | Synthetic |
| Calibration check | Weekly Monday 07:00 | Validation |

## Secrets Required

| Secret | Source | Registration |
|--------|--------|-------------|
| EIA_API_KEY | eia.gov | Free: https://www.eia.gov/opendata/register.php |
| ENTSOE_API_TOKEN | entsoe.eu | Free: https://transparency.entsoe.eu/ |

All other APIs (NBP, PSE, Open-Meteo, ECB, GDELT, Yahoo, Sodir, e-petrol) are public and require no authentication.

## File Structure

```
orlen/
├── 00-setup/          # Databases, warehouses, roles, EAIs, secrets
├── 01-schemas/        # Schema definitions
├── 02-tables/         # All table DDLs (RFP, SAP, CSIRE, domains)
├── 03-procedures/     # Grouped: generators, loaders, CDC, ML, CSIRE
├── 04-tasks/          # Full task DAG definitions
├── 05-ml-models/      # Anomaly detection + fit views
├── 06-cortex-search/  # KB search service + documents
├── 07-streamlit/      # 13+ Streamlit app code
├── 08-governance/     # Tags, masking, RLS, DMFs
├── 09-seed-data/      # Initial data population
├── 10-native-app/     # App package definition
├── kb/                # Knowledge base documents
└── docs/              # Architecture, demo flows
```
