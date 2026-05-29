#!/usr/bin/env python3
"""
build_knowledge_base.py — ORLEN Knowledge Base Document Corpus
Fetches public pages (ORLEN IR, PSE, TGE, NBP, regulatory) + inlines UC documentation
Loads into ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE table for Cortex Search Service
"""
import json
import textwrap
import time

# ── Inline UC Documentation Docs ─────────────────────────────────────────────

UC_DOCS = [
    {
        "doc_id": "UC1_DOC",
        "title": "UC1 – MODS Petroleum Intelligence Dashboard",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC1",
        "content": """
UC1 – MODS Report (Monthly Oil Date Service) — Dokumentacja Use Case

DESCRIPTION: IEA MODS petroleum date management dashboard integrating global date
supply and demand of petroleum products in one Snowflake interface.

BUSINESS OWNER: Marek Sitarski, VP Downstream, PKN ORLEN SA.
COST CENTER: DOWNSTREAM.
DATA LAYER: Table UC1_MODS (2400 rows, monthly date 2019-2023).
KOLUMNY KLUCZOWE: REPORT_DATE, COUNTRY, REGION, PRODUCT_GROUP, SUPPLY_KBPD,
  DEMAND_KBPD, NET_IMPORTS_KBPD, STOCKS_MBBLS, DAYS_FORWARD_COVER.

METRYKI BIZNESOWE:
- Balance of supply and demand (surplus/deficit) in thousands barrels/day.
- Pokrycie zapasami w dniach (minimum OECD: 90 dni, standard IEA).
- Net imports as an indicator of the country's energy dependence.
- Supply/demand volumes per IEA region (Europe, North America, Asia-Pacific, etc.)

AGENT USE CASES:
- "What was the balance of supply and demand for diesel oil in Europe in 2023?"
- "Which countries had less than 90 days of stock coverage?"
- "Jak zmienił się net imports ropy dla Polski w latach 2019-2023?"
- "What is the global volume of gasoline supply in Q3 2022?"

SOURCE: IEA MODS flat files (monthly). Date imported automatically by the Snowflake pipeline.
REFRESH: Monthly (after IEA MODS publication, ~20th of the following month).
SiS APP: UC1_MODS_DASHBOARD - Choropleth map, trend charts, region filters.
        """
    },
    {
        "doc_id": "UC2_DOC",
        "title": "UC2 – Wholesale Volume Dashboard (Plan vs Actual)",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC2",
        "content": """
UC2 – Wholesale Volume – Use Case Documentation

DESCRIPTION: Daily dashboard of the volume of wholesale sales of ORLEN fuels
with comparison of implementation to the operational and financial plan.

BUSINESS OWNER: Marek Sitarski, VP Downstream, PKN ORLEN SA.
COST CENTER: DOWNSTREAM.
WARSTWA DANYCH: Tabela UC2_WHOLESALE (92 052 rows, data dayne 2019-2025).
GRAIN: Daily sales per product per customer segment.

PRODUCTS: Diesel (ON), Gasoline 95 (PB95), Gasoline 98 (PB98), Jet Fuel (JET), HFO (Heavy Fuel Oil), LPG Auto.
CUSTOMER SEGMENTS: Industrial, Retail Network, Aviation, Marine, Export, Wholesale B2B.
MAPOWANIE PRODUKT→SEGMENT (realistyczne): ON→wszystkie 6; JET→Aviation,Export,Wholesale B2B; HFO→Marine,Industrial,Export; PB95→Retail Network,Wholesale B2B,Export; PB98→Retail Network,Wholesale B2B; LPG→Retail Network,Industrial,Wholesale B2B.
KOLUMNY KLUCZOWE: REPORT_DATE, PRODUCT_CODE, PRODUCT_NAME, CUSTOMER_SEGMENT,
  VOLUME_ACTUAL_T, VOLUME_PLAN_OPS_T, VOLUME_PLAN_FIN_T, PRICE_PLN_T, MARGIN_PLN_T, REVENUE_PLN.

METRYKI BIZNESOWE:
- Plan execution operacyjnego (%) = VOLUME_ACTUAL / VOLUME_PLAN_OPS * 100.
- Deviation from the financial plan (tons and PLN value).
- Average unit margin [PLN/ton] per product.
- Total wholesale revenue [PLN].

AGENT USE CASES:
- "What was the implementation of the diesel volume plan in 2024?"
- "Compare Jet Fuel sales volume in Q1 2024 vs Q1 2023."
- "In which customer segment were there the greatest deviations from the plan?"
- "What was the wholesale revenue trend in 2024?"

SOURCE: SAP ERP (SD module). Date pulled daily by the Snowflake pipeline.
SiS APP: UC2_WHOLESALE_VOLUME - plan/actual charts, deviation tables, product/segment filters.
        """
    },
    {
        "doc_id": "UC3_DOC",
        "title": "UC3 – Revenue Segmentation IFRS 15 / MSSF 15",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC3",
        "content": """
UC3 – Revenue Segmentation IFRS 15 – Use Case Documentation

DESCRIPTION: Revenue analysis module according to IFRS 15 (IFRS 15 Revenue from Contracts with Customers).
Tracks contract assets, contract liabilities and deferred revenue per segment.

BUSINESS OWNER: Robert Jedrzejczyk, VP Finance, PKN ORLEN SA.
COST CENTER: FINANCE.
DATA LAYER: Table UC3_REVENUE (240 rows, monthly date 2019-2024).

SEGMENTY BIZNESOWE ORLEN: Downstream, Upstream, Energetyka, Detal, Gas.
TYPES OF LIABILITIES (IFRS 15): Short-term (<12 months), Medium-term (12-36 months), Long-term (>36 months).
KOLUMNY KLUCZOWE: PERIOD, SEGMENT, SUBSEGMENT, OBLIGATION_TYPE,
  REVENUE_RECOGNIZED_PLN, CONTRACT_ASSET_PLN, CONTRACT_LIABILITY_PLN, DEFERRED_PLN.

DEFINICJE MSSF 15:
- CONTRACT ASSETS: The right to remuneration in exchange for goods/services transferred to the customer,
  when this right depends on something other than the passage of time.
- CONTRACTUAL OBLIGATIONS: The obligation to transfer goods/services to the customer,
  from whom remuneration has been received (or is due) - advance payments.
- DEFERRED REVENUE: The portion of remuneration that will be recognized in future periods.

METRYKI BIZNESOWE:
- Net contract balance = contract assets - contract liabilities.
- Revenue recognized in P&L per segment and liability type.
- Analiza deferred revenue backlog.

AGENT USE CASES:
- "What are the assets and contractual liabilities of the Downstream segment in 2024?"
- "How much was the deferred revenue for the Energy segment?"
- "Compare the net balance of short vs long term contracts."

SOURCE: SAP FI (Financial Accounting) + Hyperion HFM. Monthly report.
APLIKACJA SiS: UC3_REVENUE_SEGMENTATION — sankey diagrams, waterfall charts, compliance matrices.
        """
    },
    {
        "doc_id": "UC4_DOC",
        "title": "UC4 – FX Differences Daily Treasury Report",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC4",
        "content": """
UC4 – Daily FX Difference Report – Use Case Documentation

OPIS: Daily report pozycji walutowych Skarbu (Treasury) ORLEN.
Includes RECEIVABLE (receivables) and LIABILITY (payables) exposures
for customers according to EUR, USD, GBP, CZK currencies with NBP rates.

BUSINESS OWNER: Robert Jedrzejczyk, VP Finance/Treasury, PKN ORLEN SA.
COST CENTER: TREASURES.
WARSTWA DANYCH: Tabela UC4_FX (5 848 rows, data dayne).

WALUTY: EUR, USD, GBP, CZK.
ITEM TYPES: RECEIVABLE (FX receivables - assets), LIABILITY (FX liabilities - liabilities).
RATES: Average rates of the National Bank of Poland (National Bank of Poland) - official tables A and B.
KOLUMNY KLUCZOWE: POSITION_DATE, CLIENT_ID, CLIENT_NAME, CONTRACT_ID, CURRENCY,
  EXPOSURE_FC, NBP_RATE, EXPOSURE_PLN, REALIZED_PLN, UNREALIZED_PLN, POSITION_TYPE.

METRYKI BIZNESOWE:
- FX result = exchange differences realized + unrealized [PLN].
- Netto eksFX position per currency (RECEIVABLE - LIABILITY) [PLN].
- Effective average settlement rate vs. NBP rate.
- Kumulatywny result FX YTD.

WYNIK FX vs KURS NBP:
- When the rate increases: RECEIVABLE (USD) → profit, LIABILITY (USD) → loss.
- Gdy rate spada: RECEIVABLE (USD) → strata, LIABILITY (USD) → profit.
- ORLEN is naturally short in EUR due to fuel exports abroad.

AGENT USE CASES:
- "What was the total result of exchange rate differences on EUR in 2024?"
- "Compare realized vs unrealized exchange rate differences on USD."
- "What are the 5 largest currency exposures according to the counterparty?"
- "How did the USD/PLN exchange rate affect the FX result in Q2 2024?"

SOURCE: SAP Treasury + automatic download of NBP API rates.
APLIKACJA SiS: UC4_FX_DIFFERENCES — dashboard ryzyka walutowego z waterfall P&L.
        """
    },
    {
        "doc_id": "UC5_DOC",
        "title": "UC5 – Cost Report (Project Skylane Multi-ERP)",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC5",
        "content": """
UC5 – Skylane Project Cost Report – Use Case Documentation

DESCRIPTION: Consolidated cost report for the financial transformation project
Skylane integrating date from 4 ERP systems: SAP_PL, SAP_CZ, SAP_DE, Oracle EBS.
Kategorie: doradztwo (consulting), prawne (legal), marketing, sponsoring, PR.

BUSINESS OWNER: Robert Jedrzejczyk, VP Finance, PKN ORLEN SA.
COST CENTER: FINANCE.
DATA LAYER: UC5_COSTS table (2,160 rows, monthly date 2022-2025).

ORLEN GROUP COMPANIES IN SCOPE: ORLEN SA (Poland), Unipetrol (Czech Republic), ORLEN Deutschland (Germany),
  ORLEN Upstream, ORLEN Energetyka.
ERP SOURCES: SAP_PL (main SAP ORLEN SA), SAP_CZ (Unipetrol), SAP_DE (Deutschland), Oracle_EBS.
KATEGORIE KOSZTOWE: Consulting, Legal, Marketing, Sponsoring, PR.

KOLUMNY KLUCZOWE: PERIOD, ENTITY, COST_CATEGORY, SUBCATEGORY, VENDOR_NAME,
  CAPEX_OPEX, BUDGET_PLN, ACTUAL_PLN, COMMITMENT_PLN, ERP_SOURCE.

METRYKI BIZNESOWE:
- Budget implementation [%] = ACTUAL / BUDGET * 100.
- Budget deviation [PLN] = BUDGET - ACTUAL.
- Total involved [PLN] = ACTUAL + COMMITMENT.
- Comparison of CAPEX vs OPEX per category.

AGENT USE CASES:
- "What is the implementation of the consulting costs budget in 2024?"
- "Compare consulting costs between ORLEN SA and Unipetrol."
- "What are the commitments at the end of Q3 2024?"
- "Which vendor had the largest share in legal costs?"

PROJEKT SKYLANE: Transformacja systemu finansowego ORLEN Group — centralizacja
reporting, migration from Oracle EBS to S/4HANA, implementation of Hyperion HFM as a system
consolidation. Estimated budget: PLN 250 million in 2022-2026.

SiS APPLICATION: UC5_COST_REPORT - cost tables, waterfall, budget vs actual, KPIs.
        """
    },
    {
        "doc_id": "UC6_DOC",
        "title": "UC6 – E&P Upstream Financial Performance Dashboard",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC6",
        "content": """
UC6 – Upstream E&P Resulti Finansowe — Dokumentacja Use Case

DESCRIPTION: Quarterly dashboard of financial and operational business results
poszukiwawczo-wydobywczej (E&P) ORLEN w Polsce, Czechach i Estonii.
Multi-walutowy (USD/PLN/currency funkcjonalna).

BUSINESS OWNER: Ireneusz Prugar, VP Upstream, PKN ORLEN SA.
COST CENTER: UPSTREAM_EP.
WARSTWA DANYCH: Tabela UC6_UPSTREAM (56 rows, data kwartalne 2019-2022).

LINIE BIZNESOWE E&P:
- EP Poland: oil and gas deposits in Poland (Barnowko, Lubiatow, Miocin, Plotki).
- EP Czech: oil and gas deposits in the Czech Republic (Bystrice, Duchcov, Zaluzi). Unipetrol segment.
- EP Baltics: oil shale in Estonia (Pakri). Enefit company.

RESOURCE TYPES: Oil (crude oil), Gas (natural gas), Oil Shale (oil shale).
WALUTY FUNKCJONALNE: PLN (EP Poland), CZK (EP Czech), EUR (EP Baltics/Estonia).

METRYKI KLUCZOWE:
- Production [boed]: barrels of oil equivalent per day.
- Rezerwy 2P [mmboe]: rezerwy Proved+Probable wg SPE-PRMS standard (mln boe).
- CAPEX [USD million]: capital expenditure (drilling, infrastructure, seismics).
- OPEX [USD/boe]: cost operacyjny na baryłkę = lifting cost.
- EBITDA [USD/PLN million]: profit before interest, taxes, depreciation and amortization.
- EBITDA margin [%] = EBITDA / REVENUE * 100.

INDUSTRY STANDARDS:
- SPE-PRMS (Society of Petroleum Engineers - Petroleum Resource Management System):
  standard for the classification and reporting of hydrocarbon resources.
- Rezerwy 2P = Proved (P1) + Probable (P2) — standard reportowania ORLEN.
- boe (barrel of oil equivalent): 1 boe = 6 MCF of gas = approx. 159 liters of oil.

AGENT USE CASES:
- "What was the production of the Czech EP in 2021?"
- "Compare EBITDA of oil and oil shale deposits."
- "Which deposit has the highest 2P reserves?"
- "How has OPEX per boe changed in EP Poland in recent quarters?"
- "What is the total production of E&P ORLEN in boed?"

SiS APPLICATION: UC6_UPSTREAM - deposit map, production and reserves charts, waterfall EBITDA.
        """
    },
    {
        "doc_id": "UC7_DOC",
        "title": "UC7 – Wind Farm Kobylnica (OZE Analytics + Cortex ML FORECAST)",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC7",
        "content": """
UC7 – Farm Wiatrowa Kobylnica — Dokumentacja Use Case

OPIS: Zaawansowana analysta operacyjna farmy wiatrowej Kobylnica (18 turbine, 36 MW)
combining AVEVA PI sensor date, IMWM meteorology and the PSE/TGE energy market.
Includes wind generation forecasting using Snowflake Cortex ML FORECAST.

BUSINESS OWNER: Tomasz Staszak, VP Energy, ORLEN Energy Odnawialna.
COST CENTER: ENERGY_RENEWABLES.
LOCATION: Kobylnica, Pomeranian Voivodeship, Poland (54°25'N 17°13'E).
INSTALLED POWER: 36 MW (18 turbinees x 2 MW each, Vestas V80-2.0 model).

DATA SOURCES:
1. UC7_WIND_SENSOR (12 960 rows): Odczyty 15-minutowe z 18 turbine (T01-T18).
   Source: AVEVA PI System (historian).
   Pola: TS, TURBINE_ID, WIND_SPEED_MS, WIND_DIR_DEG, AIR_TEMP_C, POWER_OUTPUT_KW, STATUS.
2. UC7_WEATHER (720 rows): Godzinowe data meteorologiczne Kobylnicy.
   Source: IMWM-PIB (Institute of Meteorology and Water Management) + Open-Meteo API.
   Pola: TS, WIND_SPEED_10M_MS, WIND_SPEED_100M_MS, WIND_DIR_DEG, TEMPERATURE_C, IS_FORECAST.
3. UC7_MARKET (720 rows): Godzinowe prices energii elektrycznej i data rynku KSE.
   Source: PSE (Polish Power Grids) API + TGE (Towarowa Giełda Energii).
   Pola: TS, PSE_PRICE_PLN_MWH, TGE_PRICE_PLN_MWH, SYSTEM_LOAD_MW, WIND_GENERATION_MW, BALANCING_COST_PLN.

DATA LINKS:
- Sensor (15 min) ← DATE_TRUNC('HOUR') → Weather (1h): coupling with meteorological date.
- Sensor (15 min) ← DATE_TRUNC('HOUR') → Market (1h): wyprice energii wg cen PSE/TGE.

CORTEX ML FORECAST:
FORECAST model trained on historical date (wind speed, temperature, direction)
to predict power generation 48 hours in advance. Model types: per-turbinee + farm in total.
Resulti prognoz zapisywane do tabeli UC7_FORECAST.

STATUSY TURBINY:
- OK: normalna praca.
- WARNING: warning (e.g. excessive vibration, high bearing temperature).
- FAULT: failure - turbinee turned off.
- MAINT: scheduled maintenance (inspections every 6 months).

METRYKI BIZNESOWE:
- Farm availability [%] = (OK time / total time) * 100. Target: ≥97%.
- Capacity utilization factor [CF%] = current generation / installed capacity.
- Estimated revenue = SUM(power_kw) / 1000 * PSE_price / 4 [PLN/15 min].
- Balancing cost = paid by the operator for deviation from the generation schedule.

AGENT USE CASES:
- "What was the total generation of the Kobylnica farm last week?"
- "Which turbinees had a breakdown in 2024 and how long were they turned off?"
- "What is the generation forecast for the next 24 hours?"
- "How does the price of PSE correlate with wind generation in Poland?"
- "What was the estimated revenue from energy sales in December 2024?"

SiS APPLICATION: UC7_WIND_FARM - farm map, generation time charts, status heat maps, ML forecast.
        """
    },
    {
        "doc_id": "UC8_DOC",
        "title": "UC8 – Retail Analytics & Customer Loyalty (HLD)",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC8",
        "content": """
UC8 – Retail Analytics & VITAY Loyalty — Dokumentacja Use Case (HLD)

OPIS: High-Level Design (HLD) dla analizy sieci stacji paliw ORLEN i programu
VITAY loyalty card. UC8 doesn't have a full Date Mart - it presents an architecture
target for future implementation.

BUSINESS OWNER: Piotr Szymański, VP Retail, PKN ORLEN SA.
COST CENTER: RETAIL_CONSUMERS.
STATUS: HLD / Architecture Blueprint - demonstration date on the station map from GUGiK/OSM sources.

ORLEN STATION NETWORK:
- Polska: ~1 800 stacji (marki ORLEN, BLISKA, oraz partnerskie).
- Germany: ~600 stations under the ORLEN Deutschland brand (former STAR).
- Czechy: ~400 stacji (Benzina, Unipetrol).
- Lithuania, Hungary: selected locations.
- Total ORLEN Group: over 2,800 stations (one of the largest networks in Central Europe).

VITAY LOYALTY PROGRAM:
- Aktywni klienci: ponad 6 mln posiadaczy karty VITAY.
- Mechanism: collecting points for refueling + store purchases.
- Product categories: fuel, shop, STOP CAFE, car wash.
- Data: transakcje, segmentacja RFM (Recency, Frequency, Monetary), predykcja churn.

ARCHITEKTURA DOCELOWA (DATA MART UC8):
- Fact tables: RETAIL_TRANSACTIONS, VITAY_POINTS_EVENTS.
- Dimension tables: DIM_STATION, DIM_CUSTOMER, DIM_PRODUCT, DIM_DATE.
- KPI metrics: average bill, frequency of visits, customer LTV, station NPS.
- ML models: customer segmentation (K-means), churn prediction (XGBoost).

INTEGRACJE TECHNICZNE W SCOPE UC8:
- GUGiK (General Office of Geodesy and Cartography): address and cadastral date.
- OpenStreetMap: POI (points of interest) date around stations.
- ORLEN Connect API: distributors' telemetry date.

SiS APP: UC8_RETAIL_STORES - interactive station map (Pydeck), sales analytics.
        """
    }
]

