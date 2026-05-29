-- Domain Database Tables (CURATED + PRESENTATION layers)


-- ====== ORLEN_ENGLISH_CORPORATE ======


-- ORLEN_ENGLISH_CORPORATE.CURATED.ESG_METRICS_QUARTERLY

"create or replace TABLE ESG_METRICS_QUARTERLY (
	ESG_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(ENTITY_ID || METRIC_CODE || YEAR_QUARTER).',
	ENTITY_ID VARCHAR(16) NOT NULL COMMENT 'Entity or group level.',
	ENTITY_NAME VARCHAR(128) COMMENT 'Entity name.',
	YEAR_QUARTER VARCHAR(7) NOT NULL COMMENT 'Reporting quarter: YYYY-QN format (e.g. 2025-Q1).',
	METRIC_CODE VARCHAR(32) NOT NULL COMMENT 'ESG metric: CO2_SCOPE1_KT, CO2_SCOPE2_KT, CO2_SCOPE3_KT, ENERGY_GJ, WATER_M3, SPILL_COUNT, LTIF, GENDER_F_PCT, BOARD_DIVERSITY_PCT, GREEN_CAPEX_MPLN.',
	METRIC_NAME VARCHAR(128) COMMENT 'Human-readable metric name.',
	METRIC_VALUE NUMBER(18,6) COMMENT 'Metric value in stated unit.',
	METRIC_UNIT VARCHAR(32) COMMENT 'Unit of measure.',
	GRI_STANDARD VARCHAR(32) COMMENT 'GRI standard reference (e.g. GRI 305-1 for Scope 1 emissions).',
	VERIFIED BOOLEAN COMMENT 'TRUE if externally verified by auditor. Required for annual sustainability report.',
	TARGET_VALUE NUMBER(18,6) COMMENT '2030 strategic target for this metric.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_ESG primary key (ESG_KEY)
)COMMENT='Quarterly ESG/sustainability metrics aligned to GRI standards and TNFD framework. Scope 1/2/3 emissions, energy, water, HSSE, gender diversity. Input to annual sustainability report and regulatory disclosures. Data Product Owner: Group CDO office / ESG team.'
;"


-- ORLEN_ENGLISH_CORPORATE.CURATED.FINANCIAL_KPI_MONTHLY

