-- ============================================================================
-- UC12 — CSIRE Monitor: Snowflake Setup Script
-- ============================================================================
-- Creates the CSIRE schema, 6 tables, stage folder, and Streamlit object.
-- Run with: snow sql -c SFSEEUROPE_ME_DEMO_603 -f setup.sql
-- ============================================================================

USE ROLE ACCOUNTADMIN;
USE DATABASE ORLEN_ENGLISH_DEMO;

-- ── Schema ──────────────────────────────────────────────────────────────────
CREATE SCHEMA IF NOT EXISTS CSIRE
  COMMENT = 'Centralny System Informacji Rynku Energii — mock data for UC12 dashboard';

USE SCHEMA CSIRE;

-- ── Tables ──────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS KPI_DAILY (
    KPI_ID        NUMBER(38,0) AUTOINCREMENT START 1 INCREMENT 1 NOORDER,
    CALC_DATE     DATE NOT NULL,
    PROCESS_CODE  VARCHAR(10) NOT NULL  COMMENT '6.1/6.2/6.2ZS/7.2/PROC',
    PERIOD_TYPE   VARCHAR(5)  NOT NULL  COMMENT '1d/5d/1m/6m',
    KPI_TYPE      VARCHAR(20) NOT NULL  COMMENT 'COMPLETENESS/TIMELINESS/CORRECTNESS',
    NUMERATOR     NUMBER(12,0),
    DENOMINATOR   NUMBER(12,0),
    KPI_VALUE     NUMBER(8,4)           COMMENT 'Percentage 0-100',
    TARGET_VALUE  NUMBER(8,4)           COMMENT 'Regulatory target threshold',
    IS_COMPLIANT  BOOLEAN,
    OSD_CODE      VARCHAR(10),
    DETAILS_JSON  VARIANT               COMMENT 'Breakdown details',
    CREATED_AT    TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
) COMMENT = 'Dzienne wartosci KPI CSIRE: Kompletnosc, Terminowosc, Poprawnosc';

CREATE TABLE IF NOT EXISTS PP_MASTER (
    PP_ID                       VARCHAR(20) NOT NULL,
    PP_NAME                     VARCHAR(100),
    OSD_CODE                    VARCHAR(10) COMMENT 'Operator Systemu Dystrybucyjnego',
    SE_CODE                     VARCHAR(10) COMMENT 'Sprzedawca Energii',
    REGION                      VARCHAR(50),
    CITY                        VARCHAR(100),
    PL_096_TYP_UKLADU          VARCHAR(10) COMMENT 'Typ ukladu pomiarowo-rozliczeniowego',
    PL_095_STATUS_PRZYLACZENIA  VARCHAR(5)  COMMENT 'Status przylaczenia PP',
    PL_082_STATUS_FIZYCZNY      VARCHAR(10) COMMENT 'Status fizyczny dostaw',
    PL_099_METODA_POMIARU       VARCHAR(5)  COMMENT 'Metoda pomiaru',
    PL_069_OKRES_ROZLICZENIOWY  VARCHAR(10) COMMENT 'Okres rozliczeniowy',
    PL_READING_SCHEDULE         VARCHAR(10) COMMENT 'Harmonogram odczytu',
    HAS_LATE_UPDATE             BOOLEAN DEFAULT FALSE COMMENT 'Conventional meter exempt until 2026-07-01',
    INSTALLED_DATE              DATE,
    TARIFF_GROUP                VARCHAR(10),
    CONTRACTED_POWER_KW         NUMBER(10,2),
    IS_ACTIVE                   BOOLEAN DEFAULT TRUE,
    CREATED_AT                  TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    UPDATED_AT                  TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
) COMMENT = 'Rejestr Punktow Pomiarowych (PP) z atrybutami CSIRE';

CREATE TABLE IF NOT EXISTS PROCESS_MESSAGES (
    MSG_ID            NUMBER(38,0) AUTOINCREMENT START 1 INCREMENT 1 NOORDER,
    SWI_MSG_CODE      VARCHAR(30) NOT NULL COMMENT 'e.g. 2.2.1.1, 7.5.1.1',
    PROCESS_NAME      VARCHAR(100),
    SENDER_TYPE       VARCHAR(10) COMMENT 'OSD/SE/OIRE',
    SENDER_CODE       VARCHAR(20),
    RECEIVER_TYPE     VARCHAR(10),
    RECEIVER_CODE     VARCHAR(20),
    PP_ID             VARCHAR(20),
    MSG_TIMESTAMP     TIMESTAMP_NTZ,
    DEADLINE_TIMESTAMP TIMESTAMP_NTZ,
    WTE_STATUS        VARCHAR(30) COMMENT 'Na czas/Przeterminowane',
    MSG_CONTENT_TYPE  VARCHAR(50),
    VALIDATION_STATUS VARCHAR(20) COMMENT 'VALID/INVALID/PENDING',
    ERROR_CODES       VARCHAR(500),
    CREATED_AT        TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
) COMMENT = 'Monitor komunikatow SWI - procesy skladowe';

