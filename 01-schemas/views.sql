-- ORLEN Views (used by ML models, agents, and Streamlit apps)



-- CARTO_VIEWS.A00_GRANICE_PANSTWA

"create or replace view A00_GRANICE_PANSTWA(
	JPT_KOD_JE COMMENT 'TERYT administrative unit code',
	JPT_SJR_KO COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ COMMENT 'Administrative unit name in Polish',
	JPT_POWIER COMMENT 'Area in square meters',
	JPT_ORGAN_ COMMENT 'Governing authority name',
	JPT_WAZNA_ COMMENT 'Boundary validity start date',
	IIP_PRZEST COMMENT 'Spatial infrastructure namespace',
	IIP_IDENTY COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY COMMENT 'Boundary polygon geography in WGS84'
) as
SELECT
    JPT_KOD_JE, JPT_SJR_KO, JPT_NAZWA_, JPT_POWIER, JPT_ORGAN_, JPT_WAZNA_, IIP_PRZEST, IIP_IDENTY,
    TO_GEOGRAPHY(ST_TRANSFORM(GEOMETRY, 4326)) AS GEOMETRY
FROM ORLEN_ENGLISH_DEMO.DEV.A00_GRANICE_PANSTWA;"


-- CARTO_VIEWS.A01_GRANICE_WOJEWODZTW

"create or replace view A01_GRANICE_WOJEWODZTW(
	JPT_KOD_JE COMMENT 'TERYT administrative unit code',
	JPT_SJR_KO COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ COMMENT 'Administrative unit name in Polish',
	JPT_POWIER COMMENT 'Area in square meters',
	JPT_ORGAN_ COMMENT 'Governing authority name',
	JPT_WAZNA_ COMMENT 'Boundary validity start date',
	IIP_PRZEST COMMENT 'Spatial infrastructure namespace',
	IIP_IDENTY COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY COMMENT 'Boundary polygon geography in WGS84'
) as
SELECT
    JPT_KOD_JE,
    JPT_SJR_KO,
    JPT_NAZWA_,
    JPT_POWIER,
    JPT_ORGAN_,
    JPT_WAZNA_,
    IIP_PRZEST,
    IIP_IDENTY,
    TO_GEOGRAPHY(ST_TRANSFORM(GEOMETRY, 4326)) AS GEOMETRY
FROM ORLEN_ENGLISH_DEMO.DEV.A01_GRANICE_WOJEWODZTW;"


-- CARTO_VIEWS.A02_GRANICE_POWIATOW

"create or replace view A02_GRANICE_POWIATOW(
	JPT_KOD_JE COMMENT 'TERYT administrative unit code',
	JPT_SJR_KO COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ COMMENT 'Administrative unit name in Polish',
	JPT_POWIER COMMENT 'Area in square meters',
	JPT_ORGAN_ COMMENT 'Governing authority name',
	JPT_WAZNA_ COMMENT 'Boundary validity start date',
	IIP_PRZEST COMMENT 'Spatial infrastructure namespace',
	IIP_IDENTY COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY COMMENT 'Boundary polygon geography in WGS84'
) as
SELECT
    JPT_KOD_JE, JPT_SJR_KO, JPT_NAZWA_, JPT_POWIER, JPT_ORGAN_, JPT_WAZNA_, IIP_PRZEST, IIP_IDENTY,
    TO_GEOGRAPHY(ST_TRANSFORM(GEOMETRY, 4326)) AS GEOMETRY
FROM ORLEN_ENGLISH_DEMO.DEV.A02_GRANICE_POWIATOW;"


-- CARTO_VIEWS.A03_GRANICE_GMIN

"create or replace view A03_GRANICE_GMIN(
	JPT_KOD_JE COMMENT 'TERYT administrative unit code',
	JPT_SJR_KO COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ COMMENT 'Administrative unit name in Polish',
	JPT_POWIER COMMENT 'Area in square meters',
	JPT_ORGAN_ COMMENT 'Governing authority name',
	JPT_WAZNA_ COMMENT 'Boundary validity start date',
	IIP_PRZEST COMMENT 'Spatial infrastructure namespace',
	IIP_IDENTY COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY COMMENT 'Boundary polygon geography in WGS84'
) as
SELECT
    JPT_KOD_JE, JPT_SJR_KO, JPT_NAZWA_, JPT_POWIER, JPT_ORGAN_, JPT_WAZNA_, IIP_PRZEST, IIP_IDENTY,
    TO_GEOGRAPHY(ST_TRANSFORM(GEOMETRY, 4326)) AS GEOMETRY
FROM ORLEN_ENGLISH_DEMO.DEV.A03_GRANICE_GMIN;"


-- CARTO_VIEWS.A04_GRANICE_MIAST

