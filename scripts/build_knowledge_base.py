#!/usr/bin/env python3
"""
build_knowledge_base.py — ORLEN Knowledge Base Document Corpus
Fetches public pages (ORLEN IR, PSE, TGE, NBP, regulatory) + inlines UC documentation
Loads into ORLEN_DEMO.RFP.RFP_KNOWLEDGE_BASE table for Cortex Search Service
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
UC1 – Raport MODS (Monthly Oil Data Service) — Dokumentacja Use Case

OPIS: Pulpit zarządzania danymi naftowymi IEA MODS integrujący globalne dane
podaży i popytu produktów naftowych w jednym interfejsie Snowflake.

WŁAŚCICIEL BIZNESOWY: Marek Sitarski, VP Downstream, PKN ORLEN SA.
CENTRUM KOSZTÓW: DOWNSTREAM.
WARSTWA DANYCH: Tabela UC1_MODS (2400 wierszy, dane miesięczne 2019-2023).
KOLUMNY KLUCZOWE: REPORT_DATE, COUNTRY, REGION, PRODUCT_GROUP, SUPPLY_KBPD,
  DEMAND_KBPD, NET_IMPORTS_KBPD, STOCKS_MBBLS, DAYS_FORWARD_COVER.

METRYKI BIZNESOWE:
- Saldo podaży i popytu (nadwyżka/deficyt) w tys. baryłek/dobę.
- Pokrycie zapasami w dniach (minimum OECD: 90 dni, standard IEA).
- Import netto jako wskaźnik zależności energetycznej kraju.
- Wolumeny podaży/popytu per region IEA (Europa, Ameryka Pn., Azja-Pacyfik, etc.)

PRZYPADKI UŻYCIA AGENTA:
- "Jaki był bilans podaży i popytu oleju napędowego w Europie w 2023?"
- "Które kraje miały pokrycie zapasami poniżej 90 dni?"
- "Jak zmienił się import netto ropy dla Polski w latach 2019-2023?"
- "Jaki jest globalny wolumen podaży benzyny w Q3 2022?"

ŹRÓDŁO: Pliki flat IEA MODS (miesięczne). Dane importowane automatycznie przez pipeline Snowflake.
ODŚWIEŻANIE: Miesięczne (po publikacji IEA MODS, ~20. dzień następnego miesiąca).
APLIKACJA SiS: UC1_MODS_DASHBOARD — mapa choroplethowa, wykresy trendów, filtry regionów.
        """
    },
    {
        "doc_id": "UC2_DOC",
        "title": "UC2 – Wholesale Volume Dashboard (Plan vs Actual)",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC2",
        "content": """
UC2 – Wolumen Sprzedaży Hurtowej — Dokumentacja Use Case

OPIS: Dzienny dashboard wolumenu sprzedaży hurtowej paliw ORLEN
z porównaniem realizacji do planu operacyjnego i finansowego.

WŁAŚCICIEL BIZNESOWY: Marek Sitarski, VP Downstream, PKN ORLEN SA.
CENTRUM KOSZTÓW: DOWNSTREAM.
WARSTWA DANYCH: Tabela UC2_WHOLESALE (92 052 wierszy, dane dzienne 2019-2025).
ZIARNISTOŚĆ: Dzienna sprzedaż per produkt per segment klienta.

PRODUKTY: Diesel (ON), Benzyna 95 (PB95), Benzyna 98 (PB98), Jet Fuel (JET), HFO (Ciężki Olej Opałowy), LPG Auto.
SEGMENTY KLIENTÓW: Industrial, Retail Network, Aviation, Marine, Export, Wholesale B2B.
MAPOWANIE PRODUKT→SEGMENT (realistyczne): ON→wszystkie 6; JET→Aviation,Export,Wholesale B2B; HFO→Marine,Industrial,Export; PB95→Retail Network,Wholesale B2B,Export; PB98→Retail Network,Wholesale B2B; LPG→Retail Network,Industrial,Wholesale B2B.
KOLUMNY KLUCZOWE: REPORT_DATE, PRODUCT_CODE, PRODUCT_NAME, CUSTOMER_SEGMENT,
  VOLUME_ACTUAL_T, VOLUME_PLAN_OPS_T, VOLUME_PLAN_FIN_T, PRICE_PLN_T, MARGIN_PLN_T, REVENUE_PLN.

METRYKI BIZNESOWE:
- Realizacja planu operacyjnego (%) = VOLUME_ACTUAL / VOLUME_PLAN_OPS * 100.
- Odchylenie od planu finansowego (tony i wartość PLN).
- Średnia marża jednostkowa [PLN/tona] per produkt.
- Łączny przychód hurtowy [PLN].

PRZYPADKI UŻYCIA AGENTA:
- "Jaka była realizacja planu wolumenu oleju napędowego w 2024?"
- "Porównaj wolumen sprzedaży Jet Fuel w Q1 2024 vs Q1 2023."
- "W którym segmencie klientów były największe odchylenia od planu?"
- "Jaki był trend przychodów hurtowych w 2024 roku?"

ŹRÓDŁO: SAP ERP (SD moduł). Dane wyciągane co dobę przez Snowflake pipeline.
APLIKACJA SiS: UC2_WHOLESALE_VOLUME — wykresy plan/actual, tabele odchyleń, filtry produktu/segmentu.
        """
    },
    {
        "doc_id": "UC3_DOC",
        "title": "UC3 – Revenue Segmentation IFRS 15 / MSSF 15",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC3",
        "content": """
UC3 – Segmentacja Przychodów MSSF 15 — Dokumentacja Use Case

OPIS: Moduł analizy przychodów wg MSSF 15 (IFRS 15 Revenue from Contracts with Customers).
Śledzi aktywa kontraktowe, zobowiązania kontraktowe i przychód odroczony per segment.

WŁAŚCICIEL BIZNESOWY: Robert Jedrzejczyk, VP Finance, PKN ORLEN SA.
CENTRUM KOSZTÓW: FINANCE.
WARSTWA DANYCH: Tabela UC3_REVENUE (240 wierszy, dane miesięczne 2019-2024).

SEGMENTY BIZNESOWE ORLEN: Downstream, Upstream, Energetyka, Detal, Gas.
TYPY ZOBOWIĄZAŃ (IFRS 15): Short-term (<12 mies.), Medium-term (12-36 mies.), Long-term (>36 mies.).
KOLUMNY KLUCZOWE: PERIOD, SEGMENT, SUBSEGMENT, OBLIGATION_TYPE,
  REVENUE_RECOGNIZED_PLN, CONTRACT_ASSET_PLN, CONTRACT_LIABILITY_PLN, DEFERRED_PLN.

DEFINICJE MSSF 15:
- AKTYWA KONTRAKTOWE: Prawo do wynagrodzenia w zamian za dobra/usługi przeniesione na klienta,
  kiedy to prawo jest uzależnione od czegoś innego niż upływ czasu.
- ZOBOWIĄZANIA KONTRAKTOWE: Zobowiązanie do przeniesienia dóbr/usług na klienta,
  od którego otrzymano wynagrodzenie (lub jest ono wymagalne) — zaliczki.
- PRZYCHÓD ODROCZONY: Część wynagrodzenia, która zostanie ujęta w przyszłych okresach.

METRYKI BIZNESOWE:
- Saldo netto kontraktów = aktywa kontraktowe - zobowiązania kontraktowe.
- Przychód ujęty w P&L per segment i typ zobowiązania.
- Analiza deferred revenue backlog.

PRZYPADKI UŻYCIA AGENTA:
- "Jakie są aktywa i zobowiązania kontraktowe segmentu Downstream w 2024?"
- "Ile wynosił przychód odroczony dla segmentu Energetyka?"
- "Porównaj saldo netto kontraktów krótko- vs długoterminowych."

ŹRÓDŁO: SAP FI (Financial Accounting) + Hyperion HFM. Raport miesięczny.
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
UC4 – Dzienny Raport Różnic Kursowych FX — Dokumentacja Use Case

OPIS: Dzienny raport pozycji walutowych Skarbu (Treasury) ORLEN.
Obejmuje ekspozycje RECEIVABLE (należności) i LIABILITY (zobowiązania)
dla klientów wg walut EUR, USD, GBP, CZK z kursami NBP.

WŁAŚCICIEL BIZNESOWY: Robert Jedrzejczyk, VP Finance/Treasury, PKN ORLEN SA.
CENTRUM KOSZTÓW: TREASURY.
WARSTWA DANYCH: Tabela UC4_FX (5 848 wierszy, dane dzienne).

WALUTY: EUR, USD, GBP, CZK.
TYPY POZYCJI: RECEIVABLE (należności FX — aktywa), LIABILITY (zobowiązania FX — pasywa).
KURSY: Kursy średnie NBP (Narodowy Bank Polski) — oficjalne tabele A i B.
KOLUMNY KLUCZOWE: POSITION_DATE, CLIENT_ID, CLIENT_NAME, CONTRACT_ID, CURRENCY,
  EXPOSURE_FC, NBP_RATE, EXPOSURE_PLN, REALIZED_PLN, UNREALIZED_PLN, POSITION_TYPE.

METRYKI BIZNESOWE:
- Wynik FX = różnice kursowe zrealizowane + niezrealizowane [PLN].
- Netto ekspozycja walutowa per waluta (RECEIVABLE - LIABILITY) [PLN].
- Efektywny kurs średni rozliczenia vs kurs NBP.
- Kumulatywny wynik FX YTD.

WYNIK FX vs KURS NBP:
- Gdy kurs rośnie: RECEIVABLE (USD) → zysk, LIABILITY (USD) → strata.
- Gdy kurs spada: RECEIVABLE (USD) → strata, LIABILITY (USD) → zysk.
- ORLEN jest naturalnie krótki EUR z powodu eksportu paliw za granicę.

PRZYPADKI UŻYCIA AGENTA:
- "Jaki był łączny wynik różnic kursowych na EUR w 2024?"
- "Porównaj realizowane vs niezrealizowane różnice kursowe na USD."
- "Jakie są 5 największych ekspozycji walutowych według kontrahenta?"
- "Jak kurs USD/PLN wpłynął na wynik FX w Q2 2024?"

ŹRÓDŁO: SAP Treasury + automatyczne pobieranie kursów NBP API.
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
UC5 – Raport Kosztów Projekt Skylane — Dokumentacja Use Case

OPIS: Skonsolidowany raport kosztów dla projektu transformacji finansowej
Skylane integrujący dane z 4 systemów ERP: SAP_PL, SAP_CZ, SAP_DE, Oracle EBS.
Kategorie: doradztwo (consulting), prawne (legal), marketing, sponsoring, PR.

WŁAŚCICIEL BIZNESOWY: Robert Jedrzejczyk, VP Finance, PKN ORLEN SA.
CENTRUM KOSZTÓW: FINANCE.
WARSTWA DANYCH: Tabela UC5_COSTS (2 160 wierszy, dane miesięczne 2022-2025).

SPÓŁKI GRUPY ORLEN W SCOPE: ORLEN SA (Polska), Unipetrol (Czechy), ORLEN Deutschland (Niemcy),
  ORLEN Upstream, ORLEN Energetyka.
ŹRÓDŁA ERP: SAP_PL (główny SAP ORLEN SA), SAP_CZ (Unipetrol), SAP_DE (Deutschland), Oracle_EBS.
KATEGORIE KOSZTOWE: Consulting, Legal, Marketing, Sponsoring, PR.

KOLUMNY KLUCZOWE: PERIOD, ENTITY, COST_CATEGORY, SUBCATEGORY, VENDOR_NAME,
  CAPEX_OPEX, BUDGET_PLN, ACTUAL_PLN, COMMITMENT_PLN, ERP_SOURCE.

METRYKI BIZNESOWE:
- Realizacja budżetu [%] = ACTUAL / BUDGET * 100.
- Odchylenie od budżetu [PLN] = BUDGET - ACTUAL.
- Łącznie zaangażowane [PLN] = ACTUAL + COMMITMENT.
- Porównanie CAPEX vs OPEX per kategoria.

PRZYPADKI UŻYCIA AGENTA:
- "Jaka jest realizacja budżetu kosztów doradztwa w 2024?"
- "Porównaj koszty consulting między ORLEN SA a Unipetrol."
- "Jakie są zobowiązania (commitments) na koniec Q3 2024?"
- "Który vendor miał największy udział w kosztach legal?"

PROJEKT SKYLANE: Transformacja systemu finansowego Grupy ORLEN — centralizacja
raportowania, migracja z Oracle EBS na S/4HANA, wdrożenie Hyperion HFM jako systemu
konsolidacji. Szacowany budżet: 250 mln PLN w latach 2022-2026.

APLIKACJA SiS: UC5_COST_REPORT — tabele kosztów, waterfall budżet vs actual, KPIs.
        """
    },
    {
        "doc_id": "UC6_DOC",
        "title": "UC6 – E&P Upstream Financial Performance Dashboard",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC6",
        "content": """
UC6 – Upstream E&P Wyniki Finansowe — Dokumentacja Use Case

OPIS: Kwartalny dashboard wyników finansowych i operacyjnych działalności
poszukiwawczo-wydobywczej (E&P) ORLEN w Polsce, Czechach i Estonii.
Multi-walutowy (USD/PLN/waluta funkcjonalna).

WŁAŚCICIEL BIZNESOWY: Ireneusz Prugar, VP Upstream, PKN ORLEN SA.
CENTRUM KOSZTÓW: UPSTREAM_EP.
WARSTWA DANYCH: Tabela UC6_UPSTREAM (56 wierszy, dane kwartalne 2019-2022).

LINIE BIZNESOWE E&P:
- EP Poland: złoża ropy i gazu w Polsce (Barnowko, Lubiatow, Miocin, Plotki).
- EP Czech: złoża ropy i gazu w Czechach (Bystrice, Duchcov, Zaluzi). Segment Unipetrol.
- EP Baltics: łupki bitumiczne w Estonii (Pakri). Spółka Enefit.

TYPY ZASOBÓW: Oil (ropa naftowa), Gas (gaz ziemny), Oil Shale (łupki bitumiczne).
WALUTY FUNKCJONALNE: PLN (EP Poland), CZK (EP Czech), EUR (EP Baltics/Estonia).

METRYKI KLUCZOWE:
- Produkcja [boed]: baryłki ekwiwalentu ropy na dobę (barrels of oil equivalent per day).
- Rezerwy 2P [mmboe]: rezerwy Proved+Probable wg SPE-PRMS standard (mln boe).
- CAPEX [mln USD]: nakłady inwestycyjne (wiercenia, infrastruktura, seismika).
- OPEX [USD/boe]: koszt operacyjny na baryłkę = lifting cost.
- EBITDA [mln USD/PLN]: zysk przed odsetkami, podatkami, amortyzacją.
- Marża EBITDA [%] = EBITDA / REVENUE * 100.

STANDARDY BRANŻOWE:
- SPE-PRMS (Society of Petroleum Engineers - Petroleum Resource Management System):
  standard klasyfikacji i raportowania zasobów węglowodorowych.
- Rezerwy 2P = Proved (P1) + Probable (P2) — standard raportowania ORLEN.
- boe (barrel of oil equivalent): 1 boe = 6 MCF gazu = ok. 159 litrów ropy.

PRZYPADKI UŻYCIA AGENTA:
- "Jaka była produkcja EP Czech w 2021 roku?"
- "Porównaj EBITDA złóż ropy i łupków bitumicznych."
- "Które złoże ma najwyższe rezerwy 2P?"
- "Jak zmienił się OPEX na boe w EP Poland w ostatnich kwartałach?"
- "Jaka jest łączna produkcja E&P ORLEN w boed?"

APLIKACJA SiS: UC6_UPSTREAM — mapa złóż, wykresy produkcji i rezerw, waterfall EBITDA.
        """
    },
    {
        "doc_id": "UC7_DOC",
        "title": "UC7 – Wind Farm Kobylnica (OZE Analytics + Cortex ML FORECAST)",
        "category": "use_case_documentation",
        "source_url": "internal",
        "uc_tags": "UC7",
        "content": """
UC7 – Farma Wiatrowa Kobylnica — Dokumentacja Use Case

OPIS: Zaawansowana analityka operacyjna farmy wiatrowej Kobylnica (18 turbin, 36 MW)
łącząca dane sensorowe AVEVA PI, meteorologię IMGW i rynek energii PSE/TGE.
Zawiera prognozowanie generacji wiatru za pomocą Snowflake Cortex ML FORECAST.

WŁAŚCICIEL BIZNESOWY: Tomasz Staszak, VP Energy, ORLEN Energia Odnawialna.
CENTRUM KOSZTÓW: ENERGY_RENEWABLES.
LOKALIZACJA: Kobylnica, Województwo Pomorskie, Polska (54°25'N 17°13'E).
MOC ZAINSTALOWANA: 36 MW (18 turbin x 2 MW każda, model Vestas V80-2.0).

ŹRÓDŁA DANYCH:
1. UC7_WIND_SENSOR (12 960 wierszy): Odczyty 15-minutowe z 18 turbin (T01-T18).
   Źródło: AVEVA PI System (historian).
   Pola: TS, TURBINE_ID, WIND_SPEED_MS, WIND_DIR_DEG, AIR_TEMP_C, POWER_OUTPUT_KW, STATUS.
2. UC7_WEATHER (720 wierszy): Godzinowe dane meteorologiczne Kobylnicy.
   Źródło: IMGW-PIB (Instytut Meteorologii i Gospodarki Wodnej) + Open-Meteo API.
   Pola: TS, WIND_SPEED_10M_MS, WIND_SPEED_100M_MS, WIND_DIR_DEG, TEMPERATURE_C, IS_FORECAST.
3. UC7_MARKET (720 wierszy): Godzinowe ceny energii elektrycznej i dane rynku KSE.
   Źródło: PSE (Polskie Sieci Elektroenergetyczne) API + TGE (Towarowa Giełda Energii).
   Pola: TS, PSE_PRICE_PLN_MWH, TGE_PRICE_PLN_MWH, SYSTEM_LOAD_MW, WIND_GENERATION_MW, BALANCING_COST_PLN.

POWIĄZANIA DANYCH:
- Sensor (15 min) ← DATE_TRUNC('HOUR') → Weather (1h): sprzężenie z danymi meteorologicznymi.
- Sensor (15 min) ← DATE_TRUNC('HOUR') → Market (1h): wycena energii wg cen PSE/TGE.

CORTEX ML FORECAST:
Model FORECAST trenowany na danych historycznych (prędkość wiatru, temperatura, kierunek)
do przewidywania generacji mocy na 48h do przodu. Typy modeli: per-turbina + farma łącznie.
Wyniki prognoz zapisywane do tabeli UC7_FORECAST.

STATUSY TURBINY:
- OK: normalna praca.
- WARNING: ostrzeżenie (np. wibracje ponadnormatywne, wysoka temp. łożysk).
- FAULT: awaria — turbina wyłączona.
- MAINT: planowa konserwacja (przeglądy co 6 miesięcy).

METRYKI BIZNESOWE:
- Dyspozycyjność farmy [%] = (czas OK / czas łączny) * 100. Cel: ≥97%.
- Współczynnik wykorzystania mocy [CF%] = aktualna generacja / moc zainstalowana.
- Szacunkowy przychód = SUM(power_kw) / 1000 * PSE_price / 4 [PLN/15 min].
- Koszt bilansowania = zapłacony przez operatora za odchylenie od grafiku generacji.

PRZYPADKI UŻYCIA AGENTA:
- "Jaka była łączna generacja farmy Kobylnica w ostatnim tygodniu?"
- "Które turbiny miały awarię w 2024 roku i jak długo były wyłączone?"
- "Jaka jest prognoza generacji na najbliższe 24 godziny?"
- "Jak cena PSE koreluje z generacją wiatrową w Polsce?"
- "Jaki był szacunkowy przychód ze sprzedaży energii w grudniu 2024?"

APLIKACJA SiS: UC7_WIND_FARM — mapa farm, wykresy czasowe generacji, heat-mapy statusów, prognoza ML.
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
lojalnościowego VITAY. UC8 nie posiada pełnego Data Mart — prezentuje architekturę
docelową dla przyszłej implementacji.

WŁAŚCICIEL BIZNESOWY: Piotr Szymański, VP Retail, PKN ORLEN SA.
CENTRUM KOSZTÓW: RETAIL_CONSUMERS.
STATUS: HLD / Architecture Blueprint — dane demonstracyjne na mapie stacji ze źródeł GUGiK/OSM.

SIEĆ STACJI ORLEN:
- Polska: ~1 800 stacji (marki ORLEN, BLISKA, oraz partnerskie).
- Niemcy: ~600 stacji pod marką ORLEN Deutschland (dawny STAR).
- Czechy: ~400 stacji (Benzina, Unipetrol).
- Litwa, Węgry: wybrane lokalizacje.
- Razem Grupa ORLEN: ponad 2 800 stacji (jedna z największych sieci w Europie Środkowej).

PROGRAM LOJALNOŚCIOWY VITAY:
- Aktywni klienci: ponad 6 mln posiadaczy karty VITAY.
- Mechanizm: zbieranie punktów za tankowanie + zakupy sklepowe.
- Kategorie produktów: paliwa, sklep, kawiarnia STOP CAFE, myjnia.
- Dane: transakcje, segmentacja RFM (Recency, Frequency, Monetary), predykcja churn.

ARCHITEKTURA DOCELOWA (DATA MART UC8):
- Tabele faktów: RETAIL_TRANSACTIONS, VITAY_POINTS_EVENTS.
- Tabele wymiarów: DIM_STATION, DIM_CUSTOMER, DIM_PRODUCT, DIM_DATE.
- Metryki KPI: średni rachunek, częstotliwość wizyt, LTV klienta, NPS stacji.
- Modele ML: segmentacja klientów (K-means), predykcja churn (XGBoost).

INTEGRACJE TECHNICZNE W SCOPE UC8:
- GUGiK (Główny Urząd Geodezji i Kartografii): dane adresowe i katastralne.
- OpenStreetMap: dane POI (points of interest) wokół stacji.
- ORLEN Connect API: dane telemetryczne dystrybutorów.

APLIKACJA SiS: UC8_RETAIL_STORES — mapa interaktywna stacji (Pydeck), analityka sprzedaży.
        """
    }
]