# ── Public Web Pages to Fetch ─────────────────────────────────────────────────

PAGES_TO_FETCH = [
    # ORLEN Corporate
    {"url": "https://www.orlen.pl/pl/o-firmie/o-grupie/", "title": "ORLEN Grupa — O Firmie", "category": "corporate_overview", "uc_tags": "UC1,UC2,UC3,UC4,UC5,UC6,UC7,UC8"},
    {"url": "https://www.orlen.pl/pl/o-firmie/strategia/", "title": "ORLEN Strategia 2030", "category": "corporate_strategy", "uc_tags": "UC1,UC2,UC3,UC5"},
    {"url": "https://www.orlen.pl/pl/o-firmie/historia/", "title": "ORLEN History", "category": "corporate_overview", "uc_tags": "UC1"},
    {"url": "https://www.orlen.pl/pl/dla-inwestora/", "title": "ORLEN Relacje Inwestorskie", "category": "investor_relations", "uc_tags": "UC3,UC4,UC5,UC6"},
    {"url": "https://www.orlen.pl/pl/dla-inwestora/data-finansowe/", "title": "ORLEN Data Finansowe", "category": "financial_date", "uc_tags": "UC3,UC4,UC5,UC6"},
    # ORLEN Energy
    {"url": "https://www.orlenenergy.pl/", "title": "ORLEN Energy — OZE", "category": "energy_renewables", "uc_tags": "UC7"},
    # PSE Market
    {"url": "https://www.pse.pl/areay-dzialalnosci/rynek-energii", "title": "PSE Rynek Energii", "category": "energy_market", "uc_tags": "UC7"},
    {"url": "https://www.pse.pl/data-systemowe", "title": "PSE Data Systemowe KSE", "category": "energy_market", "uc_tags": "UC7"},
    # TGE
    {"url": "https://tge.pl/o-tge", "title": "TGE Towarowa Giełda Energii", "category": "energy_market", "uc_tags": "UC7"},
    {"url": "https://tge.pl/rynek-energii-elektrycznej", "title": "TGE Rynek Energii Elektrycznej", "category": "energy_market", "uc_tags": "UC7"},
    # NBP
    {"url": "https://nbp.pl/policy-pieniezna/", "title": "NBP Monetary Policy", "category": "regulatory_financial", "uc_tags": "UC4"},
    {"url": "https://nbp.pl/statystyka-i-sprawozdawczosc/ratey/", "title": "NBP Ratey Walut — Metodologia", "category": "market_date", "uc_tags": "UC4"},
    # Energy Regulation
    {"url": "https://www.ure.gov.pl/pl/energy-elektryczna/oze", "title": "URE - Renewable Energy Sources", "category": "regulatory_energy", "uc_tags": "UC7"},
    {"url": "https://www.ure.gov.pl/pl/rynki-energii/energy-elektryczna", "title": "URE Rynek Energii Elektrycznej", "category": "regulatory_energy", "uc_tags": "UC7"},
]

