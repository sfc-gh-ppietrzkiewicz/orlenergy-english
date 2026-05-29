-- ORLEN_ENGLISH_DEMO.RFP Tables
-- Auto-extracted DDL


-- CALIBRATION_CHECK_LOG

"create or replace TABLE CALIBRATION_CHECK_LOG (
	CHECK_TS TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Znacznik czasu kontroli kalibracji (Calibration check timestamp)',
	UC VARCHAR(16777216) COMMENT 'Przypadek uzycia UC1-UC13 (Use case identifier)',
	METRIC VARCHAR(16777216) COMMENT 'Name metryki kalibracyjnej (Calibration metric name)',
	ACTUAL_VALUE FLOAT COMMENT 'Wartosc rzeczywista metryki (Actual metric value)',
	EXPECTED_LOW FLOAT COMMENT 'Dolna granica oczekiwanego zakresu (Expected range lower bound)',
	EXPECTED_HIGH FLOAT COMMENT 'Gorna granica oczekiwanego zakresu (Expected range upper bound)',
	STATUS VARCHAR(16777216) COMMENT 'Status kontroli: PASS, FAIL, WARNING (Check status)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='PLATFORM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='PLATFORM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC0')
;"


-- COLUMN_CLASSIFICATIONS

"create or replace TABLE COLUMN_CLASSIFICATIONS (
	TABLE_NAME VARCHAR(16777216) COMMENT 'Pelna nazwa tabeli (Fully qualified table name)',
	COLUMN_NAME VARCHAR(16777216) COMMENT 'Name kolumny (Column name)',
	EXISTING_COMMENT VARCHAR(16777216) COMMENT 'Istniejacy komentarz kolumny przed klasyfikacja (Existing column comment before classification)',
	AI_CATEGORY VARCHAR(16777216) COMMENT 'Kategoria klasyfikacji AI: PII/Sensitive/Public (AI classification category)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='PLATFORM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='PLATFORM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC0')
COMMENT='Resulti klasyfikacji kolumn (PII/Sensitive) z Snowflake Date Classification dla tabel ORLEN_ENGLISH_DEMO.'
;"


-- COMMODITY_SPOT_PRICES

"create or replace TABLE COMMODITY_SPOT_PRICES (
	PRICE_DATE DATE,
	COMMODITY VARCHAR(16777216) NOT NULL,
	COMMODITY_LABEL VARCHAR(16777216),
	PRICE_USD FLOAT,
	PRICE_PLN FLOAT,
	CHANGE_PCT FLOAT,
	UNIT VARCHAR(16777216),
	SOURCE VARCHAR(16777216),
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP()
)COMMENT='[LIVE] Commodity spot prices relevant to ORLEN: Brent crude, WTI, Natural Gas (Henry Hub). Source: Yahoo Finance API. Refreshed hourly.'
;"


-- CSIRE_ALERT_LOG

"create or replace TABLE CSIRE_ALERT_LOG (
	LOG_ID NUMBER(38,0) NOT NULL autoincrement start 1 increment 1 noorder COMMENT 'Identyfikator wpisu logu alertu (Alert log entry ID)',
	ALERT_TIME TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas wygenerowania alertu CSIRE (CSIRE alert timestamp)',
	KPI_TYPE VARCHAR(100) COMMENT 'Type KPI: COMPLETENESS, TIMELINESS, CORRECTNESS (KPI type)',
	THRESHOLD_PCT FLOAT COMMENT 'Prog procentowy KPI wyzwalajacy alert (KPI threshold percentage)',
	TRIGGERED_VALUE FLOAT COMMENT 'Wartosc KPI ktora wyzwolila alert (KPI value that triggered alert)',
	BREACH_DAYS NUMBER(38,0) COMMENT 'Count dni naruszenia progu (Number of days threshold breached)',
	CREATED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas utworzenia rekordu (Record creation timestamp)',
	primary key (LOG_ID)
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC12')
;"


-- ECB_FX_RATES

"create or replace TABLE ECB_FX_RATES (
	RATE_DATE DATE NOT NULL COMMENT 'Date rateu walutowego ECB (ECB exchange rate date)',
	CURRENCY VARCHAR(3) NOT NULL COMMENT 'Code waluty ISO 4217: EUR, USD, GBP, CZK (ISO currency code)',
	PLN_RATE FLOAT NOT NULL COMMENT 'Rate ECB przeliczony na PLN (ECB rate converted to PLN)',
	SOURCE VARCHAR(10) DEFAULT 'ECB' COMMENT 'Identyfikator źródła danych: ECB (date source identifier)',
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Znacznik czasu załadowania rekordu (ETL load timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC4')
COMMENT='[LIVE] ECB daily exchange rates vs PLN. Source: date-api.ecb.euoil.eu SDMX. Updated daily.'
;"


-- ENTSOE_DA_PRICES

"create or replace TABLE ENTSOE_DA_PRICES (
	PRICE_DATE DATE NOT NULL COMMENT 'Date doby handlowej Day-Ahead (delivery date)',
	HOUR_UTC NUMBER(38,0) NOT NULL COMMENT 'Godzina dostawy w strefie UTC, 0–23 (delivery hour UTC)',
	HOUR_LOCAL NUMBER(38,0) COMMENT 'Godzina dostawy w czasie lokalnym CET/CEST, 0–23 (delivery hour local)',
	PRICE_EUR_MWH FLOAT COMMENT 'Price Day-Ahead w EUR/MWh z platformy ENTSO-E (DA price in EUR per MWh)',
	PRICE_PLN_MWH FLOAT COMMENT 'Price Day-Ahead przeliczona na PLN/MWh wg rateu EUR/PLN (DA price in PLN per MWh)',
	EUR_PLN_RATE FLOAT COMMENT 'Rate EUR/PLN użyty do przeliczenia prices (EUR/PLN exchange rate applied)',
	DATA_SOURCE VARCHAR(16777216) DEFAULT 'ENTSOE_API' COMMENT 'Data source: ENTSOE_API lub MOCK (date source identifier)',
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Znacznik czasu załadowania rekordu do Snowflake (ingestion timestamp)',
	constraint PK_ENTSOE unique (PRICE_DATE, HOUR_UTC)
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC7')
COMMENT='[LIVE - PENDING TOKEN] ENTSO-E day-ahead electricity prices for Poland (10YPL-AREA-----S). EUR/MWh converted to PLN via NBP rates. Source: transparency.entsoe.eu. Refreshed daily 13:30 Warsaw via LOAD_ENTSOE_DA_PRICES(). Token pending — contact ENTSO-E support.'
;"


-- GDELT_SUPPLY_EVENTS

"create or replace TABLE GDELT_SUPPLY_EVENTS (
	EVENT_DATE DATE COMMENT 'Date zdarzenia geopolitycznego (geopolitical event date)',
	HEADLINE VARCHAR(500) COMMENT 'Nagłówek/opis zdarzenia z GDELT (GDELT event headline)',
	AFFECTED_REGION VARCHAR(100) COMMENT 'Region dotknięty zdarzeniem: Middle East, Baltic, etc. (affected geographic region)',
	COMMODITY VARCHAR(50) COMMENT 'Raw material objęty zdarzeniem: Crude Oil, LNG, etc. (affected commodity)',
	SEVERITY VARCHAR(10) COMMENT 'Poziom zagrożenia: CRITICAL, HIGH, MEDIUM, LOW (threat severity)',
	TONE_SCORE FLOAT COMMENT 'Result tonalności GDELT: ujemny = negatywny sentyment (GDELT tone score)',
	SOURCE_DOMAIN VARCHAR(200) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'Domena źródłowa artykułu (source article domain)',
	SOURCE_URL VARCHAR(1000) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'URL artykułu źródłowego (source article URL)',
	SOURCE_COUNTRY VARCHAR(100) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY') COMMENT 'Country publikacji źródła (source country of publication)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC10')
COMMENT='[LIVE] Geopolitical supply chain events from GDELT. Source: api.gdeltproject.org.'
;"


-- NBP_FX_RATES

"create or replace TABLE NBP_FX_RATES (
	RATE_DATE DATE NOT NULL COMMENT 'Date rateu walutowego z tabeli NBP (FX rate date)',
	CURRENCY VARCHAR(16777216) NOT NULL COMMENT 'Code waluty ISO 4217, np. EUR, USD, GBP (ISO currency code)',
	MID_RATE FLOAT NOT NULL COMMENT 'Rate średni NBP dataj waluty w PLN (mid exchange rate PLN)',
	TABLE_NO VARCHAR(16777216) COMMENT 'Numer tabeli rateowej NBP, np. 072/A/NBP/2025 (NBP table number)',
	FETCHED_AT TIMESTAMP_NTZ(9) NOT NULL DEFAULT CURRENT_TIMESTAMP() COMMENT 'Znacznik czasu pobrania danych z API NBP (API fetch timestamp)',
	constraint PK_NBP_FX_RATES primary key (RATE_DATE, CURRENCY)
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC4')
;"


-- NPD_PRODUCTION

"create or replace TABLE NPD_PRODUCTION (
	REPORT_MONTH DATE,
	FIELD_NAME VARCHAR(9) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='NAME'),
	COUNTRY VARCHAR(6) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY'),
	OIL_GROSS_MILL_SM3 FLOAT,
	GAS_GROSS_BILL_SM3 FLOAT,
	NGL_GROSS_MILL_SM3 FLOAT,
	COND_GROSS_MILL_SM3 FLOAT,
	OIL_NET_MILL_SM3 FLOAT,
	GAS_NET_BILL_SM3 FLOAT,
	WATER_MILL_SM3 FLOAT,
	YEAR NUMBER(4,0),
	MONTH NUMBER(2,0),
	SOURCE VARCHAR(9),
	LOADED_AT TIMESTAMP_LTZ(9)
);"