"create or replace view A04_GRANICE_MIAST(
	JPT_KOD_JE COMMENT 'TERYT administrative unit code',
	JPT_SJR_KO COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ COMMENT 'Administrative unit name in Polish',
	JPT_POWIER COMMENT 'Area in square meters',
	JPT_ORGAN_ COMMENT 'Governing authority name',
	JPT_WAZNA_ COMMENT 'Boundary validity start date',
	IIP_PRZEST COMMENT 'Spatial infrastructure namespace',
	IIP_IDENTY COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY COMMENT 'Boundary polygon geography in WGS84'
) as
SELECT
    JPT_KOD_JE, JPT_SJR_KO, JPT_NAZWA_, JPT_POWIER, JPT_ORGAN_, JPT_WAZNA_, IIP_PRZEST, IIP_IDENTY,
    TO_GEOGRAPHY(ST_TRANSFORM(GEOMETRY, 4326)) AS GEOMETRY
FROM ORLEN_ENGLISH_DEMO.DEV.A04_GRANICE_MIAST;"


-- CARTO_VIEWS.A05_GRANICE_JEDNOSTEK_EWIDENCYJNYCH

"create or replace view A05_GRANICE_JEDNOSTEK_EWIDENCYJNYCH(
	JPT_KOD_JE COMMENT 'TERYT administrative unit code',
	JPT_SJR_KO COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ COMMENT 'Administrative unit name in Polish',
	JPT_POWIER COMMENT 'Area in square meters',
	JPT_ORGAN_ COMMENT 'Governing authority name',
	JPT_WAZNA_ COMMENT 'Boundary validity start date',
	IIP_PRZEST COMMENT 'Spatial infrastructure namespace',
	IIP_IDENTY COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY COMMENT 'Boundary polygon geography in WGS84'
) as
SELECT
    JPT_KOD_JE, JPT_SJR_KO, JPT_NAZWA_, JPT_POWIER, JPT_ORGAN_, JPT_WAZNA_, IIP_PRZEST, IIP_IDENTY,
    TO_GEOGRAPHY(ST_TRANSFORM(GEOMETRY, 4326)) AS GEOMETRY
FROM ORLEN_ENGLISH_DEMO.DEV.A05_GRANICE_JEDNOSTEK_EWIDENCYJNYCH;"


-- CARTO_VIEWS.A06_OBREBY

"create or replace view A06_OBREBY(
	JPT_KOD_JE COMMENT 'TERYT administrative unit code',
	JPT_SJR_KO COMMENT 'Administrative unit type code from PRG registry',
	JPT_NAZWA_ COMMENT 'Administrative unit name in Polish',
	JPT_POWIER COMMENT 'Area in square meters',
	JPT_ORGAN_ COMMENT 'Governing authority name',
	JPT_WAZNA_ COMMENT 'Boundary validity start date',
	IIP_PRZEST COMMENT 'Spatial infrastructure namespace',
	IIP_IDENTY COMMENT 'Spatial infrastructure unique identifier',
	GEOMETRY COMMENT 'Boundary polygon geography in WGS84'
) as
SELECT
    JPT_KOD_JE, JPT_SJR_KO, JPT_NAZWA_, JPT_POWIER, JPT_ORGAN_, JPT_WAZNA_, IIP_PRZEST, IIP_IDENTY,
    TO_GEOGRAPHY(ST_TRANSFORM(GEOMETRY, 4326)) AS GEOMETRY
FROM ORLEN_ENGLISH_DEMO.DEV.A06_OBREBY;"


-- RFP.SUPPLY_CHAIN_DISRUPTION_V

"create or replace secure view SUPPLY_CHAIN_DISRUPTION_V(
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
	SOURCE_URL
) COMMENT='Backward-compatible view on SUPPLY_CHAIN_DISRUPTION_DT. Near-real-time supply chain intelligence.'
 as SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.SUPPLY_CHAIN_DISRUPTION_DT;"


-- RFP.UC2_WHOLESALE

"create or replace view UC2_WHOLESALE(
	REPORT_DATE COMMENT 'Date reportowania volumeu salesy hurtowej (reporting date)',
	PRODUCT_CODE COMMENT 'Product code fuelwego, np. ON, Pb95, JET (fuel product code)',
	PRODUCT_NAME COMMENT 'Pełna product name fuelwego (fuel product name)',
	CUSTOMER_SEGMENT COMMENT 'Customer segment hurtowego: Detal, Przemysł, Lotnictwo, Bunkrowanie (wholesale customer segment)',
	VOLUME_ACTUAL_T COMMENT 'Sales volume faktycznej w tonach (actual sales volume, metric tons)',
	VOLUME_PLAN_OPS_T COMMENT 'Volume planowany operacyjnie w tonach (operational plan volume, metric tons)',
	VOLUME_PLAN_FIN_T COMMENT 'Volume planowany finansowo w tonach — budżet (financial plan volume, metric tons)',
	PRICE_PLN_T WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_TRADING_AMOUNT COMMENT 'Mediocrea price salesy hurtowej w PLN za tonę (avg wholesale price PLN/t)',
	MARGIN_PLN_T WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_TRADING_AMOUNT COMMENT 'Margin jednostkowa w PLN za tonę (unit margin PLN/t)',
	REVENUE_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_TRADING_AMOUNT COMMENT 'Revenue ze salesy hurtowej w PLN (wholesale revenue PLN)'
) WITH ROW ACCESS POLICY ORLEN_ENGLISH_DEMO.RFP.RLS_TRADING_DOMAIN ON (REPORT_DATE)
 WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='DOWNSTREAM', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC2')
 COMMENT='UC2 – Compatibility View on UC2_WHOLESALE_DT. [SYNTHETIC] Models ORLEN Paliwa SA subsidiary wholesale volumes. Lineage: SAP_LANDING.SAP_VBRP → UC2_WHOLESALE_DT → UC2_WHOLESALE.'
 as