# ── Document store (inline, no web fetch needed) ─────────────────────────────

def get_all_documents():
    """Return all documents (UC docs inline + web pages as placeholder with metadate)."""
    docs = []
    
    # UC documentation
    for doc in UC_DOCS:
        docs.append({
            "DOC_ID": doc["doc_id"],
            "TITLE": doc["title"],
            "CATEGORY": doc["category"],
            "SOURCE_URL": doc["source_url"],
            "UC_TAGS": doc["uc_tags"],
            "CONTENT_TEXT": textwrap.dedent(doc["content"]).strip()
        })
    
    return docs


def fetch_page_text(url: str, title: str) -> str:
    """Fetch plain text from a web page (best-effort, returns metadate on failure)."""
    try:
        import urllib.request
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; ORLEN-KB-Builder/1.0; +https://orlen.pl)",
                "Accept": "text/html,application/xhtml+xml"
            }
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
        
        # Strip HTML tags simply
        import re
        # Remove scripts and styles
        raw = re.sub(r'<(script|style)[^>]*>.*?</(script|style)>', '', raw, flags=re.DOTALL | re.IGNORECASE)
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', raw)
        # Normalize whitespace
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = text.strip()
        # Truncate to ~4000 chars
        if len(text) > 4000:
            text = text[:4000] + "...[truncated]"
        return text if len(text) > 100 else None
    except Exception as e:
        return None