CREATE TABLE IF NOT EXISTS BILLING_READINGS (
    READING_ID             NUMBER(38,0) AUTOINCREMENT START 1 INCREMENT 1 NOORDER,
    PP_ID                  VARCHAR(20) NOT NULL,
    BILLING_PERIOD_CODE    VARCHAR(10) COMMENT 'CK0603-CK0609',
    PERIOD_START           DATE,
    PERIOD_END             DATE,
    READING_DATE           DATE,
    ENERGY_TOTAL_KWH       NUMBER(14,2),
    ENERGY_PEAK_KWH        NUMBER(14,2),
    ENERGY_OFFPEAK_KWH     NUMBER(14,2),
    SWI_MSG_ID             VARCHAR(30) COMMENT '6.2.1.1',
    SUBMISSION_TIMESTAMP   TIMESTAMP_NTZ,
    DEADLINE_TIMESTAMP     TIMESTAMP_NTZ COMMENT '42 days after period end',
    IS_ON_TIME             BOOLEAN,
    CSIRE_STATUS           VARCHAR(20),
    IS_SUPPLIER_CHANGE     BOOLEAN DEFAULT FALSE COMMENT '6.2 ZS - zmiana sprzedawcy',
    SUPPLIER_CHANGE_DATE   DATE,
    CREATED_AT             TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
) COMMENT = 'Proces 6.2 - Odczyty rozliczeniowe';

CREATE TABLE IF NOT EXISTS DAILY_PROFILES (
    PROFILE_ID             NUMBER(38,0) AUTOINCREMENT START 1 INCREMENT 1 NOORDER,
    PP_ID                  VARCHAR(20) NOT NULL,
    PROFILE_DATE           DATE NOT NULL,
    INTERVAL_START         TIMESTAMP_NTZ NOT NULL,
    INTERVAL_END           TIMESTAMP_NTZ NOT NULL,
    ENERGY_KWH             NUMBER(12,4),
    REACTIVE_KVARH         NUMBER(12,4),
    QUALITY_FLAG           VARCHAR(5) COMMENT 'M=Measured, E=Estimated, N=Not available',
    SWI_MSG_ID             VARCHAR(30) COMMENT 'SWI message ref: 6.1.1.1',
    SUBMISSION_TIMESTAMP   TIMESTAMP_NTZ,
    DEADLINE_TIMESTAMP     TIMESTAMP_NTZ COMMENT 'n+1 07:00',
    IS_ON_TIME             BOOLEAN,
    CSIRE_STATUS           VARCHAR(20) COMMENT 'SUBMITTED/ACCEPTED/REJECTED/CORRECTED',
    R1_TIMESTAMP           TIMESTAMP_NTZ COMMENT 'Rejection timestamp (6.1.1.2)',
    R2_TIMESTAMP           TIMESTAMP_NTZ COMMENT 'Confirmation timestamp (6.1.1.3)',
    REJECTION_REASON       VARCHAR(200),
    CREATED_AT             TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
) COMMENT = 'Proces 6.1 - Dobowe profile zuzycia energii';

CREATE TABLE IF NOT EXISTS DATA_REQUESTS (
    REQUEST_ID             NUMBER(38,0) AUTOINCREMENT START 1 INCREMENT 1 NOORDER,
    REQUEST_CODE           VARCHAR(30) COMMENT '7.2.1.1 REQ',
    REQUESTOR_TYPE         VARCHAR(10) COMMENT 'SE/OSD/POB/UU',
    REQUESTOR_CODE         VARCHAR(20),
    PP_ID                  VARCHAR(20),
    REQUEST_TIMESTAMP      TIMESTAMP_NTZ,
    REQUEST_TYPE           VARCHAR(50) COMMENT 'Type of data requested',
    RESPONSE_CODE          VARCHAR(30) COMMENT '7.2.1.2 or 7.2.1.4',
    RESPONSE_TYPE          VARCHAR(20) COMMENT 'NOTF_REJECT/NOTF_SHARE',
    RESPONSE_TIMESTAMP     TIMESTAMP_NTZ,
    REJECTION_REASON_CODE  VARCHAR(10) COMMENT 'CE205=no consent, etc.',
    IS_ON_TIME             BOOLEAN,
    DEADLINE_TIMESTAMP     TIMESTAMP_NTZ,
    CREATED_AT             TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
) COMMENT = 'Proces 7.2 - Udostepnianie danych na wniosek';


-- ── Streamlit deployment ────────────────────────────────────────────────────
-- Run these after PUT-ing files to stage:

-- PUT 'file://streamlit_app.py'      @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
-- PUT 'file://environment.yml'       @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
-- PUT 'file://utils/__init__.py'     @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
-- PUT 'file://utils/orlen_theme.py'  @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;
-- PUT 'file://utils/orlen_logo.py'   @ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire/utils/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;

CREATE OR REPLACE STREAMLIT ORLEN_ENGLISH_DEMO.RFP.UC12_CSIRE
  ROOT_LOCATION = '@ORLEN_ENGLISH_DEMO.RFP.RFP_STAGE/uc12_csire'
  MAIN_FILE = '/streamlit_app.py'
  QUERY_WAREHOUSE = 'ORLEN_DEV'
  COMMENT = 'UC12 — CSIRE Monitor';
