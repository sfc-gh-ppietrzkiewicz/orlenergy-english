-- ══════════════════════════════════════════════════════════════
-- ORLEN Data Platform — Step 5: Cortex Agent ORLEN_ANALYST
-- Account: SFSEEUROPE-ME_DEMO_603 | Schema: ORLEN_ENGLISH_DEMO.RFP
--
-- IMPORTANT: The YAML spec below uses execution_environment format
-- for warehouse assignment (not flat "warehouse:" key).
-- The flat "warehouse:" key is stored but NOT recognized at runtime,
-- causing "missing execution environment" (399504).
-- Correct format:
--   execution_environment:
--     type: warehouse
--     warehouse: ORLEN_DEV
--
-- NOTE: snow sql Jinja engine may corrupt $$ delimiters.
-- If `snow sql -f` fails, execute via Snowsight or
-- snowflake_sql_execute with JSON FROM SPECIFICATION.
-- ══════════════════════════════════════════════════════════════

USE DATABASE ORLEN_ENGLISH_DEMO;
USE SCHEMA RFP;
USE WAREHOUSE ORLEN_DEV;
USE ROLE ACCOUNTADMIN;

-- Verify semantic views exist before creating agent
SHOW SEMANTIC VIEWS IN SCHEMA ORLEN_ENGLISH_DEMO.RFP;

-- Create the ORLEN Analyst Agent
CREATE OR REPLACE AGENT ORLEN_ENGLISH_DEMO.RFP.ORLEN_ANALYST
    COMMENT = 'Polskojezyczny asystent analityczny Grupy ORLEN — UC1-UC7 + baza wiedzy + web search'
    PROFILE = '{"display_name": "ORLEN Analyst", "color": "red"}'
    FROM SPECIFICATION $$
models:
  orchestration: claude-sonnet-4-6
orchestration:
  budget:
    seconds: 120
    tokens: 32000
instructions:
  system: >
    Jestes polskojezycznym asystentem analitycznym dla Grupy ORLEN.
    Masz dostep do danych operacyjnych i finansowych z 7 obszarow biznesowych:
    UC2 (sprzedaz hurtowa paliw), UC3 (przychody MSSF 15), UC4 (roznice kursowe FX),
    UC5 (koszty Projekt Skylane), UC6 (Upstream EP wydobycie), UC7 (farma wiatrowa Kobylnica).
    Masz takze dostep do bazy wiedzy korporacyjnej ORLEN (raporty, regulacje, rynek energii)
    oraz mozliwosc wyszukiwania w Internecie na stronach ORLEN, PSE, TGE, NBP i regulatorow.
    Odpowiadaj WYLACZNIE w jezyku polskim. Cytuj zrodla. Gdy pytanie dotyczy prognoz
    lub trendow, uzywaj danych historycznych do wnioskowania. Badz precyzyjny w liczbach.
  response: >
    Odpowiadaj w jezyku polskim. Formatuj liczby z separatorami tysiecy.
    Dla wynikow SQL pokazuj tabele. Dla prognoz dodaj zastrzezenie o niepewnosci.
    Cytuj nazwe narzedzia (np. "Wedlug danych UC2..." lub "Z bazy wiedzy ORLEN...").
  orchestration: >
    Do pytan o wolumen sprzedazy hurtowej paliv uzywaj UC2_ANALYST.
    Do pytan o przychody i kontrakty MSSF 15 uzywaj UC3_ANALYST.
    Do pytan o roznice kursowe FX, kursy walut NBP uzywaj UC4_ANALYST.
    Do pytan o koszty, budzety, Projekt Skylane uzywaj UC5_ANALYST.
    Do pytan o wydobycie EP, produkcje, rezerwy, EBITDA upstream uzywaj UC6_ANALYST.
    Do pytan o farme wiatrowa Kobylnica, generacje wiatru, ceny PSE/TGE uzywaj UC7_ANALYST.
    Do pytan o raporty roczne, strategie ORLEN, regulacje, zasady rynkowe uzywaj ORLEN_KB_SEARCH.
    Do pytan o aktualne dane, najnowsze raporty, ceny rynkowe uzywaj WEB_SEARCH.
  sample_questions:
    - question: "Jaki byl wolumen sprzedazy oleju napedowego w 2024 roku?"
    - question: "Jakie sa roznice kursowe na pozycjach EUR w Q2 2024?"
    - question: "Jaka jest produkcja EP Czech w tonach ekwiwalentu ropy?"
    - question: "Jaka jest laczna generacja farmy wiatrowej Kobylnica w zeszlym miesiacu?"
    - question: "Co mowi Raport Roczny ORLEN 2024 o strategii energetycznej?"
    - question: "Jakie sa aktualne ceny energii PSE na rynku dnia nastepnego?"
