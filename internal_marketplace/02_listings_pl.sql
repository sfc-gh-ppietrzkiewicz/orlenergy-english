-- ============================================================
-- ORLEN Internal Marketplace - Organizational listings of date products
-- Language: Polish | Date Mesh according to wiki
-- Correct syntax: CREATE ORGANIZATION LISTING
-- Region konta: AZURE_UAENORTH | Konto: ME_DEMO_603
-- REQUIRED: SHOW AVAILABLE ORGANIZATION PROFILES → insert profile name below
-- ============================================================

-- ── 1. UPSTREAM: Daily Well Production ─────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_UPS_001_PRODUKCJA_ODWIERTOW
  SHARE ORLEN_ENGLISH_UPSTREAM_WELL_PRODUCTION_V1_SHARE AS
$$
title: "Dzienna Production Wellów — Upstream E&P"
description: |
  Dzienna production ropy, gasu i wody na poziomie wellu dla wszystkich
  aktywów upstream Grupy Orlen. Data z systemu OSDU i SCADA via integracja CDC.
  Warstwa prezentacyjna — data strategiczne o zasobach wyłączone.
  **SLA:** Gold — odświeżanie T+1 do godz. 06:00 CET.
  **Data zone:** ZONE_C | **Klasyfikacja:** INTERNAL.
  **Owner:** VP ds. Technologii i Danych Upstream.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "upstream-date@orlen.pl"
approver_contact: "upstream-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_UPSTREAM
    objects:
      - schema: PRESENTATION
        name: WELL_PRODUCTION_DAILY_V1
        domain: TABLE

usage_examples:
  - title: "Dzienna production według countryu"
    description: "Agregacja daynej produkcji ropy według countryu dla aktywów Grupy."
    query: |
      SELECT COUNTRY_CODE, PRODUCTION_DATE,
             SUM(OIL_PRODUCTION_BBL) AS ROPA_BBL,
             SUM(GAS_PRODUCTION_MCF) AS GAZ_MCF
      FROM ORLEN_ENGLISH_UPSTREAM.PRESENTATION.WELL_PRODUCTION_DAILY_V1
      WHERE PRODUCTION_DATE >= DATEADD('day', -30, CURRENT_DATE())
      GROUP BY 1, 2 ORDER BY 2 DESC, 1;
  - title: "Aktywne welly według pola"
    description: "Lista aktywnych wellów pogrupowana według pola wydobywczego."
    query: |
      SELECT FIELD_NAME, COUNT(*) AS LICZBA_ODWIERTOW,
             SUM(OIL_PRODUCTION_BBL) AS LACZNIE_ROPA_BBL
      FROM ORLEN_ENGLISH_UPSTREAM.PRESENTATION.WELL_PRODUCTION_DAILY_V1
      WHERE WELL_STATUS = 'PRODUCING'
        AND PRODUCTION_DATE = DATEADD('day', -1, CURRENT_DATE())
      GROUP BY 1 ORDER BY 3 DESC;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 2. UPSTREAM: Wallet Make ────────────────────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_UPS_002_PORTFEL_ZLOZ
  SHARE ORLEN_ENGLISH_UPSTREAM_FIELD_PORTFOLIO_V1_SHARE AS
$$
title: "Portfolio Fields Upstream — Przegląd"
description: |
  Aktywny portfolio fields upstream Grupy Orlen: licencja, basen sedymentacyjny,
  udział pracujący i date pierwszej produkcji. Odświeżanie tygodniowe.
  Data strategiczne o zasobach accessne tylko dla ról STRATEGY/EXEC.
  **Strefa:** ZONE_C | **Klasyfikacja:** INTERNAL | **SLA:** Silver.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "upstream-date@orlen.pl"
approver_contact: "upstream-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_UPSTREAM
    objects:
      - schema: PRESENTATION
        name: FIELD_OVERVIEW_V1
        domain: TABLE

usage_examples:
  - title: "Aktywne złoża według countryu"
    description: "Count produkujących fields pogrupowana według countryu."
    query: |
      SELECT COUNTRY_CODE, FIELD_STATUS,
             COUNT(*) AS LICZBA_ZLOZ
      FROM ORLEN_ENGLISH_UPSTREAM.PRESENTATION.FIELD_OVERVIEW_V1
      WHERE FIELD_STATUS = 'PRODUCING'
      GROUP BY 1, 2 ORDER BY 3 DESC;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 3. REFINING: Daily Refinery Processsing ───────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_REF_001_PRZEROB_RAFINERII
  SHARE ORLEN_ENGLISH_REFINING_THROUGHPUT_V1_SHARE AS