SELECT
    REPORT_DATE,
    PRODUCT_CODE,
    PRODUCT_NAME,
    CUSTOMER_SEGMENT,
    VOLUME_ACTUAL_T,
    VOLUME_PLAN_OPS_T,
    VOLUME_PLAN_FIN_T,
    PRICE_PLN_T,
    MARGIN_PLN_T,
    REVENUE_PLN
FROM ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE_DT;"


-- RFP.UC3_REVENUE

"create or replace view UC3_REVENUE(
	PERIOD COMMENT 'Period sprawozdawczy — pierwszy day montha (reporting period, month start)',
	RBUKRS COMMENT 'Code companies SAP FI (SAP company code, Buchungskreis)',
	LEGAL_ENTITY COMMENT 'Name podmiotu prawnego GK ORLEN (legal entity name within ORLEN Group)',
	SEGMENT COMMENT 'Segment operacyjny wg MSSF 8: Rafineria, Petrochemia, Detal, Energetyka (IFRS 8 operating segment)',
	SUBSEGMENT COMMENT 'Podsegment przychodowy, np. Paliwa, Oleje, Asfalty (revenue sub-segment)',
	OBLIGATION_TYPE COMMENT 'Type liabilities do wykonania wg MSSF 15: Point-in-time lub Over-time (IFRS 15 performance obligation type)',
	REVENUE_RECOGNIZED_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Revenue rozpoznany w danym periodie wg MSSF 15 w PLN (IFRS 15 revenue recognized)',
	CONTRACT_ASSET_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Aktywo z tytułu umów z klientami w PLN (IFRS 15 contract asset)',
	CONTRACT_LIABILITY_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Zobowiązanie z tytułu umów z klientami w PLN — zaliczki i przedpłaty (IFRS 15 contract liability)',
	DEFERRED_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Deferred revenue w PLN — liabilities do wykonania niezrealizowane (deferred revenue PLN)'
) WITH ROW ACCESS POLICY ORLEN_ENGLISH_DEMO.RFP.RLS_FINANCE_DOMAIN ON (PERIOD)
 WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='MONTHLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC3')
 COMMENT='UC3 — View kompatybilnosci. Domyslnie zwraca data poszczegolnych podmiotow (bez eliminacji). [SYNTHETIC] GK ORLEN Group revenue per IFRS 15. Lineage: SAP_FAGLFLEXA → UC3_REVENUE_DT → UC3_REVENUE.'
 as
SELECT
    PERIOD,
    RBUKRS,
    LEGAL_ENTITY,
    SEGMENT,
    SUBSEGMENT,
    OBLIGATION_TYPE,
    REVENUE_RECOGNIZED_PLN,
    CONTRACT_ASSET_PLN,
    CONTRACT_LIABILITY_PLN,
    DEFERRED_PLN
FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
WHERE IS_ELIMINATION = FALSE;"


-- RFP.UC3_REVENUE_CONSOLIDATED

"create or replace view UC3_REVENUE_CONSOLIDATED(
	PERIOD COMMENT 'Period sprawozdawczy skonsolidowany — pierwszy day montha (consolidated reporting period)',
	SEGMENT COMMENT 'Segment operacyjny GK ORLEN wg MSSF 8 (IFRS 8 operating segment, group-level)',
	SUBSEGMENT COMMENT 'Podsegment przychodowy po eliminacji wewnątrzgrupowej (consolidated revenue sub-segment)',
	OBLIGATION_TYPE COMMENT 'Type liabilities do wykonania wg MSSF 15 (IFRS 15 performance obligation type)',
	REVENUE_RECOGNIZED_PLN COMMENT 'Przychod ujety skonsolidowany PLN (Consolidated recognized revenue PLN)',
	CONTRACT_ASSET_PLN COMMENT 'Aktywa contractual skonsolidowane PLN (Consolidated contract assets PLN)',
	CONTRACT_LIABILITY_PLN COMMENT 'Skonsolidowane zobowiązanie z tytułu umów w PLN (consolidated contract liability)',
	DEFERRED_PLN COMMENT 'Skonsolidowany revenue odroczony w PLN (consolidated deferred revenue)'
) WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='MONTHLY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC3')
 COMMENT='UC3 — Skonsolidowane przychody GK ORLEN (MSSF 10+15). Total wszystkich podmiotow z eliminacjami IC. [SYNTHETIC]'
 as
