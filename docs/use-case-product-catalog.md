# ORLEN Date Hub — Use Case Product Catalog

**Prepared by**: Business Analysis & Date Product Management  
**Platform**: Snowflake · Streamlit in Snowflake (SiS)  
**Hub**: `ORLEN_ENGLISH_DEMO.RFP` · 14 use cases · 18 Streamlit apps  
**Version**: 1.0 · 2026-04-17

---

## How to Use This Catalog

Each use case is documented as a **date product** — something a business consumer can discover, evaluate, and adopt. For every product you will find:

- **Product Card** — what it is, who it serves, what it replaces
- **User Story** — a narrative "day in the life" spricerio
- **KPI Dictionary** — every metric on the dashboard, defined
- **Sample Questions** — 10 questions the product answers
- **Date Quality Scorecard** — freshness, completeness, provenance rating
- **Access & Onboarding** — how to get started

---

## Product Index

| # | Product | Domain | Persona | Date Typee |
|---|---------|--------|---------|-----------|
| UC0 | [ORLEN Analyst — AI Agent](#uc0--orlen-analyst--ai-agent) | AI / Knowledge | All employees | Static (KB) |
| UC1 | [MODS — Global Petroleum Market](#uc1--mods--global-petroleum-market) | Downstream | VP Downstream | Synthetic |
| UC2 | [Wholesale Fuel Volume](#uc2--wholesale-fuel-volume) | Downstream | VP Downstream, Trading | Synthetic + Live |
| UC3 | [IFRS Revenue Consolidation](#uc3--ifrs-revenue-consolidation) | Finance | VP Finance, IR | Synthetic |
| UC4 | [FX Differences (Treasury)](#uc4--fx-differences-treasury) | Treasury | VP Finance, Treasury | Synthetic + Live |
| UC5 | [Project Skylane Cost Report](#uc5--project-skylane-cost-report) | Finance | VP Finance, PMO | Synthetic |
| UC6 | [Upstream Operations (E&P)](#uc6--upstream-operations-ep) | Upstream | VP Upstream | Synthetic |
| UC7 | [Wind Farm Kobylnica](#uc7--wind-farm-kobylnica) | Energy | VP Energy | Hybrid (Live+Synth) |
| UC8 | [Retail Network Architecture](#uc8--retail-network-architecture) | Consumers | VP Consumers, CTO | Static (HLD) |
| UC9 | [EV Site Planning](#uc9--ev-site-planning) | Geo/Spatial | VP Downstream | Synthetic |
| UC10 | [Supply Chain Resilience](#uc10--supply-chain-resilience) | Supply Chain | Supply Chain Dir. | Hybrid (Live) |
| UC11 | [NIS2 Compliance Centre](#uc11--nis2-compliance-centre) | Compliance | CISO | Synthetic + Live |
| UC12 | [CSIRE Energy Monitor](#uc12--csire-energy-monitor) | Compliance | VP Energy | Hybrid |
| UC13 | [FinOps Cost Intelligence](#uc13--finops-cost-intelligence) | Platform | CDO, CFO | Live |

---

## UC0 — ORLEN Analyst — AI Agent

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC0_ORLEN_AGENT` |
| **One-liner** | Natural language Q&A over all ORLEN Hub datesets using Cortex Agent + RAG |
| **Domain** | AI / Knowledge Management |
| **Primary Persona** | All employees — from analyst to C-suite |
| **Replaces** | Manual SQL queries, emailing date team, searching SharePoint |
| **Date Sources** | All UC tables via Cortex Agent tools + `RFP_KNOWLEDGE_BASE` (90 documents) |
| **AI Stack** | Cortex Search (arctic-embed-m-v1.5) · Cortex Agent · Analyst (semantic model) |
| **Refresh** | Knowledge base: manual curation. Agent: real-time queries |

### User Story

> **Anna, Financial Analyst**: "I need to prepare a board memo on ORLEN's FX exposure this quarter. Instead of asking Treasury for a spreadsheet, I open the ORLEN Analyst and type: *'Jaka jest nasza eksFX position EUR i USD w ostatnim monthu?'* The agent queries UC4_FX_DT, returns a table of net positions by currency, and adds the latest NBP rates. I follow up: *'Porównaj z zeszłym quarterem i podsumuj trend.'* In 30 seconds I have a draft paragraph for the memo — grounded in live date, not a stale extract."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Query response time | Time from question to answer | Seconds |
| Knowledge base coverage | Documents indexed in Cortex Search | Count (90) |
| Supported UC scope | Use cases accessible via agent tools | Count (14) |

### Sample Questions the Product Answers

1. Jaka jest dzisiejsza price hurtowa Pb95?
2. Ile turbine na farmie Kobylnica ma status WARNING?
3. Pokaż przychody GK ORLEN za ostatni quarter wg segmentów.
4. Jaki jest rate EUR/PLN z NBP na dzisiaj?
5. Które pola upstream mają najwyższą produkcję?
6. Jaki jest result KPI kompletności CSIRE w tym monthu?
7. Pokaż zdarzenia zakłóceń łańcucha dostaw z ostatniego tygodnia.
8. Jaka jest forecast pogody na 48h dla farmy Kobylnica?
9. Porównaj costs Projekt Skylane: budżet vs wykonanie za Q1.
10. Jaki jest obecny rate akcji ORLEN SA na GPW?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | N/A | Agent queries live tables |
| Completeness | High | 90 KB documents, all 14 UCs accessible |
| Provenance | Mixed | Depends on underlying UC date quality |
| Accuracy | High | Grounded in actual Snowflake date, not hallucinated |

### Access

| Role | Access |
|------|--------|
| `ORLEN_APP_ROLE` | Full access |
| `ORLEN_DATA_CONSUMER` | Full access |

---

## UC1 — MODS — Global Petroleum Market

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC1_MODS` |
| **One-liner** | Monthly Oil Date Service — global petroleum supply/demand by country, region, and product group |
| **Domain** | Downstream |
| **Primary Persona** | VP Downstream — trading and logistics decisions |
| **Replaces** | Monthly Excel reports from IEA MODS flat files |
| **Date Source** | `UC1_MODS` (7,589 rows) — synthetic model calibrated to IEA date |
| **Grain** | Monthly × Country × Region × Product Group |
| **Refresh** | Monthly (1st of month, 07:00 Warsaw) + daily synthetic walk |

### User Story

> **Marek, VP Downstream**: "Every first Monday of the month, I review global crude supply vs demand before our trading committee. I open UC1 and immediately see the OECD supply/demand balance chart. I filter to 'Middle East' and 'Crude Oil' — the forward cover has dropped below 55 days. I drill into country-level detail, compare with the net imports trend, and export the filtered view for my committee slide. The dashboard replaces the 3-hour manual process of downloading IEA files, pivoting in Excel, and building charts."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Supply (SUPPLY_KBPD) | Total petroleum supply by country/region | Thousand barrels per day |
| Demand (DEMAND_KBPD) | Total petroleum demand by country/region | Thousand barrels per day |
| Net Imports (NET_IMPORTS_KBPD) | Imports minus exports | Thousand barrels per day |
| Stocks (STOCKS_MBBLS) | Commercial petroleum inventories | Million barrels |
| Days Forward Cover | Stocks / daily demand | Days |
| Supply-Demand Balance | Supply minus Demand | Thousand barrels per day |

### Sample Questions

1. Jaki jest global supply balance/demandu ropy w ostatnim monthu?
2. Które regiony mają deficyt supplyowy?
3. Jak zmienił się forward cover OECD w ciągu ostatnich 12 miesięcy?
4. Jaka jest dynamika importu netto w countryach Bliskiego Wschodu?
5. Który product (oil/gasoline/diesel) ma najszybciej rosnący demand?
6. Porównaj inventories komercyjne USA vs Euoil.
7. Jaki jest trend produkcji OPEC w tym yearu?
8. Czy forward cover spadł poniżej 60-dniowego progu bezpieczeństwa?
9. Pokaż sezonowość demandu na paliwa w Europie.
10. Jaki jest udział productów naftowych w imporcie netto Polski?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | Medium | Latest: 2025-12-01 (monthly grain, needs trigger for 2026) |
| Completeness | High | 8 quarters of history, all regions/products covered |
| Provenance | Synthetic | Random walk ±2% on IEA-calibrated baselines |
| Accuracy | Medium | Directionally correct; not for trading decisions |

---

## UC2 — Wholesale Fuel Volume

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC2_WHOLESALE` |
| **One-liner** | Daily wholesale fuel sales: actual vs operational plan vs financial plan, with margin and price analysis |
| **Domain** | Downstream |
| **Primary Persona** | VP Downstream — refinery output optimization, commercial planning |
| **Replaces** | SAP SD billing reports (VBRP), Excel plan tracking sheets |
| **Date Sources** | `UC2_WHOLESALE_DT` (92K rows, Dynamic Table) + `UC2_WHOLESALE_PRICES` (160 rows, LIVE e-petrol.pl) + `V_MARKETPLACE_ECONOMIC_INDICATORS` (Marketplace) |
| **Grain** | Daily × Product Code × Customer Segment |
| **Refresh** | DT: hourly lag. Prices: Mon-Fri 10:00 from e-petrol.pl |

### User Story

> **Marek, VP Downstream**: "Each morning at the 08:30 operations call, I pull up UC2 on the conference screen. The top KPIs show yesterday's total volume was 4,200 tonnes — 102% of operational plan. I click into the waterfall chart to decompose the deviation: +150t from price effect (higher Pb98 demand), -80t from volume mix (less diesel exports). The YoY comparison shows we're tracking 5% above last year. On the right panel, today's live wholesale prices from e-petrol.pl confirm our Pb95 price is competitive. I screenshot the deviation waterfall for the trading committee."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Volume Actual (VOLUME_ACTUAL_T) | Realized wholesale deliveries | Tonnes |
| Volume Plan OPS (VOLUME_PLAN_OPS_T) | Operational plan target | Tonnes |
| Volume Plan FIN (VOLUME_PLAN_FIN_T) | Financial plan target | Tonnes |
| Plan Achievement (%) | Actual / Plan OPS × 100 | Percent |
| Price (PRICE_PLN_T) | Net revenue per tonne | PLN/tonne |
| Margin (MARGIN_PLN_T) | Net margin per tonne | PLN/tonne |
| Revenue (REVENUE_PLN) | Total net revenue | PLN |
| Deviation Decomposition | Price / volume / mix waterfall | PLN |
| YoY Growth | Current vs prior year same period | Percent |
| Wholesale Price (LIVE) | e-petrol.pl published price | PLN/m3, PLN/l |

### Sample Questions

1. Ile ton paliwa sprzedaliśmy hurtowo wczoraj?
2. Czy realizujemy operational plan na current month?
3. Jaki jest udział Pb95 vs ON w salesy hurtowej?
4. Jak wygląda dekompozycja odchyleń price/volume/mix?
5. Jaka jest margin jednostkowa na Pb98 w kanale stacyjnym?
6. Porównaj realizację salesy Q1 2026 vs Q1 2025.
7. Który segment klientów generuje najwyższą marżę?
8. Jaka jest dzisiejsza price hurtowa ON Ekodiesel na e-petrol.pl?
9. Czy jesteśmy na ścieżce do wykonania planu finansowego?
10. Pokaż trend daynej salesy Pb95 w ostatnim monthu.

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | DT refreshes hourly; prices Mon-Fri 10:00 |
| Completeness | High | 92K rows, 2019-2026, all products/segments |
| Provenance | Hybrid | Synthetic CDC + live e-petrol.pl prices |
| Accuracy | Medium | Volumes calibrated to ORLEN Paliwa AR disclosures |

### Marketplace Enrichment

**Source**: `V_MARKETPLACE_ECONOMIC_INDICATORS` (Snowflake Public Date Free — FRED)  
**Section in app**: "Kontekst makroekonomiczny — Snowflake Marketplace"  
**Indicators**: CPI fuel oil, petroleum refinery shipments, industrial production crude processing, refinery inventory  
**Value**: Answers whether revenue growth is real or inflation-driven; correlates wholesale volume trends with US macro petroleum indicators.

### Masking Policies

| Column | Policy | Visible To |
|--------|--------|-----------|
| `PRICE_PLN_T` | `MASK_TRADING_AMOUNT` | ACCOUNTADMIN, ORLEN_ENGLISH_TRADING_CONSUMER, ORLEN_FINANCE_CONSUMER |
| `MARGIN_PLN_T` | `MASK_TRADING_AMOUNT` | ACCOUNTADMIN, ORLEN_ENGLISH_TRADING_CONSUMER, ORLEN_FINANCE_CONSUMER |
| `REVENUE_PLN` | `MASK_TRADING_AMOUNT` | ACCOUNTADMIN, ORLEN_ENGLISH_TRADING_CONSUMER, ORLEN_FINANCE_CONSUMER |

---

## UC3 — IFRS Revenue Consolidation

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC3_REVENUE` |
| **One-liner** | GK ORLEN group revenue per IFRS 10 (consolidation) + IFRS 15 (contracts) — 7 legal entities with intercompany eliminations |
| **Domain** | Finance |
| **Primary Persona** | VP Finance — IFRS compliance, investor relations, audit preparation |
| **Replaces** | Manual SAP FI consolidation in Excel, BPC/BCS reporting |
| **Date Source** | `UC3_REVENUE_DT` (1,000 rows, Dynamic Table) from SAP FAGLFLEXA |
| **Grain** | Monthly × Company Code × Segment × Obligation Typee |
| **Refresh** | DT: hourly lag. CDC: daily 06:10 Warsaw |

### User Story

> **Robert, VP Finance**: "Quarterly earnings are in two weeks and Investor Relations needs the segment breakdown. I open UC3 in 'Skonsolidowany' mode — consolidated Group revenue shows 68B PLN for Q1 2026. I toggle to 'IC eliminations' to verify intercompany eliminations total -4.2B PLN — consistent with our internal trading volume. I switch to entity view and compare ORLEN SA vs Energa vs ORLEN Unipetrol. The obligation type breakdown (Point-in-time vs Over time) matches our IFRS 15 disclosure requirements. I export the segment treemap for the IR deck."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Revenue Recognized (REVENUE_RECOGNIZED_PLN) | Revenue per IFRS 15 obligation satisfied | PLN |
| Contract Assets (CONTRACT_ASSET_PLN) | Revenue earned but not yet invoiced | PLN |
| Contract Liabilities (CONTRACT_LIABILITY_PLN) | Cash received but performance obligation pending | PLN |
| Deferred Revenue (DEFERRED_PLN) | Revenue recognized over time, not yet earned | PLN |
| IC Eliminations | Intercompany transaction adjustment | PLN |
| Segment Revenue | Revenue by business segment (Downstream, Energy, etc.) | PLN |
| Entity Revenue | Revenue by legal entity (ORLEN SA, Energa, etc.) | PLN |

### Sample Questions

1. Jaki jest skonsolidowany revenue GK ORLEN za ostatni quarter?
2. Ile wynoszą eliminacje międzyspółkowe?
3. Który segment generuje najwyższy revenue: Downstream czy Energy?
4. Jaki jest udział ORLEN Lietuva w przychodach grupy?
5. Jak wygląda podział zobowiązań wg typu MSSF 15?
6. Porównaj przychody Q1 2026 vs Q4 2025.
7. Jaka jest dynamika aktywów kontraktowych w czasie?
8. Czy przychody odroczne rosną — co to oznacza dla przepływów?
9. Pokaż trend przychodów Energa w ujęciu monthlym.
10. Jaki udział mają eliminacje IC w przychodach brutto?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | DT hourly; latest period 2026-04-01 |
| Completeness | High | 7 entities, all IFRS 15 obligation types |
| Provenance | Synthetic | Calibrated to ORLEN Group AR 2023 (~280B PLN/year) |
| Accuracy | Medium | Structure mirrors IFRS reporting; values approximate |

---

## UC4 — FX Differences (Treasury)

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC4_FX` |
| **One-liner** | Daily treasury FX positions — receivables/liabilities by client and currency, with realized/unrealized P&L and hedging analytics |
| **Domain** | Treasury |
| **Primary Persona** | VP Finance, Treasury Director — FX risk management |
| **Replaces** | SAP Treasury position reports, manual NBP rate lookups |
| **Date Sources** | `UC4_FX_DT` (5,904 rows) + `NBP_FX_RATES` (2,304 rows, LIVE api.nbp.pl) + `ECB_FX_RATES` (LIVE ECB API) + `V_MARKETPLACE_FX_RATES` (Marketplace) |
| **Grain** | Daily × Client × Currency × Position Typee |
| **Refresh** | DT: hourly. NBP rates: daily 10:00 Warsaw |

### User Story

> **Katarzyna, Treasury Director**: "At 10:15 each morning, after NBP publishes today's mid-rates, I check UC4. The exposure heatmap shows our EUR receivables spiked to 2.1B — above the 2.0B hedging threshold. I click into the VaR panel: parametric 1-day VaR at 95% confidence is 18M PLN — within risk appetite. The hedging coverage indicator shows 78% of EUR exposure is hedged. I drill into the unrealized P&L waterfall: the PLN weakening added +32M unrealized gain. I flag the EUR spike in my report to the Risk Committee."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Exposure FC | Open position in foreign currency | FC units |
| NBP Rate | National Bank of Poland mid-rate | PLN/FC |
| Exposure PLN | FC position × NBP rate | PLN |
| Realized P&L | Settled FX differences | PLN |
| Unrealized P&L | Mark-to-market on open positions | PLN |
| Net Exposure | Receivables minus Liabilities | PLN |
| VaR (95%, 1d) | Parametric Value-at-Risk | PLN |
| Hedging Coverage | Hedged volume / total exposure | Percent |

### Sample Questions

1. Jaka jest nasza eksFX position EUR na dzisiaj?
2. Ile wynosi niezrealizowany P&L z różnic rateowych?
3. Który kontrahent generuje najwyższą ekspozycję USD?
4. Jaki jest rate NBP EUR/PLN na dzisiaj?
5. Jak zmienił się VaR w ciągu ostatnich 30 dni?
6. Czy coverage hedgingowy jest powyżej progu 80%?
7. Porównaj ekspozycję EUR vs USD vs GBP vs CZK.
8. Jaki jest trend zrealizowanego P&L z różnic rateowych w Q1?
9. Pokaż receivables vs liabilities walutowe po kontrahentach.
10. O ile spadłaby ekspozycja PLN gdyby EUR upowernił się o 1%?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | DT hourly; NBP rates daily (latest: D-1 weekday) |
| Completeness | High | 4 currencies, all clients, all position types |
| Provenance | Hybrid | Positions synthetic; NBP rates LIVE from api.nbp.pl |
| Accuracy | Medium | FX exposure ~10B PLN net (per ORLEN AR sensitivity) |

### Multi-Source FX Enrichment

**Sources**: `ECB_FX_RATES` (LIVE ECB SDMX API) + `V_MARKETPLACE_FX_RATES` (Snowflake Marketplace)  
**Section in app**: "Multi-source validation of rates: NBP vs ECB vs Snowflake Marketplace"  
**Features**:
- 3-source EUR/PLN comparison chart (NBP red, ECB blue dashed, Marketplace green dotted)
- Spread divergence table with >0.5% alert badges
- Extended currency coverage: NOK, SEK, CHF (Marketplace only — not available from NBP mid-rate table A)

**Value**: Demonstrates date governance maturity — treasury decisions cross-validated against independent rate sources. Spread alerts catch date quality issues or market anomaliess.

---

## UC5 — Project Skylane Cost Report

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC5_COSTS` |
| **One-liner** | Multi-ERP cost consolidation for Project Skylane — budget vs actual vs commitments across SAP and Oracle |
| **Domain** | Finance |
| **Primary Persona** | VP Finance, PMO Director — finance transformation oversight |
| **Replaces** | Separate SAP CO reports from PL/CZ/DE + Oracle EBS extracts |
| **Date Source** | `UC5_COSTS_DT` (4,724 rows, Dynamic Table) from SAP COEP |
| **Grain** | Monthly × Entity × Cost Category × Vendor |
| **Refresh** | DT: hourly lag. CDC: daily 06:15 Warsaw |

### User Story

> **Robert, VP Finance**: "Project Skylane — our finance transformation — spans 4 ERPs across 3 countries. Before UC5, getting a consolidated cost view required a week of manual extraction. Now I open the dashboard and see the S-curve: cumulative budget 85M PLN, actual spend 72M PLN, EAC forecast 91M PLN — 7% over budget. The VAC (Variance at Completion) is -6M PLN. I drill into cost categories: consulting costs are the main overrun driver (+4.2M). I filter to SAP_CZ entity and see their marketing costs are 15% under budget. I share the EAC/ETC table with the steering committee."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Budget (BUDGET_PLN) | Approved project budget (WRTTP=01) | PLN |
| Actual (ACTUAL_PLN) | Incurred costs to date (WRTTP=04) | PLN |
| Commitment (COMMITMENT_PLN) | Open purchase orders (WRTTP=06) | PLN |
| EAC (Estimate at Completion) | Actual + remaining commitment projection | PLN |
| ETC (Estimate to Complete) | EAC minus Actual | PLN |
| VAC (Variance at Completion) | Budget minus EAC | PLN |
| Budget Utilization | Actual / Budget × 100 | Percent |
| CAPEX / OPEX Split | Investment vs operational cost allocation | PLN |

### Sample Questions

1. Jaki jest aktualny stan wykonania budżetu Projektu Skylane?
2. Czy forecast EAC mieści się w zatwierdzonym budżecie?
3. Która kategoria costów przekracza budżet?
4. Ile wynoszą otwarte liabilities (PO) na day dzisiejszy?
5. Porównaj costs SAP_PL vs SAP_CZ vs SAP_DE vs Oracle_EBS.
6. Jaki jest udział CAPEX vs OPEX w wydatkach Skylane?
7. Pokaż krzywą S: kumulatywny budżet vs wykonanie.
8. Który supplier generuje najwyższe costs konsultingowe?
9. Jak wygląda trend VAC w ostatnich 6 monthach?
10. Jaki jest burn rate — czy środki wystarczą do końca projektu?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | DT hourly; latest period 2026-04-16 |
| Completeness | High | 4 ERP sources, all categories, CAPEX+OPEX |
| Provenance | Synthetic | Multi-ERP model calibrated to typical transformation projects |
| Accuracy | Medium | Directionally correct cost structures |

---

## UC6 — Upstream Operations (E&P)

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC6_UPSTREAM` |
| **One-liner** | Quarterly E&P portfolio — production, reserves, CAPEX/OPEX, revenue across Poland, Czech Republic, and Estonia in multi-currency |
| **Domain** | Upstream |
| **Primary Persona** | VP Upstream — asset allocation, reserve management |
| **Replaces** | Quarterly HFM consolidation reports, manual multi-currency translation |
| **Date Source** | `UC6_UPSTREAM` (98 rows) — 14 quarters × 7 fields + `NPD_PRODUCTION` (LIVE SODIR/NPD API) |
| **Grain** | Quarterly × Field × Country |
| **Refresh** | Quarterly (1st of Jan/Apr/Jul/Oct) |

### User Story

> **Ireneusz, VP Upstream**: "Ahead of the Strategy 2035 review, I need the upstream portfolio performance summary. I open UC6 and toggle currency display to 'USD (reportowa)' — total production is 16.5K boed, reserves 2P are 42 mmboe. I filter to EP Poland and see the Lublin field production dropped 8% QoQ. I switch to 'PLN' view to see the PLN revenue impact — the PLN weakening partially offset the volume decline. I compare CAPEX efficiency (OPEX $/boe) across countries: Estonia is the most efficient at $8.2/boe. I export the field-by-field waterfall for the board presentation."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Production (PRODUCTION_BOED) | Daily oil-equivalent production | Barrels of oil equiv. per day |
| Reserves 2P (RESERVES_2P_MMBOE) | Proved + Probable reserves | Million boe |
| CAPEX (CAPEX_MUSD) | Capital expenditure on field development | Million USD |
| OPEX per BOE (OPEX_USD_BOE) | Operating cost per barrel produced | USD/boe |
| Revenue (REVENUE_MUSD) | Hydrocarbon sales revenue | Million USD |
| EBITDA (EBITDA_MUSD) | Earnings before interest, tax, depreciation | Million USD |
| Revenue FC / PLN | Revenue in functional currency and PLN | FC / PLN |

### Sample Questions

1. Jaka jest łączna production E&P GK ORLEN w tym kwartale?
2. Które pole ma najwyższy EBITDA?
3. Porównaj OPEX/boe Polska vs Czechy vs Estonia.
4. Jak zmieniły się zasoby 2P w ciągu ostatniego yearu?
5. Jaki jest CAPEX alokowany na nowe inwestycje vs utrzymanie?
6. Pokaż trend produkcji w ujęciu quarterlym od 2023.
7. Jaki jest wpływ rateu walutowego na przychody PLN?
8. Który country ma najwyższą efektywność wydobycia?
9. Porównaj revenue w walucie funkcjonalnej vs USD.
10. Jaka jest dynamika EBITDA marży w segmencie upstream?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | Latest: 2026-04-01 (current quarter, just backfilled) |
| Completeness | High | 14 quarters, 7 fields, 3 countries |
| Provenance | Synthetic | Random walk ±5% on ORLEN AR upstream calibration |
| Accuracy | Medium | ~15-17K boed, ~100M USD revenue matches AR segment |

### SODIR Enrichment (Norwegian Petroleum Directorate)

**Source**: `NPD_PRODUCTION` (LIVE — Norwegian Petroleum Directorate / Sokkeldirektoratet API)  
**Section in app**: "Norweskie pola — Data SODIR"  
**Features**:
- Monthly Norwegian field-level production: oil net/gross, NGL, condensate, water (million Sm³)
- Oil production bar chart with water overlay
- Stacked gross production chart (oil + NGL + condensate)
- Benchmark: SODIR quarterly average vs UC6 portfolio production (boe/d conversion: 1M Sm³ × 6.29 = boe)

**Value**: ORLEN acquired Norwegian E&P assets — SODIR date provides independent government-source validation of Norwegian shelf production volumes. Benchmark chart contextualizes ORLEN portfolio against broader Norwegian production.

### Masking Policies

| Column | Policy | Visible To |
|--------|--------|-----------|
| `REVENUE_PLN` | `MASK_FINANCIAL_AMOUNT` | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER |
| `EBITDA_PLN` | `MASK_FINANCIAL_AMOUNT` | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER |
| `REVENUE_MUSD` | `MASK_FINANCIAL_AMOUNT_FLOAT` | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER |
| `EBITDA_MUSD` | `MASK_FINANCIAL_AMOUNT_FLOAT` | ACCOUNTADMIN, ORLEN_FINANCE_CONSUMER |

---

## UC7 — Wind Farm Kobylnica

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC7_WIND_FARM` (+ `UC7_MOBILE` for field technicians) |
| **One-liner** | Real-time 36 MW wind farm monitoring — SCADA sensors, weather, ML anomaly detection, electricity market, revenue optimization |
| **Domain** | Energy / Renewables |
| **Primary Persona** | VP Energy — asset performance, maintenance planning, energy trading |
| **Replaces** | AVEVA PI manual dashboards, separate weather/market screens, Excel anomaly logs |
| **Date Sources** | 7 tables + 8 views + 2 ML models (see below) |
| **Grain** | 1-minute (SCADA) / 15-minute (sensors) / hourly (weather, market) |
| **Refresh** | Sensors: 1 minute. Weather: daily. Market: daily. Anomaly detection: hourly |

### Date Sources

| Table | Rows | Typee | Source |
|-------|------|------|--------|
| UC7_REALTIME_SENSOR | 394K | HYBRID | 1-min SCADA powerk |
| UC7_WIND_SENSOR | 35K | SYNTHETIC | 15-min sensor date |
| UC7_WEATHER | 1.3K | HYBRID | Synthetic + Open-Meteo LIVE |
| UC7_WEATHER_FORECAST | 44K | HYBRID | Synthetic + Open-Meteo LIVE |
| UC7_MARKET | 2.4K | HYBRID | Synthetic + PSE LIVE |
| PSE_MARKET_LIVE | 2.3K | LIVE | PSE RCE prices |
| UC7_ANOMALY_LOG | 1.7K | ML output | Hourly detection results |

### User Story

> **Tomasz, VP Energy**: "Monday 07:00 — I open UC7 on my tablet. The farm overview shows 16/18 turbinees green, 1 warning (T07 — bearing vibration elevated), 1 in maintenance. Total power 28 MW, CF 78%. I tap the 'Monitoring stanu' tab — T07's drive-end bearing temperature is 72°C, trending up since Saturday. The ML anomaly log flagged it 6 hours ago. I schedule a maintenance window for Thursday. I switch to 'Optymalizator przychodów' — the 48h forecast shows high wind Wednesday night when PSE prices peak at 520 PLN/MWh. The optimizer recommends selling on PSE spot rather than TGE — 12K PLN additional revenue. I send the maintenance order and trading recommendation from one screen."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Farm Power | Total instantaneous output | MW |
| Capacity Factor (CF%) | Actual / rated capacity × 100 | Percent |
| Turbinee Status | OK / WARNING / MAINT / FAULT count | Count |
| Average Wind Speed | Farm-level mean wind speed | m/s |
| Bearing Temp DE/NDE | Drive-end / non-drive-end bearing temperature | °C |
| Gearbox Oil Temp | Gearbox oil temperature | °C |
| Vibration DE | Drive-end vibration level | mm/s |
| PSE Price (RCE) | Polish power exchange day-ahead price | PLN/MWh |
| TGE Price | Polish energy exchange spot price | PLN/MWh |
| System Load (KSE) | National grid system load | MW |
| Wind Generation | National wind power generation | MW |
| Anomaly Score | ML model anomaly probability | 0-1 |
| Revenue Forecast | 48h forward revenue estimate per market channel | PLN |

### Tabs

1. **Operacje real-time** — live sensor date, turbinee status grid, power curve
2. **Monitoring stanu** — condition monitoring: vibrations, temperatures, oil quality
3. **Pogoda** — Open-Meteo weather with 48h forecast overlay
4. **Cortex ML FORECAST** — Snowflake ML time-series forecast
5. **Rynek PSE/TGE** — electricity market heatmaps, price trends
6. **Optymalizator przychodów** — 3-spricerio revenue optimizer (PSE/TGE/balancing)
7. **Anomalies** — ML anomaly detection results and severity dashboard
8. **ESG & Emisje CO₂** — Climate Watch GHG emissions, decarbonization trajectory, avoided emissions calculator
9. **Zadania & Status** — task management and date pipeline status

### Sample Questions

1. Ile turbine jest aktywnych w tej chwili?
2. Jaki jest capacity factor farmy w ostatnich 24 godzinach?
3. Która turbinee ma najwyższą temperaturę łożyska?
4. Jaka jest forecast prędkości wiatru na następne 48h?
5. Kiedy ostatnio wykryto anomalię i jakiego typu?
6. Jaka jest optymalna strategia salesy energii na jutro?
7. Porównaj cenę PSE vs TGE dla okna szczytowego.
8. Ile MWh wyprodukowała farm w tym monthu?
9. Jaki jest trend wibracji łożyska T07 w ostatnim tygodniu?
10. Pokaż korelację prędkości wiatru vs powery wyjściowej.

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | Very High | Sensors: 1 minute. Weather: daily LIVE. Market: daily LIVE |
| Completeness | High | 18 turbinees, 14+ sensor channels, 3 weather sources |
| Provenance | Hybrid | SCADA powerk + LIVE PSE/Open-Meteo. ML models retrained weekly |
| Accuracy | High | Weather is real (Open-Meteo); market is real (PSE API) |

### Climate Watch ESG Enrichment

**Source**: `V_MARKETPLACE_CLIMATE_WATCH` (Snowflake Public Date Free — WRI Climate Watch)  
**Tab**: "ESG & Emisje CO₂" (tab 8)  
**Features**:
- GHG emissions by country (Poland, Czech Republic, Norway, Germany, EU-27) — total CO₂ equivalent
- Poland vs Norway decarbonization trajectory area chart (2000–latest)
- Avoided emissions calculator: 36 MW × 8,760 h × 0.30 CF × 0.7 tCO₂/MWh ≈ 66,000 tCO₂/year

**Value**: Supports ORLEN green transition narrative — quantifies ESG contribution of wind farm investment against national emission baselines. Poland's emission factor (~0.7 tCO₂/MWh) makes renewables particularly impactful.

---

## UC8 — Retail Network Architecture

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC8_RETAIL_HLD` |
| **One-liner** | High-level design (HLD) for ORLEN's retail station date platform — architecture documentation, not operational analytics |
| **Domain** | Consumers & Products |
| **Primary Persona** | VP Consumers, CTO — architecture review, capacity planning |
| **Replaces** | Static architecture PowerPoint decks |
| **Date Source** | No base tables — architectural reference with computed metrics |
| **Refresh** | Static (manual update) |

### User Story

> **Adam, CTO**: "The architecture review board needs to validate our retail platform design before RFP finalization. I open UC8 and navigate through 6 sections: Solution Overview (architecture principles), HLD Architecture (component diagram with SPCS, SiS, 5 date sources), Security Architecture (2FA, encryption, row-level security), Scalability (2,000 concurrent users, auto-scaling), Date Integration (5 ERP sources, CDC pipeline design), and UC Coverage Matrix (traceability to RFP requirements). Each section has a narrative explanation with Snowflake-specific implementation details. I share the URL with the review board — no PowerPoint needed."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Active Stations | Stations reporting date | Count (~2,000) |
| Fuel Volume | Daily/monthly retail fuel sales | Litres |
| POS Transactions | Point-of-sale transaction count | Count |
| System Uptime | Platform availability | Percent |
| Concurrent Users | Simultaneous dashboard users | Count |

### Sample Questions

1. Jaka jest architektura platformy danych dla sieci stacji?
2. Ile równoczesnych userów obsługuje platforma?
3. Jak zapewnione jest 2FA i szyfrowanie danych?
4. Jakie 5 źródeł danych jest zintegrowanych?
5. Jak wygląda pipeline CDC z SAP POS do Snowflake?
6. Jaki jest model skalowalności (auto-scaling)?
7. Które wymagania RFP pokrywa ten use case?
8. Jak działa row-level security na poziomie stacji?
9. Jaka jest architektura SPCS dla tej platformy?
10. Jak wygląda disaster recovery plan?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | N/A | Static architecture documentation |
| Completeness | High | All HLD sections covered |
| Provenance | Static | Architectural design reference |
| Accuracy | N/A | Design spec, not operational date |

---

## UC9 — EV Site Planning

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC9_EV_PLANNING` |
| **One-liner** | Multi-criteria EV charging site selection using H3 spatial scoring — demand, grid, competition, zoning |
| **Domain** | Geospatial / Downstream |
| **Primary Persona** | VP Downstream — EV infrastructure rollout, site acquisition |
| **Replaces** | Manual GIS analysis, consultant studies for EV station placement |
| **Date Sources** | 11 tables in `EV_SITE_FINDER` (33.5K rows) — H3 scored hexagons, POIs, substations |
| **Grain** | H3 resolution 8 hexagons (~460m edge) |
| **Refresh** | Static (batch analysis of Szczecin district) |

### User Story

> **Maria, EV Infrastructure Manager**: "ORLEN committed to 1,000 new EV charging points by 2028 under Strategy 2035. I open UC9 and see a PyDeck 3D map of Szczecin district with H3 hexagons colored by suitability tier: 47 HIGH (green), 112 MEDIUM (yellow), the rest LOW/excluded. I click a HIGH-scoring hex near the A6 highway interchange — score 78/90 with breakdown: Demand 28 (shopping mall + parking lot), Grid 22 (substation within 500m), Competition 18 (no chargers within 2km), Zoning 10 (commercial zone). The POI panel shows 12 retail POIs in the hex. I add it to my shortlist. For comparison, I check a nearby hex scored 42 — low demand (residential), far from substation. The scoring model saves weeks of manual site assessment."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Total Score | Composite site suitability | Points (0-90) |
| Score Tier | HIGH (≥65) / MEDIUM (≥40) / LOW (<40) | Category |
| Demand Score | POI density + parking capacity | Points (0-30) |
| Grid Score | Proximity to 110kV+ substations | Points (0-25) |
| Competition Score | Inverse of nearby EV chargers within 2km | Points (0-20) |
| Zoning Score | Land-use compatibility | Points (0-15) |
| POI Count | Points of interest in hex | Count |
| Parking Capacity | Total parking spots in hex | Count |
| Distance to Substation | Nearest 110kV+ substation | Meters |
| EV Stations Within 2km | Competitor charger count | Count |

### Sample Questions

1. Które lokalizacje mają najwyższy potencjał dla stacji EV?
2. Ile heksagonów ma ocenę HIGH (≥65)?
3. Jaka jest accessność infrastruktury sieciowej w rejonie portu?
4. Gdzie jest najniższa konkurencja (brak ładowarek w promieniu 2km)?
5. Pokaż top-10 lokalizacji posortowanych wg łącznej oprices.
6. Jaki jest rozkład resultów: demand vs grid vs competition vs zoning?
7. Czy są wykluczone areay (tereny chronione, woda)?
8. Jaka jest odległość do najbliższej stacji transformatorowej?
9. Porównaj strefy komercyjne vs mieszkalne pod kątem demandu.
10. Który hex ma najwyższy potencjał demandu (POI + parking)?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | N/A | Static batch analysis |
| Completeness | High | Full H3 coverage of Szczecin district (2,154 hexes) |
| Provenance | Synthetic | Based on real BDOT10k topology + OpenChargeMap |
| Accuracy | Medium | Scoring weights are configurable; POI date from GUGiK |

---

## UC10 — Supply Chain Resilience

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC10_SUPPLY_CHAIN` |
| **One-liner** | Crude oil supply chain risk intelligence — disruption monitoring, route risk, alternative suppliers, with live GDELT geopolitical events |
| **Domain** | Supply Chain / Downstream |
| **Primary Persona** | Supply Chain Director — route planning, supplier diversification |
| **Replaces** | Manual Bloomberg/Reuters news monitoring, spreadsheet risk matrices |
| **Date Sources** | 4 base tables + `GDELT_SUPPLY_EVENTS` (LIVE) + `SUPPLY_CHAIN_DISRUPTION_V` (unified view) |
| **Grain** | Event-level (disruptions), route-level (shipping), supplier-level |
| **Refresh** | GDELT: every 6 hours. Curated events: daily |

### User Story

> **Piotr, Supply Chain Director**: "Tensions in the Strait of Hormuz have escalated overnight. I open UC10 and see the GDELT feed has flagged 3 new events in the last 6 hours — all tagged CRITICAL. The route risk panel shows the Hormuz tanker route at 'Very High' risk with a 15-day delay estimate. I switch to 'Alternative Suppliers' — the dashboard shows Norwegian Shelf supply can cover 40% of our Middle East volume at +$3.2/bbl premium. The Marketplace intelligence panel shows 2 Snowflake datesets available for deeper analysis. I compose a memo to the trading committee recommending a 20% shift to Norwegian Shelf crude for Q3."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Active Disruptions | Current supply chain events | Count |
| Risk Level | CRITICAL / HIGH / MEDIUM / LOW per event | Category |
| Estimated Delay | Supply delay from disruption | Days |
| Route Risk Score | Composite shipping route risk | 0-100 |
| Supplier Coverage | Alternative supplier capacity vs demand | Percent |
| Premium vs Baseline | Additional cost of alternative sourcing | USD/bbl |
| GDELT Event Count | Real-time geopolitical events | Count |
| Time Since Last Event | Days since most recent disruption | Days |

### Sample Questions

1. Jakie są aktywne zagrożenia dla łańcucha dostaw ORLEN?
2. Która trasa morska ma najwyższe ryzyko w tej chwili?
3. Jaki jest alternatywny supplier dla ropy z Bliskiego Wschodu?
4. Ile costuje przestawienie na dostawy z Norweskiego Szelfu?
5. Pokaż ostatnie zdarzenia GDELT dotyczące ropy i sankcji.
6. Jaki jest szacowany czas opóźnienia przez Cieśninę Hormuz?
7. Które trasy mają najniższe ryzyko (green corridor)?
8. Jaka jest pokrywalność dostaw alternatywnymi suppliermi?
9. Czy są nowe data Marketplace dotyczące supply chain intelligence?
10. Pokaż timeline zdarzeń zakłóceniowych od początku yearu.

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | GDELT refreshes every 6 hours |
| Completeness | Medium | 63 events, 20 routes, 20 suppliers (demo scope) |
| Provenance | Hybrid | Curated events (manual) + GDELT (live API) |
| Accuracy | Medium | GDELT events are real; risk scoring is modeled |

---

## UC11 — NIS2 Compliance Centre

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC11_NIS2` |
| **One-liner** | NIS2 Directive (EU 2022/2555) compliance command centre — maturity scoring against all 10 Article 21 mandates |
| **Domain** | Compliance / Cybersecurity |
| **Primary Persona** | CISO — regulatory compliance, board reporting, audit readiness |
| **Replaces** | Manual compliance spreadsheets, separate SIEM/access management tools |
| **Date Sources** | `SNOWFLAKE.ACCOUNT_USAGE` (LOGIN_HISTORY, ACCESS_HISTORY, POLICY_REFERENCES) + computed NIS2 maturity model |
| **Grain** | Per Article 21 mandate (10 mandates), per day |
| **Refresh** | Live (Snowflake usage views) + static maturity assessment |

### User Story

> **Paweł, CISO**: "The NIS2 compliance deadline is approaching and the board wants an executive briefing. I open UC11 and see the weighted maturity gauge: 2.4/3.0 ('Managed'). The mandate table shows 8 of 10 mandates at green/yellow, but two are red: 'Supply chain security' (1.8) and 'Incident handling' (1.5). I drill into the incident handling section — the mean time to detect is 4.2 hours, above our 2-hour target. The access history panel shows 3 accounts without MFA. I click 'Narrative CISO' to get an auto-generated executive summary in Polish: 'GK ORLEN wykazuje zaawansowany poziom dojrzałości w 8/10 mandatów NIS2. Wymagane natychmiastowe działania: wdrożenie SIEM z detekcją <2h oraz audit łańcucha dostaw ICT.' I copy this to my board memo."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| NIS2 Maturity Score | Weighted average across 10 mandates | 0-3 scale |
| Maturity Level | Reactive (0-1) / Developing (1-2) / Managed (2-3) | Category |
| Per-Mandate Score | Individual Article 21 mandate compliance | 0-3 |
| Failed Login Attempts | Unsuccessful authentication count | Count/day |
| MFA Coverage | Accounts with multi-factor auth enabled | Percent |
| Mean Time to Detect (MTTD) | Average incident detection time | Hours |
| Policy Coverage | Tables with access/masking policies | Percent |
| Privileged Access Reviews | Days since last access audit | Days |

### Sample Questions

1. Jaki jest obecny poziom dojrzałości NIS2 dla GK ORLEN?
2. Które mandaty Art. 21 wymagają natychmiastowego działania?
3. Ile kont nie ma włączonego MFA?
4. Jaki jest średni czas wykrycia incydentu (MTTD)?
5. Pokaż trend nieudanych logowań w ostatnim monthu.
6. Jaki jest status audytu bezpieczeństwa łańcucha dostaw ICT?
7. Porównaj poziom dojrzałości cyberbezpieczeństwa vs year temu.
8. Ile polityk accessu jest wdrożonych na tabelach wrażliwych?
9. Wygeneruj narrację CISO do reportu zarządu.
10. Jaki jest road map do osiągnięcia poziomu 3.0 we wszystkich mandatech?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | Snowflake usage views are T-1 to T-2 |
| Completeness | High | All 10 NIS2 Art. 21 mandates covered |
| Provenance | Hybrid | Live Snowflake date + static maturity weights |
| Accuracy | Medium | Maturity model is heuristic; login/access date is real |

---

## UC12 — CSIRE Energy Monitor

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC12_CSIRE` |
| **One-liner** | CSIRE (Central Energy Market Information System) compliance monitor — metering point KPIs, SWI message flow, SLA tracking |
| **Domain** | Compliance / Energy Regulation |
| **Primary Persona** | VP Energy — regulatory reporting to URE, OSD compliance |
| **Replaces** | Manual URE report compilation, separate OSD billing systems |
| **Date Sources** | 6 tables in `ORLEN_ENGLISH_DEMO.CSIRE` (64.9K rows total) |
| **Grain** | Daily (KPIs), per PP (metering points), per message (SWI) |
| **Refresh** | KPI_DAILY: daily 06:30 (hybrid — synth + LIVE PSE demand/price). Other tables: static |

### User Story

> **Ewa, Energy Regulatory Manager**: "URE has requested our quarterly CSIRE compliance report. I open UC12 and navigate to the KPI tab. Completeness (Kompletnosc) is 99.4% — above the 99% URE target. Timeliness (Terminowosc) shows 98.7%, also compliant. But accuracy (Poprawnosc) for ENEA OSD is 97.1% — below the 98% threshold. I drill into the rejection reasons: 12 readings were rejected for 'invalid meter constant'. I switch to the SWI Messages tab — the message latency chart shows a spike on April 3rd. The alert configuration panel shows I've set a breach threshold at 97.5% with daily monitoring — it would have caught this 2 days earlier. I export the KPI trends for the URE submission."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Completeness (Kompletnosc) | Meter readings received / expected × 100 | Percent |
| Timeliness (Terminowosc) | Submissions within SLA deadline / total × 100 | Percent |
| Accuracy (Poprawnosc) | Readings passing validation / total × 100 | Percent |
| KPI Target | URE regulatory threshold | Percent |
| Is Compliant | KPI value ≥ target | Boolean |
| PP Count | Active metering points | Count (500) |
| Demand (LIVE) | PSE system demand | GW |
| RCE Price (LIVE) | PSE reference clearing energy price | PLN/MWh |
| SWI Message Count | Processs messages sent/received | Count |
| Alert Breach Days | Days where KPI was below threshold | Count |

### Sample Questions

1. Czy spełniamy wymagania URE dotyczące kompletności odczytów?
2. Jaki jest procent terminowych rozliczeń w ostatnim monthu?
3. Który OSD (ENEA/PGE/TAURON) ma najniższy wskaźnik poprawności?
4. Ile punktów urementch jest aktywnych w systemie CSIRE?
5. Pokaż trend KPI kompletności w ostatnich 90 dniach.
6. Jaki jest aktualny demand systemowy z PSE w GW?
7. Ile komunikatów SWI odrzucono w ostatnim tygodniu?
8. Czy ustawione alerty SLA wykryłyby breach z 3 kwietnia?
9. Porównaj KPI timeliness między OSD ENEA vs PGE.
10. Jaki jest profil dobowy zużycia energii dla typu PP C11?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | High | KPI daily; PSE demand/price LIVE via API |
| Completeness | High | 500 PPs, 3 OSD codes, all CSIRE processes |
| Provenance | Hybrid | Synthetic KPIs (Gaussian walk on URE targets) + LIVE PSE |
| Accuracy | Medium | KPI trends are realistic; absolute values approximate |

---

## UC13 — FinOps Cost Intelligence

### Product Card

| Field | Value |
|-------|-------|
| **App** | `UC13_FINOPS` |
| **One-liner** | Snowflake cost analytics — warehouse credits, Cortex AI token usage, 30-day forecast, chargeback by department |
| **Domain** | Platform / FinOps |
| **Primary Persona** | CDO, CFO — cloud cost optimization, budget management |
| **Replaces** | Manual Snowflake usage reports, Excel credit tracking |
| **Date Source** | `SNOWFLAKE.ACCOUNT_USAGE` views (WAREHOUSE_METERING, QUERY_HISTORY, CORTEX_AI_FUNCTIONS_USAGE, METERING_DAILY) — all LIVE |
| **Grain** | Daily (credits), per-query (cost), per-warehouse (chargeback) |
| **Refresh** | Real-time (Snowflake usage views, T-1 to T-2 latency) |

### User Story

> **Tomasz, CDO**: "CFO wants to know if we're on track for our Snowflake commitment this quarter. I open UC13 and see: 847 credits consumed in April, projected 1,280 by month-end (linear regression). The commitment tracker shows we're at 72% utilization against our annual commitment — on track. The warehouse breakdown shows ORLEN_DEV consumed 65% of credits; the ORLEN_LARGE warehouse spiked on April 3rd (the EV analysis run). The Cortex AI panel shows 4,200 tokens in the last 7 days — mostly from UC0 ORLEN Agent. I set the credit price to $3.00 and see the PLN equivalent using today's NBP rate: 12,420 PLN projected monthly cost. I screenshot the chargeback table for the finance review."

### KPI Dictionary

| KPI | Definition | Unit |
|-----|-----------|------|
| Credits Consumed | Total Snowflake compute credits used | Credits |
| Credit Cost | Credits × price per credit | USD / PLN |
| 30-Day Forecast | Linear regression projection | Credits |
| Commitment Utilization | Used / committed × 100 | Percent |
| Credits by Warehouse | Per-warehouse credit breakdown | Credits |
| Cortex AI Tokens | Token consumption by Cortex functions | Tokens |
| Top Queries by Cost | Most expensive queries | Credits |
| Storage Cost | Date storage charges | Credits |
| Daily Burn Rate | Average daily credit consumption | Credits/day |
| Chargeback by Department | Cost allocation per team/warehouse | PLN |

### Sample Questions

1. Ile kredytów Snowflake zużyliśmy w tym monthu?
2. Jaka jest forecast zużycia na koniec montha?
3. Który warehouse zużywa najwięcej kredytów?
4. Czy mieścimy się w annualm commitment?
5. Ile costuje Cortex AI (UC0 agent) miesięcznie?
6. Pokaż top-10 najdroższych zapytań SQL.
7. Jaki jest cost w PLN przy cenie $3.00/kredyt?
8. Jak wygląda trend daily zużycia w ostatnich 30 dniach?
9. Który zespół/dział ponosi najwyższe costs (chargeback)?
10. Czy jest anomaly w zużyciu — nagły skok w ostatnim tygodniu?

### Date Quality Scorecard

| Dimension | Rating | Note |
|-----------|--------|------|
| Freshness | Very High | Snowflake ACCOUNT_USAGE views, T-1 to T-2 |
| Completeness | High | All warehouses, all queries, full Cortex usage |
| Provenance | Live | 100% real Snowflake platform date |
| Accuracy | Very High | Direct from Snowflake metering — authoritative |

---

## Cross-Product Quality Summary

| UC | Freshness | Completeness | Provenance | Accuracy | Overall |
|----|-----------|-------------|------------|----------|---------|
| UC0 | N/A | High | Mixed | High | A |
| UC1 | Medium | High | Synthetic | Medium | B |
| UC2 | High | High | Hybrid | Medium | A- |
| UC3 | High | High | Synthetic | Medium | B+ |
| UC4 | High | High | Hybrid | Medium | A- |
| UC5 | High | High | Synthetic | Medium | B+ |
| UC6 | High | High | Synthetic | Medium | B+ |
| UC7 | Very High | High | Hybrid | High | A |
| UC8 | N/A | High | Static | N/A | B |
| UC9 | N/A | High | Synthetic | Medium | B |
| UC10 | High | Medium | Hybrid | Medium | B+ |
| UC11 | High | High | Hybrid | Medium | A- |
| UC12 | High | High | Hybrid | Medium | A- |
| UC13 | Very High | High | Live | Very High | A+ |

---

## Access & Onboarding

### How to Access

All products are available as Streamlit apps inside Snowflake. Start at the **ORLEN Hub** landing page:

```
Snowsight → Projects & Notebooks → Streamlit → ORLEN_ENGLISH_DEMO.RFP.LANDING
```

Or navigate directly to any app: `ORLEN_ENGLISH_DEMO.RFP.<UC_NAME>`

### RBAC Model

| Role | Access Level |
|------|-------------|
| `ACCOUNTADMIN` | Full access to all 14 products |
| `ORLEN_APP_ROLE` | Read-only access to all products |
| `ORLEN_DATA_CONSUMER` | All CERTIFIED/PUBLIC date products |
| `ORLEN_FINANCE_CONSUMER` | + CONFIDENTIAL financial KPIs (UC4, Stock Price) |
| `ORLEN_ENGLISH_TRADING_CONSUMER` | + CONFIDENTIAL trading date (UC2) |

### Getting Started Checklist

1. Request `ORLEN_APP_ROLE` from your date steward
2. Open ORLEN Hub landing page — familiarize with the 6 live pulse KPIs
3. Click into the use case relevant to your domain
4. Use the sidebar manual (every app has a 5-section Polish quick guide)
5. For ad-hoc questions, use UC0 ORLEN Analyst — type in natural language
6. Report date quality issues to the Date Quality Dashboard (`DQ_DASHBOARD`)

---

*End of Catalog. Version 1.0 — 2026-04-17*
