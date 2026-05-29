# UC11 — NIS2 Compliance Command Centre

Streamlit-in-Snowflake application for monitoring ORLEN Group compliance with
**NIS2 Directive (EU) 2022/2555** — the EU-wide cybersecurity regulation for
essential and important entities.

ORLEN is classified as an **Essential Entity** under **Annex I — Energy**,
supervised by CERT Polska with penalties up to €10 M or 2 % of global turnover.

## Tabs

| Tab | Purpose |
|-----|---------|
| **Command Centre** | Art. 21 posture score (0-10), unprotected tables, MFA coverage, governance policies, schema coverage heat-map |
| **72-Hour Drill** | 5-step CSIRT incident simulation: ACCESS_HISTORY, LOGIN_HISTORY, POLICY_REFERENCES, Time Travel recovery, Cortex AI CSIRT draft |
| **Coverage Audit** | Data protection policy inventory, unprotected objects, masking/row-access gap analysis |
| **Resilience** | Business continuity & disaster recovery readiness, Time Travel verification, failover status |

## Data Sources

All data comes from Snowflake system views — no external connections required:

- `SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY`
- `SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY`
- `SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES`
- `ORLEN_ENGLISH_DEMO.INFORMATION_SCHEMA.TABLES`
- `ORLEN_ENGLISH_DEMO.CSIRE.*` (energy market context)
- Cortex AI (`SNOWFLAKE.CORTEX.COMPLETE`) for CSIRT narrative generation

## Deployment

```
Stage  : @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc11_nis2/
Object : ORLEN_ENGLISH_DEMO.RFP.UC11_NIS2
Warehouse: ORLEN_DEV
```

```sql
PUT 'file:///path/to/streamlit_app.py' @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc11_nis2/
    OVERWRITE=TRUE AUTO_COMPRESS=FALSE;
PUT 'file:///path/to/utils/orlen_theme.py' @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc11_nis2/utils/
    OVERWRITE=TRUE AUTO_COMPRESS=FALSE;

CREATE OR REPLACE STREAMLIT ORLEN_ENGLISH_DEMO.RFP.UC11_NIS2
    ROOT_LOCATION  = '@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc11_nis2'
    MAIN_FILE      = '/streamlit_app.py'
    QUERY_WAREHOUSE = 'ORLEN_DEV';
```

## Project Structure

```
.
├── streamlit_app.py        # Main application (741 lines, 4 tabs)
├── environment.yml         # SiS Anaconda dependencies
├── utils/
│   ├── __init__.py
│   ├── orlen_theme.py      # Shared ORLEN theme (sidebar_manual, info_tip, metric_row)
│   └── orlen_logo.py       # Base64-encoded ORLEN logo
├── README.md
├── CHANGELOG.md
└── .gitignore
```

## Part of ORLEN Hub

This app is UC11 in the ORLEN Data Platform — a suite of 15 Streamlit dashboards
(UC0–UC13 + Landing) covering refinery operations, wholesale trading, revenue,
FX treasury, cost control, upstream E&P, wind energy, retail, EV planning,
supply chain, NIS2 compliance, CSIRE energy market, and FinOps.