SELECT
    PERIOD,
    SEGMENT,
    SUBSEGMENT,
    OBLIGATION_TYPE,
    SUM(REVENUE_RECOGNIZED_PLN)  AS REVENUE_RECOGNIZED_PLN,
    SUM(CONTRACT_ASSET_PLN)      AS CONTRACT_ASSET_PLN,
    SUM(CONTRACT_LIABILITY_PLN)  AS CONTRACT_LIABILITY_PLN,
    SUM(DEFERRED_PLN)            AS DEFERRED_PLN
FROM ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
GROUP BY PERIOD, SEGMENT, SUBSEGMENT, OBLIGATION_TYPE;"


-- RFP.UC4_FX

"create or replace view UC4_FX(
	POSITION_DATE COMMENT 'Date wyprices pozycji walutowej (FX position valuation date)',
	CLIENT_ID COMMENT 'Identyfikator klienta/kontrahenta w systemie SAP Treasury (counterparty ID)',
	CLIENT_NAME WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_CLIENT_NAME COMMENT 'Name kontrahenta transakcji walutowej (counterparty name)',
	CONTRACT_ID COMMENT 'Numer kontraktu walutowego FX forward/spot (FX contract identifier)',
	CURRENCY COMMENT 'Currency ekspozycji: EUR, USD, GBP, CZK, SEK (exposure currency ISO 4217)',
	POSITION_TYPE COMMENT 'Type pozycji: SPOT, FORWARD, OPTION (FX position type)',
	EXPOSURE_FC COMMENT 'EksFX position w walucie obcej (exposure in foreign currency)',
	NBP_RATE COMMENT 'Rate średni NBP użyty do wyprices pozycji (NBP mid-rate used for valuation)',
	EXPOSURE_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'EksFX position przeliczona na PLN (exposure converted to PLN)',
	REALIZED_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Zrealizowane różnice rateowe w PLN — zamknięte pozycje (realized FX gains/losses PLN)',
	UNREALIZED_PLN WITH MASKING POLICY ORLEN_ENGLISH_DEMO.RFP.MASK_FINANCIAL_AMOUNT COMMENT 'Niezrealizowane różnice rateowe w PLN — otwarte pozycje (unrealized FX gains/losses PLN)'
) WITH ROW ACCESS POLICY ORLEN_ENGLISH_DEMO.RFP.RLS_FINANCE_DOMAIN ON (POSITION_DATE)
 WITH TAG (ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.DOMAIN_TAG='FINANCE', ORLEN_ENGLISH_DEMO.RFP.PROVENANCE_TAG='SYNTHETIC', ORLEN_ENGLISH_DEMO.RFP.REFRESH_CADENCE_TAG='DAILY', ORLEN_ENGLISH_DEMO.RFP.UC_TAG='UC4')
 COMMENT='Widok kompatybilnosci na UC4_FX_DT. Lineage: SAP_LANDING.SAP_ACDOCA_FX → UC4_FX_DT → UC4_FX.'
 as
SELECT POSITION_DATE, CLIENT_ID, CLIENT_NAME, CONTRACT_ID, CURRENCY,
       POSITION_TYPE, EXPOSURE_FC, NBP_RATE, EXPOSURE_PLN,
       REALIZED_PLN, UNREALIZED_PLN
FROM ORLEN_ENGLISH_DEMO.RFP.UC4_FX_DT;"


-- RFP.UC7_AD_FARM_DETECT_V

"create or replace view UC7_AD_FARM_DETECT_V(
	TS_HOUR,
	TOTAL_POWER_KW,
	AVG_TURBINE_POWER_KW,
	FARM_CAPACITY_FACTOR,
	ACTIVE_TURBINE_COUNT,
	FAULT_TURBINE_COUNT,
	WARNING_TURBINE_COUNT,
	AVG_WIND_SPEED_MS,
	WIND_SPEED_SPREAD,
	AVG_TEMP_C,
	TURBINE_COUNT,
	WEATHER_WIND_100M_MS,
	EXPECTED_POWER_FACTOR,
	POWER_VS_EXPECTED
) COMMENT='UC7 AD — Farm inference input. Only rows after the fit view cutoff (last 24h of date).'
 as
SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_FARM_TRAINING_V
WHERE TS_HOUR > (SELECT MAX(TS_HOUR) FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_FARM_FIT_V);"


-- RFP.UC7_AD_FARM_FIT_V

"create or replace view UC7_AD_FARM_FIT_V(
	TS_HOUR,
	TOTAL_POWER_KW,
	AVG_TURBINE_POWER_KW,
	FARM_CAPACITY_FACTOR,
	ACTIVE_TURBINE_COUNT,
	FAULT_TURBINE_COUNT,
	WARNING_TURBINE_COUNT,
	AVG_WIND_SPEED_MS,
	WIND_SPEED_SPREAD,
	AVG_TEMP_C,
	TURBINE_COUNT,
	WEATHER_WIND_100M_MS,
	EXPECTED_POWER_FACTOR,
	POWER_VS_EXPECTED
) COMMENT='UC7 AD — Farm training subset. Excludes the most recent 24h for holdout detection.'
 as
SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_FARM_TRAINING_V
WHERE TS_HOUR < DATEADD('HOUR', -24, (SELECT MAX(TS_HOUR) FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_FARM_TRAINING_V));"