"create or replace TABLE FINANCIAL_KPI_MONTHLY (
	KPI_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(ENTITY_ID || KPI_CODE || YEAR_MONTH).',
	ENTITY_ID VARCHAR(16) NOT NULL COMMENT 'Legal entity or segment identifier. Group level = ORLEN_GROUP.',
	ENTITY_NAME VARCHAR(128) COMMENT 'Entity name.',
	YEAR_MONTH VARCHAR(7) NOT NULL COMMENT 'Reporting month YYYY-MM.',
	KPI_CODE VARCHAR(32) NOT NULL COMMENT 'KPI identifier: REVENUE, EBITDA, EBIT, NET_INCOME, CAPEX, FCF, NET_DEBT, ROACE.',
	KPI_VALUE_MPLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'KPI value in million PLN. FINANCIAL_SENSITIVE — masked outside FINANCE roles.',
	KPI_VALUE_MUSD NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'KPI value in million USD. Converted at ECB month-end rate. FINANCIAL_SENSITIVE.',
	YTD_VALUE_MPLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Year-to-date cumulative value in million PLN. FINANCIAL_SENSITIVE.',
	BUDGET_VALUE_MPLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Approved budget for the period in million PLN. FINANCIAL_SENSITIVE.',
	VARIANCE_PCT NUMBER(8,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Actual vs budget variance %. FINANCIAL_SENSITIVE.',
	REPORTING_CURRENCY VARCHAR(3) NOT NULL DEFAULT 'PLN' COMMENT 'Primary reporting currency.',
	SOURCE_SYSTEM VARCHAR(32) COMMENT 'Source: SAP_FI_CONSOLIDATION, BPC_PLANNING, HYPERION.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_FIN_KPI primary key (KPI_KEY)
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CFO Data Office / cfo-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE')
COMMENT='Golden monthly financial KPIs per entity. Sourced from Oracle Hyperion consolidation (migrating to SAP BDC). All financial values masked outside FINANCE_ANALYST and FINANCE_CONTROLLER roles. FINANCIAL_SENSITIVE classification. SLA: 10th business day of following month. Data Product Owner: Group CFO Data Office.'
;"


-- ORLEN_ENGLISH_CORPORATE.CURATED.HEADCOUNT_MONTHLY

"create or replace TABLE HEADCOUNT_MONTHLY (
	HC_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(ENTITY_ID || YEAR_MONTH || SEGMENT_CODE).',
	ENTITY_ID VARCHAR(16) NOT NULL COMMENT 'Legal entity or group rollup.',
	ENTITY_NAME VARCHAR(128) COMMENT 'Entity name.',
	YEAR_MONTH VARCHAR(7) NOT NULL COMMENT 'Reporting month YYYY-MM.',
	SEGMENT_CODE VARCHAR(32) NOT NULL COMMENT 'Workforce segment: MANAGEMENT, PROFESSIONAL, TECHNICAL, OPERATIONS, SUPPORT.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country.',
	HEADCOUNT_FTE NUMBER(10,2) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'Full-time equivalent headcount. Aggregate only — no individual records.',
	NEW_HIRES NUMBER(38,0) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'New hires in the month.',
	ATTRITION NUMBER(38,0) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'Leavers in the month.',
	ATTRITION_RATE_PCT NUMBER(6,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'Monthly attrition rate %.',
	GENDER_BALANCE_F_PCT NUMBER(6,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'Female % of workforce. ESG KPI target: >30% by 2030. PII_MEDIUM — cohort aggregate, not individual.',
	AVG_TENURE_YEARS NUMBER(6,2) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'Average tenure in years. Cohort aggregate.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_HC primary key (HC_KEY)
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CDO office / cdo-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='PSEUDONYMIZED')
COMMENT='Monthly headcount analytics — cohort/segment level only. No individual employee data. PII removed at staging. Source: SuccessFactors HR aggregations via CDC. Minimum cohort size 10 enforced to prevent re-identification. ESG reporting input. Data Product Owner: Group CDO office.'
;"


-- ORLEN_ENGLISH_CORPORATE.CURATED.SUBSIDIARY_MASTER

"create or replace TABLE SUBSIDIARY_MASTER (
	SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Unique subsidiary identifier. System of record: SAP HR org management.',
	SUBSIDIARY_NAME VARCHAR(128) NOT NULL COMMENT 'Legal entity name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country of incorporation.',
	BUSINESS_DOMAIN VARCHAR(32) NOT NULL COMMENT 'Primary domain: UPSTREAM | REFINING | RETAIL | TRADING | CORPORATE | CHEMICALS | ENERGY.',
	PARENT_SUBSIDIARY_ID VARCHAR(16) COMMENT 'Parent entity in ownership hierarchy. NULL for ORLEN_SA (ultimate parent).',
	OWNERSHIP_PCT NUMBER(6,4) COMMENT 'Orlen Group direct ownership %. FINANCIAL_SENSITIVE.',
	REGULATORY_ZONE VARCHAR(8) NOT NULL COMMENT 'Data zone classification: ZONE_A | ZONE_B | ZONE_C. Drives data architecture decisions for this entity.',
	CRITICAL_INFRA_FLAG BOOLEAN COMMENT 'TRUE if designated as critical infrastructure under Polish law or EU NIS2. Restricts cloud data movement for operational data.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_SUBSIDIARY primary key (SUBSIDIARY_ID)
)COMMENT='Golden subsidiary/entity master. Foundation reference dimension for all domain data products. Includes regulatory zone classification and critical infrastructure flag — key inputs to data zone assignment. Ownership % masked outside FINANCE roles. Data Product Owner: Group CDO office.'
;"


-- ORLEN_ENGLISH_CORPORATE.PRESENTATION.ESG_SCORECARD_V1

"create or replace TABLE ESG_SCORECARD_V1 (
	ENTITY_NAME VARCHAR(128) NOT NULL COMMENT 'Entity or group.',
	YEAR_QUARTER VARCHAR(7) NOT NULL COMMENT 'Quarter YYYY-QN.',
	METRIC_CODE VARCHAR(32) NOT NULL COMMENT 'ESG metric code.',
	METRIC_NAME VARCHAR(128) COMMENT 'Metric description.',
	METRIC_VALUE NUMBER(18,6) COMMENT 'Current value.',
	METRIC_UNIT VARCHAR(32) COMMENT 'Unit of measure.',
	TARGET_VALUE NUMBER(18,6) COMMENT '2030 strategic target.',
	TARGET_GAP NUMBER(18,6) COMMENT 'Current value minus target (positive = over target).',
	GRI_STANDARD VARCHAR(32) COMMENT 'GRI standard reference.',
	VERIFIED BOOLEAN COMMENT 'Externally auditor-verified.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='PUBLIC', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CDO/ESG Team / esg-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='BRONZE')
COMMENT='[CERTIFIED] ESG Scorecard — v1.0. Quarterly ESG metrics per entity vs 2030 targets. GRI-aligned. Used for sustainability reporting, investor relations, regulatory disclosure (TNFD, CSRD). Freshness SLA: 15th day after quarter end. Open access (PUBLIC classification). Data Product Owner: Group CDO/ESG team.'
;"


-- ORLEN_ENGLISH_CORPORATE.PRESENTATION.GROUP_FINANCIAL_KPI_V1

"create or replace TABLE GROUP_FINANCIAL_KPI_V1 (
	ENTITY_NAME VARCHAR(128) NOT NULL COMMENT 'Entity or segment name.',
	YEAR_MONTH VARCHAR(7) NOT NULL COMMENT 'Reporting month YYYY-MM.',
	KPI_CODE VARCHAR(32) NOT NULL COMMENT 'REVENUE | EBITDA | EBIT | NET_INCOME | CAPEX | FCF | NET_DEBT | ROACE.',
	KPI_VALUE_MPLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'KPI value million PLN. Masked outside FINANCE roles.',
	BUDGET_VALUE_MPLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Budget million PLN. Masked outside FINANCE roles.',
	VARIANCE_PCT NUMBER(8,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Actual vs budget %. Masked outside FINANCE roles.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CFO Data Office / cfo-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Group Financial KPIs — v1.0. Monthly P&L and balance sheet KPIs per entity. All value columns masked outside FINANCE_ANALYST and FINANCE_CONTROLLER roles. Freshness SLA: 10th business day of following month. Data Product Owner: Group CFO Data Office.'
;"


-- ORLEN_ENGLISH_CORPORATE.PRESENTATION.SUBSIDIARY_MAP_V1

"create or replace TABLE SUBSIDIARY_MAP_V1 (
	SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Subsidiary identifier.',
	SUBSIDIARY_NAME VARCHAR(128) NOT NULL COMMENT 'Legal entity name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'Country of incorporation.',
	BUSINESS_DOMAIN VARCHAR(32) NOT NULL COMMENT 'Primary business domain.',
	PARENT_SUBSIDIARY_ID VARCHAR(16) COMMENT 'Parent entity ID. NULL for ORLEN_SA.',
	REGULATORY_ZONE VARCHAR(8) NOT NULL COMMENT 'Data zone: ZONE_A | ZONE_B | ZONE_C.',
	CRITICAL_INFRA_FLAG BOOLEAN COMMENT 'Critical infrastructure designation.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CDO office / cdo-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Subsidiary Map — v1.0. Group entity hierarchy and regulatory zone classification. Foundation reference for all cross-domain analytics. Ownership % excluded (see restricted product). Freshness SLA: within 24h of structural change. Data Product Owner: Group CDO office.'
;"


-- ====== ORLEN_ENGLISH_REFINING ======


-- ORLEN_ENGLISH_REFINING.CURATED.PRODUCT_YIELD_MONTHLY

"create or replace TABLE PRODUCT_YIELD_MONTHLY (
	YIELD_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(REFINERY_ID || PRODUCT_CODE || YEAR_MONTH).',
	REFINERY_ID VARCHAR(16) NOT NULL COMMENT 'Refinery identifier.',
	PRODUCT_CODE VARCHAR(16) NOT NULL COMMENT 'Product code per Orlen product taxonomy. E.g. GASOLINE_95, DIESEL_B7, JET_A1, LPG, NAPHTHA, FUEL_OIL.',
	PRODUCT_NAME VARCHAR(128) COMMENT 'Human-readable product name.',
	YEAR_MONTH VARCHAR(7) NOT NULL COMMENT 'Reporting month in YYYY-MM format.',
	YIELD_VOLUME_KT NUMBER(12,4) COMMENT 'Monthly product yield in kilotonnes.',
	YIELD_PCT_OF_CRUDE NUMBER(6,4) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='COMMERCIAL') COMMENT 'Yield as % of crude intake for the month.',
	QUALITY_SPEC_COMPLIANT BOOLEAN COMMENT 'TRUE if all batch quality tests passed. FALSE triggers QA review workflow.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_YIELD primary key (YIELD_KEY)
)COMMENT='Monthly product yield by refinery and product type. Golden record with quality compliance flag. Source: LIMS (laboratory information management system) + SAP PP. Used by Trading for product supply planning. SLA: 5th business day of following month.'
;"