-- NPD_STAGING

"create or replace TABLE NPD_STAGING (
	REPORT_MONTH VARCHAR(134217728),
	FIELD_NAME VARCHAR(134217728),
	COUNTRY VARCHAR(134217728) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY'),
	OIL_NET_MILL_SM3 FLOAT,
	GAS_NET_BILL_SM3 FLOAT,
	NGL_GROSS_MILL_SM3 FLOAT,
	COND_GROSS_MILL_SM3 FLOAT,
	OIL_GROSS_MILL_SM3 FLOAT,
	WATER_MILL_SM3 FLOAT,
	YEAR NUMBER(38,0),
	MONTH NUMBER(38,0),
	SOURCE VARCHAR(134217728)
);"


-- ORLEN_CALIBRATION_REF

"create or replace TABLE ORLEN_CALIBRATION_REF (
	YEAR NUMBER(38,0),
	QUARTER VARCHAR(4),
	METRIC_NAME VARCHAR(200),
	VALUE_PLN_MLN FLOAT,
	VALUE_USD_MLN FLOAT,
	SEGMENT VARCHAR(50),
	ENTITY VARCHAR(200),
	SOURCE VARCHAR(200),
	NOTES VARCHAR(2000)
)COMMENT='ORLEN Group financial and operational reference date. Source: official Data finansowo-operacyjne 4Q25 report + public IR date.'
;"


-- ORLEN_STOCK_PRICE

"create or replace TABLE ORLEN_STOCK_PRICE (
	TRADE_DATE DATE NOT NULL COMMENT 'Trading day',
	CLOSE_PLN FLOAT NOT NULL COMMENT 'Closing price [PLN]',
	OPEN_PLN FLOAT COMMENT 'Opening price [PLN]',
	HIGH_PLN FLOAT COMMENT 'Day high [PLN]',
	LOW_PLN FLOAT COMMENT 'Day low [PLN]',
	VOLUME NUMBER(38,0) COMMENT 'Trading volume (shares)',
	MARKET_CAP_BN_PLN FLOAT COMMENT 'Approximate market cap [billion PLN]',
	CHANGE_PCT FLOAT COMMENT 'Day-over-day change [%]',
	SOURCE VARCHAR(50) DEFAULT 'YAHOO_FINANCE' COMMENT 'Date source',
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'ETL load timestamp'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC0')
COMMENT='[LIVE] ORLEN SA (PKN.WA) daily stock price from Yahoo Finance API. Ticker: PKN.WA (Warsaw Stock Exchange). ~1.16B shares outstanding.'
;"


-- PSE_MARKET_LIVE

"create or replace TABLE PSE_MARKET_LIVE (
	BUSINESS_DATE DATE NOT NULL COMMENT 'Date handlowa doby rynkowej (market business date)',
	TS TIMESTAMP_NTZ(9) NOT NULL COMMENT 'Znacznik czasu godziny handlowej CET (hourly timestamp, CET)',
	PSE_RCE_PLN_MWH FLOAT COMMENT 'Price rozliczeniowa RCE na Rynku Balanceującym w PLN/MWh (PSE balancing market settlement price)',
	SYSTEM_LOAD_MW FLOAT COMMENT 'Obciążenie Countryowego Systemu Elektroenergetycznego w MW (national grid load)',
	WIND_GENERATION_MW FLOAT COMMENT 'Generacja wiatrowa KSE w MW (wind power generation in national grid)',
	SOLAR_GENERATION_MW FLOAT COMMENT 'Generacja fotowoltaiczna KSE w MW (solar PV generation in national grid)',
	DATA_SOURCE VARCHAR(16777216) DEFAULT 'PSE_API' COMMENT 'Data source: PSE_API lub MOCK (date source identifier)',
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Znacznik czasu załadowania rekordu do Snowflake (ingestion timestamp)',
	constraint PK_PSE_MARKET unique (TS)
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='HOURLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC7')
COMMENT='[LIVE] Hourly PSE electricity market date: RCE prices (PLN/MWh), KSE system load, wind and solar generation. Source: api.reporty.pse.pl. Refreshed daily 08:00 Warsaw via UC7_REFRESH_PSE_MARKET(). Backfilled 90 days from 2026-01-14.'
;"


-- RFP_KNOWLEDGE_BASE

"create or replace TABLE RFP_KNOWLEDGE_BASE (
	DOC_ID VARCHAR(50) NOT NULL COMMENT 'Identyfikator dokumentu w bazie wiedzy (Knowledge base document ID)',
	TITLE VARCHAR(500) NOT NULL COMMENT 'Tytul dokumentu (Document title)',
	CATEGORY VARCHAR(100) NOT NULL COMMENT 'Kategoria dokumentu: strategy, regulation, market (Document category)',
	SOURCE_URL VARCHAR(1000) COMMENT 'URL zrodlowy dokumentu (Document source URL)',
	UC_TAGS VARCHAR(100) COMMENT 'Tagi UC powiazane z dokumentem (Related UC tags)',
	CONTENT_TEXT VARCHAR(16777216) NOT NULL COMMENT 'Pelna tresc dokumentu do wyszukiwania semantycznego (Full text for semantic search)',
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas zaladowania dokumentu do bazy (Document load timestamp)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='AI_KNOWLEDGE', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_KNOWLEDGE_BASE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='AI', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC0')
COMMENT='Knowledge base for ORLEN Cortex Search Service.'
;"


-- SUPPLY_CHAIN_ALERT_LOG

"create or replace TABLE SUPPLY_CHAIN_ALERT_LOG (
	ALERT_TS TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP(),
	EVENT_DATE DATE,
	DATA_SOURCE VARCHAR(50),
	HEADLINE VARCHAR(500),
	COMMODITY VARCHAR(50),
	AFFECTED_REGION VARCHAR(100),
	TONE_SCORE FLOAT
)COMMENT='Alert log for CRITICAL supply chain disruption events. Fed by ALERT_SUPPLY_CHAIN_CRITICAL.'
;"


-- SUPPLY_CHAIN_DISRUPTION_DT

"create or replace dynamic table SUPPLY_CHAIN_DISRUPTION_DT(
	DATA_SOURCE,
	EVENT_DATE,
	HEADLINE,
	AFFECTED_REGION,
	AFFECTED_ROUTE,
	COMMODITY,
	SEVERITY,
	SUPPLY_IMPACT_KBPD,
	DURATION_DAYS,
	STATUS,
	DESCRIPTION,
	TONE_SCORE,
	SOURCE_URL WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL')
) target_lag = '15 minutes' refresh_mode = AUTO initialize = ON_CREATE warehouse = ORLEN_DEV
 COMMENT='Unified supply chain disruption intelligence (DT). Auto-refreshes every 15 min. Sources: UC10 curated events + GDELT real-time news + EIA supply/demand.'
 as

-- Layer 1: Curated disruption events (UC10 enriched)
SELECT 
    'DISRUPTION_EVENT' AS DATA_SOURCE,
    d.EVENT_DATE,
    d.EVENT_NAME AS HEADLINE,
    d.AFFECTED_REGION,
    d.AFFECTED_ROUTE,
    d.COMMODITY,
    d.SEVERITY,
    d.SUPPLY_IMPACT_KBPD,
    d.DURATION_DAYS,
    d.STATUS,
    d.DESCRIPTION,
    NULL::FLOAT AS TONE_SCORE,
    NULL::VARCHAR AS SOURCE_URL