-- RFP.UC7_AD_FARM_TRAINING_V

"create or replace view UC7_AD_FARM_TRAINING_V(
	TS_HOUR,
	TOTAL_POWER_KW,
	AVG_TURBINE_POWER_KW,
	FARM_CAPACITY_FACTOR,
	ACTIVE_TURBINE_COUNT,
	FAULT_TURBINE_COUNT,
	WARNING_TURBINE_COUNT,
	AVG_WIND_SPEED_MS,
	WIND_SPEED_SPREAD,
	AVG_TEMP_C,
	TURBINE_COUNT,
	WEATHER_WIND_100M_MS,
	EXPECTED_POWER_FACTOR,
	POWER_VS_EXPECTED
) COMMENT='UC7 Anomaly Detection — hourly farm-level training features. Aggregates all turbinees, compares actual output vs weather forecast expected power.'
 as
WITH hourly_farm AS (
  SELECT
    TS_HOUR,
    SUM(POWER_OUTPUT_KW)                        AS TOTAL_POWER_KW,
    AVG(POWER_OUTPUT_KW)                        AS AVG_TURBINE_POWER_KW,
    SUM(POWER_OUTPUT_KW) / 36000.0              AS FARM_CAPACITY_FACTOR,
    COUNT_IF(STATUS = 'OK')                     AS ACTIVE_TURBINE_COUNT,
    COUNT_IF(STATUS = 'FAULT')                  AS FAULT_TURBINE_COUNT,
    COUNT_IF(STATUS = 'WARNING')                AS WARNING_TURBINE_COUNT,
    AVG(WIND_SPEED_MS)                          AS AVG_WIND_SPEED_MS,
    MAX(WIND_SPEED_MS) - MIN(WIND_SPEED_MS)     AS WIND_SPEED_SPREAD,
    AVG(AIR_TEMP_C)                             AS AVG_TEMP_C,
    COUNT(DISTINCT TURBINE_ID)                  AS TURBINE_COUNT
  FROM ORLEN_ENGLISH_DEMO.RFP.UC7_WIND_SENSOR
  GROUP BY TS_HOUR
  HAVING COUNT(*) >= 10
)
SELECT
  f.TS_HOUR,
  f.TOTAL_POWER_KW,
  f.AVG_TURBINE_POWER_KW,
  f.FARM_CAPACITY_FACTOR,
  f.ACTIVE_TURBINE_COUNT,
  f.FAULT_TURBINE_COUNT,
  f.WARNING_TURBINE_COUNT,
  f.AVG_WIND_SPEED_MS,
  f.WIND_SPEED_SPREAD,
  f.AVG_TEMP_C,
  f.TURBINE_COUNT,
  w.WIND_SPEED_100M_MS                         AS WEATHER_WIND_100M_MS,
  COALESCE(wf.EST_POWER_FACTOR, 0)             AS EXPECTED_POWER_FACTOR,
  f.FARM_CAPACITY_FACTOR - COALESCE(wf.EST_POWER_FACTOR, 0)
                                                AS POWER_VS_EXPECTED
FROM hourly_farm f
LEFT JOIN ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER w
  ON f.TS_HOUR = w.TS
  AND w.IS_FORECAST = FALSE
LEFT JOIN ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER_FORECAST wf
  ON f.TS_HOUR = wf.TS
  AND wf.IS_FORECAST = FALSE;"


-- RFP.UC7_AD_TURBINE_DETECT_V

"create or replace view UC7_AD_TURBINE_DETECT_V(
	TS_HOUR,
	TURBINE_ID,
	AVG_WIND_SPEED_MS,
	MAX_WIND_SPEED_MS,
	STDDEV_WIND_SPEED_MS,
	AVG_WIND_DIR_DEG,
	AVG_TEMP_C,
	AVG_POWER_KW,
	SUM_POWER_KWH,
	CAPACITY_FACTOR,
	POWER_WIND_RATIO,
	FAULT_COUNT,
	WARNING_COUNT,
	WEATHER_WIND_100M_MS,
	SENSOR_WEATHER_DELTA
) COMMENT='UC7 AD — Turbinee inference input. Only rows after the fit view cutoff (last 24h of date).'
 as
SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_TURBINE_TRAINING_V
WHERE TS_HOUR > (SELECT MAX(TS_HOUR) FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_TURBINE_FIT_V);"


-- RFP.UC7_AD_TURBINE_FIT_V

"create or replace view UC7_AD_TURBINE_FIT_V(
	TS_HOUR,
	TURBINE_ID,
	AVG_WIND_SPEED_MS,
	MAX_WIND_SPEED_MS,
	STDDEV_WIND_SPEED_MS,
	AVG_WIND_DIR_DEG,
	AVG_TEMP_C,
	AVG_POWER_KW,
	SUM_POWER_KWH,
	CAPACITY_FACTOR,
	POWER_WIND_RATIO,
	FAULT_COUNT,
	WARNING_COUNT,
	WEATHER_WIND_100M_MS,
	SENSOR_WEATHER_DELTA
) COMMENT='UC7 AD — Turbinee training subset. Excludes the most recent 24h for holdout detection.'
 as
