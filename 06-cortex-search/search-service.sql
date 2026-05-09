-- Cortex Search Service: ORLEN Knowledge Base
-- 97 documents covering all use cases, architecture, and domain knowledge

CREATE CORTEX SEARCH SERVICE ORLEN_DEMO.RFP.ORLEN_KB_SEARCH
  ON CONTENT_TEXT
  ATTRIBUTES TITLE, CATEGORY, UC_TAGS, SOURCE_URL
  WAREHOUSE = ORLEN_DEV
  TARGET_LAG = '1 day'
AS (
    SELECT DOC_ID, TITLE, CATEGORY, UC_TAGS, SOURCE_URL, CONTENT_TEXT
    FROM ORLEN_DEMO.RFP.RFP_KNOWLEDGE_BASE
);

-- To seed the KB, run: INSERT INTO ORLEN_DEMO.RFP.RFP_KNOWLEDGE_BASE ...
-- See 09-seed-data/kb-documents.sql for the 97 documents