-- ORLEN_ENGLISH_REFINING.CURATED.REFINERY_THROUGHPUT_DAILY

"create or replace TABLE REFINERY_THROUGHPUT_DAILY cluster by (PRODUCTION_DATE, REFINERY_ID)(
	THROUGHPUT_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(REFINERY_ID || PRODUCTION_DATE).',
	REFINERY_ID VARCHAR(16) NOT NULL COMMENT 'Refinery identifier. Values: PLOCK_PL, GDANSK_PL, LITVINOV_CZ, JEDLICZE_PL, TRZEBINIA_PL, MAZEIKIAI_LT.',
	REFINERY_NAME VARCHAR(128) COMMENT 'Human-readable refinery name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3.',
	SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Operating subsidiary.',
	PRODUCTION_DATE DATE NOT NULL COMMENT 'Calendar date.',
	CRUDE_INTAKE_KT NUMBER(12,4) COMMENT 'Total crude oil intake in kilotonnes.',
	DISTILLATE_OUTPUT_KT NUMBER(12,4) COMMENT 'Total distillate output in kilotonnes. Excludes losses.',
	CONVERSION_RATE_PCT NUMBER(6,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='COMMERCIAL') COMMENT 'Conversion rate: distillate / crude * 100. KPI for refinery efficiency.',
	ENERGY_CONSUMPTION_GJ NUMBER(14,4) COMMENT 'Total energy consumed in gigajoules. Input for ESG/carbon intensity calculation.',
	CAPACITY_UTILISATION_PCT NUMBER(6,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='COMMERCIAL') COMMENT 'Actual crude intake as % of nameplate capacity. Key operational KPI.',
	UNPLANNED_DOWNTIME_HRS NUMBER(8,2) COMMENT 'Hours of unplanned downtime. Alert if >4h in any single day.',
	PLANNED_DOWNTIME_HRS NUMBER(8,2) COMMENT 'Hours of planned maintenance downtime.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	INTEGRATION_BATCH_ID VARCHAR(64) COMMENT 'Source batch identifier for lineage.',
	constraint PK_REFINERY_TP primary key (THROUGHPUT_KEY)
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Refining Operations Data / refining-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='Golden daily refinery throughput record. Validated against process historian (PI System) and SAP PP confirmations. Discrepancies >0.5% flagged for manual review. Source: aggregated snapshot from PI System (on-prem) + SAP CDC. SLA: T+1 by 08:00 UTC. Data Product Owner: VP Refining Operations Data.'
;"


