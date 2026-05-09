"""
UC8 — Sieć C&P i architektura HLD
Przegląd architektury — 5 źródeł ERP, wdrożenie SPCS, 2FA, współbieżność 2 000 użytkowników.
Interesariusz: Wiceprezes ds. Konsumentów (transformacja sieci C&P).
"""

import streamlit as st
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, page_header, section, info_tip, sidebar_manual

st.set_page_config(page_title="UC8 — Sieć C&P i architektura HLD", page_icon="O", layout="wide")
apply_theme()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_logo()
    st.markdown("### Architektura HLD")
    st.caption("Dashboard C&P · Grupa ORLEN")
    st.markdown("---")
    view = st.radio("Sekcja", [
        "Przegląd rozwiązania",
        "Architektura HLD",
        "Architektura bezpieczeństwa",
        "Architektura skalowalności",
        "Źródła danych i integracja",
        "Pokrycie UC i zgodność z wymaganiami",
    ])
    st.markdown("---")
    st.caption("Właściciel architektury: Snowflake EMEA")
    st.caption("Platforma: Snowflake SPCS · SiS")

    sidebar_manual([
        {"heading": "Cel dashboardu",
         "body": "<p>Architektura platformy danych dla sieci ~2000 stacji C&P ORLEN. "
                 "Prezentuje <b>projekt wysokopoziomowy (HLD)</b> integracji 5 źródeł danych.</p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Stacje aktywne</b> — liczba stacji raportujących dane</li>"
                 "<li><b>Wolumen paliwowy</b> — sprzedaż dziennna/miesięczna (litry)</li>"
                 "<li><b>Transakcje</b> — liczba transakcji POS</li>"
                 "<li><b>Uptime</b> — dostępność systemów stacyjnych</li>"
                 "</ul>"},
        {"heading": "Jak czytać wykresy",
         "body": "<ul>"
                 "<li><b>Architektura</b> — diagram przepływu danych EPS → Snowflake</li>"
                 "<li><b>Bezpieczeństwo</b> — model 2FA/MFA dla operatorów stacji</li>"
                 "<li><b>Skalowalność</b> — projekt współbieżności 2000 użytkowników</li>"
                 "</ul>"},
        {"heading": "Filtry",
         "body": "<p>Wybierz <b>region</b>, <b>typ stacji</b> i <b>zakres dat</b>.</p>"},
        {"heading": "Decyzje biznesowe",
         "body": "<ul>"
                 "<li>Walidacja architektury HLD przed implementacją</li>"
                 "<li>Planowanie migracji danych EPS/ZASP do Snowflake</li>"
                 "<li>Wymiarowanie infrastruktury dla 2000 współbieżnych sesji</li>"
                 "</ul>"},
    ])

# ── Header ────────────────────────────────────────────────────────────────────
page_header("UC8 — Dashboard C&P i architektura HLD",
            "Architektura aplikacji natywnej Snowflake dla platformy analitycznej Grupy ORLEN")

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Główny interesariusz</span><br>"
    "<span style='color:#888;font-size:12px;'>Wiceprezes ds. Konsumentów · Transformacja sieci C&P i lojalnościowej</span>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════