FROM ORLEN_ENGLISH_DEMO.RFP.UC10_SUPPLY_DISRUPTIONS d

UNION ALL

-- Layer 2: GDELT real-time geopolitical events
SELECT 
    'GDELT_NEWS' AS DATA_SOURCE,
    g.EVENT_DATE,
    g.HEADLINE,
    g.AFFECTED_REGION,
    NULL AS AFFECTED_ROUTE,
    g.COMMODITY,
    g.SEVERITY,
    NULL AS SUPPLY_IMPACT_KBPD,
    NULL AS DURATION_DAYS,
    NULL AS STATUS,
    g.SOURCE_DOMAIN || ' (' || COALESCE(g.SOURCE_COUNTRY, '?') || ')' AS DESCRIPTION,
    g.TONE_SCORE,
    g.SOURCE_URL
FROM ORLEN_ENGLISH_DEMO.RFP.GDELT_SUPPLY_EVENTS g

UNION ALL

-- Layer 3: EIA supply/demand for key Middle East producers
SELECT 
    'EIA_SUPPLY' AS DATA_SOURCE,
    m.REPORT_DATE AS EVENT_DATE,
    m.COUNTRY || ' — ' || m.PRODUCT_GROUP || ' supply/demand' AS HEADLINE,
    m.REGION AS AFFECTED_REGION,
    NULL AS AFFECTED_ROUTE,
    m.PRODUCT_GROUP AS COMMODITY,
    CASE 
        WHEN m.SUPPLY_KBPD IS NOT NULL AND m.DEMAND_KBPD IS NOT NULL 
             AND m.SUPPLY_KBPD < m.DEMAND_KBPD * 0.95 THEN 'HIGH'
        WHEN m.SUPPLY_KBPD IS NOT NULL AND m.DEMAND_KBPD IS NOT NULL 
             AND m.SUPPLY_KBPD < m.DEMAND_KBPD THEN 'MEDIUM'
        ELSE 'LOW'
    END AS SEVERITY,
    m.SUPPLY_KBPD AS SUPPLY_IMPACT_KBPD,
    NULL AS DURATION_DAYS,
    'DATA' AS STATUS,
    'Supply: ' || COALESCE(TO_VARCHAR(m.SUPPLY_KBPD), 'N/A') || ' kbpd | Demand: ' || COALESCE(TO_VARCHAR(m.DEMAND_KBPD), 'N/A') || ' kbpd | Stocks: ' || COALESCE(TO_VARCHAR(m.STOCKS_MBBLS), 'N/A') || ' Mbbls' AS DESCRIPTION,
    NULL::FLOAT AS TONE_SCORE,
    NULL::VARCHAR AS SOURCE_URL
FROM ORLEN_ENGLISH_DEMO.RFP.UC1_MODS m
WHERE m.REGION IN ('Middle East', 'OECD Europe', 'Non-OECD Europe')
  AND m.REPORT_DATE >= '2024-01-01';"


-- UC10_ALTERNATIVE_SUPPLIERS

"create or replace TABLE UC10_ALTERNATIVE_SUPPLIERS (
	COMMODITY VARCHAR(100) COMMENT 'Raw material: Crude Oil, Diesel, Naphtha itp. (Commodity type)',
	SUPPLIER_COUNTRY VARCHAR(100) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY') COMMENT 'Country dostawcy (Supplier country)',
	SUPPLIER_REGION VARCHAR(100) COMMENT 'Region dostawcy: Middle East, West Africa itp. (Supplier region)',
	SUPPLIER_ENTITY VARCHAR(200) COMMENT 'Name podmiotu dostawcy (Supplier entity name)',
	CAPACITY_KBPD FLOAT COMMENT 'Zdolnosc produkcyjna tys. barylek/day (Production capacity kbpd)',
	AVAILABLE_FOR_EXPORT_KBPD FLOAT COMMENT 'Dostepna ilosc na eksport tys. barylek/day (Available export kbpd)',
	COST_INDEX FLOAT COMMENT 'Indeks costowy wzgledem biezacego dostawcy, 1.0=baseline (Cost index vs current)',
	TRANSIT_DAYS_TO_POLAND NUMBER(38,0) COMMENT 'Czas tranzytu do Polski w dniach (Transit time to Poland in days)',
	CHOKEPOINT_FREE BOOLEAN COMMENT 'Czy trasa omija waskie gardla: Suez, Hormuz (Route avoids chokepoints)',
	CONTRACT_TYPE VARCHAR(50) COMMENT 'Type kontraktu: Spot, Term, Framework (Contract type)',
	QUALITY_GRADE VARCHAR(100) COMMENT 'Gatunek jakosciowy surowca (Commodity quality grade)',
	DIVERSIFICATION_PRIORITY VARCHAR(20) COMMENT 'Priorytet dywersyfikacji: HIGH, MEDIUM, LOW (Diversification priority)',
	NOTES VARCHAR(500) COMMENT 'Uwagi dodatkowe (Additional notes)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC10')
COMMENT='UC10 Supply Chain Resilience — alternative supplier options for ORLEN diversification'
;"


-- UC10_MARKETPLACE_CATALOG

"create or replace TABLE UC10_MARKETPLACE_CATALOG (
	PROVIDER_NAME VARCHAR(200) COMMENT 'Name dostawcy danych (Date provider name)',
	DATA_CATEGORY VARCHAR(100) COMMENT 'Kategoria danych: Shipping, Geopolitical, Commodity itp. (Date category)',
	DATASET_NAME VARCHAR(300) COMMENT 'Name zbioru danych (Dateset name)',
	DESCRIPTION VARCHAR(1000) COMMENT 'Description zbioru danych (Dateset description)',
	COMMODITIES_COVERED VARCHAR(500) COMMENT 'Pokrywane surowce (Commodities covered)',
	ON_SNOWFLAKE_MARKETPLACE BOOLEAN COMMENT 'Czy dostepne na Snowflake Marketplace (Available on Marketplace)',
	INTEGRATION_METHOD VARCHAR(100) COMMENT 'Metoda integracji: Date Share, API, File (Integration method)',
	USE_CASE_FOR_ORLEN VARCHAR(500) COMMENT 'Przypadek uzycia dla ORLEN (Use case for ORLEN)',
	PRIORITY VARCHAR(20) COMMENT 'Priorytet integracji: HIGH, MEDIUM, LOW (Integration priority)',
	MARKETPLACE_URL VARCHAR(500) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'URL listingu na Snowflake Marketplace (Marketplace listing URL)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC10')
COMMENT='UC10 Supply Chain Resilience — Snowflake Marketplace date providers for supply chain intelligence'
;"


-- UC10_SHIPPING_ROUTES

"create or replace TABLE UC10_SHIPPING_ROUTES (
	ROUTE_NAME VARCHAR(200) COMMENT 'Name sea routesj (Shipping route name)',
	ORIGIN_PORT VARCHAR(100) COMMENT 'Port zaladunku (Origin port)',
	ORIGIN_COUNTRY VARCHAR(100) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY') COMMENT 'Country zaladunku (Origin country)',
	ORIGIN_REGION VARCHAR(100) COMMENT 'Region zaladunku (Origin region)',
	DESTINATION_PORT VARCHAR(100) COMMENT 'Port rozladunku (Destination port)',
	DESTINATION_COUNTRY VARCHAR(100) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY') COMMENT 'Country rozladunku (Destination country)',
	COMMODITY VARCHAR(100) COMMENT 'Transportowany surowiec (Transported commodity)',
	TRANSIT_DAYS NUMBER(38,0) COMMENT 'Czas tranzytu w dniach (Transit time in days)',
	ANNUAL_VOLUME_KBPD FLOAT COMMENT 'Annual volume tys. barylek/day (Annual volume kbpd)',
	RISK_LEVEL VARCHAR(20) COMMENT 'Poziom ryzyka: LOW, MEDIUM, HIGH, CRITICAL (Risk level)',
	CHOKEPOINT VARCHAR(100) COMMENT 'Waskie gardlo na trasie: Suez Canal, Strait of Hormuz itp. (Chokepoint)',
	IS_ALTERNATIVE BOOLEAN COMMENT 'Czy trasa alternatywna (Is alternative route)',
	NOTES VARCHAR(500) COMMENT 'Uwagi dodatkowe (Additional notes)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC10')