-- ORLEN_ENGLISH_REFINING.PRESENTATION.PRODUCT_YIELD_MONTHLY_V1

"create or replace TABLE PRODUCT_YIELD_MONTHLY_V1 (
	REFINERY_ID VARCHAR(16) NOT NULL COMMENT 'Refinery identifier.',
	REFINERY_NAME VARCHAR(128) COMMENT 'Refinery name.',
	PRODUCT_CODE VARCHAR(16) NOT NULL COMMENT 'Product code per Orlen taxonomy.',
	PRODUCT_NAME VARCHAR(128) COMMENT 'Product name.',
	YEAR_MONTH VARCHAR(7) NOT NULL COMMENT 'Reporting month YYYY-MM.',
	YIELD_VOLUME_KT NUMBER(12,4) COMMENT 'Monthly yield in kilotonnes.',
	YIELD_PCT_OF_CRUDE NUMBER(6,4) COMMENT 'Yield as % of crude intake.',
	QUALITY_SPEC_COMPLIANT BOOLEAN COMMENT 'All quality tests passed.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0' COMMENT 'Schema version.',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Refining Operations Data / refining-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Product Yield Monthly — v1.0. Monthly product slate by refinery. Enables product supply planning, trading position alignment, and margin analysis. Freshness SLA: 5th business day of following month. Data Product Owner: VP Refining Operations Data.'
;"


-- ORLEN_ENGLISH_REFINING.PRESENTATION.REFINERY_THROUGHPUT_V1

"create or replace TABLE REFINERY_THROUGHPUT_V1 cluster by (PRODUCTION_DATE, REFINERY_ID)(
	REFINERY_ID VARCHAR(16) NOT NULL COMMENT 'Refinery identifier.',
	REFINERY_NAME VARCHAR(128) COMMENT 'Refinery name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country.',
	PRODUCTION_DATE DATE NOT NULL COMMENT 'Calendar date.',
	CRUDE_INTAKE_KT NUMBER(12,4) COMMENT 'Crude oil intake in kilotonnes.',
	DISTILLATE_OUTPUT_KT NUMBER(12,4) COMMENT 'Distillate output in kilotonnes.',
	CONVERSION_RATE_PCT NUMBER(6,4) COMMENT 'Conversion efficiency %.',
	CAPACITY_UTILISATION_PCT NUMBER(6,4) COMMENT 'Capacity utilisation %. Benchmarks: world-class >95%, target >90%.',
	ENERGY_CONSUMPTION_GJ NUMBER(14,4) COMMENT 'Energy consumed (GJ). Input to ESG carbon intensity KPI.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0' COMMENT 'Schema version.',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Refining Operations Data / refining-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Refinery Throughput — v1.0. Daily crude intake, distillate output, conversion rate, and capacity utilisation per refinery. Scope: all Orlen refineries. Freshness SLA: T+1 by 08:00 UTC. Consumers: Trading (feedstock/product supply), Corporate (operational KPIs), ESG reporting. Data Product Owner: VP Refining Operations Data.'
;"


-- ====== ORLEN_ENGLISH_RETAIL ======


-- ORLEN_ENGLISH_RETAIL.CURATED.CUSTOMER_SEGMENT_MONTHLY

"create or replace TABLE CUSTOMER_SEGMENT_MONTHLY (
	SEGMENT_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(SEGMENT_CODE || YEAR_MONTH).',
	SEGMENT_CODE VARCHAR(32) NOT NULL COMMENT 'Anonymised segment identifier. No PII — cohort-level only.',
	SEGMENT_NAME VARCHAR(128) COMMENT 'Business name for the segment (e.g. HIGH_FREQUENCY_DIESEL, URBAN_PETROL_LOYALIST).',
	YEAR_MONTH VARCHAR(7) NOT NULL COMMENT 'Reporting month YYYY-MM.',
	CUSTOMER_COUNT NUMBER(38,0) COMMENT 'Number of VITAY loyalty customers in segment. Minimum cohort size 1000 — smaller cohorts suppressed (re-identification prevention).',
	AVG_MONTHLY_SPEND_PLN NUMBER(10,4) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'Average monthly spend per customer in PLN. Cohort-level aggregate only.',
	AVG_VISIT_FREQUENCY NUMBER(6,2) COMMENT 'Average visits per customer per month.',
	TOP_PRODUCT_CODE VARCHAR(16) COMMENT 'Most purchased product code for this segment.',
	CHURN_RISK_SCORE NUMBER(4,3) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='PII_MEDIUM') COMMENT 'ML-derived churn risk 0.0-1.0. Refreshed monthly. Model: CORPORATE.MODELS.CHURN_V2.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_SEGMENT primary key (SEGMENT_KEY)
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='PSEUDONYMIZED', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC')
COMMENT='Monthly customer segment analytics. Cohort-level only — no individual-level PII. Minimum cohort size 1000 enforced to prevent re-identification. Source: VITAY loyalty platform aggregations (pseudonymised at source). GDPR legal basis: legitimate interest for segment analytics. Data Product Owner: VP Retail Analytics.'
;"


-- ORLEN_ENGLISH_RETAIL.CURATED.STATION_MASTER