def sql_escape(text: str) -> str:
    """Escape a string for use in a Snowflake SQL single-quoted literal.
    Escapes single quotes and removes & (Snow CLI Jinja template bug)."""
    text = text.replace("'", "''")
    text = text.replace("&", " and ")
    return text


def build_sql_file(docs: list, web_rows: list) -> str:
    """Build a single SQL file with CREATE TABLE + all INSERT statements."""
    lines = [
        "USE DATABASE ORLEN_ENGLISH_DEMO;",
        "USE SCHEMA RFP;",
        "USE WAREHOUSE ORLEN_DEV;",
        "USE ROLE ACCOUNTADMIN;",
        "",
        "CREATE OR REPLACE TABLE ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE (",
        "    DOC_ID      VARCHAR(50)   NOT NULL,",
        "    TITLE       VARCHAR(500)  NOT NULL,",
        "    CATEGORY    VARCHAR(100)  NOT NULL,",
        "    SOURCE_URL  VARCHAR(1000),",
        "    UC_TAGS     VARCHAR(100),",
        "    CONTENT_TEXT TEXT         NOT NULL,",
        "    LOADED_AT   TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()",
        ") COMMENT = 'Knowledge base for ORLEN Cortex Search Service.';",
        "",
    ]

    all_rows = docs + web_rows
    for row in all_rows:
        doc_id   = sql_escape(row["DOC_ID"])
        title    = sql_escape(row["TITLE"])
        cat      = sql_escape(row["CATEGORY"])
        src_url  = sql_escape(row.get("SOURCE_URL") or "internal")
        uc_tags  = sql_escape(row.get("UC_TAGS") or "")
        content  = sql_escape(row["CONTENT_TEXT"])
        lines.append(
            f"INSERT INTO ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE "
            f"(DOC_ID, TITLE, CATEGORY, SOURCE_URL, UC_TAGS, CONTENT_TEXT) "
            f"VALUES ('{doc_id}', '{title}', '{cat}', '{src_url}', '{uc_tags}', '{content}');"
        )

    lines += [
        "",
        "SELECT COUNT(*) AS TOTAL_DOCS, SUM(LENGTH(CONTENT_TEXT)) AS TOTAL_CHARS",
        "FROM ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE;",
    ]
    return "\n".join(lines)


