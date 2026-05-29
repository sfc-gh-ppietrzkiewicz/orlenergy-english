# Geospatial Data Population Guide

All geo data is populated via APIs and procedures — no manual file downloads needed.

## Prerequisites

Ensure these External Access Integrations are active:
```sql
-- Required for geo data population
ALTER EXTERNAL ACCESS INTEGRATION ORLEN_ENGLISH_DEMO_OSM_EAI SET ENABLED = TRUE;
ALTER EXTERNAL ACCESS INTEGRATION ORLEN_ENGLISH_DEMO_GEOPORTAL_EAI SET ENABLED = TRUE;
```

---

## 1. EV Charging Stations (~2,600 stations from OpenStreetMap)

**Source:** OpenStreetMap Overpass API  
**Procedure:** `ORLEN_ENGLISH_DEMO.DEV.FETCH_EV_ALL()`  
**EAI:** `ORLEN_ENGLISH_DEMO_OSM_EAI`

```sql
-- Downloads all EV charging stations in Poland from OSM Overpass API
-- Takes ~2-3 minutes, populates ORLEN_ENGLISH_DEMO.EV.EV_CHARGING_STATIONS
CALL ORLEN_ENGLISH_DEMO.DEV.FETCH_EV_ALL();
```

**What it does:**
- Queries Overpass API for `amenity=charging_station` in Poland bbox
- Parses JSON response (operator, capacity, power output, connectors)
- Inserts into EV_CHARGING_STATIONS table

---

## 2. ORLEN Station Network (~3,100 stations from OpenStreetMap)

**Source:** OpenStreetMap Overpass API  
**Procedure:** `ORLEN_ENGLISH_DEMO.DEV.FETCH_EV_CHARGING_DATA()` (also fetches Orlen branded stations)  
**EAI:** `ORLEN_ENGLISH_DEMO_OSM_EAI`

```sql
CALL ORLEN_ENGLISH_DEMO.DEV.FETCH_EV_CHARGING_DATA();
```

---

## 3. Road Network BDot10k (~7.6 GB, 16 voivodeships)

**Source:** GUGiK Geoportal (opendata.geoportal.gov.pl)  
**Procedure:** `ORLEN_ENGLISH_DEMO.DROGI.LOAD_ALL_VOIVODESHIPS()`  
**EAI:** `ORLEN_ENGLISH_DEMO_GEOPORTAL_EAI`  
**Time:** ~30-60 minutes (downloads + parses GeoPackage files)

```sql
-- Downloads BDot10k road data for all 16 Polish voivodeships
-- Each voivodeship is ~300-800 MB, loaded into separate table
CALL ORLEN_ENGLISH_DEMO.DROGI.LOAD_ALL_VOIVODESHIPS();
```

**Individual voivodeship (if needed):**
```sql
CALL ORLEN_ENGLISH_DEMO.DROGI.LOAD_VOIVODESHIP_GEODATA('zachodniopomorskie');
```

**Voivodeships loaded:** mazowieckie, malopolskie, wielkopolskie, podkarpackie, lubelskie, warminsko_mazurskie, pomorskie, kujawsko_pomorskie, podlaskie, dolnoslaskie, slaskie, zachodniopomorskie, lodzkie, swietokrzyskie, lubuskie, opolskie

---

## 4. EV Site Scoring (H3 hexagonal grid)

**Source:** Computed from EV stations + road traffic + substations + zoning  
**Prerequisite:** EV stations (step 1) + road traffic (step 5) must be loaded first

```sql
-- H3 grid generation (resolution 8, ~2,154 hexagons for Zachodniopomorskie)
-- This is computed by the EV Site Finder app procedures, not downloaded
-- The scoring combines: demand (traffic), grid (substations), competition, zoning

-- Substations come from OSM:
CALL ORLEN_ENGLISH_DEMO.DEV.FETCH_EV_ALL();  -- includes substations

-- H3 scoring is computed by the Streamlit app's backend queries
-- The tables H3_GRID, H3_SCORED, SCORE_* are pre-computed results
```

---

## 5. Road Traffic (GPR — General Traffic Measurement)

**Source:** GDDKiA GPR 2020/21 (pre-loaded, ~322K segments)  
**Note:** This data was loaded from a CSV/Excel published by GDDKiA. 
The raw file is on the DROGI.UPLOAD stage.

```sql
-- If table is empty, reload from stage:
COPY INTO ORLEN_ENGLISH_DEMO.RUCH_DROGOWY.DANE_RUCH_DROGOWY
FROM @ORLEN_ENGLISH_DEMO.DROGI.UPLOAD/ruch_drogowy/
FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1);
```

---

## 6. Natural Objects (Forests, Waters, Conservation areas)

**Source:** GUGiK BDot10k GeoPackage layers  
**Loaded alongside:** Step 3 (LOAD_ALL_VOIVODESHIPS extracts natural object layers too)

```sql
-- Already populated by LOAD_ALL_VOIVODESHIPS
-- If missing, re-run for one voivodeship:
CALL ORLEN_ENGLISH_DEMO.DROGI.LOAD_VOIVODESHIP_GEODATA('zachodniopomorskie');
```

---

## 7. Airspace Zones (TRA, MRT, CTR, TSA)

**Source:** Polish CAA (ULC) airspace definitions  
**Note:** Small static dataset (~500 rows total), loaded from stage

```sql
-- Pre-loaded. If empty, load from backup stage:
COPY INTO ORLEN_ENGLISH_DEMO.AIRSPACE.AIRSPACE_TRA FROM @ORLEN_ENGLISH_DEMO.DROGI.UPLOAD/airspace/;
```

---

## Population Order

Run in this order to satisfy dependencies:

```sql
-- 1. EV stations (no dependencies)
CALL ORLEN_ENGLISH_DEMO.DEV.FETCH_EV_ALL();

-- 2. Road network (no dependencies, but takes longest)
CALL ORLEN_ENGLISH_DEMO.DROGI.LOAD_ALL_VOIVODESHIPS();

-- 3. Everything else is computed from 1+2 by the Streamlit apps
```

---

## Cortex Code Skill Reference

For modifications to the BDot10k Explorer app or geo data loading:
- **Skill:** `bdot10k-app-versioning` — deploy/update the Explorer app
- **Skill:** `gugik-geoportal` — Polish GUGiK API reference (ULDK, WMS, GeoPackage)

These skills are installed at `~/.cortex/skills/` and `~/.snowflake/cortex/skills/`.
