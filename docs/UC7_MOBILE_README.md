# UC7 Mobile — Wind Farm Monitoring (SPCS + Accelerometer)

Mobile-optimized Streamlit-in-Snowflake app for the **Kobylnica wind farm** (54.22°N, 16.83°E) — 18 × Vestas V90-2.0 MW turbinees, 36 MW total capacity. Part of the **ORLEN Hub** platform (UC7 variant optimized for mobile).

**Stakeholder:** Tomasz Staszak — VP Energy, Orlen Energy (balancing cost reduction).

## Tabs

| # | Tab | Description |
|---|-----|-------------|
| 1 | **Operacje w czasie rzeczywistym** | Live farm power curve (last 30 min), turbinee status pie chart, per-turbinee power bar chart, wind-speed vs power scatter, and active alarm table. |
| 2 | **Monitoring stanu** | Drive-train condition matrix (vibration, bearing temps, gearbox oil, generator, oil particle count) with warn/critical thresholds. Time-series trends for DE bearing vibration and temperatures, oil particle bar chart, rotor RPM vs blade pitch scatter. |
| 3 | **Pogoda i wpływ** | Hub-height (100 m) wind speed forecast with gust overlay, estimated power factor, temperature/humidity forecast, wind rose (actual vs forecast), and 48 h estimated farm production. |
| 4 | **Forecast ML** | Short-term power forecast (24/48/72 h) via **Cortex ML FORECAST** with confidence intervals, plus a 10-day daily energy outlook using NWP weather ensemble spricerios. |
| 5 | **Rynek energii (PSE/TGE)** | PSE day-ahead and TGE spot prices, system load vs wind generation, hourly balancing cost exposure, and a PSE price heatmap (hour × date). |

## Date Sources

All tables reside in **UC7_MOBILE.APP** (cloned from `ORLEN_ENGLISH_DEMO.RFP`):

| Table | Content |
|-------|---------|
| `UC7_WIND_SENSOR` | Historical SCADA readings per turbinee (wind speed, power, status). |
| `UC7_WEATHER_FORECAST` | Open-Meteo/IMGW weather date — hub-height wind, temperature, humidity, gust, direction, power factor. Split into historical and forecast rows. |
| `UC7_MARKET` | PSE/TGE energy market prices, system load, wind generation, balancing costs. |
| `UC7_REALTIME_SENSOR` | Live sensor feed — vibration (DE/NDE/gearbox), bearing temps, oil analysis, rotor RPM, blade pitch, alarm codes. Populated by Snowflake Task `UC7_REALTIME_INJECTION`. |
| `UC7_FARM_HOURLY` | Hourly aggregated farm power (view created on the fly for Cortex ML FORECAST input). |

## SPCS Accelerometer Pipeline

Mobile phone accelerometer date is routed via a **Snowpark Container Services** (SPCS) endpoint for vibration analysis. The SPCS service ingests raw accelerometer readings from field technicians' phones, normalizes them, and writes vibration signatures into the real-time sensor pipeline for cross-referencing with SCADA vibration date.

## Deployment

```
Datebase/Schema : UC7_MOBILE.APP
Stage           : @UC7_MOBILE.APP.APP_STAGE/uc7_wind_farm/
Streamlit object: UC7_MOBILE.APP.UC7_WIND_FARM
Warehouse       : ORLEN_DEV
```

Deploy with Snowflake CLI:

```bash
snow stage put streamlit_app.py @UC7_MOBILE.APP.APP_STAGE/uc7_wind_farm/ --overwrite --connection SFSEEUROPE_ME_DEMO_603
snow stage put environment.yml  @UC7_MOBILE.APP.APP_STAGE/uc7_wind_farm/ --overwrite --connection SFSEEUROPE_ME_DEMO_603
snow stage put utils/           @UC7_MOBILE.APP.APP_STAGE/uc7_wind_farm/utils/ --overwrite --connection SFSEEUROPE_ME_DEMO_603
```

Infrastructure setup is in `setup.sql`.

## Dependencies

See `environment.yml` — Streamlit 1.35, Snowpark, Snowflake ML Python, Plotly 5.22, Pandas, NumPy.
