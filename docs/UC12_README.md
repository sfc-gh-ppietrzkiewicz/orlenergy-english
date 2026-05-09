# UC12 — CSIRE Monitor

**Centralny System Informacji Rynku Energii** — monitoring zgodności procesów wymiany danych energetycznych.

Streamlit-in-Snowflake dashboard tracking CSIRE process compliance for OSD operators (ENEA, TAURON, PGE) — KPI quality metrics, SWI message timeliness, billing readings, daily profiles, and data request auditing.

---

## Overview

| Item | Value |
|---|---|
| App Object | `ORLEN_DEMO.RFP.UC12_CSIRE` |
| Stage | `@ORLEN_DEMO.RFP.RFP_STAGE/uc12_csire/` |
| Warehouse | `ORLEN_DEV` |
| Data Schema | `ORLEN_DEMO.CSIRE` |
| Framework | ORLEN Theme (`orlen_theme.py`) + Polish sidebar manual |
| Part of | [ORLEN Hub](https://app.snowflake.com/sfseeurope/me_demo_603/#/streamlit-apps/ORLEN_DEMO.RFP.LANDING) — 14 use cases (UC0–UC13) |

---

## Data Model

Six tables in `ORLEN_DEMO.CSIRE`:

| Table | Rows | Description |
|---|---|---|
| `KPI_DAILY` | 8,643 | Daily KPI values: COMPLETENESS, TIMELINESS, CORRECTNESS per OSD and process |
| `PP_MASTER` | 500 | Measurement point (PP) registry — OSD, region, contracted power, active status |
| `PROCESS_MESSAGES` | 3,000 | SWI messages between operators — process name, status, sender/receiver |
| `BILLING_READINGS` | 5,880 | Billing readings — CSIRE acceptance status and on-time delivery flag |
| `DAILY_PROFILES` | 43,260 | Daily load profiles — quality flags (VALID/ESTIMATED/INVALID) and timeliness |
| `DATA_REQUESTS` | 2,000 | Data sharing requests — type, response, timeliness |

**Total: ~63,000 rows** (mock data simulating OIRE processes).

---

## Tabs (7)

| # | Tab | Description |
|---|-----|-------------|
| 1 | **Dashboard** | Main KPI overview — metric row, trend line, OSD bar, SWI pie, billing/profile quality, PP by region, data requests (8 charts) |
| 2 | **KPI Kompletność** | Completeness KPIs (Wkp) — process/period selectors, summary metrics, trend chart, process 6.1 eligibility detail |
| 3 | **KPI Terminowość** | Timeliness KPIs (Wtp) — process/period selectors, summary metrics, trend chart, deadline analysis (on-time vs late stacked bar) |
| 4 | **KPI Poprawność** | Accuracy KPIs (Wp) — process/period selectors, summary metrics, trend chart, validation pie, CSIRE profile status bar |
| 5 | **Rejestr PP** | Meter point registry — summary metrics (smart/conventional/eligible), full PP listing with column config, meter type legend |
| 6 | **Monitor Komunikatów** | Message monitor — WTE/validation filters, summary metrics, volume by SWI code, WTE status by code, recent messages table, CSIRE actors reference |
| 7 | **Raporty** | Monthly KPI report, data request report (process 7.2), CSV download, regulatory footer |

Each section includes a Polish `info_tip()` explaining how to interpret the visualization.

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│  Streamlit-in-Snowflake (UC12_CSIRE)                     │
│                                                          │
│  streamlit_app.py                                        │
│  ├── 22 @st.cache_data loaders (ttl 60–300 s)           │
│  ├── st.form("filters") — OSD, process, date range       │
│  ├── 7 st.tabs (Dashboard, KPI×3, PP, Monitor, Raporty) │
│  ├── 15+ Plotly charts (line, bar, pie, stacked)         │
│  ├── sidebar_manual() — 5 Polish help sections           │
│  └── info_tip() — inline hints per chart                 │
│                                                          │
│  utils/                                                  │
│  ├── orlen_theme.py — shared CSS, section(), metric_row()│
│  └── orlen_logo.py  — base64 ORLEN logo                 │
├──────────────────────────────────────────────────────────┤
│  ORLEN_DEMO.CSIRE  (6 tables, ~63k rows)                │
│  Warehouse: ORLEN_DEV                                    │
└──────────────────────────────────────────────────────────┘
```

---

## Performance

- All queries use `@st.cache_data` with tiered TTL (60–300 s) — avoids re-querying Snowflake on widget interaction
- Sidebar filters batched via `st.form("filters")` — single rerun on submit
- Filter values converted to `tuple(sorted(...))` for stable cache hashing
- SQL-side aggregation (GROUP BY) — only aggregated rows returned to Streamlit

---

## Deployment

### Prerequisites

- Snowflake account with `ORLEN_DEMO` database and `CSIRE` schema populated
- Stage `@ORLEN_DEMO.RFP.RFP_STAGE` exists
- Warehouse `ORLEN_DEV` available

### Deploy

```bash
# 1. Upload files to stage
snow sql -c SFSEEUROPE_ME_DEMO_603 -q "
  PUT 'file://streamlit_app.py'      @ORLEN_DEMO.RFP.RFP_STAGE/uc12_csire/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://environment.yml'       @ORLEN_DEMO.RFP.RFP_STAGE/uc12_csire/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://utils/__init__.py'     @ORLEN_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://utils/orlen_theme.py'  @ORLEN_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
  PUT 'file://utils/orlen_logo.py'   @ORLEN_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
"

# 2. Create Streamlit object
snow sql -c SFSEEUROPE_ME_DEMO_603 -q "
  CREATE OR REPLACE STREAMLIT ORLEN_DEMO.RFP.UC12_CSIRE
    ROOT_LOCATION = '@ORLEN_DEMO.RFP.RFP_STAGE/uc12_csire'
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

**CSIRE** (Centralny System Informacji Rynku Energii) is Poland's central energy market information system operated by OIRE (Operator Informacji Rynku Energii). It facilitates data exchange between:

- **OSD** (Operatorzy Systemów Dystrybucyjnych) — distribution system operators: ENEA, TAURON, PGE
- **Sprzedawcy Energii (SE)** — energy retailers
- **URE** (Urząd Regulacji Energetyki) — regulatory authority

Key processes monitored:
- **6.1** — Measurement data exchange (profiles, readings)
- **6.2** — Billing and settlement data
- **7.2** — Data sharing / access requests

---

## License

Internal — ORLEN Group / Snowflake SE demo.