SELECT * FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_TURBINE_TRAINING_V
WHERE TS_HOUR < DATEADD('HOUR', -24, (SELECT MAX(TS_HOUR) FROM ORLEN_ENGLISH_DEMO.RFP.UC7_AD_TURBINE_TRAINING_V));"


-- RFP.UC7_AD_TURBINE_TRAINING_V

"create or replace view UC7_AD_TURBINE_TRAINING_V(
	TS_HOUR,
	TURBINE_ID,
	AVG_WIND_SPEED_MS,
	MAX_WIND_SPEED_MS,
	STDDEV_WIND_SPEED_MS,
	AVG_WIND_DIR_DEG,
	AVG_TEMP_C,
	AVG_POWER_KW,
	SUM_POWER_KWH,
	CAPACITY_FACTOR,
	POWER_WIND_RATIO,
	FAULT_COUNT,
	WARNING_COUNT,
	WEATHER_WIND_100M_MS,
	SENSOR_WEATHER_DELTA
) COMMENT='UC7 Anomaly Detection — hourly per-turbinee training features. Joins sensor date with weather actuals. Features: wind stats, power, capacity factor, power-wind ratio, sensor-weather delta.'
 as
WITH hourly_sensor AS (
  SELECT
    TS_HOUR,
    TURBINE_ID,
    AVG(WIND_SPEED_MS)                          AS AVG_WIND_SPEED_MS,
    MAX(WIND_SPEED_MS)                          AS MAX_WIND_SPEED_MS,
    STDDEV(WIND_SPEED_MS)                       AS STDDEV_WIND_SPEED_MS,
    AVG(WIND_DIR_DEG)                           AS AVG_WIND_DIR_DEG,
    AVG(AIR_TEMP_C)                             AS AVG_TEMP_C,
    AVG(POWER_OUTPUT_KW)                        AS AVG_POWER_KW,
    SUM(POWER_OUTPUT_KW) * 0.25                 AS SUM_POWER_KWH,
    AVG(POWER_OUTPUT_KW) / 2000.0               AS CAPACITY_FACTOR,
    COUNT_IF(STATUS = 'FAULT')                  AS FAULT_COUNT,
    COUNT_IF(STATUS = 'WARNING')                AS WARNING_COUNT,
    COUNT(*)                                    AS READING_COUNT
  FROM ORLEN_ENGLISH_DEMO.RFP.UC7_WIND_SENSOR
  GROUP BY TS_HOUR, TURBINE_ID
  HAVING COUNT(*) >= 2
)
SELECT
  s.TS_HOUR,
  s.TURBINE_ID,
  s.AVG_WIND_SPEED_MS,
  s.MAX_WIND_SPEED_MS,
  s.STDDEV_WIND_SPEED_MS,
  s.AVG_WIND_DIR_DEG,
  s.AVG_TEMP_C,
  s.AVG_POWER_KW,
  s.SUM_POWER_KWH,
  s.CAPACITY_FACTOR,
  CASE
    WHEN POWER(s.AVG_WIND_SPEED_MS, 3) > 0
    THEN s.AVG_POWER_KW / POWER(s.AVG_WIND_SPEED_MS, 3)
    ELSE 0
  END                                           AS POWER_WIND_RATIO,
  s.FAULT_COUNT,
  s.WARNING_COUNT,
  w.WIND_SPEED_100M_MS                         AS WEATHER_WIND_100M_MS,
  ABS(s.AVG_WIND_SPEED_MS - COALESCE(w.WIND_SPEED_100M_MS, s.AVG_WIND_SPEED_MS))
                                                AS SENSOR_WEATHER_DELTA
FROM hourly_sensor s
LEFT JOIN ORLEN_ENGLISH_DEMO.RFP.UC7_WEATHER w
  ON s.TS_HOUR = w.TS
  AND w.IS_FORECAST = FALSE;"


-- RFP.UC7_ANOMALY_DASHBOARD_V

"create or replace view UC7_ANOMALY_DASHBOARD_V(
	TS_HOUR,
	TURBINE_ID,
	MODEL_NAME,
	IS_ANOMALY,
	ANOMALY_SCORE,
	FORECAST,
	ACTUAL_VALUE,
	RESIDUAL,
	DETECTED_AT,
	SEVERITY,
	ANOMALY_TYPE,
	AVG_WIND_SPEED_MS,
	AVG_POWER_KW,
	CAPACITY_FACTOR,
	FAULT_COUNT,
	WARNING_COUNT,
	SENSOR_WEATHER_DELTA
) COMMENT='UC7 — Human-readable anomaly dashboard. Joins anomaly log with sensor/weather date, classifies severity and anomaly type. Last 7 days.'
 as