$$
title: "Daily Processsing Rafinerii — Operacje"
description: |
  Daily processing ropy, production destylatów, współczynnik konwersji,
  wykorzystanie powery i zużycie energii na rafinerię Grupy Orlen.
  Source: SAP PP/PI via migawka zbiorcza.
  **SLA:** Gold — T+1 do 07:00 CET.
  **Strefa:** ZONE_C | **Klasyfikacja:** INTERNAL.
  Wskaźniki operacyjne maskowane dla ról niezarządzających.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "refining-date@orlen.pl"
approver_contact: "refining-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_REFINING
    objects:
      - schema: PRESENTATION
        name: REFINERY_THROUGHPUT_V1
        domain: TABLE

usage_examples:
  - title: "Daily processing według rafinerii"
    description: "Zestawienie daynego przerobu ropy i wykorzystania powery produkcyjnej."
    query: |
      SELECT REFINERY_NAME, PRODUCTION_DATE,
             CRUDE_INTAKE_KT, DISTILLATE_OUTPUT_KT,
             CAPACITY_UTILISATION_PCT
      FROM ORLEN_ENGLISH_REFINING.PRESENTATION.REFINERY_THROUGHPUT_V1
      WHERE PRODUCTION_DATE >= DATEADD('day', -7, CURRENT_DATE())
      ORDER BY 2 DESC, 1;
  - title: "Zużycie energii miesięcznie"
    description: "Miesięczne zużycie energii w GJ na rafinerię — dla reportowania ESG."
    query: |
      SELECT REFINERY_NAME,
             DATE_TRUNC('month', PRODUCTION_DATE) AS MIESIAC,
             SUM(ENERGY_CONSUMPTION_GJ) AS ENERGIA_GJ
      FROM ORLEN_ENGLISH_REFINING.PRESENTATION.REFINERY_THROUGHPUT_V1
      GROUP BY 1, 2 ORDER BY 2 DESC, 1;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 4. REFINING: Uprofit Productowy ───────────────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_REF_002_UZYSK_PRODUKTOWY
  SHARE ORLEN_ENGLISH_REFINING_YIELD_V1_SHARE AS
$$
title: "Monthly Uprofit Productowy Rafinerii"
description: |
  Monthly uprofit productowy w tonach i % przerobionej ropy na rafinerię
  i product code. Compatibility ze standardami GRI dla reportowania ESG.
  Source: SAP PP/PI.
  **SLA:** Silver — M+3 dni robocze.
  **Strefa:** ZONE_C | **Klasyfikacja:** INTERNAL.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "refining-date@orlen.pl"
approver_contact: "refining-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_REFINING
    objects:
      - schema: PRESENTATION
        name: PRODUCT_YIELD_MONTHLY_V1
        domain: TABLE

usage_examples:
  - title: "Uprofit productowy miesięcznie"
    description: "Volume uprofitu w kt i procent przerobionej ropy według productu."
    query: |
      SELECT PRODUCT_NAME, YEAR_MONTH,
             SUM(YIELD_VOLUME_KT) AS UZYSK_KT,
             AVG(YIELD_PCT_OF_CRUDE) AS PCT_PRZEROBIONEJ_ROPY
      FROM ORLEN_ENGLISH_REFINING.PRESENTATION.PRODUCT_YIELD_MONTHLY_V1
      GROUP BY 1, 2 ORDER BY 2 DESC, 3 DESC;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 5. RETAIL: Daily Station Sales ─────────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_RET_001_SPRZEDAZE_STACJI
  SHARE ORLEN_ENGLISH_RETAIL_STATION_SALES_V1_SHARE AS
$$
title: "Dzienne Salese Stations Paliw Orlen"
description: |
  Dzienne volumey salesy paliw i productów pozafuelwych, przychody
  oraz realizacje programu lojalnościowego na stację.
  Source: POS/SAP SD via CDC.
  **GDPR:** No data osobowych (NON_PERSONAL).
  **SLA:** Gold — T+1 do 08:00 CET.
  **Strefa:** ZONE_C | **Klasyfikacja:** INTERNAL.
  Przychody maskowane dla ról niezarządzających finansami.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "retail-date@orlen.pl"
