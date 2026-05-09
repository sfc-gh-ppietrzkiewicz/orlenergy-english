# Changelog

## v1.0.0 — 2026-04-12

Initial release of UC7 Mobile — Wind Farm Monitoring dashboard.

- 5-tab Streamlit-in-Snowflake app: real-time operations, condition monitoring, weather impact, ML forecast, energy market (PSE/TGE).
- 18-turbine Kobylnica farm (36 MW) with live SCADA sensor feed via Snowflake Tasks.
- Cortex ML FORECAST integration for short-term power prediction (24/48/72 h).
- SPCS accelerometer pipeline for mobile vibration analysis.
- ORLEN-branded theme with sidebar task control (resume/suspend data injection).
