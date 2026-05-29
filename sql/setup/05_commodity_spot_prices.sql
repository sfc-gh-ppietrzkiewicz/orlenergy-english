-- ══════════════════════════════════════════════════════════════
-- ORLEN Data Platform — Commodity Spot Prices (hourly refresh)
-- Account: SFSEEUROPE-ME_DEMO_603 | Schema: ORLEN_ENGLISH_DEMO.RFP
--
-- Loads: Brent Crude, WTI Crude, Natural Gas, Jet Fuel
-- Source: Yahoo Finance API (v8 chart endpoint)
-- Task: TASK_COMMODITY_SPOT_HOURLY (every hour, Europe/Warsaw)
-- ══════════════════════════════════════════════════════════════

USE DATABASE ORLEN_ENGLISH_DEMO;
USE SCHEMA RFP;
USE WAREHOUSE ORLEN_DEV;
USE ROLE ACCOUNTADMIN;

-- Table
CREATE TABLE IF NOT EXISTS ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_PRICES (
    PRICE_DATE   DATE,
    COMMODITY    VARCHAR NOT NULL,
    COMMODITY_LABEL VARCHAR,
    PRICE_USD    FLOAT,
    PRICE_PLN    FLOAT,
    CHANGE_PCT   FLOAT,
    UNIT         VARCHAR,
    SOURCE       VARCHAR,
    LOADED_AT    TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Procedure
CREATE OR REPLACE PROCEDURE ORLEN_ENGLISH_DEMO.RFP.LOAD_COMMODITY_SPOT_PRICES()
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('snowflake-snowpark-python','requests')
HANDLER = 'run'
EXTERNAL_ACCESS_INTEGRATIONS = (ORLEN_ENGLISH_DEMO_LIVEDATA_EAI)
COMMENT='Load commodity spot prices (Brent, WTI, Natural Gas, Jet Fuel) from Yahoo Finance. Hourly refresh.'
EXECUTE AS OWNER
AS $$
import requests
from datetime import datetime

TICKERS = {
    "BZ=F": {"label": "Brent Crude", "unit": "USD/bbl"},
    "CL=F": {"label": "WTI Crude", "unit": "USD/bbl"},
    "NG=F": {"label": "Natural Gas", "unit": "USD/MMBtu"},
    "HO=F": {"label": "Jet Fuel", "unit": "USD/gal"},
}

def run(session):
    try:
        nbp_row = session.sql(
            "SELECT MID_RATE FROM ORLEN_ENGLISH_DEMO.RFP.NBP_FX_RATES "
            "WHERE CURRENCY='USD' ORDER BY RATE_DATE DESC LIMIT 1"
        ).collect()
        usd_pln = float(nbp_row[0]["MID_RATE"]) if nbp_row else 4.0
    except Exception:
        usd_pln = 4.0

    rows = []
    headers = {"User-Agent": "Snowflake-ETL/1.0"}

    for ticker, meta in TICKERS.items():
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=2d&interval=1d"
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            result = data.get("chart", {}).get("result", [])
            if not result:
                continue
            quote = result[0].get("indicators", {}).get("quote", [{}])[0]
            timestamps = result[0].get("timestamp", [])
            closes = quote.get("close", [])
            if not closes or closes[-1] is None:
                continue
            price_usd = round(closes[-1], 2)
            price_pln = round(price_usd * usd_pln, 2)
            prev_close = closes[-2] if len(closes) >= 2 and closes[-2] is not None else None
            change_pct = round((price_usd - prev_close) / prev_close * 100, 2) if prev_close else None
            trade_date = datetime.utcfromtimestamp(timestamps[-1]).strftime("%Y-%m-%d") if timestamps else datetime.utcnow().strftime("%Y-%m-%d")
            rows.append((trade_date, ticker.replace("=F", ""), meta["label"],
                         price_usd, price_pln, change_pct, meta["unit"], "YAHOO_FINANCE"))
        except Exception:
            continue

    if not rows:
        return "No commodity data fetched"

    from snowflake.snowpark import Row
    from snowflake.snowpark.types import StructType, StructField, StringType, FloatType
    schema = StructType([
        StructField("PRICE_DATE", StringType()), StructField("COMMODITY", StringType()),
        StructField("COMMODITY_LABEL", StringType()), StructField("PRICE_USD", FloatType()),
        StructField("PRICE_PLN", FloatType()), StructField("CHANGE_PCT", FloatType()),
        StructField("UNIT", StringType()), StructField("SOURCE", StringType()),
    ])
    df = session.create_dataframe([Row(*r) for r in rows], schema=schema)
    df.write.mode("overwrite").save_as_table("ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_STAGING")

    result = session.sql("""
        MERGE INTO ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_PRICES tgt
        USING ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_STAGING src
        ON tgt.COMMODITY = src.COMMODITY AND tgt.PRICE_DATE = src.PRICE_DATE::DATE
        WHEN MATCHED THEN UPDATE SET
            COMMODITY_LABEL = src.COMMODITY_LABEL, PRICE_USD = src.PRICE_USD,
            PRICE_PLN = src.PRICE_PLN, CHANGE_PCT = src.CHANGE_PCT,
            UNIT = src.UNIT, SOURCE = src.SOURCE, LOADED_AT = CURRENT_TIMESTAMP()
        WHEN NOT MATCHED THEN INSERT (
            PRICE_DATE, COMMODITY, COMMODITY_LABEL, PRICE_USD, PRICE_PLN,
            CHANGE_PCT, UNIT, SOURCE
        ) VALUES (
            src.PRICE_DATE::DATE, src.COMMODITY, src.COMMODITY_LABEL,
            src.PRICE_USD, src.PRICE_PLN, src.CHANGE_PCT, src.UNIT, src.SOURCE
        )
    """).collect()
    session.sql("DROP TABLE IF EXISTS ORLEN_ENGLISH_DEMO.RFP.COMMODITY_SPOT_STAGING").collect()

    inserted = result[0]["number of rows inserted"] if result else 0
    updated = result[0]["number of rows updated"] if result else 0
    summary = ", ".join([f"{r[2]}: {r[3]} {r[6]}" for r in rows])
    return f"Commodities: {len(rows)} loaded ({inserted} new, {updated} updated). {summary}"
$$;

-- Hourly task
CREATE TASK IF NOT EXISTS ORLEN_ENGLISH_DEMO.RFP.TASK_COMMODITY_SPOT_HOURLY
  WAREHOUSE = ORLEN_DEV
  SCHEDULE = 'USING CRON 0 * * * * Europe/Warsaw'
  COMMENT = 'Hourly commodity spot prices refresh (Brent, WTI, Natural Gas, Jet Fuel) from Yahoo Finance'
AS
  CALL ORLEN_ENGLISH_DEMO.RFP.LOAD_COMMODITY_SPOT_PRICES();

ALTER TASK ORLEN_ENGLISH_DEMO.RFP.TASK_COMMODITY_SPOT_HOURLY RESUME;

-- IATA Fuel Monitor article for Cortex Search knowledge base
INSERT INTO ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE (DOC_ID, TITLE, CATEGORY, SOURCE_URL, UC_TAGS, CONTENT_TEXT)
SELECT 'IATA_FUEL_MONITOR',
       'IATA Jet Fuel Price Monitor — Platts Global Index',
       'energy_market',
       'https://www.iata.org/en/publications/economics/fuel-monitor/',
       'UC2,UC10',
       'IATA Jet Fuel Price Monitor — Analiza cen paliwa lotniczego. '
       'Monitor Cen Paliwa Lotniczego IATA dostarcza najnowsze dane cenowe od S&P Global Platts. '
       'Indeks i dane cenowe pokazuja srednie ceny placone w rafinerii za paliwo lotnicze za raportowany tydzien. '
       'Metodologia: Platts Jet Fuel Price Index oparty na codziennych ocenach cen spot w regionalnych centrach, '
       'wazonych popytem na paliwo lotnicze. Wartosc 200 = podwojenie ceny od roku 2000. '
       'Terminologia: $/bbl (dolary/barylka), cts/gal (centy/galon), $/mt (dolary/tona metryczna). '
       'Zrodlo: S&P Global Energy Platts na licencji IATA.'
WHERE NOT EXISTS (SELECT 1 FROM ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE WHERE DOC_ID = 'IATA_FUEL_MONITOR');
