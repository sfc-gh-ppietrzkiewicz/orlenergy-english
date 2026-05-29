-- ORLEN Column Classifications & Descriptions
-- Automated governance metadate for all tables across domains

-- Total rows: 1 row(s) returned.

CNT

84

-- Sample:
/*
30 row(s) returned.

TABLE_NAME,COLUMN_NAME,EXISTING_COMMENT,AI_CATEGORY

UC7_WEATHER,WIND_DIR_DEG,Kierunek wiatru meteorologiczny [stopnie]. Meteorological wind direction in degrees. [environmental_metric],environmental_metric
UC3_REVENUE,OBLIGATION_TYPE,"Type liabilities wg MSSF 15: Short-term, Medium-term, Long-term. IFRS 15 performance obligation duration. [classification_attribute, ifrs_compliance]",classification_attribute
UC2_WHOLESALE,PRODUCT_CODE,"Product code fuelwego (np. ON, PB95, JET). Fuel product code. [technical_identifier]",technical_identifier
UC6_UPSTREAM,ASSET_TYPE,"Type zasobu: Oil, Gas, Oil Shale. Asset type (hydrocarbon type). [classification_attribute]",classification_attribute
UC5_COSTS,CAPEX_OPEX,Klasyfikacja CAPEX/OPEX. Capital expenditure (CAPEX) or operating expenditure (OPEX) classification. [classification_attribute],classification_attribute
UC7_WIND_SENSOR,TS_HOUR,Znacznik czasu zaokraglony do godziny. Timestamp truncated to hour for joining with weather and market tables. [temporal_dimension],temporal_dimension
UC4_FX,CURRENCY,"Currency pozycji (EUR, USD, GBP, CZK). Position currency (ISO 4217). [classification_attribute]",classification_attribute
UC7_WIND_SENSOR,TS,Znacznik czasu odczytu sensora (15-minutowy). Sensor reading timestamp (15-minute grain). [temporal_dimension],temporal_dimension
UC3_REVENUE,PERIOD,"Period reportowania (1. day montha). Reporting period (monthly, 1st of month). [temporal_dimension]",temporal_dimension
UC5_COSTS,PERIOD,"Period costowy (1. day montha). Cost period (monthly, 1st of month). [temporal_dimension]",temporal_dimension
UC2_WHOLESALE,CUSTOMER_SEGMENT,"Customer segment: Wholesale Direct, Retail, Industrial, Aviation, Marine, Domestic. Customer segment. [classification_attribute]",classification_attribute
UC7_WIND_SENSOR,POWER_OUTPUT_KW,"Power czynna turbiney [kW]. Active power output of turbinee in kilowatts. Max 2000 kW per turbinee. [operational_metric, financial_metric]",operational_metric
UC6_UPSTREAM,CAPEX_MUSD,Nakłady inwestycyjne [mln USD]. Capital expenditure in millions of USD. [financial_metric],financial_metric
UC6_UPSTREAM,QUARTER_DATE,Date kwartalna (1. day quarteru). Quarter start date. [temporal_dimension],temporal_dimension
UC6_UPSTREAM,OPEX_USD_BOE,"Costs operacyjne jednostkowe [USD/boe]. Operating cost per barrel of oil equivalent in USD. [financial_metric, operational_metric]",financial_metric
UC7_MARKET,PSE_PRICE_PLN_MWH,"Price dnia następnego PSE [PLN/MWh]. PSE day-ahead electricity price in PLN per megawatt-hour. [market_date, financial_metric]",market_date
UC7_WIND_SENSOR,STATUS,"Status operacyjny turbiney: OK (normalny), WARNING (ostrzeżenie), FAULT (failure), MAINT (konserwacja). Turbinee operational status. [classification_attribute]",classification_attribute
UC7_WIND_SENSOR,WIND_SPEED_MS,Prędkość wiatru na poziomie piasty [m/s]. Wind speed at hub height in meters per second. [environmental_metric],environmental_metric
UC7_WEATHER,TEMPERATURE_C,Temperatura powietrza [°C]. Air temperature in degrees Celsius. [environmental_metric],environmental_metric
UC3_REVENUE,REVENUE_RECOGNIZED_PLN,"Revenue ujęty w rachunku profitów i strat [PLN] wg MSSF 15. Revenue recognized in PnL per IFRS 15. [financial_metric, ifrs_compliance]",financial_metric
UC4_FX,CLIENT_ID,Identyfikator kontrahenta (CL001-CL008). Counterparty client identifier. [technical_identifier],technical_identifier
UC7_MARKET,TS,Znacznik czasu cen rynkowych (godzinowy). Market price timestamp (hourly grain). [temporal_dimension],temporal_dimension
UC2_WHOLESALE,VOLUME_ACTUAL_T,"Rzeczywisty sales volume [tony metryczne]. Actual sales volume in metric tonnes. [operational_metric, financial_metric]",operational_metric
UC1_MODS,SUPPLY_KBPD,"Supply productu [tys. baryłek/dobę]. Petroleum product supply in thousands of barrels per day (kbpd). [operational_metric, financial_metric]",operational_metric
UC4_FX,EXPOSURE_PLN,"EksFX position przeliczona na PLN = EXPOSURE_FC * NBP_RATE. FX exposure in PLN = exposure_fc * nbp_rate. [financial_metric, treasury_risk]",financial_metric
UC3_REVENUE,CONTRACT_LIABILITY_PLN,"Contractual obligations [PLN] – zaliczki od klientów. IFRS 15 contract liability (customer advance payments). [financial_metric, ifrs_compliance]",financial_metric
UC7_MARKET,TGE_PRICE_PLN_MWH,"Price spot TGE [PLN/MWh]. TGE (Towarowa Gielda Energii) spot price in PLN per MWh. [market_date, financial_metric]",market_date
UC7_MARKET,SYSTEM_LOAD_MW,"Countryowe zapotrzebowanie na power [MW]. National system electricity load in megawatts. [operational_metric, market_date]",operational_metric
UC3_REVENUE,DEFERRED_PLN,"Deferred revenue [PLN] – rozliczany w przyszłych periodach. Deferred revenue to be recognized in future periods. [financial_metric, ifrs_compliance]",financial_metric
UC4_FX,NBP_RATE,Rate średni NBP (Narodowy Bank Polski) na day pozycji. NBP mid-rate for position date. [market_date],market_date
*/