COMMENT='UC10 Supply Chain Resilience — shipping routes with risk assessment'
;"


-- UC10_SUPPLY_DISRUPTIONS

"create or replace TABLE UC10_SUPPLY_DISRUPTIONS (
	EVENT_DATE DATE COMMENT 'Date zdarzenia zakłóceniowego w łańcuchu dostaw (supply disruption event date)',
	EVENT_NAME VARCHAR(200) COMMENT 'Name zdarzenia zakloceniowego (Disruption event name)',
	AFFECTED_REGION VARCHAR(100) COMMENT 'Dotkniety region geopolityczny (Affected region)',
	AFFECTED_ROUTE VARCHAR(200) COMMENT 'Dotknieta trasa transportowa (Affected shipping route)',
	COMMODITY VARCHAR(100) COMMENT 'Dotkniety surowiec (Affected commodity)',
	SEVERITY VARCHAR(20) COMMENT 'Poziom zagrozenia: LOW/MEDIUM/HIGH/CRITICAL',
	SUPPLY_IMPACT_KBPD FLOAT COMMENT 'Correctness [%]lyw na podaz w tys. barylek daynie (kbpd)',
	DURATION_DAYS NUMBER(38,0) COMMENT 'Czas trwania zaklocenia w dniach (Disruption duration in days)',
	STATUS VARCHAR(30) COMMENT 'Status zdarzenia: ACTIVE, RESOLVED, MONITORING (Event status)',
	DESCRIPTION VARCHAR(1000) COMMENT 'Description zdarzenia zakloceniowego (Disruption event description)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_SUPPLY_CHAIN', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC10')
COMMENT='UC10 Supply Chain Resilience — disruption events affecting ORLEN supply routes'
;"


-- UC1_MODS

"create or replace TABLE UC1_MODS cluster by (REPORT_DATE, PRODUCT_GROUP)(
	REPORT_DATE DATE COMMENT 'Report date IEA MODS (miesięczna). Report date (monthly grain). [temporal_dimension]',
	COUNTRY VARCHAR(100) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY') COMMENT 'Country producent/konsument ropy i paliw (ISO standard). Country name. [geographical_dimension]',
	REGION VARCHAR(50) COMMENT 'IEA Geographic Region: Europe, North America, Asia Pacific, etc. IEA geographic region. [geographical_dimension]',
	PRODUCT_GROUP VARCHAR(50) COMMENT 'Product group of liquid fuels: Crude Oil, Gasoline, Diesel, Jet Fuel, LPG, Naphtha. Petroleum product group. [classification_attribute]',
	SUPPLY_KBPD FLOAT COMMENT 'Supply productu [tys. baryłek/dobę]. Petroleum product supply in thousands of barrels per day (kbpd). [operational_metric, financial_metric]',
	DEMAND_KBPD FLOAT COMMENT 'Demand na product [tys. baryłek/dobę]. Petroleum product demand in thousands of barrels per day (kbpd). [operational_metric]',
	NET_IMPORTS_KBPD FLOAT COMMENT 'Import balance netto [tys. baryłek/dobę] = import - eksport. Net imports (positive=net importer, negative=net exporter). [operational_metric]',
	STOCKS_MBBLS FLOAT COMMENT 'Inventories ropy/paliw [mln baryłek]. Petroleum stocks in millions of barrels. [operational_metric]',
	DAYS_FORWARD_COVER FLOAT COMMENT 'Pokrycie zapasami w dniach [dni]. OECD strategic reserve compliance metric: 90-day minimum required. [operational_metric, oecd_compliance]'
) WITH ROW ACCESS POLICY ORLEN_ENGLISH_DEMO.RFP.RLS_TRADING_DOMAIN ON (REPORT_DATE)
 WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_PETROLEUM_MARKET', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='MONTHLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC1')
COMMENT='UC1 – MODS Report (Monthly Oil Date Service) | IEA global petroleum supply and demand by country, region, and product group. Source: IEA MODS flat files (monthly). Stakeholder: Marek Sitarski, VP Downstream. [financial_metric, energy_analytics, oecd_compliance]'
;"


-- UC2_WHOLESALE_BACKUP

"create or replace TABLE UC2_WHOLESALE_BACKUP cluster by (REPORT_DATE, PRODUCT_CODE)(
	REPORT_DATE DATE COMMENT 'Sales date (dayna). Daily sales date. [temporal_dimension]',
	PRODUCT_CODE VARCHAR(20) COMMENT 'Product code fuelwego (np. ON, PB95, JET). Fuel product code. [technical_identifier]',
	PRODUCT_NAME VARCHAR(100) COMMENT 'Product name fuelwego (Diesel, Petrol 95, Jet Fuel, LPG, HFO, Bitumen). Fuel product name. [classification_attribute]',
	CUSTOMER_SEGMENT VARCHAR(50) COMMENT 'Customer segment: Wholesale Direct, Retail, Industrial, Aviation, Marine, Domestic. Customer segment. [classification_attribute]',
	VOLUME_ACTUAL_T FLOAT COMMENT 'Rzeczywisty sales volume [tony metryczne]. Actual sales volume in metric tonnes. [operational_metric, financial_metric]',
	VOLUME_PLAN_OPS_T FLOAT COMMENT 'Operacyjny plan salesy [tony metryczne]. Operational plan volume in metric tonnes. [operational_metric]',
	VOLUME_PLAN_FIN_T FLOAT COMMENT 'Finansowy plan salesy [tony metryczne]. Financial plan volume in metric tonnes. [financial_metric]',
	PRICE_PLN_T FLOAT COMMENT 'Price salesy netto [PLN/tona]. Net sales price in PLN per metric tonne. [financial_metric]',
	MARGIN_PLN_T FLOAT COMMENT 'Margin jednostkowa [PLN/tona]. Unit margin in PLN per metric tonne. [financial_metric]',
	REVENUE_PLN FLOAT COMMENT 'Revenue ze salesy [PLN]. Total revenue = VOLUME_ACTUAL_T * PRICE_PLN_T. [financial_metric]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC2')
COMMENT='UC2 – Backup kopia tabeli hurtowej. [SYNTHETIC] Models ORLEN Paliwa SA (downstream fuel distribution subsidiary) daily wholesale fuel sales, 2019-2025. Grain: daily × product × channel. [financial_metric, sales_analytics, plan_vs_actual]'
;"


-- UC2_WHOLESALE_DT

"create or replace dynamic table UC2_WHOLESALE_DT(
	REPORT_DATE COMMENT 'Date reportowania (dayna) / Daily report date',
	PRODUCT_CODE COMMENT 'Product code fuelwego / Fuel product code',
	PRODUCT_NAME COMMENT 'Product name / Product name',
	CUSTOMER_SEGMENT COMMENT 'Customer segment / Customer segment',
	VOLUME_ACTUAL_T COMMENT 'Volume rzeczywisty [tony] / Actual volume [tonnes]',
	VOLUME_PLAN_OPS_T COMMENT 'Operational plan [tony] / Operational plan [tonnes]',
	VOLUME_PLAN_FIN_T COMMENT 'Financial plan [tony] / Financial plan [tonnes]',
	PRICE_PLN_T COMMENT 'Price netto [PLN/tona] / Net price [PLN/tonne]',
	MARGIN_PLN_T COMMENT 'Margin jednostkowa [PLN/tona] / Unit margin [PLN/tonne]',
	REVENUE_PLN COMMENT 'Revenue netto [PLN] / Net revenue [PLN]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC2')
 target_lag = '1 hour' refresh_mode = AUTO initialize = ON_CREATE warehouse = ORLEN_DEV
 COMMENT='UC2 – DT wholesale. The plan is based on GREATEST(actual, baseline Jan-26) with noise of ±10%. Jet fuel crisis curve from March 2026 (-42% of volume).'
 as