"create or replace TABLE STATION_MASTER (
	STATION_ID VARCHAR(16) NOT NULL COMMENT 'Unique station identifier.',
	STATION_NAME VARCHAR(128) NOT NULL COMMENT 'Commercial station name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country.',
	CITY VARCHAR(128) COMMENT 'City/town.',
	REGION_CODE VARCHAR(16) COMMENT 'Internal regional code.',
	STATION_FORMAT VARCHAR(32) COMMENT 'Format: FULL_SERVICE | EXPRESS | HIGHWAY | URBAN | TRUCK_STOP.',
	EV_CHARGER_COUNT NUMBER(38,0) COMMENT 'Number of EV charging points installed.',
	EV_CHARGER_KW NUMBER(8,2) COMMENT 'Total EV charging capacity in kW.',
	OPENING_DATE DATE COMMENT 'Station opening date.',
	STATUS VARCHAR(16) NOT NULL COMMENT 'ACTIVE | CLOSED | UNDER_RENOVATION.',
	LATITUDE NUMBER(10,7) COMMENT 'Station GPS latitude.',
	LONGITUDE NUMBER(10,7) COMMENT 'Station GPS longitude.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_STATION primary key (STATION_ID)
)COMMENT='Golden station master record. Reference dimension for all retail analytics. Source: SAP RE (Real Estate) module via CDC. SLA: refreshed within 2h of any change event.'
;"


-- ORLEN_ENGLISH_RETAIL.CURATED.STATION_SALES_DAILY

"create or replace TABLE STATION_SALES_DAILY cluster by (SALE_DATE, COUNTRY_CODE)(
	SALES_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(STATION_ID || PRODUCT_CODE || SALE_DATE).',
	STATION_ID VARCHAR(16) NOT NULL COMMENT 'Unique station identifier. Links to STATION_MASTER.',
	STATION_NAME VARCHAR(128) COMMENT 'Station commercial name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country.',
	REGION_CODE VARCHAR(16) COMMENT 'Internal regional grouping for reporting.',
	SALE_DATE DATE NOT NULL COMMENT 'Calendar sale date.',
	PRODUCT_CODE VARCHAR(16) NOT NULL COMMENT 'Product sold: GASOLINE_95, GASOLINE_98, DIESEL_B7, LPG, DIESEL_HVO, EV_CHARGE_KWH.',
	VOLUME_LITRES NUMBER(14,4) COMMENT 'Total volume sold in litres. For EV: kWh equivalent.',
	REVENUE_PLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='COMMERCIAL') COMMENT 'Gross revenue in PLN. Financial sensitive — masked outside finance roles.',
	TRANSACTION_COUNT NUMBER(38,0) COMMENT 'Number of individual transactions.',
	LOYALTY_REDEMPTIONS NUMBER(38,0) COMMENT 'Number of VITAY loyalty point redemptions.',
	NON_FUEL_REVENUE_PLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='COMMERCIAL') COMMENT 'Shop/food revenue in PLN. Financial sensitive.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_STATION_SALES primary key (SALES_KEY)
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='NON_PERSONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='Golden daily station sales record. Aggregated to station+product+day — no individual transaction data (GDPR data minimisation). PII removed at staging boundary. Revenue columns masked outside FINANCE_ANALYST role. Source: CDC from POS system. SLA: T+1 by 07:00 UTC. Data Product Owner: VP Retail Analytics.'
;"


-- ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_NETWORK_V1

"create or replace TABLE STATION_NETWORK_V1 (
	STATION_ID VARCHAR(16) NOT NULL COMMENT 'Station identifier.',
	STATION_NAME VARCHAR(128) NOT NULL COMMENT 'Station name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3.',
	CITY VARCHAR(128) COMMENT 'City.',
	STATION_FORMAT VARCHAR(32) COMMENT 'FULL_SERVICE | EXPRESS | HIGHWAY | URBAN | TRUCK_STOP.',
	EV_CHARGER_COUNT NUMBER(38,0) COMMENT 'EV charging points.',
	EV_CHARGER_KW NUMBER(8,2) COMMENT 'Total EV capacity kW.',
	STATUS VARCHAR(16) NOT NULL COMMENT 'ACTIVE | CLOSED | UNDER_RENOVATION.',
	LATITUDE NUMBER(10,7) COMMENT 'GPS latitude.',
	LONGITUDE NUMBER(10,7) COMMENT 'GPS longitude.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Station Network — v1.0. Complete Orlen retail station inventory with EV infrastructure. ~3,000 stations across 8 countries. Freshness SLA: within 2h of change. Consumers: logistics planning, EV strategy, market analysis. Data Product Owner: VP Retail Analytics.'
;"


-- ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_SALES_DAILY_V1

"create or replace TABLE STATION_SALES_DAILY_V1 cluster by (SALE_DATE, COUNTRY_CODE)(
	STATION_ID VARCHAR(16) NOT NULL COMMENT 'Station identifier.',
	STATION_NAME VARCHAR(128) COMMENT 'Station name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3.',
	REGION_CODE VARCHAR(16) COMMENT 'Regional grouping.',
	SALE_DATE DATE NOT NULL COMMENT 'Calendar sale date.',
	PRODUCT_CODE VARCHAR(16) NOT NULL COMMENT 'GASOLINE_95 | GASOLINE_98 | DIESEL_B7 | LPG | DIESEL_HVO | EV_CHARGE_KWH.',
	VOLUME_LITRES NUMBER(14,4) COMMENT 'Volume sold in litres.',
	REVENUE_PLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='COMMERCIAL') COMMENT 'Gross revenue PLN. Masked outside FINANCE_ANALYST role.',
	TRANSACTION_COUNT NUMBER(38,0) COMMENT 'Number of transactions.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='NON_PERSONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Station Sales Daily — v1.0. Daily aggregated fuel and EV sales per station. No individual transaction data. Revenue column masked for non-finance roles. Freshness SLA: T+1 by 07:00 UTC. Consumers: Corporate (retail KPIs), Trading (demand signal), Supply Chain. Data Product Owner: VP Retail Analytics.'