if view == "Przegląd rozwiązania":
# ═══════════════════════════════════════════════════════════════════
    section("Platforma Analityczna ORLEN — Zakres projektu")
    info_tip("Trzy kluczowe liczby: 5 systemów źródłowych, 8 use case'ów, 2000 użytkowników szczytowo.")

    c1, c2, c3 = st.columns(3, gap="large")
    for col, title, value, sub, color in [
        (c1, "Systemy źródłowe",       "5",          "SAP PL/CZ/DE · Oracle EBS · EPS · ZASP", "#E30613"),
        (c2, "Dostarczone UC",         "8",          "UC1 do UC8 — Pełny zakres wymagań",       "#29B5E8"),
        (c3, "Aktywni użytkownicy",    "2 000",      "Szczytowa współbieżność — skalowanie horyzontalne SPCS","#F5A623"),
    ]:
        col.markdown(
            f"<div style='background:#111;border:1px solid #333;border-top:4px solid {color};"
            f"border-radius:8px;padding:20px;text-align:center;'>"
            f"<div style='color:{color};font-size:36px;font-weight:bold;'>{value}</div>"
            f"<div style='color:#fff;font-size:14px;font-weight:bold;margin:4px 0;'>{title}</div>"
            f"<div style='color:#888;font-size:11px;'>{sub}</div>"
            f"</div>", unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    section("Pokrycie domen biznesowych")
    info_tip("Zielony = Live, pomarańczowy = HLD — każdy UC mapuje się na konkretny system źródłowy.")
    uc_data = [
        ("UC1","Raport IEA MODS",           "Downstream","Wiceprezes Downstream", "Pliki płaskie IEA MODS","Live"),
        ("UC2","Sprzedaż hurtowa",           "Downstream","Wiceprezes Downstream", "SAP ERP / dzienne zasilanie","Live"),
        ("UC3","Segmentacja przychodów",     "Finanse",   "Wiceprezes Finansów",   "SAP FI / HFM","Live"),
        ("UC4","Różnice kursowe",            "Finanse",   "Wiceprezes Finansów",   "SAP Skarbowość / NBP","Live"),
        ("UC5","Zarządzanie kosztami","Finanse","Wiceprezes Finansów",   "SAP PL/CZ/DE · Oracle EBS","Live"),
        ("UC6","Upstream operacyjny",        "Upstream",  "Wiceprezes Upstream",   "ORLEN Upstream SCADA","Live"),
        ("UC7","Prognoza farmy wiatrowej",   "Energetyka","Wiceprezes Energetyki", "AVEVA PI · PSE · TGE","Live"),
        ("UC8","Sieć C&P HLD",      "Konsumenci","Wiceprezes Konsumentów","EPS · ZASP","HLD"),
        ("UC9","Planowanie stacji EV",       "Downstream","Wiceprezes Downstream", "EV_SITE_FINDER (OSM+H3)","Live"),
    ]
    for uc, name, domain, owner, sources, status in uc_data:
        color = "#90EE90" if status == "Live" else "#F5A623"
        st.markdown(
            f"<div style='background:#111;border:1px solid #222;border-left:3px solid {color};"
            f"border-radius:4px;padding:8px 14px;margin:4px 0;display:flex;align-items:center;gap:20px;'>"
            f"<span style='color:{color};font-weight:bold;min-width:40px;'>{uc}</span>"
            f"<span style='color:#fff;min-width:180px;'>{name}</span>"
            f"<span style='color:#888;min-width:100px;font-size:12px;'>{domain}</span>"
            f"<span style='color:#aaa;min-width:140px;font-size:12px;'>{owner}</span>"
            f"<span style='color:#555;font-size:11px;'>{sources}</span>"
            f"</div>", unsafe_allow_html=True
        )

# ═══════════════════════════════════════════════════════════════════
elif view == "Architektura HLD":
# ═══════════════════════════════════════════════════════════════════
    section("Diagram architektury wysokopoziomowej")
    info_tip("Przepływ danych: 5 systemów ERP → ZASP/CDC → Snowflake (Raw → Mart → SiS) → 2000 użytkowników.")

    st.markdown("""
```
┌──────────────────────────────────────────────────────────────────────────┐
│                     WARSTWA ŹRÓDŁOWA (5 SYSTEMÓW)                        │
│                                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │ SAP_PL   │  │ SAP_CZ   │  │ SAP_DE   │  │ Oracle   │  │ EPS      │  │
│  │ (ORLEN   │  │ (Uni-    │  │ (ORLEN   │  │ EBS      │  │ (SQL     │  │
│  │  SA)     │  │  petrol) │  │  DE)     │  │(Upstream)│  │ Server)  │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  │
│       │              │              │              │              │        │
│  ┌──────────────────────────────────────────────────────────────┐        │
│  │                  ZASP / WARSTWA INTEGRACJI                   │        │
│  │            (Magistrala danych · CDC · API)                   │        │
│  └──────────────────────────┬───────────────────────────────────┘        │
└─────────────────────────────┼────────────────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────────────────┐
│                        PLATFORMA SNOWFLAKE                               │
│                                                                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐         │
│  │  WARSTWA RAW    │  │  WARSTWA MART   │  │  FEATURE STORE  │         │
│  │  (ORLEN_DEMO    │  │ Tabele UC1..UC8 │  │  UC7 pogoda +   │         │
│  │   .RFP)         │  │ + widoki        │  │  cechy MODS     │         │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘         │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐        │
│  │              WARSTWA SNOWFLAKE CORTEX AI                    │        │
│  │  ML FORECAST (UC7) · Cortex Search · Cortex Analyst        │        │
│  └─────────────────────────────────────────────────────────────┘        │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐        │
│  │            STREAMLIT IN SNOWFLAKE (SiS)                     │        │
│  │  9 aplikacji: Landing + UC1-UC8 · Pody horyzontalne SPCS   │        │
│  └─────────────────────────────────────────────────────────────┘        │
└──────────────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼────────────────┐
              │               │                │
        ┌─────▼───┐    ┌──────▼──┐    ┌───────▼─────┐
        │ Użytk.  │    │ Partnerzy│    │  Narzędzia  │
        │  ORLEN  │    │ zewn.   │    │  BI (Tableau)│
        │ (2 000  │    │ (API)    │    └─────────────┘
        │  szczyt)│    └─────────┘
        └─────────┘
```
    """)

    st.markdown("""
### Uwagi do komponentów

| Warstwa | Technologia | Szczegóły |
|---|---|---|
| Zasilanie ERP | Snowpipe / ZASP CDC | Przyrostowe ładowanie CDC z 5 systemów źródłowych |
| Hurtownia danych | Snowflake VPS (Warszawa) | 3 warstwy: Raw → Refined → Mart |
| Feature Store | Tabele Snowflake | Cechy pogodowe UC7 + cechy MODS do trenowania ML |
| ML / AI | Cortex ML FORECAST | Prognoza godzinowa + dzienna generacji energii wiatrowej |
| Aplikacja | Streamlit in Snowflake (SiS) | 9 aplikacji, Python 3.11, pakiet utils |
| Wdrożenie | SPCS + SiS | Automatyczne skalowanie podów dla współbieżnego obciążenia |
| Kontrola dostępu | Snowflake RBAC + SSO | Hierarchia ról: ORLEN_VIEWER → ORLEN_ANALYST → ADMIN |
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Architektura bezpieczeństwa":
# ═══════════════════════════════════════════════════════════════════
    section("Architektura bezpieczeństwa — Projekt 2FA / MFA")
    info_tip("Każda rola wymaga MFA — konta serwisowe używają uwierzytelniania kluczem (bez MFA).")

    st.markdown("""
```
┌─────────────────────────────────────────────────────────────────┐
│               ZARZĄDZANIE TOŻSAMOŚCIĄ I DOSTĘPEM                 │
│                                                                 │
│  ┌───────────────┐     ┌───────────────┐    ┌───────────────┐  │
│  │  ORLEN AD /   │────▶│   Okta (IdP)  │───▶│  Snowflake    │  │
│  │  Azure AD     │     │  SSO SAML 2.0 │    │  OAuth 2.0    │  │
│  └───────────────┘     └───────┬───────┘    └───────────────┘  │
│                                 │                               │
│                         ┌───────▼───────┐                      │
│                         │  Warstwa MFA  │                      │
│                         │  (TOTP/Push)  │                      │
│                         └───────────────┘                      │
└─────────────────────────────────────────────────────────────────┘

PRZEPŁYW UWIERZYTELNIANIA:
  1. Użytkownik uwierzytelnia się przez ORLEN Azure AD (korporacyjne SSO)
  2. Wyzwanie MFA przez Okta Verify (TOTP) lub MS Authenticator push
  3. Asercja SAML 2.0 przekazywana do endpointu OAuth Snowflake
  4. Sesja Snowflake tworzona z przypisaniem warehouse wg roli
  5. Odświeżanie tokenu: 8h sesja, 30 dni odświeżanie (konfigurowalne per rola)

WYMUSZANIE POLITYKI MFA:
  ┌─────────────────────────────────────────────────┐
  │  ORLEN_ADMIN       → MFA WYMAGANE (zawsze)      │
  │  ORLEN_ANALYST     → MFA WYMAGANE                │
  │  ORLEN_VIEWER      → MFA WYMAGANE (SSO przez AD)│
  │  SERVICE_ACCOUNT   → Uwierzytelnianie kluczem   │
  │                       (bez MFA)                   │
  └─────────────────────────────────────────────────┘
```
    """)

    col_s1, col_s2 = st.columns(2, gap="large")
    with col_s1:
        st.markdown("""
#### Ochrona danych

| Zabezpieczenie | Implementacja |
|---|---|
| Szyfrowanie w spoczynku | AES-256 (zarządzane przez Snowflake) |
| Szyfrowanie w tranzycie | TLS 1.3 |
| Maskowanie kolumn | Dynamic Data Masking (pola RODO) |
| Bezpieczeństwo wierszy | Row Access Policies wg jednostki biznesowej |
| Ścieżka audytu | ACCESS_HISTORY + QUERY_HISTORY (365 dni) |
| Rezydencja danych | VPS Warszawa — suwerenność danych UE |
        """)
    with col_s2:
        st.markdown("""
#### Bezpieczeństwo sieci

| Warstwa | Zabezpieczenie |
|---|---|
| Network Policy | Lista dozwolonych IP — zakresy korporacyjne ORLEN |
| Private Link | Azure Private Link (Snowflake VPS) |
| SPCS | Wstrzykiwanie VNet — brak publicznego ruchu wychodzącego |
| Brama API | APIM + WAF przed ZASP |
| Zarządzanie sekretami | Azure Key Vault — brak haseł jawnym tekstem |
| Zarządzanie podatnościami | Snowflake Trust Center — ciągłe skanowanie |
        """)

    st.markdown("""
#### Zabezpieczenia RODO / Zgodność regulacyjna

- **Dane osobowe w programie lojalnościowym (UC8):** Dynamic Data Masking zastosowany na kolumnach `CUSTOMER_ID`, `EMAIL`, `PHONE`  
  dla roli `ORLEN_VIEWER`. `ORLEN_ANALYST` widzi tylko zahaszowane identyfikatory.
- **Retencja danych:** Konfigurowalny Time Travel (90 dni) + Fail-Safe.  
- **Prawo do usunięcia:** Workflow `DELETE + TRUNCATE` ze ścieżką audytu Access History.
- **Dostęp IOD:** Dedykowana rola `ORLEN_DPO` z prawem odczytu ACCESS_HISTORY + nadpisanie maskowania.
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Architektura skalowalności":
# ═══════════════════════════════════════════════════════════════════
    section("Architektura skalowalności — 2 000 współbieżnych użytkowników")
    info_tip("VIEWER warehouse skaluje się do 8 klastrów — polityka ECONOMY minimalizuje koszty.")

    st.markdown("""
```
MODEL DYSTRYBUCJI OBCIĄŻENIA — 2 000 SZCZYTOWYCH WSPÓŁBIEŻNYCH UŻYTKOWNIKÓW

  ┌───────────────────────────────────────────────────────┐
  │         WARSTWY UŻYTKOWNIKÓW (szacunkowy rozkład)     │
  │                                                       │
  │  Power Users (50)     → Bezpośredni SQL przez Snowsight│
  │  Analitycy (450)      → Aplikacje SiS ciężkie zapyt.  │
  │  Standardowi (1 200)  → Aplikacje SiS odczyt/filtr    │
  │  Konsumenci dashb.    → Landing / odświeżanie KPI     │
  │     (300)                                             │
  └───────────────────────────────────────────────────────┘

STRATEGIA WYMIAROWANIA WAREHOUSE:

  ORLEN_DEV       XS  →  Rozwój (1 klaster)
  ORLEN_VIEWER    S   →  Konsumenci SiS tylko-odczyt (2-8 klastrów)
  ORLEN_ANALYST   M   →  Obciążenia analityczne (1-4 klastrów)
  ORLEN_ADMIN     L   →  Admin / pipeline ETL (1-2 klastrów)
  ORLEN_CORTEX    M   →  ML FORECAST + wywołania Cortex AI (1-3 klastrów)

PARAMETRY AUTO-SKALOWANIA (ORLEN_VIEWER):
  MIN_CLUSTER_COUNT = 2   (zawsze aktywna baza)
  MAX_CLUSTER_COUNT = 8   (obsługa 2 000 szczytowych)
  AUTO_SUSPEND      = 60s (optymalizacja kosztów)
  SCALING_POLICY    = 'ECONOMY'  (skalowanie na podstawie kolejki)

USŁUGA AKCELERACJI ZAPYTAŃ (QAS):
  Włączona na: ORLEN_ANALYST, ORLEN_VIEWER
  Kwalifikujące się zapytania: UC2 dzienne skany (92k wierszy), UC4 dzienne złączenia (5.8k wierszy)
  Oczekiwane przyspieszenie: 2-4× na dużych agregacjach

WYKORZYSTANIE CACHE WYNIKÓW:
  Wszystkie aplikacje SiS używają @st.cache_data(ttl=300) w warstwie Python.
  Cache wyników Snowflake pokrywa powtórzone identyczne zapytania (24h).
  Oczekiwany współczynnik trafień cache: ~70% dla standardowych obciążeń.
```
    """)

    st.markdown("""
#### Planowanie pojemności — sesje współbieżne

| Scenariusz | Użytkownicy | Warehouse | Klastry | Kredyty/h |
|---|---|---|---|---|
| Poza szczytem | 100 | VIEWER(XS) | 1 | 1 |
| Normalna praca | 500 | VIEWER(S)/ANALYST(M) | 3 | 12 |
| Szczyt (cykl budżetowy) | 2 000 | VIEWER(S) × 8 klastrów | 8 | 64 |
| Awaryjne skalowanie | 2 000+ | Multi-cluster + QAS | 10 | 80 |

#### Cele SLA

| Metryka | Cel | Mechanizm |
|---|---|---|
| Czas ładowania aplikacji SiS | < 3s | Cache wyników + optymalizacja zapytań |
| Odświeżanie KPI | < 5s | Zapytania z cache warehouse |
| ML FORECAST (72h) | < 30s | Pula obliczeniowa SPCS |
| Świeżość danych (ERP) | 15 min | Snowpipe + CDC z ZASP |
| Dostępność | 99,9% | SLA Snowflake + HA multi-cluster |
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Źródła danych i integracja":
# ═══════════════════════════════════════════════════════════════════
    section("Mapa integracji systemów źródłowych")
    info_tip("12 źródeł danych — EPS i ZASP to kluczowe systemy dla UC8 (sieć C&P).")

    st.markdown("""
| # | Źródło | System | Podmiot | Pokrycie UC | Wzorzec ładowania |
|---|---|---|---|---|---|
| 1 | SAP_PL | SAP S/4HANA | ORLEN SA (Polska) | UC2,UC3,UC4,UC5 | CDC przez ZASP → Snowpipe |
| 2 | SAP_CZ | SAP ECC | Unipetrol (Czechy) | UC5,UC6 | CDC przez ZASP → Snowpipe |
| 3 | SAP_DE | SAP ECC | ORLEN Deutschland | UC5 | Batch → Azure Blob → Snowpipe |
| 4 | Oracle EBS | Oracle E-Business Suite | ORLEN Upstream | UC5,UC6 | Nifi extract → Stage |
| 5 | EPS | SQL Server (legacy) | POS C&P / Lojalność | UC8 | ODBC extract → Stage |
| 6 | ZASP | SAP BTP (Integracja) | Magistrala integracji Grupy | UC2-UC8 | Hub orkiestracji CDC |
| 7 | AVEVA PI | Historian | Dane czujników UC7 | UC7 | PI SDK → SPCS → Snowpipe |
| 8 | PSE S.A. | REST API | Rynek dnia następnego | UC7 | Godzinowy pull API → Snowpipe |
| 9 | TGE | REST API | Rynek spot/bilansowy | UC7 | Godzinowy pull API → Snowpipe |
| 10 | IEA MODS | SFTP pliki płaskie | Globalna podaż/popyt ropy | UC1 | Miesięczny ETL → Stage |
| 11 | NBP | REST API | Kursy średnie FX | UC4 | Dzienny pull API → Snowpipe |
| 12 | IMGW/Open-Meteo | API | Prognoza pogody NWP | UC7 | Co 6h → Stage |
    """)

    st.markdown("""
#### Szczegóły integracji EPS

**EPS** (Enterprise Point-of-Sale System) to starszy system transakcyjny SQL Server
obsługujący sieć C&P ORLEN:
- **Zakres:** 1 900+ stacji w Polsce, Czechach, Niemczech, Austrii
- **Dane:** Dzienne transakcje POS, mix produktowy, zdarzenia programu lojalnościowego, wolumen paliwa per stacja
- **Ekstrakcja:** Planowane wyciągi ODBC przez SSIS → Azure Blob Storage → Snowpipe
- **Opóźnienie:** T+1 zamknięcie dzienne (agregaty na koniec dnia roboczego)
- **Tabele docelowe:** `UC8_RETAIL_STATIONS`, `UC8_LOYALTY_EVENTS` (planowane w fazie 2 UC8)

#### Szczegóły integracji ZASP

**ZASP** (Platforma Integracji ORLEN — oparta na SAP BTP) pełni rolę magistrali integracji:
- Orkiestruje CDC z SAP_PL, SAP_CZ, SAP_DE
- Zapewnia transformację do kanonicznego modelu danych
- Routing do Azure Blob → Snowpipe dla zasilania Snowflake
- Architektura zdarzeniowa: SLA 15 minut od commitu w źródle do dostępności w Snowflake
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Pokrycie UC i zgodność z wymaganiami":
# ═══════════════════════════════════════════════════════════════════
    section("Macierz zgodności")
    info_tip("Wszystkie 8 UC pokryte — kluczowe osiągnięcia: multi-ERP, granulacja dzienna, ML forecast.")

    st.markdown("""
| UC | Przypadek użycia | Wymaganie | Dostarczona funkcjonalność | Status |
|---|---|---|---|---|
| UC1 | IEA MODS | Globalna analiza podaży/popytu ropy | Zasilanie plików MODS + 8 typów wykresów + 35 lat głębokości | Tak |
| UC2 | Sprzedaż hurtowa | Realizacja produktów rafineryjnych vs plan | Granulacja dzienna (2019-2025), alerty odchyleń, eksport CSV | Tak |
| UC3 | Przychody | Ujmowanie wg IFRS 15 / MSSF 15 | Kwartalnie + miesięcznie, waterfall sald kontraktowych | Tak |
| UC4 | Różnice kursowe | Dzienny monitoring ekspozycji FX | Podział RECEIVABLE/LIABILITY, kursy NBP, dzienny trend P&L | Tak |
| UC5 | Koszty | Konsolidacja OPEX na poziomie Grupy | Mix źródeł ERP (4 systemy) | Tak |
| UC6 | Upstream | Finanse E&P wielowalutowe | Przełącznik FC/PLN/USD, filtr linii biznesowej | Tak |
| UC7 | Farma wiatrowa | Prognoza generacji + rynek | 18T, Cortex ML, perspektywa 10-dniowa, zakładka rynku PSE/TGE | Tak |
| UC8 | Stacje HLD | Przegląd architektury | Źródła EPS+ZASP, 2FA, współbieżność 2 000 użytkowników | Tak |

#### Kluczowe osiągnięcia

- **Konsolidacja multi-ERP:** UC5 śledzi wydatki z SAP_PL, SAP_CZ, SAP_DE, Oracle_EBS  
  z filtrem ERP_SOURCE — bezpośrednio odpowiada na wymaganie integracji kosztów operacyjnych GK ORLEN.
- **Analiza historyczna o granulacji dziennej:** UC2 dostarcza 7-letni zbiór danych dziennych (~92k wierszy) vs  
  pierwotne dane miesięczne. Wspiera 90-dniowy rolling monitoring realizacji.
- **Podział należności/zobowiązań FX:** Wymiar POSITION_TYPE w UC4 umożliwia monitorowanie  
  ekspozycji netto wg kontrahenta — kluczowe dla testów efektywności zabezpieczeń.
- **Waluta funkcjonalna E&P:** UC6 wspiera CZK (aktywa czeskie), EUR (Estonia Pakri), PLN  
  (aktywa polskie) — odpowiada rzeczywistej strukturze raportowania ORLEN Upstream.
- **Kontekst rynku energii:** Zakładka 3 UC7 łączy przychody z generacji wiatrowej z ceną dnia następnego PSE,  
  umożliwiając biurku handlowemu Orlen Energia optymalizację pozycji bilansowej.
- **Bezpieczeństwo i skala:** Slajdy architektoniczne demonstrują 2FA/MFA przez Okta + Azure AD SAML,  
  oraz horyzontalne auto-skalowanie do 2 000 współbieżnych użytkowników na SPCS.
    """)