WITH actual_date AS (
    SELECT
        v.FKDAT,
        m.PRODUCT_CODE,
        m.PRODUCT_NAME,
        m.CUSTOMER_SEGMENT,
        SUM(v.FKIMG) AS VOL_ACTUAL,
        SUM(v.NETWR) AS NET_ACTUAL,
        SUM(v.WAVWR) AS WAV_ACTUAL
    FROM ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_VBRP v
    JOIN ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC2_MAPPING m
        ON v.MATNR = m.MATNR AND v.VTWEG = m.VTWEG
    WHERE v.CDC_OPERATION != 'D'
    GROUP BY v.FKDAT, m.PRODUCT_CODE, m.PRODUCT_NAME, m.CUSTOMER_SEGMENT
)
SELECT
    a.FKDAT                                                     AS REPORT_DATE,
    a.PRODUCT_CODE,
    a.PRODUCT_NAME,
    a.CUSTOMER_SEGMENT,
    ROUND(a.VOL_ACTUAL, 2)                                     AS VOLUME_ACTUAL_T,
    -- Operational plan: based on the LARGER of the values ​​(actual vs baseline)
    -- W normalnych czasach: actual ≈ baseline → plan ≈ actual*factor (standardowe)
    -- W kryzysie: actual < baseline → plan = baseline*factor (plan nie spada z actual)
    -- Szum ±10% via HASH
    ROUND(GREATEST(a.VOL_ACTUAL, b.BASELINE_DAILY_VOL) * b.PLAN_OPS_FACTOR 
          * (1 + (MOD(ABS(HASH(a.FKDAT, a.PRODUCT_CODE, 'OPS')), 100) - 50) / 500.0), 2) 
                                                                AS VOLUME_PLAN_OPS_T,
    ROUND(GREATEST(a.VOL_ACTUAL, b.BASELINE_DAILY_VOL) * b.PLAN_FIN_FACTOR 
          * (1 + (MOD(ABS(HASH(a.FKDAT, a.PRODUCT_CODE, 'FIN')), 120) - 60) / 500.0), 2) 
                                                                AS VOLUME_PLAN_FIN_T,
    ROUND(CASE WHEN a.VOL_ACTUAL > 0 THEN a.NET_ACTUAL / a.VOL_ACTUAL ELSE 0 END, 2) 
                                                                AS PRICE_PLN_T,
    ROUND(CASE WHEN a.VOL_ACTUAL > 0 THEN (a.NET_ACTUAL - a.WAV_ACTUAL) / a.VOL_ACTUAL ELSE 0 END, 2) 
                                                                AS MARGIN_PLN_T,
    ROUND(a.NET_ACTUAL, 2)                                     AS REVENUE_PLN
FROM actual_date a
JOIN ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC2_PLAN_BASELINE b
    ON a.PRODUCT_CODE = b.PRODUCT_CODE AND a.CUSTOMER_SEGMENT = b.CUSTOMER_SEGMENT;"


-- UC2_WHOLESALE_PRICES

"create or replace TABLE UC2_WHOLESALE_PRICES (
	PRICE_DATE DATE NOT NULL COMMENT 'Price publication date',
	PRODUCT_CODE VARCHAR(50) NOT NULL COMMENT 'Product code: PB95, PB98, ON_EKODIESEL, ON_ARKTYCZNY2, EKOTERM_PLUS',
	PRODUCT_NAME VARCHAR(200) COMMENT 'Polish product name',
	PRICE_PLN_M3 FLOAT NOT NULL COMMENT 'Wholesale price [PLN/m3] ex-VAT',
	PRICE_PLN_L FLOAT COMMENT 'Wholesale price [PLN/litre] ex-VAT (price_m3 / 1000)',
	SOURCE VARCHAR(50) DEFAULT 'E_PETROL_PL' COMMENT 'Date source',
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'ETL load timestamp'
)COMMENT='[LIVE] ORLEN wholesale fuel prices (hurtowe prices paliw) scraped from e-petrol.pl. Updated daily. Products: Pb95, Pb98, ON Ekodiesel, ON Arktyczny 2, Ekoterm Plus.'
;"


-- UC3_REVENUE_DT

"create or replace dynamic table UC3_REVENUE_DT(
	PERIOD COMMENT 'Period reportowania (month) / Reporting period (monthly)',
	RBUKRS COMMENT 'Code spolki SAP / SAP Company Code',
	LEGAL_ENTITY COMMENT 'Name podmiotu prawnego / Legal entity name',
	IS_ELIMINATION COMMENT 'TRUE = eliminacja konsolidacyjna MSSF 10 / IFRS 10 IC elimination',
	SEGMENT COMMENT 'Segment biznesowy ORLEN / ORLEN business segment',
	SUBSEGMENT COMMENT 'Podsegment biznesowy / Business subsegment',
	OBLIGATION_TYPE COMMENT 'Type zobowiazania MSSF 15 / IFRS 15 obligation type',
	REVENUE_RECOGNIZED_PLN COMMENT 'Przychod ujety [PLN] / Revenue recognized [PLN]',
	CONTRACT_ASSET_PLN COMMENT 'Aktywa contractual [PLN] / Contract assets [PLN]',
	CONTRACT_LIABILITY_PLN COMMENT 'Zobowiazania contractual [PLN] / Contract liabilities [PLN]',
	DEFERRED_PLN COMMENT 'Przychod odroczony [PLN] / Deferred revenue [PLN]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_IFRS_REVENUE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='MONTHLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC3')
 target_lag = '1 hour' refresh_mode = AUTO initialize = ON_CREATE warehouse = ORLEN_DEV
 COMMENT='UC3 — Dynamic Table przychodow MSSF 15 / IFRS 15 dla GK ORLEN (konsolidacja grupowa). [SYNTHETIC] Models consolidated revenue for GK ORLEN Group with intercompany eliminations per IFRS 10+15. Lineage: SAP_LANDING.SAP_FAGLFLEXA → SAP_UC3_MAPPING → SAP_COMPANY_CODE_MAPPING → UC3_REVENUE_DT.'
 as
SELECT
    DATE_TRUNC('MONTH', f.BUDAT)::DATE          AS PERIOD,
    f.RBUKRS,
    c.LEGAL_ENTITY,
    (f.RBUKRS = 'IC00')                          AS IS_ELIMINATION,
    m.UC3_SEGMENT                                AS SEGMENT,
    m.UC3_SUBSEGMENT                             AS SUBSEGMENT,
    m.OBLIGATION_TYPE                            AS OBLIGATION_TYPE,

    ROUND(SUM(CASE WHEN m.REVENUE_FLAG  AND f.DRCRK = 'H' THEN f.DMBTR 
                   WHEN f.RBUKRS = 'IC00' AND m.REVENUE_FLAG THEN f.DMBTR
                   ELSE 0 END), 2)
        AS REVENUE_RECOGNIZED_PLN,

    ROUND(SUM(CASE WHEN m.ASSET_FLAG AND f.DRCRK = 'S' AND f.RBUKRS != 'IC00' THEN f.DMBTR ELSE 0 END), 2)
        AS CONTRACT_ASSET_PLN,

    ROUND(SUM(CASE WHEN m.LIABILITY_FLAG AND f.DRCRK = 'H' AND f.RBUKRS != 'IC00' THEN f.DMBTR ELSE 0 END), 2)
        AS CONTRACT_LIABILITY_PLN,

    ROUND(SUM(CASE WHEN m.DEFERRED_FLAG AND f.DRCRK = 'H' AND f.RBUKRS != 'IC00' THEN f.DMBTR ELSE 0 END), 2)
        AS DEFERRED_PLN
FROM ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_FAGLFLEXA f
JOIN ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC3_MAPPING m
    ON f.HKONT = m.HKONT AND f.PRCTR = m.PRCTR AND f.RBUKRS = m.RBUKRS
JOIN ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_COMPANY_CODE_MAPPING c
    ON f.RBUKRS = c.RBUKRS
WHERE f.CDC_OPERATION != 'D'
GROUP BY 1, 2, 3, 4, 5, 6, 7;"


-- UC4_FX_BACKUP

"create or replace TABLE UC4_FX_BACKUP cluster by (POSITION_DATE, CURRENCY)(
	POSITION_DATE DATE COMMENT 'Date pozycji walutowej (dayna). Daily FX position date. [temporal_dimension]',
	CLIENT_ID VARCHAR(20) COMMENT 'Identyfikator kontrahenta (CL001-CL008). Counterparty client identifier. [technical_identifier]',
	CLIENT_NAME VARCHAR(100) COMMENT 'Name kontrahenta (zanonimizowana dla GDPR). Counterparty name (anonymized per GDPR). [classification_attribute]',
	CONTRACT_ID VARCHAR(30) COMMENT 'Identyfikator umowy/kontraktu walutowego. FX contract identifier. [technical_identifier]',
	CURRENCY VARCHAR(3) COMMENT 'Currency pozycji (EUR, USD, GBP, CZK). Position currency (ISO 4217). [classification_attribute]',
	EXPOSURE_FC FLOAT COMMENT 'EksFX position [currency obca]. FX exposure in foreign currency units. [financial_metric, treasury_risk]',
	NBP_RATE FLOAT COMMENT 'Rate średni NBP (Narodowy Bank Polski) na day pozycji. NBP mid-rate for position date. [market_date]',
	EXPOSURE_PLN FLOAT COMMENT 'EksFX position przeliczona na PLN = EXPOSURE_FC * NBP_RATE. FX exposure in PLN = exposure_fc * nbp_rate. [financial_metric, treasury_risk]',
	REALIZED_PLN FLOAT COMMENT 'Zrealizowana różnica rateowa [PLN] – z rozliczonych transakcji. Realized FX PnL in PLN on settled transactions. [financial_metric, treasury_risk]',
	UNREALIZED_PLN FLOAT COMMENT 'Niezrealizowana różnica rateowa [PLN] – z otwartych pozycji. Unrealized FX PnL in PLN on open positions. [financial_metric, treasury_risk]',
	POSITION_TYPE VARCHAR(20) COMMENT 'Type pozycji: RECEIVABLE (należność) lub LIABILITY (zobowiązanie). Position type: RECEIVABLE (asset) or LIABILITY (payable). [classification_attribute, treasury_risk]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='TREASURY', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC4')
