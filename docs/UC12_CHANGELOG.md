# Changelog

All notable changes to UC12 — CSIRE Monitor.

## [1.1.0] — 2026-04-12

### Added
- Expanded from single dashboard to 7 tabs matching source CSIRE multi-page app
- 12 new cached data loaders (22 total, tiered TTL 60–300 s)
- KPI Completeness, Punctuality, Correctness tabs with process/period selectors and trend charts
- Rejestr PP with full meter point listing and column config
- Message Monitor with WTE/validation filters and SWI code breakdown
- Raporty tab with monthly KPI report, data request report (7.2), and CSV download

## [1.0.0] — 2026-04-12

### Added
- Initial build — 10 cached SQL loaders, 8 Plotly charts, sidebar form filters
- ORLEN theme integration (`orlen_theme.py`, `orlen_logo.py`)
- Polish sidebar manual (5 sections: Cel, Metryki, Wykresy, Filtry, Decyzje)
- Inline `info_tip()` hints after every chart section
- Performance: `@st.cache_data(ttl=300)`, `st.form()`, tuple cache keys, SQL-side aggregation
- Data source expander with table metadata
- Deployed to `ORLEN_ENGLISH_DEMO.RFP.UC12_CSIRE` via `@RFP_STAGE/uc12_csire/`
- Integrated into ORLEN Hub Landing page as UC12 tile