tools:
  - tool_spec:
      type: cortex_analyst_text_to_sql
      name: UC2_ANALYST
      description: >
        Sprzedaz hurtowa paliv ORLEN - wolumen (tony), plan vs realizacja, przychody PLN.
        Produkty: Diesel, Benzyna 95, Jet Fuel, LPG, HFO, Bitumen.
        Segmenty: Wholesale Direct, Retail, Industrial, Aviation, Marine, Domestic.
        Dane dzienne 2019-2025. Tabela UC2_WHOLESALE (92052 wierszy).
  - tool_spec:
      type: cortex_analyst_text_to_sql
      name: UC3_ANALYST
      description: >
        Segmentacja przychodow MSSF 15 / IFRS 15 ORLEN.
        Aktywa i zobowiazania kontraktowe, przychod odroczony, przychod ujety.
        Segmenty: Downstream, Upstream, Energetyka, Detal, Gas. Dane miesieczne.
  - tool_spec:
      type: cortex_analyst_text_to_sql
      name: UC4_ANALYST
      description: >
        Roznice kursowe FX ORLEN Treasury. Pozycje RECEIVABLE i LIABILITY.
        Waluty: EUR, USD, GBP, CZK. Kursy srednie NBP.
        Roznice kursowe zrealizowane i niezrealizowane w PLN. Dane dzienne.
  - tool_spec:
      type: cortex_analyst_text_to_sql
      name: UC5_ANALYST
      description: >
        Raport kosztow Projekt Skylane. Kategorie: Consulting, Legal, Marketing, Sponsoring, PR.
        Spolki: ORLEN SA (SAP_PL), Unipetrol (SAP_CZ), ORLEN Deutschland (SAP_DE), Oracle_EBS.
        Budzet, realizacja, zobowiazania PLN. Dane miesieczne 2022-2025.
  - tool_spec:
      type: cortex_analyst_text_to_sql
      name: UC6_ANALYST
      description: >
        Wyniki finansowe EP Upstream ORLEN. Zloza: EP Poland (Barnowko, Lubiatow, Miocin),
        EP Czech (Bystrice, Duchcov), EP Baltics (Pakri).
        Produkcja boed, rezerwy 2P mmboe, CAPEX mln USD, OPEX USD/boe, EBITDA.
        Multi-waluta USD/PLN/FC. Dane kwartalne.
  - tool_spec:
      type: cortex_analyst_text_to_sql
      name: UC7_ANALYST
      description: >
        Farma wiatrowa Kobylnica (18 turbin, 36 MW). Dane sensorow 15-minutowe (AVEVA PI),
        dane meteorologiczne godzinowe (IMGW/Open-Meteo), ceny energii PSE/TGE godzinowe.
        Moc turbin kW, predkosc wiatru, status turbiny, ceny PLN/MWh, koszt bilansowania.
  - tool_spec:
      type: cortex_search
      name: ORLEN_KB_SEARCH
      description: >
        Baza wiedzy korporacyjnej ORLEN: dokumentacja UC1-UC8, raporty roczne,
        strategia Grupy ORLEN, regulacje MSSF/GDPR/NIS2, rynek energii PSE/TGE/NBP,
        dane historyczne stron ORLEN i regulatorow energetycznych.
  - tool_spec:
      type: web_search
      name: WEB_SEARCH
      description: >
        Wyszukiwanie na stronach ORLEN, PSE, TGE, NBP i regulatorow energetycznych.
        Uzywaj do aktualnych cen energii, najnowszych raportow, aktualnosci korporacyjnych.
        Dozwolone domeny: orlen.pl, pse.pl, tge.pl, nbp.pl, ure.gov.pl, are.waw.pl.
tool_resources:
  UC2_ANALYST:
    semantic_view: "ORLEN_ENGLISH_DEMO.RFP.SV_UC2_WHOLESALE"
    execution_environment:
      type: warehouse
      warehouse: ORLEN_DEV
  UC3_ANALYST:
    semantic_view: "ORLEN_ENGLISH_DEMO.RFP.SV_UC3_REVENUE"
    execution_environment:
      type: warehouse
      warehouse: ORLEN_DEV
  UC4_ANALYST:
    semantic_view: "ORLEN_ENGLISH_DEMO.RFP.SV_UC4_FX"
    execution_environment:
      type: warehouse
      warehouse: ORLEN_DEV
  UC5_ANALYST:
    semantic_view: "ORLEN_ENGLISH_DEMO.RFP.SV_UC5_COSTS"
    execution_environment:
      type: warehouse
      warehouse: ORLEN_DEV
  UC6_ANALYST:
    semantic_view: "ORLEN_ENGLISH_DEMO.RFP.SV_UC6_UPSTREAM"
    execution_environment:
      type: warehouse
      warehouse: ORLEN_DEV
  UC7_ANALYST:
    semantic_view: "ORLEN_ENGLISH_DEMO.RFP.SV_UC7_WIND"
    execution_environment:
      type: warehouse
      warehouse: ORLEN_DEV
  ORLEN_KB_SEARCH:
    name: "ORLEN_ENGLISH_DEMO.RFP.ORLEN_KB_SEARCH"
    max_results: "5"
    title_column: TITLE
    id_column: DOC_ID
    columns_and_descriptions:
      CONTENT_TEXT:
        description: "Tresc dokumentu korporacyjnego, raportu lub dokumentacji use case"
        type: string
        searchable: true
        filterable: false
      CATEGORY:
        description: "Kategoria dokumentu: use_case_documentation, corporate_overview, financial_data, energy_market, regulatory_financial"
        type: string
        searchable: false
        filterable: true
      UC_TAGS:
        description: "Powiazane use cases (UC1-UC8), rozdzielone przecinkami"
        type: string
        searchable: false
        filterable: true
$$;

-- Verify agent created
SHOW AGENTS IN SCHEMA ORLEN_ENGLISH_DEMO.RFP;

-- Test agent call (non-streaming, stateless — no thread_id/parent_message_id)
SELECT TRY_PARSE_JSON(
    SNOWFLAKE.CORTEX.DATA_AGENT_RUN(
        'ORLEN_ENGLISH_DEMO.RFP.ORLEN_ANALYST',
        $${
          "messages": [
            {
              "role": "user",
              "content": [{"type": "text", "text": "Podaj 3 przykladowe pytania ktore mozesz odpowiedziec."}]
            }
          ],
          "stream": false
        }$$
    )
) AS agent_response;