SELECT
  a.TS_HOUR,
  a.TURBINE_ID,
  a.MODEL_NAME,
  a.IS_ANOMALY,
  a.ANOMALY_SCORE,
  a.FORECAST,
  a.ACTUAL_VALUE,
  a.RESIDUAL,
  a.DETECTED_AT,
  -- Severity classification
  CASE
    WHEN NOT a.IS_ANOMALY THEN 'NORMAL'
    WHEN ABS(a.RESIDUAL) > 3 * ABS(a.FORECAST) THEN 'CRITICAL'
    WHEN ABS(a.RESIDUAL) > 1.5 * ABS(a.FORECAST) THEN 'HIGH'
    ELSE 'MEDIUM'
  END AS SEVERITY,
  -- Anomaly type classification
  CASE
    WHEN NOT a.IS_ANOMALY THEN NULL
    WHEN a.MODEL_NAME = 'FARM' AND a.RESIDUAL < 0 THEN 'FARM_UNDERPERFORMANCE'
    WHEN a.MODEL_NAME = 'FARM' AND a.RESIDUAL > 0 THEN 'FARM_OVERPERFORMANCE'
    WHEN a.MODEL_NAME = 'TURBINE' AND a.ACTUAL_VALUE < a.FORECAST AND s.FAULT_COUNT > 0 THEN 'TURBINE_FAULT'
    WHEN a.MODEL_NAME = 'TURBINE' AND s.SENSOR_WEATHER_DELTA > 3 THEN 'ANEMOMETER_DRIFT'
    WHEN a.MODEL_NAME = 'TURBINE' AND a.ACTUAL_VALUE < a.FORECAST THEN 'POWER_CURVE_DEVIATION_LOW'
    WHEN a.MODEL_NAME = 'TURBINE' AND a.ACTUAL_VALUE > a.FORECAST THEN 'POWER_CURVE_DEVIATION_HIGH'
    ELSE 'UNCLASSIFIED'
  END AS ANOMALY_TYPE,
  -- Enrichment from sensor date
  s.AVG_WIND_SPEED_MS,
  s.AVG_POWER_KW,
  s.CAPACITY_FACTOR,
  s.FAULT_COUNT,
  s.WARNING_COUNT,
  s.SENSOR_WEATHER_DELTA
FROM ORLEN_ENGLISH_DEMO.RFP.UC7_ANOMALY_LOG a
LEFT JOIN ORLEN_ENGLISH_DEMO.RFP.UC7_AD_TURBINE_TRAINING_V s
  ON a.TS_HOUR = s.TS_HOUR
  AND a.TURBINE_ID = s.TURBINE_ID
  AND a.MODEL_NAME = 'TURBINE'
WHERE a.TS_HOUR >= DATEADD('DAY', -7, CURRENT_TIMESTAMP());"


-- RFP.UC7_FARM_HOURLY

"create or replace view UC7_FARM_HOURLY(
	TS,
	POWER_KW
) as
                SELECT DATE_TRUNC('HOUR', TS) AS TS, SUM(POWER_OUTPUT_KW) AS POWER_KW
                FROM ORLEN_ENGLISH_DEMO.RFP.UC7_WIND_SENSOR WHERE STATUS = 'OK'
                GROUP BY 1 ORDER BY 1;"


-- RFP.V_MARKETPLACE_CLIMATE_WATCH

"create or replace view V_MARKETPLACE_CLIMATE_WATCH(
	COUNTRY,
	VARIABLE_NAME,
	YEAR_END,
	YEAR,
	VALUE,
	UNIT
) COMMENT='[MARKETPLACE] Climate Watch GHG emissions by sector for Poland + peers. Source: Snowflake Public Date Free (World Resources Institute).'
 as
SELECT
    geo.GEO_NAME AS COUNTRY,
    ts.VARIABLE_NAME,
    ts.DATE::DATE AS YEAR_END,
    YEAR(ts.DATE) AS YEAR,
    ts.VALUE,
    ts.UNIT
FROM SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.CLIMATE_WATCH_TIMESERIES ts
JOIN SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.GEOGRAPHY_INDEX geo
  ON geo.GEO_ID = ts.GEO_ID
WHERE geo.GEO_NAME IN ('Poland', 'Germany', 'Czech Republic', 'Norway', 'European Union (28)', 'World')
  AND ts.DATE >= '2000-01-01';"


-- RFP.V_MARKETPLACE_ECB_INDICATORS

"create or replace view V_MARKETPLACE_ECB_INDICATORS(
	COUNTRY,
	VARIABLE_NAME,
	INDICATOR_DATE,
	VALUE,
	UNIT
) COMMENT='[MARKETPLACE] ECB consumer price indices and residential property prices for Poland and European peers. Source: Snowflake Public Date Free.'
 as
SELECT
    geo.GEO_NAME AS COUNTRY,
    ts.VARIABLE_NAME,
    ts.DATE::DATE AS INDICATOR_DATE,
    ts.VALUE,
    ts.UNIT
FROM SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.EUROPEAN_CENTRAL_BANK_TIMESERIES ts
JOIN SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.GEOGRAPHY_INDEX geo
  ON geo.GEO_ID = ts.GEO_ID
WHERE geo.GEO_NAME IN ('Poland', 'Germany', 'Czech Republic', 'Norway', 'Lithuania', 'France')
  AND ts.DATE >= '2020-01-01';"