approver_contact: "retail-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_RETAIL
    objects:
      - schema: PRESENTATION
        name: STATION_SALES_DAILY_V1
        domain: TABLE

usage_examples:
  - title: "Top 10 stacji według volumeu"
    description: "Ranking stacji według łącznego volumeu salesy paliw w ostatnich 30 dniach."
    query: |
      SELECT STATION_NAME, COUNTRY_CODE,
             SUM(VOLUME_LITRES) AS WOLUMEN_LITRY,
             SUM(TRANSACTION_COUNT) AS TRANSAKCJE
      FROM ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_SALES_DAILY_V1
      WHERE SALE_DATE >= DATEADD('day', -30, CURRENT_DATE())
      GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 10;
  - title: "Dzienna sales według productu i regionu"
    description: "Agregacja volumeów salesy według kodu productu i regionu."
    query: |
      SELECT REGION_CODE, PRODUCT_CODE, SALE_DATE,
             SUM(VOLUME_LITRES) AS WOLUMEN_LITRY
      FROM ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_SALES_DAILY_V1
      WHERE SALE_DATE >= DATEADD('day', -7, CURRENT_DATE())
      GROUP BY 1, 2, 3 ORDER BY 4 DESC;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 6. RETAIL: Network Stations ──────────────────────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_RET_002_SIEC_STACJI
  SHARE ORLEN_ENGLISH_RETAIL_STATION_NETWORK_V1_SHARE AS
$$
title: "Network Stations Paliw Orlen — Master"
description: |
  Data masterowe stacji paliw Grupy Orlen: lokalizacja, format, liczba
  i power ładowarek EV, status operacyjny. Source: SAP MDM.
  Odświeżanie tygodniowe. Bezpieczny do użycia w analizach cross-domenowych.
  **Strefa:** ZONE_C | **Klasyfikacja:** INTERNAL | **SLA:** Silver.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "retail-date@orlen.pl"
approver_contact: "retail-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_RETAIL
    objects:
      - schema: PRESENTATION
        name: STATION_NETWORK_V1
        domain: TABLE

usage_examples:
  - title: "Stacje z infrastrukturą EV według countryu"
    description: "Count i łączna power ładowarek EV pogrupowana według countryu."
    query: |
      SELECT COUNTRY_CODE, STATUS,
             COUNT(*) AS LICZBA_STACJI,
             SUM(EV_CHARGER_COUNT) AS LADOWARKI_EV,
             SUM(EV_CHARGER_KW) AS MOCA_LACZNIE_KW
      FROM ORLEN_ENGLISH_RETAIL.PRESENTATION.STATION_NETWORK_V1
      WHERE EV_CHARGER_COUNT > 0
      GROUP BY 1, 2 ORDER BY 4 DESC;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 7. TRADING: Raw Material Prices (ZONE_B) ──────────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_TRD_001_CENY_SUROWCOW
  SHARE ORLEN_ENGLISH_TRADING_COMMODITY_PRICES_V1_SHARE AS
$$
title: "Dzienne Prices Raw materials — Trading Orlen"
description: |
  Dzienne prices OHLC raw materials (oil, producty naftowe, gas, energy)
  z licencjonowanych serwisów rynkowych Platts/Argus.
  Odświeżanie śróddayne T+0.
  **Strefa:** ZONE_B — wymagana network isolation.
  **Klasyfikacja:** INTERNAL | **SLA:** Gold.
  **Regulacje:** MAR/MiFID II.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "trading-date@orlen.pl"
approver_contact: "trading-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_TRADING
    objects:
      - schema: PRESENTATION
        name: COMMODITY_PRICES_V1
        domain: TABLE