;"


-- ====== ORLEN_ENGLISH_TRADING ======


-- ORLEN_ENGLISH_TRADING.CURATED.COMMODITY_PRICE_DAILY

"create or replace TABLE COMMODITY_PRICE_DAILY cluster by (PRICE_DATE, INSTRUMENT_CODE)(
	PRICE_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(INSTRUMENT_CODE || PRICE_DATE || SOURCE_ID).',
	INSTRUMENT_CODE VARCHAR(32) NOT NULL COMMENT 'Commodity instrument: BRENT_CRUDE, WTI_CRUDE, GASOLINE_ARA, DIESEL_ARA, JET_CIF_NWE, LPG_CP, ETS_CO2.',
	INSTRUMENT_NAME VARCHAR(128) COMMENT 'Human-readable instrument name.',
	PRICE_DATE DATE NOT NULL COMMENT 'Price reference date.',
	OPEN_PRICE NUMBER(18,6) COMMENT 'Opening price in USD/bbl or EUR/tonne as applicable.',
	HIGH_PRICE NUMBER(18,6) COMMENT 'Intraday high.',
	LOW_PRICE NUMBER(18,6) COMMENT 'Intraday low.',
	CLOSE_PRICE NUMBER(18,6) NOT NULL COMMENT 'Official closing/settlement price. Primary value used for position valuation.',
	CURRENCY VARCHAR(3) NOT NULL COMMENT 'Price currency: USD, EUR, PLN.',
	UNIT VARCHAR(16) NOT NULL COMMENT 'Price unit: BBL (barrel), MT (metric tonne), MWH, EUA.',
	SOURCE_ID VARCHAR(32) NOT NULL COMMENT 'Data source: PLATTS, ARGUS, ICE, CME, BLOOMBERG.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_PRICE primary key (PRICE_KEY)
)COMMENT='Golden daily commodity price record. Multi-source validated: discrepancies >0.5% between PLATTS and ARGUS flagged for manual settlement. Source: Bloomberg feed via CDC + Platts API. SLA: 18:00 UTC daily. Zone B — dedicated account. Data Product Owner: Head of Trading Analytics.'
;"


-- ORLEN_ENGLISH_TRADING.CURATED.HEDGING_PROGRAMME_SUMMARY

