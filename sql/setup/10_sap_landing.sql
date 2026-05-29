-- ══════════════════════════════════════════════════════════════
-- ORLEN Data Platform — Step 10: SAP Landing Layer (CDC Simulation)
-- Creates SAP_LANDING schema with SAP FI FAGLFLEXA table
-- and UC3 mapping table.
-- NOTE: In production these would be Iceberg tables with
--       CATALOG='SNOWFLAKE' on an External Volume (Azure Blob).
--       Using regular tables with CHANGE_TRACKING=TRUE as fallback
--       since no External Volume is provisioned in this demo account.
-- Account: SFSEEUROPE-ME_DEMO_603
-- ══════════════════════════════════════════════════════════════

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE ORLEN_DEV;
USE DATABASE ORLEN_ENGLISH_DEMO;

-- ── Schema ──────────────────────────────────────────────────
CREATE SCHEMA IF NOT EXISTS ORLEN_ENGLISH_DEMO.SAP_LANDING
    COMMENT = 'Warstwa ladowania SAP CDC (symulacja Iceberg) | SAP CDC landing layer simulation. Source: SAP ECC/S4HANA FI/CO modules.';

USE SCHEMA SAP_LANDING;

-- ── SAP FI: FAGLFLEXA — General Ledger Actual Line Items ────
-- This is the primary SAP table for UC3 revenue recognition.
-- In production: Iceberg table with CDC from SAP via Kafka/Fivetran.
CREATE OR REPLACE TABLE ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_FAGLFLEXA (
    -- SAP key fields
    RCLNT       VARCHAR(3)      NOT NULL  COMMENT 'Mandant SAP / SAP Client',
    RBUKRS      VARCHAR(4)      NOT NULL  COMMENT 'Kod spolki / Company Code (e.g. 1000=ORLEN SA)',
    GJAHR       NUMBER(4,0)     NOT NULL  COMMENT 'Rok obrotowy / Fiscal Year',
    BELNR       VARCHAR(10)     NOT NULL  COMMENT 'Numer dokumentu / Document Number',
    BUZEI       NUMBER(3,0)     NOT NULL  COMMENT 'Pozycja dokumentu / Line Item Number',
    -- Posting details
    BUDAT       DATE            NOT NULL  COMMENT 'Data ksiegowania / Posting Date',
    BLDAT       DATE                      COMMENT 'Data dokumentu / Document Date',
    MONAT       NUMBER(2,0)     NOT NULL  COMMENT 'Okres obrachunkowy / Fiscal Period (1-12)',
    BLART       VARCHAR(2)      NOT NULL  COMMENT 'Typ dokumentu / Document Type (SA=GL, DR=Customer, KR=Vendor)',
    -- Account assignment
    HKONT       VARCHAR(10)     NOT NULL  COMMENT 'Konto KG / G/L Account Number',
    PRCTR       VARCHAR(10)               COMMENT 'Centrum zysku / Profit Center',
    SEGMENT     VARCHAR(10)               COMMENT 'Segment sprawozdawczy / Reporting Segment',
    KOSTL       VARCHAR(10)               COMMENT 'Centrum kosztow / Cost Center',
    -- Amounts
    DMBTR       NUMBER(15,2)    NOT NULL  COMMENT 'Kwota w walucie lokalnej / Amount in Local Currency [PLN]',
    WRBTR       NUMBER(15,2)              COMMENT 'Kwota w walucie dokumentu / Amount in Document Currency',
    WAERS       VARCHAR(5)      DEFAULT 'PLN' COMMENT 'Waluta dokumentu / Document Currency',
    -- Debit/Credit indicator
    DRCRK       VARCHAR(1)      NOT NULL  COMMENT 'Wskaznik Wn/Ma / Debit(S)/Credit(H) Indicator',
    -- Text
    SGTXT       VARCHAR(50)               COMMENT 'Tekst pozycji / Item Text',
    -- CDC metadata
    CDC_TIMESTAMP TIMESTAMP_NTZ NOT NULL  COMMENT 'Znacznik czasu CDC / CDC ingestion timestamp',
    CDC_OPERATION VARCHAR(1)    NOT NULL  COMMENT 'Operacja CDC: I=Insert, U=Update, D=Delete'
)
CHANGE_TRACKING = TRUE
CLUSTER BY (BUDAT, SEGMENT)
COMMENT = 'SAP FI FAGLFLEXA — Pozycje KG (symulacja CDC) | G/L Actual Line Items (CDC simulation). Zrodlo: SAP ECC FI modul. W produkcji: tabela Iceberg z CDC via Kafka.';

-- ── UC3 Mapping: SAP GL Account → IFRS 15 Segment/Obligation ─
CREATE OR REPLACE TABLE ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC3_MAPPING (
    HKONT           VARCHAR(10)   NOT NULL  COMMENT 'Konto KG / G/L Account',
    PRCTR           VARCHAR(10)   NOT NULL  COMMENT 'Centrum zysku / Profit Center',
    UC3_SEGMENT     VARCHAR(50)   NOT NULL  COMMENT 'Segment UC3 (Downstream/Upstream/Energy/Retail)',
    UC3_SUBSEGMENT  VARCHAR(100)  NOT NULL  COMMENT 'Podsegment UC3 (Retail Fuel, Oil Production, etc.)',
    OBLIGATION_TYPE VARCHAR(50)   NOT NULL  COMMENT 'Typ zobowiazania MSSF 15 / IFRS 15 Obligation Type',
    REVENUE_FLAG    BOOLEAN       DEFAULT TRUE  COMMENT 'TRUE = konto przychodowe / revenue account',
    ASSET_FLAG      BOOLEAN       DEFAULT FALSE COMMENT 'TRUE = aktywo kontraktowe / contract asset',
    LIABILITY_FLAG  BOOLEAN       DEFAULT FALSE COMMENT 'TRUE = zobowiazanie kontraktowe / contract liability',
    DEFERRED_FLAG   BOOLEAN       DEFAULT FALSE COMMENT 'TRUE = przychod odroczony / deferred revenue',
    PRIMARY KEY (HKONT, PRCTR)
)
COMMENT = 'Mapowanie kont SAP → segmenty MSSF 15 UC3 | SAP GL account to IFRS 15 segment mapping for UC3 Revenue Segmentation';