def main():
    import subprocess

    print("=" * 60)
    print("ORLEN Knowledge Base Builder")
    print("=" * 60)

    # 1. Collect inline UC docs
    print("\n--- Collecting UC Documentation (8 docs) ---")
    docs = []
    for doc in get_all_documents():
        docs.append(doc)
        print(f"  ✓ {doc['DOC_ID']} — {doc['TITLE'][:60]}")

    # 2. Fetch web pages
    print("\n--- Fetching Web Pages ---")
    web_rows = []
    for i, page in enumerate(PAGES_TO_FETCH):
        doc_id = f"WEB_{i+1:03d}"
        print(f"  [{i+1}/{len(PAGES_TO_FETCH)}] {page['url']}")
        text = fetch_page_text(page["url"], page["title"])
        if not text:
            text = (
                f"[Page could not be fetched]\n\n"
                f"Title: {page['title']}\nURL: {page['url']}\nCategory: {page['category']}"
            )
            print(f"    ~ placeholder (fetch failed)")
        else:
            print(f"    ✓ {len(text)} chars")
        web_rows.append({
            "DOC_ID": doc_id,
            "TITLE": page["title"],
            "CATEGORY": page["category"],
            "SOURCE_URL": page["url"],
            "UC_TAGS": page["uc_tags"],
            "CONTENT_TEXT": text,
        })
        time.sleep(0.3)

    # 3. Build SQL file and execute via snow sql -f
    sql_path = "/tmp/kb_load.sql"
    sql_content = build_sql_file(docs, web_rows)
    with open(sql_path, "w", encoding="utf-8") as f:
        f.write(sql_content)
    total_rows = len(docs) + len(web_rows)
    print(f"\n--- Executing {total_rows} INSERTs via snow sql ---")

    result = subprocess.run(
        ["snow", "sql", "-c", "SFSEEUROPE_ME_DEMO_603", "-f", sql_path],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print("ERROR:")
        print(result.stderr[-2000:])
    else:
        print(result.stdout[-1000:])
        print(f"\nKnowledge base loaded: {total_rows} documents.")


if __name__ == "__main__":
    main()