"create or replace TABLE HEDGING_PROGRAMME_SUMMARY cluster by (REPORT_DATE)(
	SUMMARY_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(PROGRAMME_ID || REPORT_DATE).',
	PROGRAMME_ID VARCHAR(32) NOT NULL COMMENT 'Hedging programme identifier. Zone B — STRATEGIC classification.',
	PROGRAMME_NAME VARCHAR(128) COMMENT 'Programme name: e.g. CRUDE_PRICE_HEDGE_2025, FX_EUR_PLN_Q3.',
	REPORT_DATE DATE NOT NULL COMMENT 'Reporting date.',
	COMMODITY VARCHAR(32) COMMENT 'Hedged commodity or currency pair.',
	HEDGED_VOLUME_MT NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_TRADING_POSITION WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Total hedged volume in metric tonnes. FINANCIAL_SENSITIVE — masked outside TRADING roles.',
	HEDGE_RATIO_PCT NUMBER(6,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_TRADING_POSITION WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Hedge ratio as % of exposed volume. FINANCIAL_SENSITIVE.',
	MTM_VALUE_MUSD NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_TRADING_POSITION WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Mark-to-market value in million USD. FINANCIAL_SENSITIVE.',
	INSTRUMENT_TYPE VARCHAR(32) COMMENT 'SWAP | OPTION | FORWARD | COLLAR.',
	MATURITY_DATE DATE COMMENT 'Instrument maturity / expiry date.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_HEDGE primary key (SUMMARY_KEY)
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='RESTRICTED', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Head of Trading Analytics / trading-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE')
COMMENT='Hedging programme summary — Zone B, STRATEGIC classification. Individual deal-level data NOT available in this product. Source: ETRM system (Brady/Aspect) via aggregated snapshot. Access: TRADING_ANALYST and TRADING_RISK roles only. Data Product Owner: Head of Trading Analytics.'
;"


-- ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1

"create or replace TABLE COMMODITY_PRICES_V1 cluster by (PRICE_DATE, INSTRUMENT_CODE)(
	INSTRUMENT_CODE VARCHAR(32) NOT NULL COMMENT 'Commodity instrument code.',
	INSTRUMENT_NAME VARCHAR(128) COMMENT 'Instrument name.',
	PRICE_DATE DATE NOT NULL COMMENT 'Price reference date. Available: rolling 2 years.',
	CLOSE_PRICE NUMBER(18,6) NOT NULL COMMENT 'Official settlement price.',
	CURRENCY VARCHAR(3) NOT NULL COMMENT 'Price currency.',
	UNIT VARCHAR(16) NOT NULL COMMENT 'Price unit.',
	SOURCE_ID VARCHAR(32) NOT NULL COMMENT 'Primary source used for this record.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Head of Trading Analytics / trading-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Commodity Prices — v1.0. Daily settlement prices for key commodities (crude, products, CO2, FX). No proprietary position data. Freely accessible to all authorised internal consumers. Freshness SLA: T+0 by 18:00 UTC. Consumers: Refining (feedstock cost), Corporate (budget tracking), ESG (carbon price). Data Product Owner: Head of Trading Analytics.'
;"


-- ORLEN_ENGLISH_TRADING.PRESENTATION.HEDGING_OVERVIEW_V1

"create or replace TABLE HEDGING_OVERVIEW_V1 (
	PROGRAMME_ID VARCHAR(32) NOT NULL COMMENT 'Programme identifier.',
	PROGRAMME_NAME VARCHAR(128) COMMENT 'Programme name.',
	COMMODITY VARCHAR(32) COMMENT 'Hedged commodity.',
	REPORT_DATE DATE NOT NULL COMMENT 'Reporting date.',
	HEDGE_RATIO_PCT NUMBER(6,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_TRADING_POSITION WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Hedge ratio %. Masked outside TRADING/FINANCE roles.',
	MTM_VALUE_MUSD NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_TRADING_POSITION WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'MTM value million USD. Masked outside TRADING/FINANCE roles.',
	INSTRUMENT_TYPE VARCHAR(32) COMMENT 'Instrument type.',
	MATURITY_DATE DATE COMMENT 'Maturity date.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH ROW ACCESS POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.RAP_TRADING_ZONE_B ON (PROGRAMME_ID)
 WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Head of Trading Analytics / trading-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='PROVISIONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[PROVISIONAL] Hedging Programme Overview — v1.0. Aggregated hedging summary — no deal-level exposure. Financial columns masked outside TRADING_ANALYST and FINANCE_CONTROLLER roles. Zone B data — requires elevated access request. Freshness SLA: monthly, 3rd business day. Data Product Owner: Head of Trading Analytics.'
;"


-- ====== ORLEN_ENGLISH_UPSTREAM ======


-- ORLEN_ENGLISH_UPSTREAM.CURATED.FIELD_MASTER

"create or replace TABLE FIELD_MASTER (
	FIELD_ID VARCHAR(32) NOT NULL COMMENT 'Unique field/concession identifier. System of record: upstream ERP.',
	FIELD_NAME VARCHAR(128) NOT NULL COMMENT 'Official field name as per regulatory licence.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country.',
	BASIN VARCHAR(64) COMMENT 'Geological basin name.',
	OPERATOR_SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Orlen subsidiary acting as operator.',
	ORLEN_WORKING_INTEREST_PCT NUMBER(6,4) COMMENT 'Orlen Group working interest percentage. STRATEGIC classification — masked for non-authorised roles.',
	LICENCE_EXPIRY_DATE DATE COMMENT 'Licence expiry date. Alert triggered 180 days prior.',
	FIELD_STATUS VARCHAR(32) NOT NULL COMMENT 'EXPLORATION | DEVELOPMENT | PRODUCING | DECOMMISSIONING | ABANDONED.',
	PROVED_RESERVES_MMBBL NUMBER(12,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_STRATEGIC_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='STRATEGIC') COMMENT 'Proved (1P) reserves in million barrels of oil equivalent. STRATEGIC — masked.',
	FIRST_PRODUCTION_DATE DATE COMMENT 'Date of first commercial production.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC timestamp of last record update.',
	constraint PK_FIELD primary key (FIELD_ID)
)COMMENT='Golden field/concession master record. Contains strategic reserve and working interest data — STRATEGIC classification enforced. Updated on licence changes or annual reserves review. Source: SAP upstream module via aggregated snapshot (Zone A/B fields) or CDC (Zone C fields).'
;"


-- ORLEN_ENGLISH_UPSTREAM.CURATED.WELL_PRODUCTION_DAILY

"create or replace TABLE WELL_PRODUCTION_DAILY cluster by (PRODUCTION_DATE, COUNTRY_CODE)(
	WELL_PRODUCTION_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(WELL_ID || PRODUCTION_DATE). Primary key for this golden record.',
	WELL_ID VARCHAR(32) NOT NULL COMMENT 'Unique well identifier per UWI (Universal Well Identifier) standard. Links to WELL_MASTER reference.',
	WELL_NAME VARCHAR(128) COMMENT 'Commercial well name. May differ from regulatory designation.',
	FIELD_ID VARCHAR(32) NOT NULL COMMENT 'Parent field/concession identifier. Foreign key to FIELD_MASTER.',
	FIELD_NAME VARCHAR(128) COMMENT 'Human-readable field name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country code of the well location.',
	SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Orlen subsidiary operating the well. Links to CORPORATE.CURATED.SUBSIDIARY_MASTER.',
	PRODUCTION_DATE DATE NOT NULL COMMENT 'Calendar date of production record (UTC). Partition key.',
	OIL_PRODUCTION_BBL NUMBER(18,4) COMMENT 'Gross oil production in barrels (bbl). Zero-filled if shut-in. NULL if data not received from source.',
	GAS_PRODUCTION_MCF NUMBER(18,4) COMMENT 'Gross gas production in thousand cubic feet (Mcf).',
	WATER_PRODUCTION_BBL NUMBER(18,4) COMMENT 'Produced water volume in barrels. Used for water cut calculation.',
	OIL_PRODUCTION_MTD_BBL NUMBER(18,4) COMMENT 'Month-to-date cumulative oil production. Recalculated daily.',
	UPTIME_HOURS NUMBER(6,2) COMMENT 'Actual production hours in the day. Max 24.0. Used for efficiency KPI.',
	DOWNTIME_CODE VARCHAR(16) COMMENT 'Reason code for downtime if UPTIME_HOURS < 24. Reference: WELL_DOWNTIME_CODES.',
	WELL_STATUS VARCHAR(32) NOT NULL COMMENT 'Operational status: PRODUCING, SHUT_IN, WORKOVER, ABANDONED, TESTING.',
	DATA_SOURCE VARCHAR(64) COMMENT 'Source system identifier (e.g. SCADA_PLOCK, WITSML_OFFSHORE). Used for lineage.',
	INTEGRATION_BATCH_ID VARCHAR(64) COMMENT 'CDC batch identifier for this record. Links to GOVERNANCE.LINEAGE for full traceability.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC timestamp when record was loaded into curated layer.',
	RECORD_VERSION NUMBER(38,0) NOT NULL DEFAULT 1 COMMENT 'Incremented on each update. Enables optimistic concurrency checking by consumers.',
	IS_CURRENT BOOLEAN NOT NULL DEFAULT TRUE COMMENT 'SCD Type 2 flag. FALSE for superseded versions of the same WELL_PRODUCTION_KEY.',
	constraint PK_WELL_PROD primary key (WELL_PRODUCTION_KEY)
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Upstream Technology & Data / upstream-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='Golden well production record. One row per well per calendar day. Business rules applied: zero-fill for shut-in wells, MTD rollup, downtime code validation. Source: CDC from upstream SCADA and WITSML systems. SLA: refreshed by 06:00 UTC daily. Data Product Owner: VP Upstream Technology & Data.'
;"


-- ORLEN_ENGLISH_UPSTREAM.PRESENTATION.FIELD_OVERVIEW_V1

"create or replace TABLE FIELD_OVERVIEW_V1 (
	FIELD_ID VARCHAR(32) NOT NULL COMMENT 'Field identifier.',
	FIELD_NAME VARCHAR(128) NOT NULL COMMENT 'Official field name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country.',
	BASIN VARCHAR(64) COMMENT 'Geological basin.',
	FIELD_STATUS VARCHAR(32) NOT NULL COMMENT 'EXPLORATION | DEVELOPMENT | PRODUCING | DECOMMISSIONING | ABANDONED.',
	ACTIVE_WELL_COUNT NUMBER(38,0) COMMENT 'Count of wells with status=PRODUCING as of last refresh.',
	FIRST_PRODUCTION_DATE DATE COMMENT 'Date commercial production began.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0' COMMENT 'Schema version.',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Timestamp of last successful refresh.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Upstream Technology & Data / upstream-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Field Overview — v1.0. Non-strategic field metadata: status, location, well counts. Strategic reserve and working interest columns intentionally excluded from this product. For reserve data see restricted product FIELD_RESERVES_V1 (STRATEGIC tier, separate access request required). Freshness SLA: weekly. Data Product Owner: VP Upstream Technology & Data.'
;"


-- ORLEN_ENGLISH_UPSTREAM.PRESENTATION.WELL_PRODUCTION_DAILY_V1

"create or replace TABLE WELL_PRODUCTION_DAILY_V1 cluster by (PRODUCTION_DATE, COUNTRY_CODE)(
	WELL_ID VARCHAR(32) NOT NULL COMMENT 'Well identifier per UWI standard.',
	WELL_NAME VARCHAR(128) COMMENT 'Commercial well name.',
	FIELD_NAME VARCHAR(128) COMMENT 'Parent field name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country where the well is located.',
	PRODUCTION_DATE DATE NOT NULL COMMENT 'Calendar date of production. Range available: rolling 3 years.',
	OIL_PRODUCTION_BBL NUMBER(18,4) COMMENT 'Daily gross oil production in barrels.',
	GAS_PRODUCTION_MCF NUMBER(18,4) COMMENT 'Daily gross gas production in thousand cubic feet.',
	WATER_CUT_PCT NUMBER(6,4) COMMENT 'Water cut percentage: water_bbl / (oil_bbl + water_bbl) * 100. Derived field.',
	UPTIME_HOURS NUMBER(6,2) COMMENT 'Production hours. <24 indicates downtime event.',
	WELL_STATUS VARCHAR(32) NOT NULL COMMENT 'PRODUCING | SHUT_IN | WORKOVER | ABANDONED | TESTING.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0' COMMENT 'Data product schema version. Consumers must validate compatibility on version change.',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Timestamp of last successful data refresh.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Upstream Technology & Data / upstream-data@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Well Production Daily — v1.0. Daily oil, gas and water production per well. Scope: all Orlen-operated assets globally. Freshness SLA: T+1 by 06:00 UTC. Consumers: Trading (supply forecasting), Refining (feedstock planning), Corporate (E&P KPI reporting). Data Product Owner: VP Upstream Technology & Data. Schema contract: backwards-compatible changes only — breaking changes require 90-day deprecation notice.'
;"