COMMENT='UC4 – Exchange Differences Report | Daily FX treasury positions (RECEIVABLE/LIABILITY) by client and currency (EUR/USD/GBP/CZK), NBP mid-rates, realized and unrealized PnL. Source: SAP Treasury + NBP API. Stakeholder: Robert Jedrzejczyk, VP Finance. [treasury_risk, fx_management, daily_grain]'
;"


-- UC4_FX_DT

"create or replace dynamic table UC4_FX_DT(
	POSITION_DATE COMMENT 'Date pozycji walutowej (dayna) / FX position date',
	CLIENT_ID COMMENT 'ID kontrahenta / Counterparty ID',
	CLIENT_NAME COMMENT 'Name kontrahenta / Counterparty name',
	CONTRACT_ID COMMENT 'Identyfikator kontraktu FX / FX contract ID',
	CURRENCY COMMENT 'Currency pozycji / Position currency',
	POSITION_TYPE COMMENT 'Type pozycji: RECEIVABLE/LIABILITY',
	EXPOSURE_FC COMMENT 'Ekspozycja [currency obca] / FX exposure in foreign currency',
	NBP_RATE COMMENT 'Rate sredni NBP / NBP mid-rate',
	EXPOSURE_PLN COMMENT 'Ekspozycja [PLN] / PLN exposure',
	REALIZED_PLN COMMENT 'Roznice rateowe zrealizowane [PLN] / Realized FX P&L',
	UNREALIZED_PLN COMMENT 'Roznice rateowe niezrealizowane [PLN] / Unrealized FX P&L'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_FX_REFERENCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC4')
 target_lag = '1 hour' refresh_mode = AUTO initialize = ON_CREATE warehouse = ORLEN_DEV
 COMMENT='UC4 – Dynamic Table roznic rateowych FX. Lineage: SAP_LANDING.SAP_ACDOCA_FX → UC4_FX_DT. Pozycje walutowe EUR/USD/GBP/CZK.'
 as
SELECT
    a.BUDAT                                                          AS POSITION_DATE,
    m.CLIENT_ID,
    m.CLIENT_NAME,
    m.CONTRACT_PREFIX || '-' || TO_CHAR(a.BUDAT, 'YYMMDD')          AS CONTRACT_ID,
    m.CURRENCY,
    m.POSITION_TYPE,

    -- SPOT exposure in foreign currency
    ROUND(SUM(CASE WHEN a.TXJCD = 'SPOT' THEN a.WRBTR ELSE 0 END), 2) AS EXPOSURE_FC,

    -- NBP rate from SPOT entries (average of the day)
    ROUND(AVG(CASE WHEN a.TXJCD = 'SPOT' THEN a.KURSF END), 4)     AS NBP_RATE,

    -- SPOT exposure in PLN
    ROUND(SUM(CASE WHEN a.TXJCD = 'SPOT' THEN a.DMBTR ELSE 0 END), 2) AS EXPOSURE_PLN,

    -- Realized P&L: positive if debit (S), negative if credit (H)
    ROUND(SUM(CASE WHEN a.TXJCD = 'REALIZED'
                   THEN CASE a.DRCRK WHEN 'S' THEN a.DMBTR ELSE -a.DMBTR END
                   ELSE 0 END), 2)                                   AS REALIZED_PLN,

    -- Unrealized P&L
    ROUND(SUM(CASE WHEN a.TXJCD = 'UNREALIZED'
                   THEN CASE a.DRCRK WHEN 'S' THEN a.DMBTR ELSE -a.DMBTR END
                   ELSE 0 END), 2)                                   AS UNREALIZED_PLN

FROM ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_ACDOCA_FX a
JOIN ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC4_MAPPING m
    ON a.KUNNR = m.KUNNR AND LEFT(a.HKONT, 3) = m.HKONT_PREFIX
WHERE a.CDC_OPERATION != 'D'
GROUP BY a.BUDAT, m.CLIENT_ID, m.CLIENT_NAME, m.CONTRACT_PREFIX, m.CURRENCY, m.POSITION_TYPE;"


-- UC5_COSTS

"create or replace TABLE UC5_COSTS (
	PERIOD DATE NOT NULL COMMENT 'Period sprawozdawczy costów — pierwszy day montha (cost reporting period)',
	ENTITY VARCHAR(100) NOT NULL COMMENT 'Podmiot prawny ponoszący cost w GK ORLEN (cost-bearing legal entity)',
	COST_CATEGORY VARCHAR(50) NOT NULL COMMENT 'Kategoria costu: Energy, Logistyka, Utrzymanie, HR, IT (cost category)',
	SUBCATEGORY VARCHAR(100) NOT NULL COMMENT 'Podkategoria costu, np. Gas ziemny, Transport drogowy, Serwis techniczny (cost sub-category)',
	VENDOR_NAME VARCHAR(100) NOT NULL WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_VENDOR_NAME COMMENT 'Name dostawcy/kontrahenta z SAP MM (vendor/supplier name)',
	CAPEX_OPEX VARCHAR(5) NOT NULL COMMENT 'Klasyfikacja CAPEX vs OPEX (capital vs operating expenditure flag)',
	BUDGET_PLN NUMBER(27,2) WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Amount budżetowa w PLN na dany period i kategorię (budget amount PLN)',
	ACTUAL_PLN NUMBER(27,2) WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Cost faktycznie poniesiony w PLN (actual cost incurred PLN)',
	COMMITMENT_PLN NUMBER(27,2) WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Commitments umowne (commitment) w PLN — zamówienia otwarte (committed/obligated PLN)',
	ERP_SOURCE VARCHAR(20) NOT NULL COMMENT 'Data source ERP: SAP_CO, SAP_MM, SAP_FI (source ERP module)'
);"


-- UC5_COSTS_BACKUP

"create or replace TABLE UC5_COSTS_BACKUP cluster by (PERIOD, ENTITY)(
	PERIOD DATE COMMENT 'Period costowy (1. day montha). Cost period (monthly, 1st of month). [temporal_dimension]',
	ENTITY VARCHAR(100) COMMENT 'Company ORLEN Group: ORLEN SA, Unipetrol, ORLEN Deutschland, ORLEN Upstream, etc. ORLEN Group entity. [classification_attribute, geographical_dimension]',
	COST_CATEGORY VARCHAR(50) COMMENT 'Kategoria costowa: Consulting, Legal, Marketing, Sponsoring, PR. Cost category per Project Skylane taxonomy. [classification_attribute]',
	SUBCATEGORY VARCHAR(100) COMMENT 'Pod-kategoria costowa (np. Strategy Consulting, Brand Marketing). Cost subcategory. [classification_attribute]',
	VENDOR_NAME VARCHAR(100) COMMENT 'Name dostawcy/usługodawcy. Vendor / service provider name. [classification_attribute]',
	CAPEX_OPEX VARCHAR(5) COMMENT 'Klasyfikacja CAPEX/OPEX. Capital expenditure (CAPEX) or operating expenditure (OPEX) classification. [classification_attribute]',
	BUDGET_PLN FLOAT COMMENT 'Budget zatwierdzony [PLN]. Approved budget in PLN. [financial_metric]',
	ACTUAL_PLN FLOAT COMMENT 'Costs zrealizowane [PLN]. Actual costs incurred in PLN. [financial_metric]',
	COMMITMENT_PLN FLOAT COMMENT 'Commitments (zamówienia otwarte) [PLN]. Open purchase order commitments in PLN. [financial_metric]',
	ERP_SOURCE VARCHAR(20) COMMENT 'Źródło systemu ERP: SAP_PL, SAP_CZ, SAP_DE, Oracle_EBS. Source ERP system identifier. [technical_identifier, classification_attribute]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='STATIC', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC5')
