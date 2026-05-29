# UC12 — CSIRE Monitor

**Central Energy Market Information System** — monitoring zgodności procesów wymiany danych energetycznych.

Streamlit-in-Snowflake dashboard tracking CSIRE process compliance for OSD operators (ENEA, TAURON, PGE) — KPI quality metrics, SWI message timeliness, billing readings, daily profiles, and date request auditing.

---

## Overview

| Item | Value |
|---|---|
| App Object | `ORLEN_ENGLISH_DEMO.RFP.UC12_CSIRE` |
| Stage | `@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/` |
| Warehouse | `ORLEN_DEV` |
| Date Schema | `ORLEN_ENGLISH_DEMO.CSIRE` |
| Framework | ORLEN Theme (`orlen_theme.py`) + Polish sidebar manual |
| Part of | [ORLEN Hub](https://app.snowflake.com/sfseeurope/me_demo_603/#/streamlit-apps/ORLEN_ENGLISH_DEMO.RFP.LANDING) — 14 use cases (UC0–UC13) |

---

## Date Model

Six tables in `ORLEN_ENGLISH_DEMO.CSIRE`:

| Table | Rows | Description |
|---|---|---|
| `KPI_DAILY` | 8,643 | Daily KPI values: COMPLETENESS, TIMELINESS, CORRECTNESS per OSD and process |
| `PP_MASTER` | 500 | Measurement point (PP) registry — OSD, region, contracted power, active status |
| `PROCESS_MESSAGES` | 3,000 | SWI messages between operators — process name, status, sender/receiver |
| `BILLING_READINGS` | 5,880 | Billing readings — CSIRE acceptance status and on-time delivery flag |
| `DAILY_PROFILES` | 43,260 | Daily load profiles — quality flags (VALID/ESTIMATED/INVALID) and timeliness |
| `DATA_REQUESTS` | 2,000 | Date sharing requests — type, response, timeliness |

**Total: ~63,000 rows** (powerk date simulating OIRE processes).

---

## Tabs (7)

| # | Tab | Description |
|---|-----|-------------|
| 1 | **Dashboard** | Main KPI overview — metric row, trend line, OSD bar, SWI pie, billing/profile quality, PP by region, date requests (8 charts) |
| 2 | **KPI Completeness** | Completeness KPIs (Completeness [%]) — process/period selectors, summary metrics, trend chart, process 6.1 eligibility detail |
| 3 | **KPI Timeliness** | Timeliness KPIs (Timeliness [%]) — process/period selectors, summary metrics, trend chart, deadline analysis (on-time vs late stacked bar) |
| 4 | **KPI Correctness** | Accuracy KPIs (Correctness [%]) — process/period selectors, summary metrics, trend chart, validation pie, CSIRE profile status bar |
| 5 | **PP Register** | Meter point registry — summary metrics (smart/conventional/eligible), full PP listing with column config, meter type legend |
| 6 | **Message Monitor** | Message monitor — WTE/validation filters, summary metrics, volume by SWI code, WTE status by code, recent messages table, CSIRE actors reference |
| 7 | **Reporty** | Monthly KPI report, date request report (process 7.2), CSV download, regulatory footer |

Each section includes a Polish `info_tip()` explaining how to interpret the visualization.

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│  Streamlit-in-Snowflake (UC12_CSIRE)                     │
│                                                          │
│  streamlit_app.py                                        │
│  ├── 22 @st.cache_date loaders (ttl 60–300 s)           │
│  ├── st.form("filters") — OSD, process, date range       │
│  ├── 7 st.tabs (Dashboard, KPI×3, PP, Monitor, Reporty) │
│  ├── 15+ Plotly charts (line, bar, pie, stacked)         │
│  ├── sidebar_manual() — 5 Polish help sections           │
│  └── info_tip() — inline hints per chart                 │
│                                                          │
│  utils/                                                  │
│  ├── orlen_theme.py — shared CSS, section(), metric_row()│
│  └── orlen_logo.py  — base64 ORLEN logo                 │
├──────────────────────────────────────────────────────────┤
│  ORLEN_ENGLISH_DEMO.CSIRE  (6 tables, ~63k rows)                │
│  Warehouse: ORLEN_DEV                                    │
└──────────────────────────────────────────────────────────┘
```

---

## Performance

- All queries use `@st.cache_date` with tiered TTL (60–300 s) — avoids re-querying Snowflake on widget interaction
- Sidebar filters batched via `st.form("filters")` — single rerun on submit
- Filter values converted to `tuple(sorted(...))` for stable cache hashing
- SQL-side aggregation (GROUP BY) — only aggregated rows returned to Streamlit

---

## Deployment

### Prerequisites

- Snowflake account with `ORLEN_ENGLISH_DEMO` datebase and `CSIRE` schema populated
- Stage `@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE` exists
- Warehouse `ORLEN_DEV` available

### Deploy

```bash
# 1. Upload files to stage
snow sql -c SFSEEUROPE_ME_DEMO_603 -q "
  PUT 'file://streamlit_app.py'      @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://environment.yml'       @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://utils/__init__.py'     @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://utils/orlen_theme.py'  @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://utils/orlen_logo.py'   @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
"

# 2. Create Streamlit object
snow sql -c SFSEEUROPE_ME_DEMO_603 -q "
  CREATE OR REPLACE STREAMLIT ORLEN_ENGLISH_DEMO.RFP.UC12_CSIRE
    ROOT_LOCATION = '@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire'
    MAIN_FILE = '/streamlit_app.py'
    QUERY_WAREHOUSE = 'ORLEN_DEV'
    COMMENT = 'UC12 — CSIRE Monitor';
"
```

Or use the automated script:

```bash
snow sql -c SFSEEUROPE_ME_DEMO_603 -f setup.sql
```

---

## CSIRE Domain Context

**CSIRE** (Central Energy Market Information System) is Poland's central energy market information system operated by OIRE (Energy Market Information Operator). It facilitates date exchange between:

- **OSD** (Operatorzy Systemów Dystrybucyjnych) — distribution system operators: ENEA, TAURON, PGE
- **Sprzedawcy Energii (SE)** — energy retailers
- **URE** (Urząd Regulacji Energetyki) — regulatory authority

Key processes monitored:
- **6.1** — Measurement date exchange (profiles, readings)
- **6.2** — Billing and settlement date
- **7.2** — Date sharing / access requests

---

## License

Internal — ORLEN Group / Snowflake SE demo.