usage_examples:
  - title: "Price zamknięcia ropy Brent — ostatnie 30 dni"
    description: "History dailych cen zamknięcia ropy gatunku Brent."
    query: |
      SELECT PRICE_DATE, CLOSE_PRICE, CURRENCY, UNIT
      FROM ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1
      WHERE INSTRUMENT_CODE = 'BRENT'
        AND PRICE_DATE >= DATEADD('day', -30, CURRENT_DATE())
      ORDER BY PRICE_DATE DESC;
  - title: "Zmienność cen według surowca"
    description: "Miesięczna rozpiętość cen (max-min) jako miara zmienności rynkowej."
    query: |
      SELECT INSTRUMENT_NAME,
             DATE_TRUNC('month', PRICE_DATE) AS MIESIAC,
             MAX(CLOSE_PRICE) - MIN(CLOSE_PRICE) AS ROZPITOSC_CENOWA,
             CURRENCY
      FROM ORLEN_ENGLISH_TRADING.PRESENTATION.COMMODITY_PRICES_V1
      GROUP BY 1, 2, 4 ORDER BY 2 DESC, 3 DESC;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 8. TRADING: Hedging (ZONE_B / CONFIDENTIAL) ───────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_TRD_002_HEDGING
  SHARE ORLEN_ENGLISH_TRADING_HEDGING_V1_SHARE AS
$$
title: "Przegląd Programu Hedgingu — Trading Orlen"
description: |
  Compliance [%]ółczynnik zabezpieczenia, value MTM i typ instrumentu na program
  hedgingowy Grupy Orlen.
  **DOSTĘP OGRANICZONY:** TRADING_ANALYST, TRADING_RISK, EXEC_ROLE.
  Kolumny pozycji i MTM maskowane dla pozostałych ról.
  **Strefa:** ZONE_B | **Klasyfikacja:** CONFIDENTIAL | **SLA:** Silver.
  **Regulacje:** MAR/MiFID II. Owner: Head of Trading Analytics.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "trading-date@orlen.pl"
approver_contact: "trading-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_TRADING
    objects:
      - schema: PRESENTATION
        name: HEDGING_OVERVIEW_V1
        domain: TABLE

usage_examples:
  - title: "Aktywne programy hedgingowe"
    description: "Programy zabezpieczające z terminem zapadalności w przyszłości."
    query: |
      SELECT PROGRAMME_NAME, COMMODITY,
             HEDGE_RATIO_PCT, INSTRUMENT_TYPE, MATURITY_DATE
      FROM ORLEN_ENGLISH_TRADING.PRESENTATION.HEDGING_OVERVIEW_V1
      WHERE MATURITY_DATE > CURRENT_DATE()
      ORDER BY MATURITY_DATE ASC;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 9. CORPORATE: KPI Finansowe (ZONE_B / CONFIDENTIAL) ───────────
CREATE ORGANIZATION LISTING ORLEN_DP_CRP_001_KPI_FINANSOWE
  SHARE ORLEN_ENGLISH_CORPORATE_FINANCIAL_KPI_V1_SHARE AS
$$
title: "Grupowe KPI Finansowe Orlen — Miesięczne"
description: |
  Grupowe wskaźniki finansowe KPI vs budżet na podmiot Grupy Orlen.
  Source: Oracle Hyperion + SAP FI.
  **DOSTĘP OGRANICZONY:** FINANCE_CONTROLLER, EXEC_ROLE.
  Wartości KPI maskowane dla pozostałych ról.
  **Strefa:** ZONE_B | **Klasyfikacja:** CONFIDENTIAL | **SLA:** Silver — M+5 dni roboczych.
  **Standard:** MSSF/IFRS. Owner: Group CFO Date Office.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "cfo-date@orlen.pl"
approver_contact: "cfo-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_CORPORATE
    objects:
      - schema: PRESENTATION
        name: GROUP_FINANCIAL_KPI_V1
        domain: TABLE

usage_examples:
  - title: "EBITDA Grupy miesięcznie"
    description: "Miesięczna value EBITDA vs budżet dla podmiotów Grupy."
    query: |
      SELECT ENTITY_NAME, YEAR_MONTH,
             KPI_VALUE_MPLN, BUDGET_VALUE_MPLN, VARIANCE_PCT
      FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.GROUP_FINANCIAL_KPI_V1
      WHERE KPI_CODE = 'EBITDA'
      ORDER BY YEAR_MONTH DESC, ENTITY_NAME;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 10. CORPORATE: Karta ESG (ZONE_C / PUBLICZNY) ───────────
CREATE ORGANIZATION LISTING ORLEN_DP_CRP_002_KARTA_ESG
  SHARE ORLEN_ENGLISH_CORPORATE_ESG_SCORECARD_V1_SHARE AS