-- RFP.V_MARKETPLACE_ECONOMIC_INDICATORS

"create or replace view V_MARKETPLACE_ECONOMIC_INDICATORS(
	VARIABLE_NAME,
	RELEASE_NAME,
	RELEASE_SOURCE,
	MEASURE,
	FREQUENCY,
	UNIT,
	SEASONALLY_ADJUSTED,
	INDICATOR_DATE,
	VALUE
) COMMENT='[MARKETPLACE] FRED economic indicators: CPI, PPI, industrial production, petroleum refinery, employment. Source: Snowflake Public Date Free.'
 as
SELECT
    ts.VARIABLE_NAME,
    attr.RELEASE_NAME,
    attr.RELEASE_SOURCE,
    attr.MEASURE,
    attr.FREQUENCY,
    attr.UNIT,
    attr.SEASONALLY_ADJUSTED,
    ts.DATE::DATE AS INDICATOR_DATE,
    ts.VALUE
FROM SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.FINANCIAL_ECONOMIC_INDICATORS_TIMESERIES ts
JOIN SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.FINANCIAL_ECONOMIC_INDICATORS_ATTRIBUTES attr
  ON attr.VARIABLE = ts.VARIABLE
WHERE ts.DATE >= '2020-01-01'
  AND (
    attr.VARIABLE_NAME ILIKE '%petroleum refiner%'
    OR attr.VARIABLE_NAME ILIKE '%crude oil%'
    OR attr.VARIABLE_NAME ILIKE '%consumer price index%all items%'
    OR attr.VARIABLE_NAME ILIKE '%producer price index%crude%'
    OR attr.VARIABLE_NAME ILIKE '%industrial production%crude%'
    OR attr.VARIABLE_NAME ILIKE '%natural gas%price%'
    OR attr.VARIABLE_NAME ILIKE '%fuel oil%'
  );"


-- RFP.V_MARKETPLACE_FX_RATES

"create or replace view V_MARKETPLACE_FX_RATES(
	RATE_DATE,
	BASE_CURRENCY_ID,
	QUOTE_CURRENCY_ID,
	VARIABLE_NAME,
	RATE
) COMMENT='[MARKETPLACE] Daily FX rates for PLN pairs (USD, EUR, GBP, NOK, CZK, SEK). Source: Snowflake Public Date Free. History since 1984.'
 as
SELECT
    DATE::DATE AS RATE_DATE,
    BASE_CURRENCY_ID,
    QUOTE_CURRENCY_ID,
    VARIABLE_NAME,
    VALUE AS RATE
FROM SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.FX_RATES_TIMESERIES
WHERE QUOTE_CURRENCY_ID = 'PLN'
  AND BASE_CURRENCY_ID IN ('USD', 'EUR', 'GBP', 'NOK', 'CZK', 'SEK', 'CHF')
  AND DATE >= '2020-01-01';"


-- RFP.V_OWID_ENERGY_EMISSIONS

"create or replace view V_OWID_ENERGY_EMISSIONS(
	COUNTRY,
	ISO3,
	VARIABLE_NAME,
	YEAR_END,
	YEAR,
	VALUE,
	UNIT
) COMMENT='[MARKETPLACE] OWID energy, emissions & climate indicators for Poland + key peers. Source: Snowflake Public Date Free (OWID). 10 entities, 2000+.'
 as
SELECT
    geo.GEO_NAME AS COUNTRY,
    geo.ISO_ALPHA3 AS ISO3,
    ts.VARIABLE_NAME,
    ts.DATE::DATE AS YEAR_END,
    YEAR(ts.DATE) AS YEAR,
    ts.VALUE,
    ts.UNIT
FROM SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.OUR_WORLD_IN_DATA_TIMESERIES ts
JOIN SNOWFLAKE_PUBLIC_DATA_FREE.PUBLIC_DATA_FREE.GEOGRAPHY_INDEX geo
  ON geo.GEO_ID = ts.GEO_ID
WHERE geo.GEO_NAME IN (
    'Poland', 'Germany', 'Czech Republic', 'Lithuania',
    'Norway', 'European Union (28)', 'World',
    'United States', 'United Kingdom', 'France'
)
  AND ts.DATE >= '2000-01-01'
  AND (
    ts.VARIABLE_NAME ILIKE '%CO2 emissions%'
    OR ts.VARIABLE_NAME ILIKE '%greenhouse gas%'
    OR ts.VARIABLE_NAME ILIKE '%carbon intensity%'
    OR ts.VARIABLE_NAME ILIKE '%primary energy%'
    OR ts.VARIABLE_NAME ILIKE '%oil consumption%'
    OR ts.VARIABLE_NAME ILIKE '%gas consumption%'
    OR ts.VARIABLE_NAME ILIKE '%coal consumption%'
    OR ts.VARIABLE_NAME ILIKE '%renewab%share%'
    OR ts.VARIABLE_NAME ILIKE '%fossil%share%'
    OR ts.VARIABLE_NAME ILIKE '%electricity%generation%'
    OR ts.VARIABLE_NAME ILIKE '%Population'
  );"
