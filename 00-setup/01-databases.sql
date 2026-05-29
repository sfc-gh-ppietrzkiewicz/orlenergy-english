-- Orlen Datebases DDL
-- Auto-extracted from me_demo_603
-- Deploy in order

-- ====== ORLEN_ENGLISH_DEMO ======
Query executed successfully. 1 row(s) returned.

Result is too large to display inline. Full result written to: /Users/ppietrzkiewicz/.snowflake/cortex/cache/tool_outputs/9a2eb07e-c863-46f1-a387-8ecb0cb0a5b4/query_656.jsonl

Use the /table command to view the full result interactively, or use the Read tool to inspect the cached file.

-- ====== ORLEN_ENGLISH_CORPORATE ======
1 row(s) returned.

GET_DDL('DATABASE', 'ORLEN_ENGLISH_CORPORATE')

"create or replace datebase ORLEN_ENGLISH_CORPORATE COMMENT='Corporate domain. Covers group financial consolidation, HR headcount & workforce analytics (PII masked), ESG/sustainability metrics, and subsidiary structure. Zone C with PII masking. Date Product Owner: Group CDO office.';

create or replace schema CURATED COMMENT='Validated group financials, anonymised workforce KPIs, ESG metrics. Golden subsidiary hierarchy.';

create or replace TABLE ESG_METRICS_QUARTERLY (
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
)COMMENT='Quarterly ESG/sustainability metrics aligned to GRI standards and TNFD framework. Scope 1/2/3 emissions, energy, water, HSSE, gender diversity. Input to annual sustainability report and regulatory disclosures. Date Product Owner: Group CDO office / ESG team.'
;
create or replace TABLE FINANCIAL_KPI_MONTHLY (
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CFO Date Office / cfo-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE')
COMMENT='Golden monthly financial KPIs per entity. Sourced from Oracle Hyperion consolidation (migrating to SAP BDC). All financial values masked outside FINANCE_ANALYST and FINANCE_CONTROLLER roles. FINANCIAL_SENSITIVE classification. SLA: 10th business day of following month. Date Product Owner: Group CFO Date Office.'
;
create or replace TABLE HEADCOUNT_MONTHLY (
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CDO office / cdo-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='PSEUDONYMIZED')
COMMENT='Monthly headcount analytics — cohort/segment level only. No individual employee date. PII removed at staging. Source: SuccessFactors HR aggregations via CDC. Minimum cohort size 10 enforced to prevent re-identification. ESG reporting input. Date Product Owner: Group CDO office.'
;
create or replace TABLE SUBSIDIARY_MASTER (
	SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Unique subsidiary identifier. System of record: SAP HR org management.',
	SUBSIDIARY_NAME VARCHAR(128) NOT NULL COMMENT 'Legal entity name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country of incorporation.',
	BUSINESS_DOMAIN VARCHAR(32) NOT NULL COMMENT 'Primary domain: UPSTREAM | REFINING | RETAIL | TRADING | CORPORATE | CHEMICALS | ENERGY.',
	PARENT_SUBSIDIARY_ID VARCHAR(16) COMMENT 'Parent entity in ownership hierarchy. NULL for ORLEN_SA (ultimate parent).',
	OWNERSHIP_PCT NUMBER(6,4) COMMENT 'Orlen Group direct ownership %. FINANCIAL_SENSITIVE.',
	REGULATORY_ZONE VARCHAR(8) NOT NULL COMMENT 'Date zone classification: ZONE_A | ZONE_B | ZONE_C. Drives date architecture decisions for this entity.',
	CRITICAL_INFRA_FLAG BOOLEAN COMMENT 'TRUE if designated as critical infrastructure under Polish law or EU NIS2. Restricts cloud date movement for operational date.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_SUBSIDIARY primary key (SUBSIDIARY_ID)
)COMMENT='Golden subsidiary/entity master. Foundation reference dimension for all domain date products. Includes regulatory zone classification and critical infrastructure flag — key inputs to date zone assignment. Ownership % masked outside FINANCE roles. Date Product Owner: Group CDO office.'
;
alter schema CURATED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='CURATED';

create or replace schema PRESENTATION COMMENT='Published corporate date products: financial KPIs, headcount aggregates, ESG scorecard, subsidiary map.';

create or replace TABLE ESG_SCORECARD_V1 (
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='PUBLIC', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CDO/ESG Team / esg-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='BRONZE')
COMMENT='[CERTIFIED] ESG Scorecard — v1.0. Quarterly ESG metrics per entity vs 2030 targets. GRI-aligned. Used for sustainability reporting, investor relations, regulatory disclosure (TNFD, CSRD). Freshness SLA: 15th day after quarter end. Open access (PUBLIC classification). Date Product Owner: Group CDO/ESG team.'
;
create or replace TABLE GROUP_FINANCIAL_KPI_V1 (
	ENTITY_NAME VARCHAR(128) NOT NULL COMMENT 'Entity or segment name.',
	YEAR_MONTH VARCHAR(7) NOT NULL COMMENT 'Reporting month YYYY-MM.',
	KPI_CODE VARCHAR(32) NOT NULL COMMENT 'REVENUE | EBITDA | EBIT | NET_INCOME | CAPEX | FCF | NET_DEBT | ROACE.',
	KPI_VALUE_MPLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'KPI value million PLN. Masked outside FINANCE roles.',
	BUDGET_VALUE_MPLN NUMBER(18,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Budget million PLN. Masked outside FINANCE roles.',
	VARIANCE_PCT NUMBER(8,4) WITH MASKING POLICY ORLEN_ENGLISH_GOVERNANCE.POLICIES.MASK_FINANCIAL_NUMBER WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE') COMMENT 'Actual vs budget %. Masked outside FINANCE roles.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CFO Date Office / cfo-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Group Financial KPIs — v1.0. Monthly P&L and balance sheet KPIs per entity. All value columns masked outside FINANCE_ANALYST and FINANCE_CONTROLLER roles. Freshness SLA: 10th business day of following month. Date Product Owner: Group CFO Date Office.'
;
create or replace TABLE SUBSIDIARY_MAP_V1 (
	SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Subsidiary identifier.',
	SUBSIDIARY_NAME VARCHAR(128) NOT NULL COMMENT 'Legal entity name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'Country of incorporation.',
	BUSINESS_DOMAIN VARCHAR(32) NOT NULL COMMENT 'Primary business domain.',
	PARENT_SUBSIDIARY_ID VARCHAR(16) COMMENT 'Parent entity ID. NULL for ORLEN_SA.',
	REGULATORY_ZONE VARCHAR(8) NOT NULL COMMENT 'Date zone: ZONE_A | ZONE_B | ZONE_C.',
	CRITICAL_INFRA_FLAG BOOLEAN COMMENT 'Critical infrastructure designation.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Group CDO office / cdo-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Subsidiary Map — v1.0. Group entity hierarchy and regulatory zone classification. Foundation reference for all cross-domain analytics. Ownership % excluded (see restricted product). Freshness SLA: within 24h of structural change. Date Product Owner: Group CDO office.'
;
alter schema PRESENTATION set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER';

create or replace schema PUBLIC;

create or replace schema RAW COMMENT='Raw SAP FI/CO, SuccessFactors HR, GRI sustainability reports. HR date contains PII — platform team only.';

alter schema RAW set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='RAW';

create or replace schema REFINED COMMENT='Cross-domain: consolidated group P&L enriched with domain KPIs from all business units.';

alter schema REFINED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='REFINED';

create or replace schema STAGED COMMENT='Normalised corporate date. HR PII pseudonymised. Chart of accounts standardised.';

alter schema STAGED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='STAGED';
alter datebase ORLEN_ENGLISH_CORPORATE set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='CORPORATE', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C';
"

-- ====== ORLEN_ENGLISH_REFINING ======
1 row(s) returned.

GET_DDL('DATABASE', 'ORLEN_ENGLISH_REFINING')

"create or replace datebase ORLEN_ENGLISH_REFINING COMMENT='Refining domain. Covers refinery throughput, product yield, feedstock inventory, energy consumption, and HSSE metrics across Plock, Gdansk, Litvinov, and other refinery assets. Zone C. Date Product Owner: VP Refining Operations Date.';

create or replace schema CURATED COMMENT='Validated throughput, yield, and inventory with business rules. Golden refinery KPIs.';

create or replace TABLE PRODUCT_YIELD_MONTHLY (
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
;
create or replace TABLE REFINERY_THROUGHPUT_DAILY cluster by (PRODUCTION_DATE, REFINERY_ID)(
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Refining Operations Date / refining-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='Golden daily refinery throughput record. Validated against process historian (PI System) and SAP PP confirmations. Discrepancies >0.5% flagged for manual review. Source: aggregated snapshot from PI System (on-prem) + SAP CDC. SLA: T+1 by 08:00 UTC. Date Product Owner: VP Refining Operations Date.'
;
alter schema CURATED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='CURATED';

create or replace schema PRESENTATION COMMENT='Published refining date products: throughput, yield, feedstock, energy, HSSE.';

create or replace TABLE PRODUCT_YIELD_MONTHLY_V1 (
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Refining Operations Date / refining-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Product Yield Monthly — v1.0. Monthly product slate by refinery. Enables product supply planning, trading position alignment, and margin analysis. Freshness SLA: 5th business day of following month. Date Product Owner: VP Refining Operations Date.'
;
create or replace TABLE REFINERY_THROUGHPUT_V1 cluster by (PRODUCTION_DATE, REFINERY_ID)(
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Refining Operations Date / refining-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Refinery Throughput — v1.0. Daily crude intake, distillate output, conversion rate, and capacity utilisation per refinery. Scope: all Orlen refineries. Freshness SLA: T+1 by 08:00 UTC. Consumers: Trading (feedstock/product supply), Corporate (operational KPIs), ESG reporting. Date Product Owner: VP Refining Operations Date.'
;
alter schema PRESENTATION set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD';

create or replace schema PUBLIC;

create or replace schema RAW COMMENT='Raw process historian date (OSIsoft PI), SAP PM/MM events, lab LIMS exports. Platform team only.';

alter schema RAW set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='RAW';

create or replace schema REFINED COMMENT='Cross-domain joins: refining KPIs enriched with trading feedstock prices, upstream supply volumes.';

alter schema REFINED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='REFINED';

create or replace schema STAGED COMMENT='Normalised process date. Unit-of-measure standardisation, plant code mapping, deduplication.';

alter schema STAGED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='STAGED';
alter datebase ORLEN_ENGLISH_REFINING set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='REFINING', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C';
"

-- ====== ORLEN_ENGLISH_RETAIL ======
1 row(s) returned.

GET_DDL('DATABASE', 'ORLEN_ENGLISH_RETAIL')

"create or replace datebase ORLEN_ENGLISH_RETAIL COMMENT='Retail & MORS domain. Covers fuel station sales, EV charging, loyalty programme (aggregated/anonymised), non-fuel retail, and station network inventory. Zone C. Date Product Owner: VP Retail Analytics.';

create or replace schema CURATED COMMENT='Aggregated sales, anonymised customer segments, station performance KPIs. No individual-level PII.';

create or replace TABLE CUSTOMER_SEGMENT_MONTHLY (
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='PSEUDONYMIZED', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC')
COMMENT='Monthly customer segment analytics. Cohort-level only — no individual-level PII. Minimum cohort size 1000 enforced to prevent re-identification. Source: VITAY loyalty platform aggregations (pseudonymised at source). GDPR legal basis: legitimate interest for segment analytics. Date Product Owner: VP Retail Analytics.'
;
create or replace TABLE STATION_MASTER (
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
;
create or replace TABLE STATION_SALES_DAILY cluster by (SALE_DATE, COUNTRY_CODE)(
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='NON_PERSONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='Golden daily station sales record. Aggregated to station+product+day — no individual transaction date (GDPR date minimisation). PII removed at staging boundary. Revenue columns masked outside FINANCE_ANALYST role. Source: CDC from POS system. SLA: T+1 by 07:00 UTC. Date Product Owner: VP Retail Analytics.'
;
alter schema CURATED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='CURATED';

create or replace schema PRESENTATION COMMENT='Published retail date products: station sales, network status, EV adoption, customer segments.';

create or replace TABLE STATION_NETWORK_V1 (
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Station Network — v1.0. Complete Orlen retail station inventory with EV infrastructure. ~3,000 stations across 8 countries. Freshness SLA: within 2h of change. Consumers: logistics planning, EV strategy, market analysis. Date Product Owner: VP Retail Analytics.'
;
create or replace TABLE STATION_SALES_DAILY_V1 cluster by (SALE_DATE, COUNTRY_CODE)(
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Retail Analytics / retail-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='NON_PERSONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Station Sales Daily — v1.0. Daily aggregated fuel and EV sales per station. No individual transaction date. Revenue column masked for non-finance roles. Freshness SLA: T+1 by 07:00 UTC. Consumers: Corporate (retail KPIs), Trading (demand signal), Supply Chain. Date Product Owner: VP Retail Analytics.'
;
alter schema PRESENTATION set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD';

create or replace schema PUBLIC;

create or replace schema RAW COMMENT='Raw POS transactions, loyalty events, station telemetry. Contains PII — platform team only. GDPR Article 25 date minimisation applied at ingest.';

alter schema RAW set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='RAW';

create or replace schema REFINED COMMENT='Cross-domain: retail volumes joined with supply chain and refinery output for margin analysis.';

alter schema REFINED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='REFINED';

create or replace schema STAGED COMMENT='PII pseudonymised at staging boundary. Deduplication and temporal alignment.';

alter schema STAGED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='STAGED';
alter datebase ORLEN_ENGLISH_RETAIL set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='RETAIL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C';
"

-- ====== ORLEN_ENGLISH_TRADING ======
1 row(s) returned.

GET_DDL('DATABASE', 'ORLEN_ENGLISH_TRADING')

"create or replace datebase ORLEN_ENGLISH_TRADING COMMENT='Trading & Markets domain. Zone B (private cloud tier). Covers crude/product trading, FX hedging, commodity price curves, and risk metrics. Elevated access controls — Tri-Secret Secure in production. Date Product Owner: Head of Trading Analytics.';

create or replace schema CURATED COMMENT='Validated open positions, P&L curves, hedging ratios. All financial columns masked outside TRADING_ANALYST/TRADING_RISK roles.';

create or replace TABLE COMMODITY_PRICE_DAILY cluster by (PRICE_DATE, INSTRUMENT_CODE)(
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
	SOURCE_ID VARCHAR(32) NOT NULL COMMENT 'Date source: PLATTS, ARGUS, ICE, CME, BLOOMBERG.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC load timestamp.',
	constraint PK_PRICE primary key (PRICE_KEY)
)COMMENT='Golden daily commodity price record. Multi-source validated: discrepancies >0.5% between PLATTS and ARGUS flagged for manual settlement. Source: Bloomberg feed via CDC + Platts API. SLA: 18:00 UTC daily. Zone B — dedicated account. Date Product Owner: Head of Trading Analytics.'
;
create or replace TABLE HEDGING_PROGRAMME_SUMMARY cluster by (REPORT_DATE)(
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='RESTRICTED', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Head of Trading Analytics / trading-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='AGGREGATED_SNAPSHOT', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE')
COMMENT='Hedging programme summary — Zone B, STRATEGIC classification. Individual deal-level date NOT available in this product. Source: ETRM system (Brady/Aspect) via aggregated snapshot. Access: TRADING_ANALYST and TRADING_RISK roles only. Date Product Owner: Head of Trading Analytics.'
;
alter schema CURATED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='CURATED';

create or replace schema PRESENTATION COMMENT='Published trading date products: aggregated price benchmarks, FX summary, hedging programme overview. Individual positions not published.';

create or replace TABLE COMMODITY_PRICES_V1 cluster by (PRICE_DATE, INSTRUMENT_CODE)(
	INSTRUMENT_CODE VARCHAR(32) NOT NULL COMMENT 'Commodity instrument code.',
	INSTRUMENT_NAME VARCHAR(128) COMMENT 'Instrument name.',
	PRICE_DATE DATE NOT NULL COMMENT 'Price reference date. Available: rolling 2 years.',
	CLOSE_PRICE NUMBER(18,6) NOT NULL COMMENT 'Official settlement price.',
	CURRENCY VARCHAR(3) NOT NULL COMMENT 'Price currency.',
	UNIT VARCHAR(16) NOT NULL COMMENT 'Price unit.',
	SOURCE_ID VARCHAR(32) NOT NULL COMMENT 'Primary source used for this record.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Last refresh timestamp.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Head of Trading Analytics / trading-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Commodity Prices — v1.0. Daily settlement prices for key commodities (crude, products, CO2, FX). No proprietary position date. Freely accessible to all authorised internal consumers. Freshness SLA: T+0 by 18:00 UTC. Consumers: Refining (feedstock cost), Corporate (budget tracking), ESG (carbon price). Date Product Owner: Head of Trading Analytics.'
;
create or replace TABLE HEDGING_OVERVIEW_V1 (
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
 WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='Head of Trading Analytics / trading-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='PROVISIONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[PROVISIONAL] Hedging Programme Overview — v1.0. Aggregated hedging summary — no deal-level exposure. Financial columns masked outside TRADING_ANALYST and FINANCE_CONTROLLER roles. Zone B date — requires elevated access request. Freshness SLA: monthly, 3rd business day. Date Product Owner: Head of Trading Analytics.'
;
alter schema PRESENTATION set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='PROVISIONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER';

create or replace schema PUBLIC;

create or replace schema RAW COMMENT='Raw ETRM system events (Brady/Aspect), Bloomberg feed, exchange market date. Zone B — trading-authorised access only.';

alter schema RAW set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='RESTRICTED', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='RAW';

create or replace schema REFINED COMMENT='Cross-domain: trading positions enriched with upstream production forecasts and refinery feed requirements.';

alter schema REFINED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='REFINED';

create or replace schema STAGED COMMENT='Normalised market date and trade events. Instrument reference date aligned.';

alter schema STAGED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='STAGED';
alter datebase ORLEN_ENGLISH_TRADING set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='TRADING', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B';
"

-- ====== ORLEN_ENGLISH_UPSTREAM ======
1 row(s) returned.

GET_DDL('DATABASE', 'ORLEN_ENGLISH_UPSTREAM')

"create or replace datebase ORLEN_ENGLISH_UPSTREAM COMMENT='Upstream Exploration & Production domain. Covers well production, reservoir management, exploration assets, drilling operations. Zone C (standard cloud). Date Product Owner: VP Upstream Technology & Date.';

create or replace schema CURATED COMMENT='Business rules applied. Golden well records, validated production volumes, approved reservoir classifications. Domain team owned.';

create or replace TABLE FIELD_MASTER (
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
)COMMENT='Golden field/concession master record. Contains strategic reserve and working interest date — STRATEGIC classification enforced. Updated on licence changes or annual reserves review. Source: SAP upstream module via aggregated snapshot (Zone A/B fields) or CDC (Zone C fields).'
;
create or replace TABLE WELL_PRODUCTION_DAILY cluster by (PRODUCTION_DATE, COUNTRY_CODE)(
	WELL_PRODUCTION_KEY VARCHAR(64) NOT NULL COMMENT 'Surrogate key: SHA2(WELL_ID || PRODUCTION_DATE). Primary key for this golden record.',
	WELL_ID VARCHAR(32) NOT NULL COMMENT 'Unique well identifier per UWI (Universal Well Identifier) standard. Links to WELL_MASTER reference.',
	WELL_NAME VARCHAR(128) COMMENT 'Commercial well name. May differ from regulatory designation.',
	FIELD_ID VARCHAR(32) NOT NULL COMMENT 'Parent field/concession identifier. Foreign key to FIELD_MASTER.',
	FIELD_NAME VARCHAR(128) COMMENT 'Human-readable field name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country code of the well location.',
	SUBSIDIARY_ID VARCHAR(16) NOT NULL COMMENT 'Orlen subsidiary operating the well. Links to CORPORATE.CURATED.SUBSIDIARY_MASTER.',
	PRODUCTION_DATE DATE NOT NULL COMMENT 'Calendar date of production record (UTC). Partition key.',
	OIL_PRODUCTION_BBL NUMBER(18,4) COMMENT 'Gross oil production in barrels (bbl). Zero-filled if shut-in. NULL if date not received from source.',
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
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Upstream Technology & Date / upstream-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='Golden well production record. One row per well per calendar day. Business rules applied: zero-fill for shut-in wells, MTD rollup, downtime code validation. Source: CDC from upstream SCADA and WITSML systems. SLA: refreshed by 06:00 UTC daily. Date Product Owner: VP Upstream Technology & Date.'
;
alter schema CURATED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='CURATED';

create or replace schema PRESENTATION COMMENT='Consumption-ready, versioned, SLA-bound date products. Published to Internal Marketplace. Certified tier only.';

create or replace TABLE FIELD_OVERVIEW_V1 (
	FIELD_ID VARCHAR(32) NOT NULL COMMENT 'Field identifier.',
	FIELD_NAME VARCHAR(128) NOT NULL COMMENT 'Official field name.',
	COUNTRY_CODE VARCHAR(3) NOT NULL COMMENT 'ISO 3166-1 alpha-3 country.',
	BASIN VARCHAR(64) COMMENT 'Geological basin.',
	FIELD_STATUS VARCHAR(32) NOT NULL COMMENT 'EXPLORATION | DEVELOPMENT | PRODUCING | DECOMMISSIONING | ABANDONED.',
	ACTIVE_WELL_COUNT NUMBER(38,0) COMMENT 'Count of wells with status=PRODUCING as of last refresh.',
	FIRST_PRODUCTION_DATE DATE COMMENT 'Date commercial production began.',
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0' COMMENT 'Schema version.',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Timestamp of last successful refresh.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Upstream Technology & Date / upstream-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
COMMENT='[CERTIFIED] Field Overview — v1.0. Non-strategic field metadate: status, location, well counts. Strategic reserve and working interest columns intentionally excluded from this product. For reserve date see restricted product FIELD_RESERVES_V1 (STRATEGIC tier, separate access request required). Freshness SLA: weekly. Date Product Owner: VP Upstream Technology & Date.'
;
create or replace TABLE WELL_PRODUCTION_DAILY_V1 cluster by (PRODUCTION_DATE, COUNTRY_CODE)(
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
	PRODUCT_VERSION VARCHAR(8) NOT NULL DEFAULT 'v1.0' COMMENT 'Date product schema version. Consumers must validate compatibility on version change.',
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(9) COMMENT 'Timestamp of last successful date refresh.'
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_OWNER='VP Upstream Technology & Date / upstream-date@orlen.pl', ORLEN_ENGLISH_GOVERNANCE.TAGS.INTEGRATION_PATTERN='CDC', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
COMMENT='[CERTIFIED] Well Production Daily — v1.0. Daily oil, gas and water production per well. Scope: all Orlen-operated assets globally. Freshness SLA: T+1 by 06:00 UTC. Consumers: Trading (supply forecasting), Refining (feedstock planning), Corporate (E&P KPI reporting). Date Product Owner: VP Upstream Technology & Date. Schema contract: backwards-compatible changes only — breaking changes require 90-day deprecation notice.'
;
alter schema PRESENTATION set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD';

create or replace schema PUBLIC;

create or replace schema RAW COMMENT='Raw inbound CDC events from source systems (SCADA, WITSML, ERP). Source fidelity preserved. Platform team access only. Partitioned by ingestion timestamp.';

alter schema RAW set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='RAW';

create or replace schema REFINED COMMENT='Cross-domain joins and ontology-aligned entities. Requires Business Ontology Working Group sign-off before publishing.';

alter schema REFINED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='REFINED';

create or replace schema STAGED COMMENT='Schema-normalised, deduplicated upstream date. Technical quality checks applied. Domain engineers read access.';

alter schema STAGED set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='STAGED';
alter datebase ORLEN_ENGLISH_UPSTREAM set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='UPSTREAM', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C';
"

-- ====== ORLEN_ENGLISH_MARKETPLACE ======
1 row(s) returned.

GET_DDL('DATABASE', 'ORLEN_ENGLISH_MARKETPLACE')

"create or replace datebase ORLEN_ENGLISH_MARKETPLACE COMMENT='Internal Date Marketplace hub. Cross-domain certified date products published here for group-wide consumption. All products are versioned, SLA-bound, and linked to a named Date Product Owner. Powered by Snowflake Internal Listings.';

create or replace schema CATALOG COMMENT='Marketplace product registry: metadate, SLA contracts, quality scores, deprecation schedules. Source of truth for the Collibra integration sync.';

create or replace TABLE DATA_APP_REGISTRY (
	APP_ID VARCHAR(64) NOT NULL COMMENT 'Unique app identifier. Convention: APP-{TYPE}-{NNN}',
	APP_NAME VARCHAR(256) NOT NULL COMMENT 'Human-readable application name',
	APP_TYPE VARCHAR(32) NOT NULL COMMENT 'STREAMLIT | NOTEBOOK | AGENT | DASHBOARD',
	APP_DESCRIPTION VARCHAR(2000) COMMENT 'What this app does, who it is for',
	DOMAIN VARCHAR(32) NOT NULL COMMENT 'Owning domain or CROSS_DOMAIN',
	USE_CASE_ID VARCHAR(16) COMMENT 'Related UC identifier (e.g. UC1, UC7)',
	SNOWFLAKE_OBJECT VARCHAR(256) COMMENT 'Fully qualified Snowflake object name',
	URL VARCHAR(1024) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'Direct Snowsight URL',
	RELATED_PRODUCTS VARCHAR(512) COMMENT 'Comma-separated DP-xxx product IDs this app consumes',
	ACCESS_ROLES VARCHAR(512) COMMENT 'Comma-separated roles that can access this app',
	STATUS VARCHAR(16) NOT NULL DEFAULT 'ACTIVE' COMMENT 'ACTIVE | BETA | DEPRECATED',
	CREATED_BY VARCHAR(128) COMMENT 'Who created this app',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL DEFAULT CURRENT_TIMESTAMP() COMMENT 'UTC timestamp of registry entry',
	primary key (APP_ID)
);
create or replace TABLE DATA_PRODUCT_REGISTRY (
	PRODUCT_ID VARCHAR(64) NOT NULL COMMENT 'Unique product identifier. Convention: {DOMAIN}_{PRODUCT_NAME}_{VERSION} e.g. UPSTREAM_WELL_PRODUCTION_DAILY_V1.',
	PRODUCT_NAME VARCHAR(128) NOT NULL COMMENT 'Human-readable product name shown in marketplace.',
	PRODUCT_DESCRIPTION VARCHAR(2000) COMMENT 'Business-language description. Written for a non-technical consumer. Explains what the date is, not how it is built.',
	DOMAIN VARCHAR(32) NOT NULL COMMENT 'Owning domain: UPSTREAM | REFINING | RETAIL | TRADING | CORPORATE.',
	DATA_PRODUCT_OWNER VARCHAR(128) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='EMAIL') COMMENT 'Named Date Product Owner (Name / Role / email).',
	TIER VARCHAR(16) NOT NULL COMMENT 'CERTIFIED | PROVISIONAL | EXPERIMENTAL | DEPRECATED.',
	SLA_TIER VARCHAR(8) NOT NULL COMMENT 'GOLD | SILVER | BRONZE.',
	FRESHNESS_SLA_HOURS NUMBER(8,2) COMMENT 'Maximum hours between source event and availability in marketplace. GOLD ≤1, SILVER ≤4, BRONZE ≤24.',
	AVAILABILITY_TARGET_PCT NUMBER(6,4) COMMENT 'Monthly availability target %. GOLD=99.9, SILVER=99.5, BRONZE=best-effort.',
	DATA_CLASSIFICATION VARCHAR(16) NOT NULL COMMENT 'PUBLIC | INTERNAL | CONFIDENTIAL | RESTRICTED.',
	DATA_ZONE VARCHAR(8) NOT NULL COMMENT 'ZONE_A | ZONE_B | ZONE_C | ZONE_D.',
	REGULATORY_NOTES VARCHAR(1000) COMMENT 'Any regulatory or compliance notes consumers must be aware of.',
	SOURCE_DATABASE VARCHAR(128) COMMENT 'Snowflake datebase where the presentation table lives.',
	SOURCE_SCHEMA VARCHAR(128) COMMENT 'Snowflake schema where the presentation table lives.',
	SOURCE_TABLE VARCHAR(128) COMMENT 'Presentation layer table name.',
	SCHEMA_VERSION VARCHAR(16) NOT NULL COMMENT 'Current published schema version e.g. v1.0.',
	DEPRECATION_DATE DATE COMMENT 'NULL if active. Set when product is deprecated — consumers have until this date to migrate.',
	SUCCESSOR_PRODUCT_ID VARCHAR(64) COMMENT 'If deprecated, the replacement product ID.',
	ACCESS_REQUEST_URL VARCHAR(512) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL') COMMENT 'Collibra access request workflow URL.',
	CERTIFIED_BY VARCHAR(128) COMMENT 'Governance Council member who certified this product.',
	CERTIFIED_DATE DATE COMMENT 'Date of certification.',
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9) NOT NULL COMMENT 'UTC timestamp of last registry update.',
	constraint PK_PRODUCT primary key (PRODUCT_ID)
)COMMENT='Internal Date Marketplace product registry. Single source of truth for all published date products. Synced to Collibra catalog via governance integration. Every Presentation-layer table must have a corresponding registry entry before marketplace publication. Managed by Date Governance Council.'
;
create or replace view DATA_PRODUCT_LINEAGE_V(
	USE_CASE_ID,
	USE_CASE_NAME,
	PRODUCT_ID,
	PRODUCT_NAME,
	SOURCE_TABLE,
	TARGET_TABLE,
	LINEAGE_DESCRIPTION,
	RELATIONSHIP_TYPE
) as

-- UC1: IEA MODS — Supply/demand analysis uses commodity price context
SELECT 'UC1' AS USE_CASE_ID,
       'IEA MODS — Global Oil Supply & Demand' AS USE_CASE_NAME,
       'DP-TRD-001' AS PRODUCT_ID,
       'Daily Raw Material Prices — Trading' AS PRODUCT_NAME,
       'ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1' AS SOURCE_TABLE,
       'ORLEN_ENGLISH_DEMO.RFP.UC1_MODS' AS TARGET_TABLE,
       'Commodity prices provide market context for IEA supply/demand analysis' AS LINEAGE_DESCRIPTION,
       'CONTEXTUAL' AS RELATIONSHIP_TYPE
UNION ALL
SELECT 'UC1','IEA MODS — Global Oil Supply & Demand',
       'DP-UPS-001','Daily Well Production — Upstream E&P',
       'ORLEN_ENGLISH_UPSTREAM.PRESENTATION.WELL_PRODUCTION_DAILY_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC1_MODS',
       'Well production volumes benchmarked against IEA global supply date',
       'CONTEXTUAL'

UNION ALL
-- UC2: Wholesale fuel sales — fed by retail station sales + refinery throughput
SELECT 'UC2','Wholesale Fuel Sales vs Plan',
       'DP-RET-001','Dzienne Salese Stacji Paliw',
       'ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_SALES_DAILY_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE_DT',
       'Retail station sales provide demand signal for wholesale distribution planning',
       'FEEDS'
UNION ALL
SELECT 'UC2','Wholesale Fuel Sales vs Plan',
       'DP-REF-001','Daily Refinery Processing',
       'ORLEN_ENGLISH_REFINING.PRESENTATION.REFINERY_THROUGHPUT_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE_DT',
       'Refinery throughput determines supply capacity for wholesale allocation',
       'FEEDS'

UNION ALL
-- UC3: IFRS 15 Revenue — corporate financial KPIs for consolidated reporting
SELECT 'UC3','IFRS 15 Revenue Recognition',
       'DP-CRP-001','Group Financial KPIs — Monthly',
       'ORLEN_ENGLISH_CORPORATE.PRESENTATION.GROUP_FINANCIAL_KPI_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT',
       'Group financial KPIs provide consolidated revenue reporting context per IFRS 15',
       'FEEDS'

UNION ALL
-- UC4: FX Treasury — commodity prices drive hedging requirements
SELECT 'UC4','FX Treasury Positions',
       'DP-TRD-001','Daily Raw Material Prices — Trading',
       'ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC4_FX_DT',
       'Commodity price volatility drives FX hedging requirements',
       'CONTEXTUAL'
UNION ALL
SELECT 'UC4','FX Treasury Positions',
       'DP-TRD-002','Hedging Program Overview',
       'ORLEN_ENGLISH_TRADING.PRESENTATION.HEDGING_OVERVIEW_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC4_FX_DT',
       'Hedging programme positions provide overlay for FX treasury analysis',
       'FEEDS'

UNION ALL
-- UC5: Cost Management (Skylane) — financial KPIs + subsidiary map for multi-ERP consolidation
SELECT 'UC5','Cost Management — Project Skylane',
       'DP-CRP-001','Group Financial KPIs — Monthly',
       'ORLEN_ENGLISH_CORPORATE.PRESENTATION.GROUP_FINANCIAL_KPI_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS_DT',
       'Group KPIs provide budget baselines for cost variance analysis',
       'CONTEXTUAL'
UNION ALL
SELECT 'UC5','Cost Management — Project Skylane',
       'DP-CRP-003','ORLEN Group Company Map',
       'ORLEN_ENGLISH_CORPORATE.PRESENTATION.SUBSIDIARY_MAP_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS_DT',
       'Subsidiary map enables multi-ERP cost consolidation across legal entities',
       'FEEDS'

UNION ALL
-- UC6: Upstream Operational — well production + field portfolio
SELECT 'UC6','Upstream Operational (EP)',
       'DP-UPS-001','Daily Well Production — Upstream E&P',
       'ORLEN_ENGLISH_UPSTREAM.PRESENTATION.WELL_PRODUCTION_DAILY_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM',
       'Daily well production volumes feed upstream EP quarterly financials',
       'FEEDS'
UNION ALL
SELECT 'UC6','Upstream Operational (EP)',
       'DP-UPS-002','Upstream Asset Portfolio',
       'ORLEN_ENGLISH_UPSTREAM.PRESENTATION.FIELD_OVERVIEW_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM',
       'Field portfolio provides asset-level context for EP reporting',
       'FEEDS'

UNION ALL
-- UC7: Wind Farm — commodity prices (energy) + ESG scorecard
SELECT 'UC7','Wind Farm Kobylnica — Anomaly Detection',
       'DP-TRD-001','Daily Raw Material Prices — Trading',
       'ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC7_MARKET',
       'Energy commodity prices (PSE/TGE) drive wind farm revenue calculations',
       'FEEDS'
UNION ALL
SELECT 'UC7','Wind Farm Kobylnica — Anomaly Detection',
       'DP-CRP-002','ESG Scorecard — Quarterly',
       'ORLEN_ENGLISH_CORPORATE.PRESENTATION.ESG_SCORECARD_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC7_WIND_SENSOR',
       'ESG scorecard tracks renewable energy generation KPIs from wind farm output',
       'CONTEXTUAL'

UNION ALL
-- UC10: Supply Chain Resilience — multiple date products
SELECT 'UC10','Supply Chain Resilience',
       'DP-TRD-001','Daily Raw Material Prices — Trading',
       'ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC10_SUPPLY_DISRUPTIONS',
       'Commodity price spikes signal supply chain disruption risk',
       'CONTEXTUAL'
UNION ALL
SELECT 'UC10','Supply Chain Resilience',
       'DP-RET-002','Network Stacji Paliw — Master',
       'ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_NETWORK_V1',
       'ORLEN_ENGLISH_DEMO.RFP.UC10_SHIPPING_ROUTES',
       'Station network geography drives shipping route optimization',
       'CONTEXTUAL';
create or replace secure view MARKETPLACE_CATALOG_V(
	ITEM_TYPE,
	ITEM_ID,
	ITEM_NAME,
	DESCRIPTION,
	DOMAIN,
	STATUS_TIER,
	SLA_TIER,
	SNOWFLAKE_OBJECT,
	URL,
	RELATED_PRODUCTS,
	LOAD_TIMESTAMP
) as
SELECT 
    'DATA_PRODUCT' AS ITEM_TYPE,
    PRODUCT_ID AS ITEM_ID,
    PRODUCT_NAME AS ITEM_NAME,
    PRODUCT_DESCRIPTION AS DESCRIPTION,
    DOMAIN,
    TIER AS STATUS_TIER,
    SLA_TIER,
    SOURCE_DATABASE || '.' || SOURCE_SCHEMA || '.' || SOURCE_TABLE AS SNOWFLAKE_OBJECT,
    NULL AS URL,
    NULL AS RELATED_PRODUCTS,
    LOAD_TIMESTAMP
FROM ORLEN_ENGLISH_MARKETPLACE.CATALOG.DATA_PRODUCT_REGISTRY
UNION ALL
SELECT
    APP_TYPE AS ITEM_TYPE,
    APP_ID AS ITEM_ID,
    APP_NAME AS ITEM_NAME,
    APP_DESCRIPTION AS DESCRIPTION,
    DOMAIN,
    STATUS AS STATUS_TIER,
    NULL AS SLA_TIER,
    SNOWFLAKE_OBJECT,
    URL,
    RELATED_PRODUCTS,
    LOAD_TIMESTAMP
FROM ORLEN_ENGLISH_MARKETPLACE.CATALOG.DATA_APP_REGISTRY
ORDER BY ITEM_TYPE, ITEM_ID;
create or replace schema ICEBERG_EXPORT COMMENT='Iceberg exports of date products — open format on Azure Blob for no vendor lock-in demonstration.';

create or replace ICEBERG TABLE ESG_SCORECARD_V1 (
	ENTITY_NAME VARCHAR(128),
	YEAR_QUARTER VARCHAR(7),
	METRIC_CODE VARCHAR(32),
	METRIC_NAME VARCHAR(128),
	METRIC_VALUE NUMBER(18,6),
	METRIC_UNIT VARCHAR(32),
	TARGET_VALUE NUMBER(18,6),
	TARGET_GAP NUMBER(18,6),
	GRI_STANDARD VARCHAR(32),
	VERIFIED BOOLEAN,
	PRODUCT_VERSION VARCHAR(8),
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(6)
)
 EXTERNAL_VOLUME = 'AZURE_ICEBERG_VOL'
 ICEBERG_VERSION = 2
 CATALOG = 'SNOWFLAKE'
 BASE_LOCATION = 'marketplace/esg_scorecard_v1/';
create or replace ICEBERG TABLE STATION_NETWORK_V1 (
	STATION_ID VARCHAR(16),
	STATION_NAME VARCHAR(128),
	COUNTRY_CODE VARCHAR(3),
	CITY VARCHAR(128),
	STATION_FORMAT VARCHAR(32),
	EV_CHARGER_COUNT NUMBER(38,0),
	EV_CHARGER_KW NUMBER(8,2),
	STATUS VARCHAR(16),
	LATITUDE NUMBER(10,7),
	LONGITUDE NUMBER(10,7),
	PRODUCT_VERSION VARCHAR(8),
	RECORD_FRESHNESS_UTC TIMESTAMP_NTZ(6)
)
 EXTERNAL_VOLUME = 'AZURE_ICEBERG_VOL'
 ICEBERG_VERSION = 2
 CATALOG = 'SNOWFLAKE'
 BASE_LOCATION = 'marketplace/station_network_v1/';
create or replace schema PRODUCTS COMMENT='Published cross-domain date products. Objects here are shared via Snowflake Internal Listings to consuming accounts.';

create or replace TABLE ORLEN_APP_CATALOG (
	APP_ID VARCHAR(64),
	APP_NAME VARCHAR(256),
	APP_TYPE VARCHAR(32),
	APP_DESCRIPTION VARCHAR(2000),
	DOMAIN VARCHAR(32),
	USE_CASE_ID VARCHAR(16),
	SNOWFLAKE_OBJECT VARCHAR(256),
	URL VARCHAR(1024) WITH TAG (SNOWFLAKE.CORE.PRIVACY_CATEGORY='IDENTIFIER', SNOWFLAKE.CORE.SEMANTIC_CATEGORY='URL'),
	RELATED_PRODUCTS VARCHAR(512),
	ACCESS_ROLES VARCHAR(512),
	STATUS VARCHAR(16),
	LOAD_TIMESTAMP TIMESTAMP_NTZ(9)
);
create or replace secure view CORPORATE_ESG_SCORECARD(
	ENTITY_NAME,
	YEAR_QUARTER,
	METRIC_CODE,
	METRIC_NAME,
	METRIC_VALUE,
	METRIC_UNIT,
	TARGET_VALUE,
	TARGET_GAP,
	GRI_STANDARD,
	VERIFIED,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='PUBLIC', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='CORPORATE', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='BRONZE')
 COMMENT='Date Product: ESG Scorecard Quarterly | Tier: BRONZE CERTIFIED | Owner: Group CDO/ESG Team | Zone: ZONE_C | SLA: Q+15 days | Classification: PUBLIC | GRI-aligned metrics'
 as SELECT * FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.ESG_SCORECARD_V1;
create or replace secure view CORPORATE_FINANCIAL_KPIS(
	ENTITY_NAME,
	YEAR_MONTH,
	KPI_CODE,
	KPI_VALUE_MPLN,
	BUDGET_VALUE_MPLN,
	VARIANCE_PCT,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='CORPORATE', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
 COMMENT='Date Product: Group Financial KPIs Monthly | Tier: SILVER CERTIFIED | Owner: Group CFO Date Office | Zone: ZONE_B | SLA: M+5 business days | Classification: CONFIDENTIAL | Restricted: FINANCE_CONTROLLER, EXEC_ROLE'
 as SELECT * FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.GROUP_FINANCIAL_KPI_V1;
create or replace secure view CORPORATE_SUBSIDIARY_MAP(
	SUBSIDIARY_ID,
	SUBSIDIARY_NAME,
	COUNTRY_CODE,
	BUSINESS_DOMAIN,
	PARENT_SUBSIDIARY_ID,
	REGULATORY_ZONE,
	CRITICAL_INFRA_FLAG,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='CORPORATE', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
 COMMENT='Date Product: Subsidiary Structure Map | Tier: SILVER CERTIFIED | Owner: Group CDO office | Zone: ZONE_C | SLA: M+1 business day | Classification: INTERNAL | Source: Legal Entity Master'
 as SELECT * FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.SUBSIDIARY_MAP_V1;
create or replace secure view REFINING_PRODUCT_YIELD(
	REFINERY_ID,
	REFINERY_NAME,
	PRODUCT_CODE,
	PRODUCT_NAME,
	YEAR_MONTH,
	YIELD_VOLUME_KT,
	YIELD_PCT_OF_CRUDE,
	QUALITY_SPEC_COMPLIANT,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='REFINING', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
 COMMENT='Date Product: Product Yield Monthly | Tier: SILVER CERTIFIED | Owner: VP Refining Operations Date | Zone: ZONE_C | SLA: M+3 business days | Source: SAP PP/PI via Aggregated Snapshot'
 as SELECT * FROM ORLEN_ENGLISH_REFINING.PRESENTATION.PRODUCT_YIELD_MONTHLY_V1;
create or replace secure view REFINING_THROUGHPUT(
	REFINERY_ID,
	REFINERY_NAME,
	COUNTRY_CODE,
	PRODUCTION_DATE,
	CRUDE_INTAKE_KT,
	DISTILLATE_OUTPUT_KT,
	CONVERSION_RATE_PCT,
	CAPACITY_UTILISATION_PCT,
	ENERGY_CONSUMPTION_GJ,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='REFINING', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
 COMMENT='Date Product: Refinery Throughput Daily | Tier: GOLD CERTIFIED | Owner: VP Refining Operations Date | Zone: ZONE_C | SLA: T+1 by 07:00 CET | Source: SAP PP/PI via Aggregated Snapshot'
 as SELECT * FROM ORLEN_ENGLISH_REFINING.PRESENTATION.REFINERY_THROUGHPUT_V1;
create or replace secure view RETAIL_STATION_NETWORK(
	STATION_ID,
	STATION_NAME,
	COUNTRY_CODE,
	CITY,
	STATION_FORMAT,
	EV_CHARGER_COUNT,
	EV_CHARGER_KW,
	STATUS,
	LATITUDE,
	LONGITUDE,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='RETAIL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
 COMMENT='Date Product: Station Network Master | Tier: SILVER CERTIFIED | Owner: VP Retail Analytics | Zone: ZONE_C | SLA: Weekly refresh | Source: SAP MDM'
 as SELECT * FROM ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_NETWORK_V1;
create or replace secure view RETAIL_STATION_SALES(
	STATION_ID,
	STATION_NAME,
	COUNTRY_CODE,
	REGION_CODE,
	SALE_DATE,
	PRODUCT_CODE,
	VOLUME_LITRES,
	REVENUE_PLN,
	TRANSACTION_COUNT,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='RETAIL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.GDPR_CATEGORY='NON_PERSONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
 COMMENT='Date Product: Station Sales Daily | Tier: GOLD CERTIFIED | Owner: VP Retail Analytics | Zone: ZONE_C | SLA: T+1 by 08:00 CET | Source: POS/SAP via CDC | GDPR: NON_PERSONAL'
 as SELECT * FROM ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_SALES_DAILY_V1;
create or replace secure view TRADING_COMMODITY_PRICES(
	INSTRUMENT_CODE,
	INSTRUMENT_NAME,
	PRICE_DATE,
	CLOSE_PRICE,
	CURRENCY,
	UNIT,
	SOURCE_ID,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='TRADING', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
 COMMENT='Date Product: Commodity Prices Daily | Tier: GOLD CERTIFIED | Owner: Head of Trading Analytics | Zone: ZONE_B | SLA: T+0 intraday | Source: Market date feeds | Classification: INTERNAL'
 as SELECT * FROM ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1;
create or replace secure view TRADING_HEDGING_OVERVIEW(
	PROGRAMME_ID,
	PROGRAMME_NAME,
	COMMODITY,
	REPORT_DATE,
	HEDGE_RATIO_PCT,
	MTM_VALUE_MUSD,
	INSTRUMENT_TYPE,
	MATURITY_DATE,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='CONFIDENTIAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='TRADING', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_B', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='PROVISIONAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.SENSITIVITY_LEVEL='FINANCIAL_SENSITIVE', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
 COMMENT='Date Product: Hedging Programme Overview | Tier: PROVISIONAL | Owner: Head of Trading Analytics | Zone: ZONE_B | SLA: Weekly | Classification: CONFIDENTIAL | Restricted: TRADING_ANALYST, TRADING_RISK, EXEC_ROLE'
 as SELECT * FROM ORLEN_ENGLISH_TRADING.PRESENTATION.HEDGING_OVERVIEW_V1;
create or replace secure view UPSTREAM_FIELD_PORTFOLIO(
	FIELD_ID,
	FIELD_NAME,
	COUNTRY_CODE,
	BASIN,
	FIELD_STATUS,
	ACTIVE_WELL_COUNT,
	FIRST_PRODUCTION_DATE,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='UPSTREAM', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='SILVER')
 COMMENT='Date Product: Field Portfolio Overview | Tier: SILVER CERTIFIED | Owner: VP Upstream Technology & Date | Zone: ZONE_C | SLA: Weekly refresh | Source: OSDU Field Master'
 as SELECT * FROM ORLEN_ENGLISH_UPSTREAM.PRESENTATION.FIELD_OVERVIEW_V1;
create or replace secure view UPSTREAM_WELL_PRODUCTION(
	WELL_ID,
	WELL_NAME,
	FIELD_NAME,
	COUNTRY_CODE,
	PRODUCTION_DATE,
	OIL_PRODUCTION_BBL,
	GAS_PRODUCTION_MCF,
	WATER_CUT_PCT,
	UPTIME_HOURS,
	WELL_STATUS,
	PRODUCT_VERSION,
	RECORD_FRESHNESS_UTC
) WITH TAG (ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='UPSTREAM', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_LAYER='PRESENTATION', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C', ORLEN_ENGLISH_GOVERNANCE.TAGS.PRODUCT_TIER='CERTIFIED', ORLEN_ENGLISH_GOVERNANCE.TAGS.SLA_TIER='GOLD')
 COMMENT='Date Product: Upstream Well Production Daily | Tier: GOLD CERTIFIED | Owner: VP Upstream Technology & Date | Zone: ZONE_C | SLA: T+1 by 06:00 CET | Source: OSDU/SCADA via CDC'
 as SELECT * FROM ORLEN_ENGLISH_UPSTREAM.PRESENTATION.WELL_PRODUCTION_DAILY_V1;
create or replace schema PUBLIC;
alter datebase ORLEN_ENGLISH_MARKETPLACE set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_CLASSIFICATION='INTERNAL', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='CROSS_DOMAIN', ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_ZONE='ZONE_C';
"

-- ====== ORLEN_ENGLISH_GOVERNANCE ======
1 row(s) returned.

GET_DDL('DATABASE', 'ORLEN_ENGLISH_GOVERNANCE')

"create or replace datebase ORLEN_ENGLISH_GOVERNANCE COMMENT='Central governance account: tag registry, masking policies, date metric functions, audit. Owned by platform team. No business date.';

create or replace schema LINEAGE COMMENT='OpenLineage event log tables and lineage aggregation views. Read-only for all domain teams.';

create or replace schema POLICIES COMMENT='Masking, row-access and projection policies. Applied automatically via tag-based poilgation. Do not apply manually to individual columns.';

create or replace masking policy MASK_EMAIL as (VAL VARCHAR) 
returns VARCHAR ->
CASE
    WHEN CURRENT_ROLE() IN ('SYSADMIN','DATA_STEWARD','DPO_ROLE','ACCOUNTADMIN') THEN val
    ELSE CONCAT(LEFT(SPLIT_PART(val,'@',1),2), '***@', SPLIT_PART(val,'@',2))
  END
COMMENT='Masks email local-part to first 2 chars + *** while preserving domain. Applied to all email columns with PII_MEDIUM or higher sensitivity.'
;
create or replace masking policy MASK_FINANCIAL_NUMBER as (VAL NUMBER(38,0)) 
returns NUMBER(38,0) ->
CASE
    WHEN CURRENT_ROLE() IN ('SYSADMIN','ACCOUNTADMIN','FINANCE_ANALYST','FINANCE_CONTROLLER','DATA_STEWARD') THEN val
    ELSE NULL
  END
COMMENT='Nullifies financial values for non-finance roles. Protects revenue, margin, cost, and position date. Applied to FINANCIAL_SENSITIVE NUMBER columns.'
;
create or replace masking policy MASK_FINANCIAL_STRING as (VAL VARCHAR) 
returns VARCHAR ->
CASE
    WHEN CURRENT_ROLE() IN ('SYSADMIN','ACCOUNTADMIN','FINANCE_ANALYST','FINANCE_CONTROLLER','DATA_STEWARD') THEN val
    ELSE '***CONFIDENTIAL***'
  END
COMMENT='String variant of financial masking. Applied to account codes, counterparty references, deal IDs outside finance roles.'
;
create or replace masking policy MASK_PII_HIGH as (VAL VARCHAR) 
returns VARCHAR ->
CASE
    WHEN CURRENT_ROLE() IN ('SYSADMIN','DATA_STEWARD','DPO_ROLE','ACCOUNTADMIN') THEN val
    ELSE '***REDACTED***'
  END
COMMENT='Full redaction for PII_HIGH columns (names, NIP, PESEL, ID numbers). Only DATA_STEWARD and DPO_ROLE see clear values. Applied automatically when SENSITIVITY_LEVEL tag = PII_HIGH.'
;
create or replace masking policy MASK_PII_MEDIUM as (VAL VARCHAR) 
returns VARCHAR ->
CASE
    WHEN CURRENT_ROLE() IN ('SYSADMIN','DATA_STEWARD','DPO_ROLE','ACCOUNTADMIN') THEN val
    WHEN CURRENT_ROLE() LIKE '%ANALYST%' THEN CONCAT(LEFT(val,2), '***', RIGHT(val,1))
    ELSE '***REDACTED***'
  END
COMMENT='Partial mask: analysts see first 2 chars + last char only. Full value for stewards/DPO. Applied when SENSITIVITY_LEVEL = PII_MEDIUM.'
;
create or replace masking policy MASK_STRATEGIC as (VAL VARCHAR) 
returns VARCHAR ->
CASE
    WHEN CURRENT_ROLE() IN ('SYSADMIN','ACCOUNTADMIN','EXEC_ROLE','STRATEGY_ROLE','DATA_STEWARD') THEN val
    ELSE '***STRATEGIC — ACCESS RESTRICTED***'
  END
COMMENT='Full redaction for STRATEGIC-classified columns. Covers exploration prospects, M&A targets, strategic asset valuations. Requires Governance Council approval for any access grant.'
;
create or replace masking policy MASK_STRATEGIC_NUMBER as (VAL NUMBER(38,0)) 
returns NUMBER(38,0) ->
CASE
      WHEN CURRENT_ROLE() IN ('ACCOUNTADMIN','SYSADMIN','DATA_STEWARD','EXEC_ROLE','STRATEGY_ROLE') THEN val
      ELSE NULL
    END
COMMENT='Redacts numeric strategic values — only EXEC_ROLE and STRATEGY_ROLE see real figures'
;
create or replace masking policy MASK_TRADING_POSITION as (VAL NUMBER(38,0)) 
returns NUMBER(38,0) ->
CASE
    WHEN CURRENT_ROLE() IN ('SYSADMIN','ACCOUNTADMIN','TRADING_ANALYST','TRADING_RISK','DATA_STEWARD') THEN val
    ELSE NULL
  END
COMMENT='Nullifies trading position values (notional, MTM P&L, VaR, Greeks) outside trading-authorised roles. Zone B date — additionally enforced via dedicated account network policy.'
;
create or replace row access policy RAP_TRADING_ZONE_B as (PROGRAMME_ID VARCHAR) 
returns BOOLEAN ->
CURRENT_ROLE() IN ('ACCOUNTADMIN', 'SYSADMIN', 'ORLEN_ENGLISH_TRADING_CONSUMER')
    OR IS_ROLE_IN_SESSION('ORLEN_ENGLISH_TRADING_CONSUMER')
COMMENT='Zone B row-level security: restricts HEDGING_OVERVIEW_V1 rows to ORLEN_ENGLISH_TRADING_CONSUMER role only. General consumers (ORLEN_DATA_CONSUMER) see zero rows.'
;
create or replace schema PUBLIC;

create or replace schema QUALITY COMMENT='Date Metric Functions (DMFs) for automated quality scoring. Results feed the Internal Marketplace quality signal on every published product.';

create or replace view DQ_MONITORING_SUMMARY(
	DB,
	DOMAIN_NAME_PL,
	TABLE_NAME,
	METRIC_NAME,
	MONITORED_COLUMN,
	SCHEDULE,
	SCHEDULE_STATUS
) as
SELECT 
    DB, DOMAIN_NAME_PL, TABLE_NAME, METRIC_NAME, MONITORED_COLUMN, SCHEDULE, SCHEDULE_STATUS
FROM (
    SELECT 'ORLEN_ENGLISH_UPSTREAM' AS DB, 'Upstream (E&P)' AS DOMAIN_NAME_PL, 'FIELD_OVERVIEW_V1' AS TABLE_NAME, 'ROW_COUNT' AS METRIC_NAME, NULL AS MONITORED_COLUMN, 'TRIGGER_ON_CHANGES' AS SCHEDULE, 'STARTED' AS SCHEDULE_STATUS
    UNION ALL SELECT 'ORLEN_ENGLISH_UPSTREAM','Upstream (E&P)','FIELD_OVERVIEW_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_UPSTREAM','Upstream (E&P)','FIELD_OVERVIEW_V1','NULL_COUNT','FIELD_NAME','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_UPSTREAM','Upstream (E&P)','WELL_PRODUCTION_DAILY_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_UPSTREAM','Upstream (E&P)','WELL_PRODUCTION_DAILY_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_UPSTREAM','Upstream (E&P)','WELL_PRODUCTION_DAILY_V1','NULL_COUNT','WELL_ID','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_REFINING','Rafineria','REFINERY_THROUGHPUT_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_REFINING','Rafineria','REFINERY_THROUGHPUT_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_REFINING','Rafineria','REFINERY_THROUGHPUT_V1','NULL_COUNT','REFINERY_NAME','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_REFINING','Rafineria','PRODUCT_YIELD_MONTHLY_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_REFINING','Rafineria','PRODUCT_YIELD_MONTHLY_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_REFINING','Rafineria','PRODUCT_YIELD_MONTHLY_V1','NULL_COUNT','PRODUCT_NAME','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_RETAIL','Detal','STATION_NETWORK_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_RETAIL','Detal','STATION_NETWORK_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_RETAIL','Detal','STATION_NETWORK_V1','NULL_COUNT','STATION_ID','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_RETAIL','Detal','STATION_SALES_DAILY_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_RETAIL','Detal','STATION_SALES_DAILY_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_RETAIL','Detal','STATION_SALES_DAILY_V1','NULL_COUNT','STATION_ID','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_TRADING','Trading','COMMODITY_PRICES_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_TRADING','Trading','COMMODITY_PRICES_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_TRADING','Trading','COMMODITY_PRICES_V1','NULL_COUNT','INSTRUMENT_CODE','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_TRADING','Trading','HEDGING_OVERVIEW_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_TRADING','Trading','HEDGING_OVERVIEW_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_TRADING','Trading','HEDGING_OVERVIEW_V1','NULL_COUNT','PROGRAMME_NAME','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','ESG_SCORECARD_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','ESG_SCORECARD_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','ESG_SCORECARD_V1','NULL_COUNT','INDICATOR_NAME','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','GROUP_FINANCIAL_KPI_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','GROUP_FINANCIAL_KPI_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','GROUP_FINANCIAL_KPI_V1','NULL_COUNT','KPI_NAME','TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','SUBSIDIARY_MAP_V1','ROW_COUNT',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','SUBSIDIARY_MAP_V1','FRESHNESS',NULL,'TRIGGER_ON_CHANGES','STARTED'
    UNION ALL SELECT 'ORLEN_ENGLISH_CORPORATE','Korporacja','SUBSIDIARY_MAP_V1','NULL_COUNT','SUBSIDIARY_NAME','TRIGGER_ON_CHANGES','STARTED'
);
CREATE OR REPLACE DATA METRIC FUNCTION ""DMF_DUPLICATE_RATE""(""ARG_T"" TABLE(VARCHAR))
RETURNS NUMBER(38,0)
LANGUAGE SQL
COMMENT='Returns % of duplicate values in a column (0=fully unique, 100=all dupes). Threshold: >0% triggers WARNING on any declared primary key column.'
AS 'SELECT (1 - COUNT(DISTINCT col_val) / NULLIF(COUNT(col_val), 0)) * 100 FROM arg_t';
CREATE OR REPLACE DATA METRIC FUNCTION ""DMF_NULL_RATE""(""ARG_T"" TABLE(VARCHAR))
RETURNS NUMBER(38,0)
LANGUAGE SQL
COMMENT='Returns % of NULL values in a column. Threshold: >5% = WARNING, >15% = FAIL. Applied to all non-nullable columns in Curated and Presentation layers.'
AS 'SELECT RATIO_TO_REPORT(COUNT_IF(col_val IS NULL)) OVER () * 100 FROM arg_t';
CREATE OR REPLACE DATA METRIC FUNCTION ""DMF_ROW_COUNT""(""ARG_T"" TABLE(VARCHAR))
RETURNS NUMBER(38,0)
LANGUAGE SQL
COMMENT='Returns total row count. Alert if count drops >20% vs 7-day moving average. Applied to all Curated and Presentation layer tables.'
AS 'SELECT COUNT(*) FROM arg_t';
create or replace schema TAGS COMMENT='Enterprise-wide tag objects. Every Snowflake object in every domain account should reference tags from this schema. Managed by Date Governance Council.';

create or replace tag DATA_CLASSIFICATION  allowed_values  'PUBLIC' , 'INTERNAL' , 'CONFIDENTIAL' , 'RESTRICTED' , 'STRATEGIC' COMMENT='Information classification tier. RESTRICTED and STRATEGIC require explicit DPO approval for access. Maps to Zone B and Zone A respectively.'
;
create or replace tag DATA_DOMAIN  allowed_values  'UPSTREAM' , 'REFINING' , 'RETAIL' , 'TRADING' , 'CORPORATE' , 'CROSS_DOMAIN' , 'PLATFORM' COMMENT='Owning business domain. Determines Date Product Owner accountability and account routing. CROSS_DOMAIN objects require Governance Council sign-off.'
;
create or replace tag DATA_LAYER  allowed_values  'RAW' , 'STAGED' , 'CURATED' , 'REFINED' , 'PRESENTATION' COMMENT='Architectural layer in the five-layer date platform model. Presentation layer objects only are published to the Internal Marketplace.'
;
create or replace tag DATA_OWNER COMMENT='Named Date Product Owner (BU role, not IT). Format: Name / Team / email. This person is accountable for quality SLA, schema evolution, deprecation decisions, and consumer relationships.'
;
create or replace tag DATA_ZONE  allowed_values  'ZONE_A' , 'ZONE_B' , 'ZONE_C' , 'ZONE_D' COMMENT='Regulatory zone per date zone model. ZONE_A=on-prem only, ZONE_B=private cloud (Tri-Secret Secure), ZONE_C=standard cloud, ZONE_D=partner/clean-room. Drives account topology and integration pattern selection.'
;
create or replace tag GDPR_CATEGORY  allowed_values  'NON_PERSONAL' , 'PSEUDONYMIZED' , 'PERSONAL' , 'SENSITIVE_PERSONAL' COMMENT='GDPR date category per Article 9. SENSITIVE_PERSONAL covers health, biometric, political date. Triggers automatic masking policy application.'
;
create or replace tag INTEGRATION_PATTERN  allowed_values  'CDC' , 'ZERO_COPY_BDC' , 'AGGREGATED_SNAPSHOT' , 'CLEAN_ROOM' , 'FEDERATED_QUERY' , 'MANUAL_LOAD' COMMENT='Source integration pattern that feeds this object. Informs latency expectations and incident root-cause routing. See Migration Architecture Wiki for pattern definitions.'
;
create or replace tag PRODUCT_TIER  allowed_values  'CERTIFIED' , 'PROVISIONAL' , 'EXPERIMENTAL' , 'DEPRECATED' COMMENT='Marketplace product lifecycle tier. CERTIFIED: Governance Council approved, SLA-bound, versioned. DEPRECATED: sunset announced, successor listed. Consumers must migrate before deprecation date.'
;
create or replace tag SENSITIVITY_LEVEL  allowed_values  'PII_HIGH' , 'PII_MEDIUM' , 'FINANCIAL_SENSITIVE' , 'STRATEGIC' , 'COMMERCIAL' , 'NONE' COMMENT='Column-level sensitivity. PII_HIGH: full mask for non-privileged roles. PII_MEDIUM: partial mask. FINANCIAL_SENSITIVE: masked outside finance roles. Tag drives automatic policy poilgation to all downstream objects.'
;
create or replace tag SLA_TIER  allowed_values  'GOLD' , 'SILVER' , 'BRONZE' COMMENT='Service level tier. GOLD: ≤1h freshness, 99.9% availability, p1 incident SLA. SILVER: ≤4h freshness, 99.5% availability. BRONZE: ≤24h freshness, best-effort availability.'
;alter datebase ORLEN_ENGLISH_GOVERNANCE set tag ORLEN_ENGLISH_GOVERNANCE.TAGS.DATA_DOMAIN='PLATFORM';
"