# ── Public Web Pages to Fetch ─────────────────────────────────────────────────

PAGES_TO_FETCH = [
    # ORLEN Corporate
    {"url": "https://www.orlen.pl/pl/o-firmie/o-grupie/", "title": "ORLEN Grupa — O Firmie", "category": "corporate_overview", "uc_tags": "UC1,UC2,UC3,UC4,UC5,UC6,UC7,UC8"},
    {"url": "https://www.orlen.pl/pl/o-firmie/strategia/", "title": "ORLEN Strategia 2030", "category": "corporate_strategy", "uc_tags": "UC1,UC2,UC3,UC5"},
    {"url": "https://www.orlen.pl/pl/o-firmie/historia/", "title": "ORLEN Historia", "category": "corporate_overview", "uc_tags": "UC1"},
    {"url": "https://www.orlen.pl/pl/dla-inwestora/", "title": "ORLEN Relacje Inwestorskie", "category": "investor_relations", "uc_tags": "UC3,UC4,UC5,UC6"},
    {"url": "https://www.orlen.pl/pl/dla-inwestora/dane-finansowe/", "title": "ORLEN Dane Finansowe", "category": "financial_data", "uc_tags": "UC3,UC4,UC5,UC6"},
    # ORLEN Energy
    {"url": "https://www.orlenenergia.pl/", "title": "ORLEN Energia — OZE", "category": "energy_renewables", "uc_tags": "UC7"},
    # PSE Market
    {"url": "https://www.pse.pl/obszary-dzialalnosci/rynek-energii", "title": "PSE Rynek Energii", "category": "energy_market", "uc_tags": "UC7"},
    {"url": "https://www.pse.pl/dane-systemowe", "title": "PSE Dane Systemowe KSE", "category": "energy_market", "uc_tags": "UC7"},
    # TGE
    {"url": "https://tge.pl/o-tge", "title": "TGE Towarowa Giełda Energii", "category": "energy_market", "uc_tags": "UC7"},
    {"url": "https://tge.pl/rynek-energii-elektrycznej", "title": "TGE Rynek Energii Elektrycznej", "category": "energy_market", "uc_tags": "UC7"},
    # NBP
    {"url": "https://nbp.pl/polityka-pieniezna/", "title": "NBP Polityka Pieniężna", "category": "regulatory_financial", "uc_tags": "UC4"},
    {"url": "https://nbp.pl/statystyka-i-sprawozdawczosc/kursy/", "title": "NBP Kursy Walut — Metodologia", "category": "market_data", "uc_tags": "UC4"},
    # Energy Regulation
    {"url": "https://www.ure.gov.pl/pl/energia-elektryczna/oze", "title": "URE — Odnawialne Źródła Energii", "category": "regulatory_energy", "uc_tags": "UC7"},
    {"url": "https://www.ure.gov.pl/pl/rynki-energii/energia-elektryczna", "title": "URE Rynek Energii Elektrycznej", "category": "regulatory_energy", "uc_tags": "UC7"},
]

# ── Document store (inline, no web fetch needed) ─────────────────────────────

def get_all_documents():
    """Return all documents (UC docs inline + web pages as placeholder with metadata)."""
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
    """Fetch plain text from a web page (best-effort, returns metadata on failure)."""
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
        "USE DATABASE ORLEN_DEMO;",
        "USE SCHEMA RFP;",
        "USE WAREHOUSE ORLEN_DEV;",
        "USE ROLE ACCOUNTADMIN;",
        "",
        "CREATE OR REPLACE TABLE ORLEN_DEMO.RFP.RFP_KNOWLEDGE_BASE (",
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
            f"INSERT INTO ORLEN_DEMO.RFP.RFP_KNOWLEDGE_BASE "
            f"(DOC_ID, TITLE, CATEGORY, SOURCE_URL, UC_TAGS, CONTENT_TEXT) "
            f"VALUES ('{doc_id}', '{title}', '{cat}', '{src_url}', '{uc_tags}', '{content}');"
        )

    lines += [
        "",
        "SELECT COUNT(*) AS TOTAL_DOCS, SUM(LENGTH(CONTENT_TEXT)) AS TOTAL_CHARS",
        "FROM ORLEN_DEMO.RFP.RFP_KNOWLEDGE_BASE;",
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