COMMENT='UC5 – Cost Report (Skylane Project) | Multi-ERP cost consolidation: consulting, legal, marketing, sponsoring and PR from SAP_PL, SAP_CZ, SAP_DE, Oracle EBS. Project Skylane financial transformation context. Stakeholder: Robert Jedrzejczyk, VP Finance. [cost_management, multi_erp, project_skylane]'
;"


-- UC6_UPSTREAM

"create or replace TABLE UC6_UPSTREAM cluster by (QUARTER_DATE, BUSINESS_LINE)(
	QUARTER_DATE DATE COMMENT 'Date kwartalna (1. day quarteru). Quarter start date. [temporal_dimension]',
	FIELD_NAME VARCHAR(100) COMMENT 'Name złoża EP (np. Bystrice, Duchcov, Plotki, Barnowko, Pakri). EP field name. [geographical_dimension, classification_attribute]',
	COUNTRY VARCHAR(50) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='QUASI_IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='COUNTRY') COMMENT 'Country lokalizacji złoża (Czech Republic, Poland, Estonia). Field country. [geographical_dimension]',
	ASSET_TYPE VARCHAR(50) COMMENT 'Type zasobu: Oil, Gas, Oil Shale. Asset type (hydrocarbon type). [classification_attribute]',
	PRODUCTION_BOED FLOAT COMMENT 'Production ekwiwalentna [boe/dobę]. Daily production in barrels of oil equivalent per day (boed). [operational_metric]',
	RESERVES_2P_MMBOE FLOAT COMMENT 'Rezerwy 2P (Proved+Probable) [mln boe]. 2P (Proved+Probable) reserves in million barrels of oil equivalent (mmboe). SPE-PRMS standard. [operational_metric]',
	CAPEX_MUSD FLOAT COMMENT 'Nakłady inwestycyjne [mln USD]. Capital expenditure in millions of USD. [financial_metric]',
	OPEX_USD_BOE FLOAT COMMENT 'Costs operacyjne jednostkowe [USD/boe]. Operating cost per barrel of oil equivalent in USD. [financial_metric, operational_metric]',
	REVENUE_MUSD FLOAT WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT_FLOAT COMMENT 'Przychody EP [mln USD]. EP revenue in millions of USD (reporting currency). [financial_metric]',
	EBITDA_MUSD FLOAT WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT_FLOAT COMMENT 'EBITDA [mln USD]. Earnings before interest, taxes, depreciation and amortization in millions of USD. [financial_metric]',
	BUSINESS_LINE VARCHAR(50) COMMENT 'Linia biznesowa EP: EP Poland, EP Czech, EP Baltics. EP business line. [classification_attribute]',
	FUNCTIONAL_CURRENCY VARCHAR(10) COMMENT 'Currency funkcjonalna złoża: PLN, CZK, EUR. Field functional currency per IAS 21. [classification_attribute, financial_metric]',
	REVENUE_FC NUMBER(12,2) COMMENT 'Przychody w walucie funkcjonalnej [FC]. Revenue in field functional currency. [financial_metric, multi_currency]',
	EBITDA_FC NUMBER(12,2) COMMENT 'EBITDA w walucie funkcjonalnej [FC]. EBITDA in field functional currency. [financial_metric, multi_currency]',
	REVENUE_PLN NUMBER(12,2) WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Przychody przeliczone na PLN [PLN]. Revenue converted to PLN at period-average rate. [financial_metric, multi_currency]',
	EBITDA_PLN NUMBER(12,2) WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'EBITDA przeliczona na PLN [PLN]. EBITDA converted to PLN at period-average rate. [financial_metric, multi_currency]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='UPSTREAM_EP', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_ENGLISH_UPSTREAM_EP', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='UPSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='QUARTERLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC6')
COMMENT='UC6 – Upstream Operational (EP) | Quarterly EP financials by field and country (Poland, Czech Republic, Estonia). Multi-currency: USD/PLN/functional. Business lines: EP Poland, EP Czech, EP Baltics. Source: ORLEN Upstream SCADA + HFM. Stakeholder: Ireneusz Prugar, VP Upstream. [upstream_ep, multi_currency, production_reserves]'
;"


-- UC7_ANOMALY_LOG

"create or replace TABLE UC7_ANOMALY_LOG cluster by (TS_HOUR)(
	DETECTED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas wykonania detekcji anomalii (detection run timestamp)',
	TS_HOUR TIMESTAMP_NTZ(9) NOT NULL COMMENT 'Godzina odczytu sensorowego (sensor reading hour)',
	TURBINE_ID VARCHAR(10) COMMENT 'ID turbiney — NULL dla anomalii na poziomie farmy (turbinee ID, NULL for farm-level)',
	MODEL_NAME VARCHAR(32) NOT NULL COMMENT 'Name modelu: TURBINE lub FARM (model identifier)',
	IS_ANOMALY BOOLEAN NOT NULL COMMENT 'Czy wykryto anomalię (anomaly flag)',
	ANOMALY_SCORE FLOAT COMMENT 'Result anomalii — im wyższy tym silniejsza anomaly (anomaly score)',
	FORECAST FLOAT COMMENT 'Prognozowana value metryki przez model (model forecast value)',
	ACTUAL_VALUE FLOAT COMMENT 'Rzeczywista value metryki (actual metric value)',
	RESIDUAL FLOAT COMMENT 'Różnica: actual - forecast (residual)'
)COMMENT='UC7 - Wind speed and power anomaly detection log. Populated automatically by UC7_DETECT_ANOMALIES().'
;"


-- UC7_MARKET

"create or replace TABLE UC7_MARKET (
	TS TIMESTAMP_NTZ(9) COMMENT 'Znacznik czasu godziny handlowej (market hourly timestamp)',
	PSE_PRICE_PLN_MWH NUMBER(28,8) COMMENT 'Price rozliczeniowa PSE w PLN/MWh (PSE settlement price)',
	TGE_PRICE_PLN_MWH NUMBER(28,8) COMMENT 'Price kontraktu godzinowego TGE w PLN/MWh (TGE hourly contract price)',
	SYSTEM_LOAD_MW NUMBER(29,0) COMMENT 'Obciążenie systemowe KSE w MW (national grid system load)',
	WIND_GENERATION_MW NUMBER(29,0) COMMENT 'Generacja wiatrowa KSE w MW (national wind power generation)',
	BALANCING_COST_PLN NUMBER(30,8) COMMENT 'Cost balanceowania farmy wiatrowej w PLN (wind farm balancing cost)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='HOURLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC7')
;"


-- UC7_REALTIME_SENSOR

"create or replace TABLE UC7_REALTIME_SENSOR (
	TS TIMESTAMP_NTZ(9) NOT NULL COMMENT 'Znacznik czasu odczytu sensora 15-min (Sensor reading timestamp 15-min)',
	TURBINE_ID VARCHAR(20) NOT NULL COMMENT 'Identyfikator turbiney T01-T18 (Turbinee ID T01-T18)',
	WIND_SPEED_MS FLOAT COMMENT 'Predkosc wiatru na gondoli m/s (Nacelle wind speed m/s)',
	WIND_DIR_DEG FLOAT COMMENT 'Kierunek wiatru na gondoli stopnie (Nacelle wind direction degrees)',
	POWER_OUTPUT_KW FLOAT COMMENT 'Power wyjsciowa turbiney kW (Turbinee power output kW)',
	ROTOR_RPM FLOAT COMMENT 'Obroty wirnika RPM (Rotor speed RPM)',
	AIR_TEMP_C FLOAT COMMENT 'Temperatura powietrza na gondoli st. C (Nacelle air temperature Celsius)',
	BEARING_TEMP_DE_C FLOAT COMMENT 'Temperatura łożyska strony napędowej °C (drive-end bearing temperature)',
	BEARING_TEMP_NDE_C FLOAT COMMENT 'Temperatura łożyska strony wolnej °C (non-drive-end bearing temperature)',
	GEARBOX_OIL_TEMP_C FLOAT COMMENT 'Temperatura oleju w skrzyni biegów °C (gearbox oil sump temperature)',
	GEARBOX_BEARING_TEMP_C FLOAT COMMENT 'Temperatura łożyska wału szybkoobrotowego skrzyni °C (gearbox high-speed shaft bearing temp)',
	GENERATOR_TEMP_C FLOAT COMMENT 'Temperatura uzwojenia generatora °C (generator winding temperature)',
	VIBRATION_DE_MM_S FLOAT COMMENT 'Wibracje łożyska strony napędowej mm/s RMS (drive-end vibration velocity)',
	VIBRATION_NDE_MM_S FLOAT COMMENT 'Wibracje łożyska strony wolnej mm/s RMS (non-drive-end vibration velocity)',
	VIBRATION_GEARBOX_MM_S FLOAT COMMENT 'Wibracje skrzyni biegów mm/s RMS (gearbox vibration velocity)',
	BLADE_PITCH_DEG FLOAT COMMENT 'Kąt pochylenia łopat wirnika w stopniach; 0=maks. power, 90=pozycja chorągiewkowa (blade pitch angle)',
	NACELLE_DIR_DEG FLOAT COMMENT 'Orientacja gondoli (kąt obrotu yaw) w stopniach (nacelle yaw angle)',
	YAW_ERROR_DEG FLOAT COMMENT 'Błąd kąta obrotu gondoli vs kierunek wiatru w stopniach (yaw misalignment error)',
	OIL_PRESSURE_BAR FLOAT COMMENT 'Cisnienie oleju hydraulicznego bar (Hydraulic oil pressure bar)',
	OIL_PARTICLE_COUNT FLOAT COMMENT 'Count cząstek metalicznych w oleju w ppm — wskaźnik zużycia (metallic particle count in oil, wear indicator)',
	STATUS VARCHAR(10) DEFAULT 'OK' COMMENT 'Status turbiney: RUNNING, STOPPED, MAINTENANCE, ERROR (Turbinee status)',
	ALARM_CODE VARCHAR(50) COMMENT 'Aktywny kod alarmowy SCADA, jeśli występuje (active SCADA alarm code if any)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='REAL_TIME', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC7')