$$
title: "Karta Resultów ESG Orlen — Quarternie"
description: |
  Quarterne wskaźniki ESG zgodne z GRI i TCFD: wartości rzeczywiste vs cele
  na podmiot Grupy Orlen.
  **Klasyfikacja: PUBLIC** — bezpieczna do użycia w reportowaniu zewnętrznym,
  relacjach inwestorskich i komunikacji z regulatorem.
  Bez maskowania. **Strefa:** ZONE_C | **SLA:** Bronze — Q+15 dni.
  Compatibility z dyrektywą CSRD i Taksonomią UE.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "esg-date@orlen.pl"
approver_contact: "esg-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_CORPORATE
    objects:
      - schema: PRESENTATION
        name: ESG_SCORECARD_V1
        domain: TABLE

usage_examples:
  - title: "Intensywność emisji CO2 vs cel"
    description: "Rzeczywiste wartości emisji CO2 w porównaniu do celów quarterlych."
    query: |
      SELECT ENTITY_NAME, YEAR_QUARTER,
             METRIC_VALUE, TARGET_VALUE,
             TARGET_GAP, GRI_STANDARD
      FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.ESG_SCORECARD_V1
      WHERE METRIC_CODE = 'CO2_INTENSITY'
      ORDER BY YEAR_QUARTER DESC, ENTITY_NAME;
  - title: "Wskaźniki ESG według standardu GRI"
    description: "Wszystkie zweryfikowane wskaźniki ESG pogrupowane według standardu GRI."
    query: |
      SELECT GRI_STANDARD, METRIC_NAME, YEAR_QUARTER,
             AVG(METRIC_VALUE) AS SREDNIA_WARTOSC,
             AVG(TARGET_VALUE) AS SREDNI_CEL
      FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.ESG_SCORECARD_V1
      WHERE VERIFIED = TRUE
      GROUP BY 1, 2, 3 ORDER BY 3 DESC, 1;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;

-- ── 11. CORPORATE: Company Map ──────────────────────────────
CREATE ORGANIZATION LISTING ORLEN_DP_CRP_003_MAPA_SPOLEK
  SHARE ORLEN_ENGLISH_CORPORATE_SUBSIDIARY_MAP_V1_SHARE AS
$$
title: "Company Map Grupy Orlen — Struktura Korporacyjna"
description: |
  Hierarchia spółek zależnych Grupy Orlen: udziały własnościowe
  (maskowane dla ról niezarządczych), strefa regulacyjna i flagi
  infrastruktury krytycznej NIS2.
  Source: Legal Entity Master (SAP MDM).
  Odświeżanie: M+1 day roboczy.
  **Strefa:** ZONE_C | **Klasyfikacja:** INTERNAL | **SLA:** Silver.
  Owner: Group CDO office.

organization_profile: "INTERNAL"

organization_targets:
  discovery:
    - all_internal_accounts: true
  access:
    - all_internal_accounts: true

support_contact: "cdo-date@orlen.pl"
approver_contact: "cdo-date@orlen.pl"

date_dictionary:
  featured:
    datebase: ORLEN_ENGLISH_CORPORATE
    objects:
      - schema: PRESENTATION
        name: SUBSIDIARY_MAP_V1
        domain: TABLE

usage_examples:
  - title: "Companies infrastruktury krytycznej (NIS2)"
    description: "Podmioty Grupy oznaczone jako infrastruktura krytyczna według NIS2."
    query: |
      SELECT SUBSIDIARY_NAME, COUNTRY_CODE,
             REGULATORY_ZONE, BUSINESS_DOMAIN
      FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.SUBSIDIARY_MAP_V1
      WHERE CRITICAL_INFRA_FLAG = TRUE
      ORDER BY COUNTRY_CODE, SUBSIDIARY_NAME;
  - title: "Hierarchia spółek Grupy"
    description: "Pełna hierarchia podmiotów ze strefami regulacyjnymi."
    query: |
      SELECT SUBSIDIARY_NAME, PARENT_SUBSIDIARY_ID,
             COUNTRY_CODE, BUSINESS_DOMAIN, REGULATORY_ZONE
      FROM ORLEN_ENGLISH_CORPORATE.PRESENTATION.SUBSIDIARY_MAP_V1
      ORDER BY BUSINESS_DOMAIN, COUNTRY_CODE, SUBSIDIARY_NAME;

locations:
  access_regions:
    - name: "PUBLIC.AZURE_UAENORTH"
$$ PUBLISH = TRUE;
