-- ══════════════════════════════════════════════════════════════
-- ORLEN Data Platform — Step 11: Dynamic Tables (UC3)
-- Creates UC3_REVENUE_DT — Dynamic Table that transforms
-- SAP FAGLFLEXA line items into IFRS 15 revenue segmentation.
-- Lineage: SAP_LANDING.SAP_FAGLFLEXA → RFP.UC3_REVENUE_DT
-- Account: SFSEEUROPE-ME_DEMO_603
-- ══════════════════════════════════════════════════════════════

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE ORLEN_DEV;
USE DATABASE ORLEN_ENGLISH_DEMO;
USE SCHEMA RFP;

-- ── Dynamic Table: UC3_REVENUE_DT ───────────────────────────
-- Aggregates SAP G/L line items monthly by IFRS 15 segment.
-- TARGET_LAG = '1 hour' simulates near-real-time refresh.
-- Produces the same shape as the original UC3_REVENUE table.
CREATE OR REPLACE DYNAMIC TABLE ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
    TARGET_LAG = '1 hour'
    WAREHOUSE  = ORLEN_DEV
AS
SELECT
    DATE_TRUNC('MONTH', f.BUDAT)::DATE          AS PERIOD,
    m.UC3_SEGMENT                                AS SEGMENT,
    m.UC3_SUBSEGMENT                             AS SUBSEGMENT,
    m.OBLIGATION_TYPE                            AS OBLIGATION_TYPE,
    -- Revenue: sum of credit-side (H) postings on revenue accounts
    ROUND(SUM(CASE WHEN m.REVENUE_FLAG  AND f.DRCRK = 'H' THEN f.DMBTR ELSE 0 END), 2)
        AS REVENUE_RECOGNIZED_PLN,
    -- Contract assets: sum of debit-side (S) postings on asset accounts
    ROUND(SUM(CASE WHEN m.ASSET_FLAG    AND f.DRCRK = 'S' THEN f.DMBTR ELSE 0 END), 2)
        AS CONTRACT_ASSET_PLN,
    -- Contract liabilities: sum of credit-side (H) postings on liability accounts
    ROUND(SUM(CASE WHEN m.LIABILITY_FLAG AND f.DRCRK = 'H' THEN f.DMBTR ELSE 0 END), 2)
        AS CONTRACT_LIABILITY_PLN,
    -- Deferred revenue: sum of credit-side (H) postings on deferred accounts
    ROUND(SUM(CASE WHEN m.DEFERRED_FLAG AND f.DRCRK = 'H' THEN f.DMBTR ELSE 0 END), 2)
        AS DEFERRED_PLN
FROM ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_FAGLFLEXA f
JOIN ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC3_MAPPING m
    ON f.HKONT = m.HKONT AND f.PRCTR = m.PRCTR
WHERE f.CDC_OPERATION != 'D'   -- exclude deletes
GROUP BY 1, 2, 3, 4;

-- ── Bilingual comments on DT columns ────────────────────────
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.PERIOD IS
    'Okres raportowania (miesiac) / Reporting period (monthly)';
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.SEGMENT IS
    'Segment biznesowy ORLEN / ORLEN business segment';
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.SUBSEGMENT IS
    'Podsegment biznesowy / Business subsegment';
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.OBLIGATION_TYPE IS
    'Typ zobowiazania MSSF 15 / IFRS 15 obligation type';
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.REVENUE_RECOGNIZED_PLN IS
    'Przychod ujety [PLN] / Revenue recognized [PLN]';
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.CONTRACT_ASSET_PLN IS
    'Aktywa kontraktowe [PLN] / Contract assets [PLN]';
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.CONTRACT_LIABILITY_PLN IS
    'Zobowiazania kontraktowe [PLN] / Contract liabilities [PLN]';
COMMENT ON COLUMN ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT.DEFERRED_PLN IS
    'Przychod odroczony [PLN] / Deferred revenue [PLN]';

-- ── Governance tags ─────────────────────────────────────────
-- First update UC_TAG to allow UC9 (from EV planning) if not already done
ALTER TAG ORLEN_ENGLISH_DEMO.RFP.UC_TAG
    ADD ALLOWED_VALUES 'UC9';

ALTER DYNAMIC TABLE ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT
    SET TAG ORLEN_ENGLISH_DEMO.RFP.UC_TAG = 'UC3',
            ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG = 'FINANCE';

-- ── Tags on SAP landing tables ──────────────────────────────
ALTER TABLE ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_FAGLFLEXA
    SET TAG ORLEN_ENGLISH_DEMO.RFP.UC_TAG = 'UC3',
            ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG = 'FINANCE';

ALTER TABLE ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC3_MAPPING
    SET TAG ORLEN_ENGLISH_DEMO.RFP.UC_TAG = 'UC3',
            ORLEN_ENGLISH_DEMO.RFP.COST_CENTER_TAG = 'FINANCE';