COMMENT='Real-time turbinee condition monitoring — SCADA/AVEVA PI powerk via Snowflake Task'
;"


-- UC7_WEATHER

"create or replace TABLE UC7_WEATHER cluster by (TS)(
	TS TIMESTAMP_NTZ(9) COMMENT 'Znacznik czasu danych pogodowych (godzinowy). Weather date timestamp (hourly grain). [temporal_dimension]',
	WIND_SPEED_10M_MS FLOAT COMMENT 'Prędkość wiatru na wys. 10m [m/s]. Wind speed at 10m height in m/s (standard meteorological measurement). [environmental_metric]',
	WIND_SPEED_100M_MS FLOAT COMMENT 'Prędkość wiatru na wys. 100m [m/s]. Wind speed at 100m height (hub height), in m/s. Key ML forecast feature. [environmental_metric]',
	WIND_DIR_DEG FLOAT COMMENT 'Kierunek wiatru meteorologiczny [stopnie]. Meteorological wind direction in degrees. [environmental_metric]',
	TEMPERATURE_C FLOAT COMMENT 'Temperatura powietrza [°C]. Air temperature in degrees Celsius. [environmental_metric]',
	IS_FORECAST BOOLEAN COMMENT 'Flaga prognozy: TRUE = data prognostyczne (IMGW/Open-Meteo), FALSE = data historyczne. Forecast flag: TRUE=forecast date, FALSE=actuals. [classification_attribute]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='HYBRID', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='HOURLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC7')
COMMENT='Hourly weather date for Kobylnica wind farm (54.38N 17.04E). [HYBRID] Synthetic base from UC7_REALTIME_INJECTION + [LIVE] Open-Meteo api.open-meteo.com merged by UC7_REFRESH_OPENMETEO_WEATHER. 6 columns (TS, wind 10m/100m, direction, temp, is_forecast). Grain: 1 hour.'
;"


-- UC7_WEATHER_FORECAST

"create or replace TABLE UC7_WEATHER_FORECAST (
	TS TIMESTAMP_NTZ(9) NOT NULL COMMENT 'Znacznik czasu prognozy pogodowej (Weather forecast timestamp)',
	FETCHED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP() COMMENT 'Czas pobrania danych z API pogodowego (API fetch timestamp)',
	WIND_SPEED_10M_MS FLOAT COMMENT 'Predkosc wiatru na 10m w m/s (Wind speed at 10m in m/s)',
	WIND_SPEED_100M_MS FLOAT COMMENT 'Predkosc wiatru na 100m w m/s — wysokosc piasty turbiney (Wind speed at 100m hub height m/s)',
	WIND_GUST_MS FLOAT COMMENT 'Porywy wiatru w m/s (Wind gust speed m/s)',
	WIND_DIR_DEG FLOAT COMMENT 'Kierunek wiatru w stopniach 0-360 (Wind direction degrees)',
	TEMPERATURE_C FLOAT COMMENT 'Temperatura powietrza st. C (Air temperature Celsius)',
	HUMIDITY_PCT FLOAT COMMENT 'Wilgotnosc wzgledna w % (Relative humidity percentage)',
	PRESSURE_HPA FLOAT COMMENT 'Cisnienie atmosferyczne hPa (Atmospheric pressure hPa)',
	PRECIPITATION_MM FLOAT COMMENT 'Opady w mm (Precipitation mm)',
	CLOUD_COVER_PCT FLOAT COMMENT 'Zachmurzenie w % (Cloud cover percentage)',
	EST_POWER_FACTOR FLOAT COMMENT 'Szacowany współczynnik powery 0–1 na podstawie krzywej powery turbiney vs prędkość wiatru (estimated power factor from wind-to-power curve)',
	IS_FORECAST BOOLEAN DEFAULT TRUE COMMENT 'Czy data prognozowe TRUE/FALSE — FALSE=data historyczne (Is forecast date)',
	FORECAST_HORIZON_H NUMBER(38,0) COMMENT 'Horyzont prognozy w godzinach od momentu pobrania danych (forecast horizon hours ahead from fetch time)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='LIVE', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='HOURLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC7')
COMMENT='Full hourly weather forecast for Kobylnica wind farm (54.38N 17.04E). [HYBRID] Synthetic base from UC7_REALTIME_INJECTION + [LIVE] Open-Meteo api.open-meteo.com merged by UC7_REFRESH_OPENMETEO_WEATHER. 14 columns incl. power factor, forecast horizon. Grain: 1 hour.'
;"


-- UC7_WIND_SENSOR

"create or replace TABLE UC7_WIND_SENSOR cluster by (TS, TURBINE_ID)(
	TS TIMESTAMP_NTZ(9) COMMENT 'Znacznik czasu odczytu sensora (15-minutowy). Sensor reading timestamp (15-minute grain). [temporal_dimension]',
	TURBINE_ID VARCHAR(10) COMMENT 'Identyfikator turbiney (T01-T18). Turbinee identifier, 18 turbinees at Kobylnica wind farm. [technical_identifier]',
	WIND_SPEED_MS FLOAT COMMENT 'Prędkość wiatru na poziomie piasty [m/s]. Wind speed at hub height in meters per second. [environmental_metric]',
	WIND_DIR_DEG FLOAT COMMENT 'Kierunek wiatru [stopnie, 0-360]. Wind direction in degrees (0=North, 90=East). [environmental_metric]',
	AIR_TEMP_C FLOAT COMMENT 'Temperatura powietrza przy turbineie [°C]. Air temperature at turbinee in degrees Celsius. [environmental_metric]',
	POWER_OUTPUT_KW FLOAT COMMENT 'Power czynna turbiney [kW]. Active power output of turbinee in kilowatts. Max 2000 kW per turbinee. [operational_metric, financial_metric]',
	STATUS VARCHAR(20) COMMENT 'Status operacyjny turbiney: OK (normalny), WARNING (ostrzeżenie), FAULT (failure), MAINT (konserwacja). Turbinee operational status. [classification_attribute]',
	TS_HOUR TIMESTAMP_NTZ(9) COMMENT 'Znacznik czasu zaokraglony do godziny. Timestamp truncated to hour for joining with weather and market tables. [temporal_dimension]'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='ENERGY_RENEWABLES', ORLEN_ENGLISH_DEMO.RFP.DATA_PRODUCT_TAG='ORLEN_WIND_FARM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='ENERGY', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='REAL_TIME', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC7')
COMMENT='UC7 – Wind Farm Sensor Date | 15-minute sensor readings from 18 turbinees (T01-T18) at Kobylnica wind farm (36 MW). Fields: wind speed, direction, temperature, power output, turbinee status. Source: AVEVA PI historian. Stakeholder: Tomasz Staszak, VP Energy. [wind_energy, sensor_date, historian]'
;"
