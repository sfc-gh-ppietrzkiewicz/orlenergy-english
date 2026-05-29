"""UC8 - C&P network and HLD architecture
Architecture overview - 5 ERP sources, SPCS implementation, 2FA, 2,000 user concurrency.
Stakeholder: Vice President for Consumer Affairs (transformation of the C&P network)."""

import streamlit as st
from snowflake.snowpark.context import get_active_session
from utils.orlen_theme import apply_theme, render_sidebar_logo, page_header, section, info_tip, sidebar_manual

st.set_page_config(page_title="UC8 - C&P network and HLD architecture", page_icon="O", layout="wide")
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
        "Pokrycie UC i compliance z wymaganiami",
    ])
    st.markdown("---")
    st.caption("Owner architektury: Snowflake EMEA")
    st.caption("Platforma: Snowflake SPCS · SiS")

    sidebar_manual([
        {"heading": "Target dashboardu",
         "body": "<p>Architektura platformy danych dla sieci ~2000 stacji C&P ORLEN. "
                 "Presents <b>high-level design (HLD)</b> for integrating 5 date sources.</p>"},
        {"heading": "Metryki (KPI)",
         "body": "<ul>"
                 "<li><b>Stacje aktywne</b> — liczba stacji reportujących data</li>"
                 "<li><b>Volume fuelwy</b> — sales daynna/miesięczna (litry)</li>"
                 "<li><b>Transakcje</b> — liczba transakcji POS</li>"
                 "<li><b>Uptime</b> — accessność systemów stacyjnych</li>"
                 "</ul>"},
        {"heading": "How to read charts",
         "body": "<ul>"
                 "<li><b>Architektura</b> — diagram przepływu danych EPS → Snowflake</li>"
                 "<li><b>Security</b> — model 2FA/MFA dla operatorów stacji</li>"
                 "<li><b>Scalability</b> — projekt współbieżności 2000 userów</li>"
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
            "Architektura aplikacji natywnej Snowflake dla platformy analitycznej ORLEN Group")

# Stakeholder badge
st.markdown(
    "<div style='background:#1a1a1a;border:1px solid #333;border-left:4px solid #E30613;"
    "border-radius:0 8px 8px 0;padding:8px 18px;display:inline-block;margin-bottom:20px;'>"
    "<span style='color:#888;font-size:11px;text-transform:uppercase;letter-spacing:1px;'>Key stakeholder</span><br>"
    "<span style='color:#888;font-size:12px;'>Vice President for Consumer Affairs · Transformacja sieci C&P i lojalnościowej</span>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════
if view == "Przegląd rozwiązania":
# ═══════════════════════════════════════════════════════════════════
    section("Platforma Analityczna ORLEN — Zakres projektu")
    info_tip("Trzy kluczowe liczby: 5 systemów źródłowych, 8 use case'ów, 2000 userów szczytowo.")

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
    uc_date = [
        ("UC1","Report IEA MODS",           "Downstream","VP Downstream", "IEA MODS flat files","Live"),
        ("UC2","Wholesale",           "Downstream","VP Downstream", "SAP ERP / dayne zasilanie","Live"),
        ("UC3","Revenue segmentation",     "Finanse",   "Vice President of Finance",   "SAP FI / HFM","Live"),
        ("UC4","Exchange rate differences",            "Finanse",   "Vice President of Finance",   "SAP Treasury / National Bank of Poland","Live"),
        ("UC5","Cost management","Finanse","Vice President of Finance",   "SAP PL/CZ/DE · Oracle EBS","Live"),
        ("UC6","Upstream operacyjny",        "Upstream",  "VP Upstream",   "ORLEN Upstream SCADA","Live"),
        ("UC7","Forecast farmy wiatrowej",   "Energetyka","VP Energetyki", "AVEVA PI · PSE · TGE","Live"),
        ("UC8","C&P HLD network",      "Konsumenci","Vice President of Consumers","EPS · ZASP","HLD"),
        ("UC9","Planowanie stacji EV",       "Downstream","VP Downstream", "EV_SITE_FINDER (OSM+H3)","Live"),
    ]
    for uc, name, domain, owner, sources, status in uc_date:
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
    info_tip("Przepływ danych: 5 ERP systems → ZASP/CDC → Snowflake (Raw → Mart → SiS) → 2000 userów.")

    st.markdown("""
```
┌──────────────────────────────────────────────────────────────────────────┐
│ SOURCE LAYER (5 SYSTEMS) │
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
│  │  (ORLEN_ENGLISH_DEMO    │  │ Tabele UC1..UC8 │  │  UC7 pogoda +   │         │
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
        │ User  │ │ Partners │ │ Tools │
        │  ORLEN  │    │ zewn.   │    │  BI (Tableau)│
        │ (2 000  │    │ (API)    │    └─────────────┘
        │  szczyt)│    └─────────┘
        └─────────┘
```
    """)

    st.markdown("""
### Component notes

| Layer | Technology | Details |
|---|---|---|
| ERP Power | Snowpipe / ZASP CDC | Incremental load of CDC from 5 source systems |
| Hurtownia danych | Snowflake VPS (Warszawa) | 3 warstwy: Raw → Refined → Mart |
| Feature Store | Tabele Snowflake | Cechy pogodowe UC7 + cechy MODS do trenowania ML |
| ML / AI | Cortex ML FORECAST | Forecast godzinowa + dayna generacji energii wiatrowej |
| Aplikacja | Streamlit in Snowflake (SiS) | 9 aplikacji, Python 3.11, pakiet utils |
| Implementation | SPCS + SiS | Auto-scaling pods for concurrent workload |
| Access control | Snowflake RBAC + SSO | Role hierarchy: ORLEN_VIEWER → ORLEN_ANALYST → ADMIN |
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Architektura bezpieczeństwa":
# ═══════════════════════════════════════════════════════════════════
    section("Architektura bezpieczeństwa — Projekt 2FA / MFA")
    info_tip("Każda role wymaga MFA — konta serwisowe używają uwierzytelniania kluczem (bez MFA).")

    st.markdown("""
```
┌─────────────────────────────────────────────────────────────────┐
│ IDENTITY AND ACCESS MANAGEMENT │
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

AUTHENTICATION FLOW:
  1. The user authenticates via ORLEN Azure AD (corporate SSO)
  2. Wyzwanie MFA przez Okta Verify (TOTP) lub MS Authenticator push
  3. Asercja SAML 2.0 przekazywana do endpointu OAuth Snowflake
  4. Sesja Snowflake tworzona z przypisaniem warehouse wg roli
  5. Odświeżanie tokenu: 8h sesja, 30 dni odświeżanie (konfigurowalne per role)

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
        st.markdown("""#### Date protection

| Security | Implementation |
|---|---|
| Encryption at rest | AES-256 (managed by Snowflake) |
| Encryption in transit | TLS 1.3 |
| Column masking | Dynamic Date Masking (GDPR fields) |
| Row security | Row Access Policies by Business Unit |
| Audit trail | ACCESS_HISTORY + QUERY_HISTORY (365 days) |
| Date Mansion | VPS Warszawa - EU date sovereignty |""")
    with col_s2:
        st.markdown("""#### Network security

| Layer | Zabezpieczenie |
|---|---|
| Network Policy | Lista dozwolonych IP — zakresy korporacyjne ORLEN |
| Private Link | Azure Private Link (Snowflake VPS) |
| SPCS | VNet Injection - No Public Outbound |
| API Gateway | APIM + WAF before ZASP |
| Secrets management | Azure Key Vault - no clear text passwords |
| Vulnerability management | Snowflake Trust Center - Continuous Scanning |""")

    st.markdown("""
#### GDPR Security / Regulatory Compliance

- **Personal date in the loyalty program (UC8):** Dynamic Date Masking applied to the `CUSTOMER_ID`, `EMAIL`, `PHONE` columns  
  dla roli `ORLEN_VIEWER`. `ORLEN_ANALYST` widzi tylko zahaszowane identyfikatory.
- **Retencja danych:** Konfigurowalny Time Travel (90 dni) + Fail-Safe.  
- **Right to delete:** Workflow `DELETE + TRUNCATE` with Access History audit trail.
- **IOD access:** Dedicated role `ORLEN_DPO` with read access ACCESS_HISTORY + masking override.
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Architektura skalowalności":
# ═══════════════════════════════════════════════════════════════════
    section("Architektura skalowalności — 2 000 współbieżnych userów")
    info_tip("VIEWER warehouse skaluje się do 8 klastrów — policy ECONOMY minimalizuje costs.")

    st.markdown("""
```
LOAD DISTRIBUTION MODEL - 2,000 PEAK CONCURRENT USERS

  ┌───────────────────────────────────────────────────────┐
  │ USER LAYERS (estimated distribution) │
  │                                                       │
  │ Power Users (50) → Direct SQL via Snowsight│
  │  Analitycy (450)      → Aplikacje SiS ciężkie zapyt.  │
  │  Standardowi (1 200)  → Aplikacje SiS odczyt/filtr    │
  │  Konsumenci dashb.    → Landing / KPI refresh │
  │     (300)                                             │
  └───────────────────────────────────────────────────────┘

STRATEGIA WYMIAROWANIA WAREHOUSE:

  ORLEN_DEV XS → Development (1 cluster)
  ORLEN_VIEWER S → SiS consumers read-only (2-8 clusters)
  ORLEN_ANALYST M → Analytical loads (1-4 clusters)
  ORLEN_ADMIN L → Admin / ETL pipeline (1-2 clusters)
  ORLEN_CORTEX M → ML FORECAST + Cortex AI calls (1-3 clusters)

PARAMETRY AUTO-SKALOWANIA (ORLEN_VIEWER):
  MIN_CLUSTER_COUNT = 2   (zawsze aktywna baza)
  MAX_CLUSTER_COUNT = 8 (2,000 peaks supported)
  AUTO_SUSPEND = 60s (cost optimization)
  SCALING_POLICY    = 'ECONOMY'  (skalowanie na podstawie kolejki)

QUERY ACCELERATION SERVICE (QAS):
  Enabled on: ORLEN_ANALYST, ORLEN_VIEWER
  Eligible queries: UC2 daily scans (92k rows), UC4 daily joins (5.8k rows)
  Expected speedup: 2-4× on large aggregations

USING THE RESULT CACHE:
  Wszystkie aplikacje SiS używają @st.cache_date(ttl=300) w warstwie Python.
  The Snowflake results cache covers repeated identical queries (24 hours).
  Expected cache hit rate: ~70% for standard workloads.
```
    """)

    st.markdown("""
#### Capacity planning - concurrent sessions

| Spricerio | Users | Warehouse | Clusters | Credits/hour |
|---|---|---|---|---|
| Poza szczytem | 100 | VIEWER(XS) | 1 | 1 |
| Normalna praca | 500 | VIEWER(S)/ANALYST(M) | 3 | 12 |
| Peak (budget cycle) | 2,000 | VIEWER(S) × 8 clusters | 8 | 64 |
| Awaryjne skalowanie | 2 000+ | Multi-cluster + QAS | 10 | 80 |

#### Targets SLA

| Metryka | Target | Mechanizm |
|---|---|---|
| SiS application loading time | < 3s | Results cache + query optimization |
| Refreshing KPIs | < 5s | Cache warehouse queries |
| ML FORECAST (72h) | < 30s | Pula obliczeniowa SPCS |
| Date freshness (ERP) | 15 min | Snowpipe + CDC from ZASP |
| Availability | 99.9% | SLA Snowflake + HA multi-cluster |
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Źródła danych i integracja":
# ═══════════════════════════════════════════════════════════════════
    section("Map integracji systemów źródłowych")
    info_tip("12 źródeł danych — EPS i ZASP to kluczowe systemy dla UC8 (network C&P).")

    st.markdown("""
| # | Source | System | Entity | UC coverage | Loading pattern |
|---|---|---|---|---|---|
| 1 | SAP_PL | SAP S/4HANA | ORLEN SA (Polska) | UC2,UC3,UC4,UC5 | CDC przez ZASP → Snowpipe |
| 2 | SAP_CZ | SAP ECC | Unipetrol (Czechy) | UC5,UC6 | CDC przez ZASP → Snowpipe |
| 3 | SAP_DE | SAP ECC | ORLEN Deutschland | UC5 | Batch → Azure Blob → Snowpipe |
| 4 | Oracle EBS | Oracle E-Business Suite | ORLEN Upstream | UC5,UC6 | Nifi extract → Stage |
| 5 | EPS | SQL Server (legacy) | POS C&P / Loyalty | UC8 | ODBC extract → Stage |
| 6 | ZASP | SAP BTP (Integracja) | Magistrala integracji Grupy | UC2-UC8 | Hub orkiestracji CDC |
| 7 | AVEVA PI | Historyn | UC7 sensor date | UC7 | PI SDK → SPCS → Snowpipe |
| 8 | PSE S.A. | REST API | Day Ahead Market | UC7 | Hourly API pull → Snowpipe |
| 9 | TGE | REST API | Rynek spot/balanceowy | UC7 | Godzinowy pull API → Snowpipe |
| 10 | IEA MODS | SFTP flat files | Global oil supply/demand | UC1 | Monthly ETL → Stage |
| 11 | NBP | REST API | Average FX rates | UC4 | Daily API pull → Snowpipe |
| 12 | IMGW/Open-Meteo | API | Forecast pogody NWP | UC7 | Co 6h → Stage |
    """)

    st.markdown("""
#### EPS integration details

**EPS** (Enterprise Point-of-Sale System) to starszy system transakcyjny SQL Server
serving the C&P ORLEN network:
- **Zakres:** 1 900+ stacji w Polsce, Czechach, Niemczech, Austrii
- **Date:** Daily POS transactions, product mix, loyalty program events, fuel volume per station
- **Extraction:** Scheduled ODBC extracts via SSIS → Azure Blob Storage → Snowpipe
- **Delay:** T+1 daily close (aggregates at the end of the business day)
- **Tabele docelowe:** `UC8_RETAIL_STATIONS`, `UC8_LOYALTY_EVENTS` (planowane w fazie 2 UC8)

#### ZASP integration details

**ZASP** (ORLEN Integration Platform - based on SAP BTP) serves as an integration bus:
- Orkiestruje CDC z SAP_PL, SAP_CZ, SAP_DE
- Provides transformation to the canonical date model
- Routing do Azure Blob → Snowpipe dla zasilania Snowflake
- Event architecture: SLA 15 minutes from commit in source to availability in Snowflake
    """)

# ═══════════════════════════════════════════════════════════════════
elif view == "Pokrycie UC i compliance z wymaganiami":
# ═══════════════════════════════════════════════════════════════════
    section("Macierz zgodności")
    info_tip("Wszystkie 8 UC pokryte — kluczowe osiągnięcia: multi-ERP, granulacja dayna, ML forecast.")

    st.markdown("""
| UC | Use case | Requirement | Functionality delivered | Status |
|---|---|---|---|---|
| UC1 | IEA MODS | Global Oil Supply/Demand Analysis | Powered by MODS files + 8 types of charts + 35 years of depth | Yes |
| UC2 | Wholesale | Refinery products implementation vs. plan | Daily granularity (2019-2025), deviation alerts, CSV export | Yes |
| UC3 | Revenue | Accounting according to IFRS 15 / IFRS 15 | Quarterly + monthly, waterfall of contract balances | Yes |
| UC4 | Exchange rate differences | Daily FX exposure monitoring | RECEIVABLE/LIABILITY division, NBP rates, daily P&L trend | Yes |
| UC5 | Costs | OPEX consolidation at the Group level | Mix of ERP sources (4 systems) | Yes |
| UC6 | Upstream | Multi-currency E&P Finance | Przełącznik FC/PLN/USD, filtr business line | Yes |
| UC7 | Wind farm | Generation forecast + market | 18T, Cortex ML, 10-day perspective, PSE/TGE market tab | Yes |
| UC8 | Stacje HLD | Przegląd architektury | Sources EPS+ZASP, 2FA, concurrency 2,000 users | Yes |

#### Key achievements

- **Multi-ERP Consolidation:** UC5 tracks expenses from SAP_PL, SAP_CZ, SAP_DE, Oracle_EBS  
  with the ERP_SOURCE filter - directly responds to the requirement to integrate the operating costs of the ORLEN Group.
- **Daily granular historical analysis:** UC2 provides 7 years of daily date set (~92k rows) vs  
  original monthly date. Supports 90-day rolling monitoring of implementation.
- **Breakdown of receivables/payables FX:** The POSITION_TYPE dimension in UC4 enables monitoring  
  net exposure by counterparty - crucial for security effectiveness tests.
- **Currency funkcjonalna E&P:** UC6 wspiera CZK (aktywa czeskie), EUR (Estonia Pakri), PLN  
  (aktywa polskie) — odpowiada rzeczywistej strukturze reportowania ORLEN Upstream.
- **Energy market context:** Tab 3 of UC7 combines revenues from wind generation with the PSE day-ahead price,  
  enabling the Orlen Energy trading desk to optimize its balance sheet position.
- **Security and Scale:** Architectural slides demonstrate 2FA/MFA over Okta + Azure AD SAML,  
  and horizontal auto-scaling to 2,000 concurrent users per SPCS.
    """)
