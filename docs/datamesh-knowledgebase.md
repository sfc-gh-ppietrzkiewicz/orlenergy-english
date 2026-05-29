# ORLEN Group — Federated Data Mesh Knowledge Base

**Prepared by**: Chief Data Officer & Data Platform Architecture  
**Framework**: Snowflake Data Mesh + Internal Marketplace (Matthias Nicola best practices)  
**Platform**: Snowflake — `SFSEEUROPE_ME_DEMO_603` (account `GE80144`)  
**Organization**: ORLEN S.A. (181 subsidiaries, 6 business segments, 6 countries)  
**Last updated**: 2026-04-14

---

## Table of Contents

1. [Executive Summary & Vision](#1-executive-summary--vision)
2. [ORLEN Domain Model](#2-orlen-domain-model)
3. [Snowflake Account Topology](#3-snowflake-account-topology)
4. [Federated Architecture: Deployment Model](#4-federated-architecture-deployment-model)
5. [Data Products via Internal Marketplace](#5-data-products-via-internal-marketplace)
6. [RBAC & Database Roles](#6-rbac--database-roles)
7. [4-Layer Sharing Governance](#7-4-layer-sharing-governance)
8. [Data Product Quality & Lifecycle](#8-data-product-quality--lifecycle)
9. [Mapping Current State to Target State](#9-mapping-current-state-to-target-state)
10. [Implementation Roadmap](#10-implementation-roadmap)
11. [Top 10 Challenges & Mitigations](#11-top-10-challenges--mitigations)
12. [Appendix: Reference Architecture SQL](#appendix-reference-architecture-sql)

---

## 1. Executive Summary & Vision

### Why Data Mesh for ORLEN

ORLEN S.A. is Central Europe's largest energy conglomerate — 181 subsidiaries across 6 countries, operating in refining, petrochemicals, gas distribution, power generation, retail fuel, upstream E&P, and new mobility. Following the 2022 mergers with Grupa LOTOS and PGNiG, ORLEN tripled in size and complexity. The Strategy 2035 reorganization into 6 business segments (Upstream, Gas, Refining, Petrochemicals, Retail, Energy) demands a data architecture that matches the organizational structure.

**The problem with centralized data management at ORLEN's scale:**

- A single CDO team cannot keep pace with data requests from 6 segments, each with distinct domain expertise, regulatory obligations, and analytical needs
- Cross-entity consolidation (IFRS 10+15 for GK ORLEN group) requires data from multiple SAP instances (PL, CZ, DE, LT) — yet each subsidiary has its own data stewards who understand their local context best
- NIS2 (EU Directive 2022/2555) imposes cybersecurity governance across all segments — but each segment has different risk profiles and compliance postures
- FinOps cost attribution requires per-domain warehouse isolation, yet cross-domain queries (the AI Agent, UC0) must access all datasets

**Data mesh addresses this** by distributing data ownership to business domains while maintaining central governance guardrails. The four principles of data mesh — **domain-centric ownership**, **data as a product**, **self-service infrastructure**, and **federated governance** — align naturally with ORLEN's organizational structure and Strategy 2035.

### Target State Vision

### Guiding Principles

1. **Domains own their data products** — including documentation, quality, SLAs, and lifecycle
2. **Central team owns the platform** — infrastructure, security policies, governance guardrails, SAP integration
3. **Internal Marketplace is the distribution layer** — no direct cross-schema grants; all sharing via org listings
4. **Start simple, iterate** — begin with domain-per-database within single account; evolve to multi-account only if regulatory isolation demands it
5. **Snowflake-native** — use built-in features (database roles, listings, tags, row-access policies, Horizon Catalog) rather than external catalog tools

---

## 2. ORLEN Domain Model

### Domain Mapping: Strategy 2035 Segments → Data Domains → Use Cases

ORLEN's Strategy 2035 defines 6 business segments. We map these to **7 data domains** (splitting Corporate Functions into Finance and Compliance, and adding a cross-cutting AI domain):

| # | Data Domain | Strategy 2035 Segment | Use Cases | Domain Owner (Role) | Key Subsidiaries |
|---|---|---|---|---|---|
| **D1** | **Downstream & Trading** | Refining + Petrochemicals | UC1 (MODS), UC2 (Wholesale), UC10 (Supply Chain) | VP Downstream Operations | ORLEN Paliwa, ORLEN Lietuva, Unipetrol |
| **D2** | **Finance & Consolidation** | Corporate Functions | UC3 (IFRS Revenue), UC4 (FX), UC5 (Costs), UC13 (FinOps) | CFO / Group Controller | ORLEN S.A. (central), ORLEN CUK |
| **D3** | **Energy & Renewables** | Energy | UC7 (Wind Farm), UC12 (CSIRE) | VP Energy / Energa CEO | Energa, Baltic Power, ORLEN Energia |
| **D4** | **Upstream & Gas** | Upstream + Gas | UC6 (E&P) | VP Upstream | LOTOS Petrobaltic, PGNiG Upstream |
| **D5** | **Retail & Mobility** | Retail | UC8 (Retail HLD), UC9 (EV Planning) | VP Retail | ORLEN Paliwa, ORLEN Deutschland |
| **D6** | **Cybersecurity & Compliance** | Corporate Functions | UC11 (NIS2) | CISO | ORLEN S.A. (central) |
| **D7** | **AI & Knowledge** | Cross-cutting | UC0 (Agent Hub) | CDO | ORLEN S.A. (central) |

### Domain Boundary Rationale

**D1 — Downstream & Trading**: UC1 (global petroleum market intelligence), UC2 (wholesale fuel sales), and UC10 (supply chain resilience) share the same business context — the flow of crude oil through refining to fuel distribution. The domain owner needs a unified view of market conditions (UC1), sales execution (UC2), and logistics risk (UC10).

**D2 — Finance & Consolidation**: UC3 (IFRS 10+15 revenue), UC4 (FX treasury), UC5 (costs), and UC13 (FinOps) are all under CFO purview. UC3 performs group consolidation across 6 RBUKRS codes — this is inherently a finance function. UC5 depends on UC4 for FX conversion rates, making them tightly coupled. UC13 (FinOps) tracks platform costs that the CFO allocates to domains.

**D3 — Energy & Renewables**: UC7 (wind farm operations) and UC12 (CSIRE energy market monitor) both deal with the Polish energy market — PSE electricity prices, ENTSO-E day-ahead market, renewable generation. Energa (ORLEN's power subsidiary) would own this domain.

**D4 — Upstream & Gas**: UC6 (E&P operations) covers upstream production and reserves across Norway, Poland, Lithuania. Post-PGNiG merger, this is a large, distinct domain with its own regulatory framework (Norwegian Petroleum Directorate, Polish Mining Authority).

**D5 — Retail & Mobility**: UC8 (retail station network) and UC9 (EV site planning) share the same physical infrastructure — ORLEN's 3,000+ stations. The VITAY loyalty data and footfall analysis span both.

**D6 — Cybersecurity & Compliance**: UC11 (NIS2) is isolated because cybersecurity governance spans all domains and has privileged access to `SNOWFLAKE.ACCOUNT_USAGE`. The CISO requires independent oversight capability.

**D7 — AI & Knowledge**: UC0 (ORLEN Agent) is inherently cross-domain — it queries all UC datasets via Cortex Analyst tools and searches the knowledge base. This domain consumes from all others but doesn't produce data products for business use; it produces an AI service.

### Cross-Domain Dependencies

These cross-domain dependencies are a key design consideration. The Internal Marketplace is the mechanism to make them explicit, governed, and discoverable — rather than hidden in direct SQL grants.

---

## 3. Snowflake Account Topology

### Current State: Monolithic Single-Account

**Problems with current state:**
- No domain isolation — all UCs share `RFP` schema
- No data product concept — consumers query raw tables directly
- Flat RBAC — `ORLEN_APP_ROLE` grants SELECT on everything
- No discoverability — no Internal Marketplace, no domain profiles
- No cost attribution — single `ORLEN_DEV` warehouse for all workloads
- No data contracts — breaking changes propagate silently (see wiki §19 Impact Analysis)

### Target State: Domain-per-Database (Single Account)

**Recommended topology**: domain-per-database within a single Organization Account. This provides domain isolation via database-level ownership while avoiding the operational overhead of multi-account management.

### Why Single Account (Not Multi-Account)

| Factor | Single Account | Multi-Account |
|---|---|---|
| **Complexity** | Low — familiar model | High — account provisioning, cross-account RBAC |
| **Cross-domain queries** | Direct SQL with database roles | Requires listings + Uniform Listing Locator |
| **Cost management** | Per-warehouse chargeback via tags | Per-account billing (cleaner but more overhead) |
| **Governance policies** | Single policy scope | Must replicate policies per account |
| **ORLEN scale (14 UCs)** | Sufficient | Overkill — multi-account suits 50+ domains |
| **Internal Marketplace** | Works within single account | Also works, adds cross-region capability |

**Recommendation**: Start with single account + domain-per-database. Evolve to multi-account only if:
- Regulatory isolation is mandated (e.g., NIS2 requires separate account for compliance data)
- ORLEN expands to multi-region/multi-cloud (Azure UAE + AWS EU)
- Domain count exceeds ~20, making single-account management unwieldy

---

## 4. Federated Architecture: Deployment Model

### The 4 Deployment Models

Based on Matthias Nicola's framework, organizations choose from 4 deployment models based on their federation maturity:

| Model | Data Pipeline | Domain Isolation | Best For |
|---|---|---|---|
| **Centralized** | Central ingest + transform + serve | None — single schema | Small orgs, early-stage |
| **Central Ingest — Coarse Domain Integration** | Central ingest + integration; domains curate | Schema-level | Mid-size, shared services team |
| **Centralized Integration — Federated Data Products** | Central ingest + integration; domains own products | **Database-level** | **Large enterprises with central SAP** |
| **Fully Federated** | Domains own everything end-to-end | Full account isolation | Mature domains, no shared sources |

### ORLEN's Choice: Centralized Integration — Federated Data Products

**Why this model fits ORLEN:**

1. **SAP is centrally managed**: ORLEN S.A. runs SAP ECC/S4HANA centrally for FI/CO/SD/Treasury. CDC extraction from SAP is a platform engineering function, not a domain function. Domains don't own their SAP source — they consume from it.

2. **Integration layer is shared**: The FX rate table (from NBP API via UC4) is consumed by UC2 (Downstream), UC5 (Finance), and UC7 (Energy). SAP mapping tables are shared across UC2-UC5. This integration logic belongs to a central shared services layer.

3. **But data products are domain-specific**: The wholesale fuel report (UC2) is a Downstream product. The IFRS 10+15 consolidated revenue (UC3) is a Finance product. The wind farm forecast (UC7) is an Energy product. Each domain understands its own business rules, SLAs, and consumers.

### Architecture Layers

### Cross-Domain Data Flow: FX Rates Example

The FX rate dependency (UC4 → UC2, UC5, UC7) illustrates why "Centralized Integration" is needed:

The `INTEGRATION_DB.FX_RATES` tables are published as an Internal Marketplace listing ("ORLEN FX Reference Data") — any domain can discover and consume them without requesting direct grants.

---

## 5. Data Products via Internal Marketplace

### What Is a Data Product at ORLEN

A data product is a **self-contained, documented, governed, and discoverable unit of data** published by a domain team for consumption by other domains or business users. In Snowflake, a data product is materialized as an **Organization Listing** on the Internal Marketplace.

Each ORLEN data product includes:

| Component | Snowflake Object | Example |
|---|---|---|
| **Core data** | Views or tables | `DOWNSTREAM_DB.PRODUCTS.UC2_WHOLESALE_V` |
| **Semantic layer** | Semantic View | `SV_UC2_WHOLESALE` |
| **Documentation** | Listing description + data dictionary | Business context, schema, refresh cadence |
| **Quality metrics** | DQ metrics view | `DOWNSTREAM_DB.PRODUCTS.UC2_DQ_METRICS` |
| **Governance** | Tags, masking policies, row-access policies | `UC_TAG='UC2'`, `COST_CENTER_TAG='DOWNSTREAM'` |
| **AI interface** | Cortex Analyst tool | `UC2_ANALYST` (text-to-SQL) |
| **Ownership** | Domain profile | Downstream & Trading team |

### Data Product Catalog

| Data Product | Domain | Listing Name | Objects Included | Consumers |
|---|---|---|---|---|
| Global Petroleum Market | D1 Downstream | `ORLEN_PETROLEUM_MARKET` | UC1_MODS, SV_UC1_MODS | Finance (benchmarking), AI Agent |
| Wholesale Fuel Sales | D1 Downstream | `ORLEN_WHOLESALE_SALES` | UC2_WHOLESALE_V, SV_UC2_WHOLESALE, UC2_DQ | Finance, AI Agent |
| Supply Chain Risk | D1 Downstream | `ORLEN_SUPPLY_CHAIN` | UC10_DISRUPTIONS, UC10_ROUTES, UC10_SUPPLIERS | Energy, Finance |
| IFRS Revenue (GK ORLEN) | D2 Finance | `ORLEN_IFRS_REVENUE` | UC3_REVENUE_V, UC3_CONSOLIDATED, SV_UC3 | All segments (statutory) |
| FX Reference Data | D2 Finance | `ORLEN_FX_REFERENCE` | NBP_FX_RATES, UC4_FX_V, SV_UC4_FX | All domains |
| Cost Consolidation | D2 Finance | `ORLEN_COST_REPORT` | UC5_COSTS_V, SV_UC5_COSTS | Downstream, Energy, Upstream |
| Platform FinOps | D2 Finance | `ORLEN_FINOPS` | UC13 credit/token views | All domains (chargeback) |
| Wind Farm Operations | D3 Energy | `ORLEN_WIND_FARM` | UC7_WIND_SENSOR, UC7_MARKET, UC7_WEATHER, SV_UC7 | Finance (revenue), AI Agent |
| CSIRE Energy Market | D3 Energy | `ORLEN_CSIRE` | KPI_DAILY, PP_MASTER, PROCESS_MESSAGES | Compliance, Finance |
| Upstream E&P | D4 Upstream | `ORLEN_ENGLISH_UPSTREAM_EP` | UC6_UPSTREAM, SV_UC6_UPSTREAM | Finance (consolidation) |
| Retail Network | D5 Retail | `ORLEN_ENGLISH_RETAIL_NETWORK` | UC8_STATION_MASTER, SV_UC8 | Finance, AI Agent |
| EV Site Planning | D5 Retail | `ORLEN_EV_PLANNING` | UC9 scored sites, EV_SITE_FINDER.* | Energy (grid capacity) |
| NIS2 Compliance Posture | D6 Compliance | `ORLEN_NIS2_POSTURE` | NIS2 maturity scores, drill logs | All domains (audit) |
| ORLEN Knowledge Base | D7 AI | `ORLEN_KNOWLEDGE_BASE` | RFP_KNOWLEDGE_BASE, ORLEN_KB_SEARCH | All domains (search) |

### Creating an Organization Listing

### Custom Data Product Attributes

Define organization-wide custom attributes to ensure consistency across all listings:

| Attribute | Required | Allowed Values | Purpose |
|---|---|---|---|
| `domain` | Yes | Downstream, Finance, Energy, Upstream, Retail, Compliance, AI | Domain ownership |
| `data_classification` | Yes | PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED | Security classification |
| `refresh_cadence` | Yes | real-time, hourly, daily, weekly, monthly, quarterly | Data freshness expectation |
| `owner_team` | Yes | Free text (team email) | Point of contact |
| `sla_availability` | No | Time (e.g., "07:00 CET") | When fresh data is guaranteed |
| `provenance` | Yes | LIVE, SYNTHETIC, HYBRID | Data origin (from provenance wiki) |

### Uniform Listing Locator — Cross-Domain Queries Without Database Creation

Consumers can query listings directly without creating a local database:

### Listing Versioning in Git

Each listing definition is stored as a YAML file in the `ORLENRFP` repository:

Use `CREATE ORGANIZATION LISTING ... FROM <versioned_stage>` for CI/CD deployment.

---

## 6. RBAC & Database Roles

### Role Hierarchy Design

Based on Matthias Nicola's JINJA template pattern, ORLEN's RBAC follows a 3-tier model: **database roles** (data access), **functional roles** (job function), and **warehouse roles** (compute access).

### Database Roles (Per-Database, Per-Schema)

Each domain database has 3 levels of database roles:

Role inheritance: `_R` → `_W` → `_C` → `DOMAIN_SYSADMIN` → `SYSADMIN`

### Functional Roles (Per-Domain)

| Role | Grants | Purpose |
|---|---|---|
| `{DOMAIN}_CICD` | `{DOMAIN}_DB_C` + `{DOMAIN}_WH_ADM` | CI/CD pipelines, schema changes |
| `{DOMAIN}_ETL` | `{DOMAIN}_DB_W` + `{DOMAIN}_WH_OPR` | Data engineers, task execution |
| `{DOMAIN}_ANALYST` | `{DOMAIN}_DB_R` + `{DOMAIN}_WH_USG` | Business analysts, read-only |

### Cross-Domain Access via Database Roles + Listings

When a Finance analyst needs to read Downstream data, they don't get a direct grant. Instead:

1. The Downstream domain publishes a listing (`ORLEN_WHOLESALE_SALES`)
2. The listing targets the `FINANCE_ANALYST` role
3. The Finance analyst discovers the listing in Internal Marketplace
4. They query via Uniform Listing Locator — no database creation needed

For the AI Agent (UC0), which needs cross-domain read access:

### Warehouse Roles

Each domain gets its own warehouse with 3 tiers of access:

This enables per-domain cost attribution — `DOWNSTREAM_WH` credits are charged to the Downstream cost center.

---

## 7. 4-Layer Sharing Governance

Based on Matthias Nicola's "Enterprise Data Sharing with Federated Governance", ORLEN's sharing governance operates across 4 layers:

### Layer 1: Visibility (Discovery Governance)

**Question**: Who can **discover** a data product exists?

| Visibility Level | Internal Marketplace Setting | ORLEN Use Case |
|---|---|---|
| **Organization-wide** | `TARGETING = ORGANIZATION` | FX Reference Data, FinOps (everyone needs these) |
| **Account-specific** | `TARGETING = ACCOUNTS('ME_DEMO_603')` | Most products (single account today) |
| **Role-specific** | `TARGETING = ROLES('FINANCE_ANALYST')` | NIS2 Posture (compliance-sensitive) |

**ORLEN recommendation**: Default to account-wide visibility. Only restrict to specific roles for compliance-sensitive products (NIS2, audit logs).

### Layer 2: Entitlement (Access Governance)

**Question**: Who can **consume** a data product?

Two approaches from Nicola's best practices:

| Approach | Mechanism | Pros | Cons |
|---|---|---|---|
| **Option 1**: Per-user targeting | Add specific accounts + roles to listing access list | Fine-grained, audit trail | Manual, doesn't scale |
| **Option 2**: Role-based targeting | Grant users a role that already has listing access | Scalable, self-service | Requires role design upfront |

**ORLEN recommendation**: **Option 2** (role-based). Map listing access to functional roles:

### Layer 3: Enforcement (Data Governance)

**Question**: What **subset** of the data product can a consumer see?

This layer uses Snowflake's policy framework to enforce fine-grained access within shared data:

#### Row-Access Policies (Geographic/Entity Filtering)

#### Column Masking (PII Protection)

#### Database Roles in Shared Listings

Database roles travel with the listing — consumers receive the role and its associated policies:

### Layer 4: Identity (Provisioning)

**Question**: Who **exists** in the system and how are users provisioned?

| Component | Technology | ORLEN Implementation |
|---|---|---|
| Authentication | Federated SSO (SAML 2.0) | Azure AD / ORLEN corporate IdP |
| User provisioning | SCIM | Auto-sync AD groups → Snowflake roles |
| Role mapping | AD Group → Snowflake Role | `ORLEN-Downstream-Analysts` → `DOWNSTREAM_ANALYST` |
| MFA | Azure AD Conditional Access | Required for all users (NIS2 Art. 21) |

### Governance Spectrum: Central vs Domain

| Governance Capability | Central | Domain | Notes |
|---|---|---|---|
| Security policies (masking, row-access) | Define templates | Apply to domain data | Central defines `ORLEN_PII_MASK`; domains apply it |
| Data classification | Own `SYSTEM$CLASSIFY()` | Tag their own columns | Central provides classification profile |
| Data quality | Define DMF standards | Implement domain-specific DMFs | Central requires freshness; domain adds business rules |
| Cost management | Set budget alerts | Monitor domain warehouse | Central sets org budget; domain manages own spend |
| Listing compliance | Define required attributes | Populate attributes | Central validates before publish |
| Audit | Full access to ACCESS_HISTORY | View own domain audit | Central owns UC11 NIS2 posture |

---

## 8. Data Product Quality & Lifecycle

### Data Product Definition Checklist

Every data product published to Internal Marketplace must satisfy these criteria before publication:

| # | Criterion | Required? | Validation |
|---|---|---|---|
| 1 | **Owner identified** | Yes | Domain profile linked to listing |
| 2 | **Business description** | Yes | Listing `description` field ≥ 100 chars |
| 3 | **Data dictionary** | Yes | All columns have COMMENT (bilingual PL+EN) |
| 4 | **Refresh cadence documented** | Yes | Custom attribute `refresh_cadence` set |
| 5 | **Data classification** | Yes | Custom attribute `data_classification` set |
| 6 | **Provenance tag** | Yes | Custom attribute `provenance` = LIVE/SYNTHETIC/HYBRID |
| 7 | **Quality metrics view** | Yes | `{DOMAIN}_DB.PRODUCTS.{UC}_DQ_METRICS` included in listing |
| 8 | **Semantic View** | Recommended | Cortex Analyst tool for natural-language queries |
| 9 | **Contact channel** | Yes | Slack/Teams channel for consumer questions |
| 10 | **SLA defined** | Recommended | `sla_availability` custom attribute |

### Automated Listing Validation

A stored procedure validates compliance before a listing can be published:

### Quality Metrics per Data Product

Each domain maintains a DQ metrics view that is included in the listing's featured objects:

| Metric | Formula | Threshold | Source |
|---|---|---|---|
| **Freshness** | `DATEDIFF('hour', MAX(refresh_ts), CURRENT_TIMESTAMP())` | < 24h (daily products) | DT refresh history |
| **Completeness** | `1 - (COUNT_IF(col IS NULL) / COUNT(*))` | > 99% | Per-column null check |
| **Row count** | `COUNT(*)` | Within 10% of expected | Historical baseline |
| **Schema stability** | Hash of column names + types | No change between versions | `INFORMATION_SCHEMA.COLUMNS` |
| **Accuracy** | Domain-specific business rules | Domain-defined | Calibration check (see wiki §22) |

### Data Product Lifecycle

**Version migration protocol** (from Nicola's best practices):
1. Publish V2 with new objects/schema
2. V1 remains available for 6 weeks (configurable)
3. Notify consumers via domain Slack channel + listing description update
4. After grace period, unpublish V1
5. Breaking changes (column removal, type change) always require a new version

### Communication Channels

| Domain | Channel | Purpose |
|---|---|---|
| Downstream & Trading | `#data-downstream` | Product updates, consumer Q&A |
| Finance & Consolidation | `#data-finance` | IFRS changes, FX rate issues |
| Energy & Renewables | `#data-energy` | Wind farm data quality, CSIRE updates |
| Upstream & Gas | `#data-upstream` | E&P production data releases |
| Retail & Mobility | `#data-retail` | Station network changes, EV updates |
| Platform Team | `#data-platform` | Infrastructure changes, SAP CDC status |
| CDO Office | `#data-governance` | Cross-domain governance, policy updates |

---

## 9. Mapping Current State to Target State

### Database Migration Matrix

| Current Location | Current Object | Target Database | Target Schema | Notes |
|---|---|---|---|---|
| `ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_VBRP` | CDC table | `SOURCE_DB.SAP_LANDING` | `SAP_VBRP` | Central ownership |
| `ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_FAGLFLEXA` | CDC table | `SOURCE_DB.SAP_LANDING` | `SAP_FAGLFLEXA` | Central ownership |
| `ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_ACDOCA_FX` | CDC table | `SOURCE_DB.SAP_LANDING` | `SAP_ACDOCA_FX` | Central ownership |
| `ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_COEP` | CDC table | `SOURCE_DB.SAP_LANDING` | `SAP_COEP` | Central ownership |
| `ORLEN_ENGLISH_DEMO.SAP_LANDING.SAP_UC*_MAPPING` | Mapping tables | `INTEGRATION_DB.MAPPING` | `SAP_UC*_MAPPING` | Central ownership |
| `ORLEN_ENGLISH_DEMO.RFP.NBP_FX_RATES` | Live API | `SOURCE_DB.EXTERNAL_FEEDS` | `NBP_FX_RATES` | Central → INTEGRATION_DB.FX_RATES |
| `ORLEN_ENGLISH_DEMO.RFP.PSE_MARKET_LIVE` | Live API | `SOURCE_DB.EXTERNAL_FEEDS` | `PSE_MARKET_LIVE` | Central |
| `ORLEN_ENGLISH_DEMO.RFP.UC1_MODS` | Table | `DOWNSTREAM_DB.CURATED` | `UC1_MODS` | D1 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.UC2_WHOLESALE_DT` | Dynamic Table | `DOWNSTREAM_DB.CURATED` | `UC2_WHOLESALE_DT` | D1 ownership; source from SOURCE_DB |
| `ORLEN_ENGLISH_DEMO.RFP.UC3_REVENUE_DT` | Dynamic Table | `FINANCE_DB.CURATED` | `UC3_REVENUE_DT` | D2 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.UC4_FX_DT` | Dynamic Table | `FINANCE_DB.CURATED` | `UC4_FX_DT` | D2 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.UC5_COSTS_DT` | Dynamic Table | `FINANCE_DB.CURATED` | `UC5_COSTS_DT` | D2 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.UC6_UPSTREAM` | Table | `UPSTREAM_DB.CURATED` | `UC6_UPSTREAM` | D4 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.UC7_*` | Tables + DTs | `ENERGY_DB.CURATED` | `UC7_*` | D3 ownership |
| `ORLEN_ENGLISH_DEMO.CSIRE.*` | Tables | `ENERGY_DB.CSIRE` | Same names | D3 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.UC8_*` | Tables | `RETAIL_DB.CURATED` | `UC8_*` | D5 ownership |
| `ORLEN_ENGLISH_DEMO.EV_SITE_FINDER.*` | Tables | `RETAIL_DB.EV_SITE_FINDER` | Same names | D5 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.UC10_*` | Tables | `DOWNSTREAM_DB.CURATED` | `UC10_*` | D1 ownership |
| `ORLEN_ENGLISH_DEMO.RFP.RFP_KNOWLEDGE_BASE` | Table | `AI_DB.KNOWLEDGE_BASE` | `RFP_KNOWLEDGE_BASE` | D7 ownership |
| `SNOWFLAKE.ACCOUNT_USAGE` | System views | Read directly | — | D6 (NIS2) + D2 (FinOps) |
| `UC7_MOBILE.APP.*` | Tables + SPCS | `ENERGY_DB.MOBILE` | Same names | D3 ownership |

### RBAC Migration Matrix

| Current Role | Target Role(s) | Grants |
|---|---|---|
| `ACCOUNTADMIN` | `ACCOUNTADMIN` (unchanged) | Platform admin only |
| `ORLEN_APP_ROLE` | Split into 7 domain `_ANALYST` roles | Per-domain read access |
| `UC7_MOBILE_USER` | `ENERGY_ANALYST` + `ENERGY_WH_USG` | D3 read + compute |
| (none) | `DOWNSTREAM_CICD/ETL/ANALYST` | D1 full hierarchy |
| (none) | `FINANCE_CICD/ETL/ANALYST` | D2 full hierarchy |
| (none) | `ENERGY_CICD/ETL/ANALYST` | D3 full hierarchy |
| (none) | `UPSTREAM_CICD/ETL/ANALYST` | D4 full hierarchy |
| (none) | `RETAIL_CICD/ETL/ANALYST` | D5 full hierarchy |
| (none) | `COMPLIANCE_ANALYST` | D6 read access |
| (none) | `AI_AGENT_ROLE` | D7 cross-domain read via listings |

### Warehouse Migration

| Current Warehouse | Target Warehouse(s) | Domain | Size |
|---|---|---|---|
| `ORLEN_DEV` (single, L) | `ORLEN_PLATFORM_WH` (M) | Central | SAP CDC, tasks |
| | `DOWNSTREAM_WH` (S) | D1 | UC1, UC2, UC10 dashboards |
| | `FINANCE_WH` (S) | D2 | UC3, UC4, UC5, UC13 dashboards |
| | `ENERGY_WH` (M) | D3 | UC7 real-time, UC12 |
| | `UPSTREAM_WH` (XS) | D4 | UC6 (quarterly, minimal) |
| | `RETAIL_WH` (S) | D5 | UC8, UC9 |
| | `AI_WH` (M) | D7 | Cortex Search, Agent queries |

### Tag Migration

| Current Tag | Target Tag | Scope Change |
|---|---|---|
| `UC_TAG` (UC0-UC13) | Keep + add `DOMAIN_TAG` | Add domain-level grouping |
| `COST_CENTER_TAG` (5 values) | Map to warehouse-based chargeback | Tags remain for metadata; cost = warehouse credits |
| (none) | `DATA_PRODUCT_TAG` | Track which listing a table belongs to |
| (none) | `PROVENANCE_TAG` (LIVE/SYNTHETIC/HYBRID) | Already in wiki; materialize as Snowflake tag |

---

## 10. Implementation Roadmap

### Phase 1: Foundation — Domain Model & RBAC Template

**Objective**: Establish organizational agreement on domains and deploy the RBAC infrastructure.

**Steps**:
1. Validate domain model (§2) with ORLEN Strategy 2035 stakeholders
2. Create JINJA template for reproducible database + role deployment (see Appendix)
3. Deploy `ADMIN_DB` with environment tags and delegated admin roles
4. Deploy RBAC hierarchy for all 7 domains (database roles, functional roles, warehouse roles)
5. Create domain warehouses with appropriate sizing and auto-suspend
6. Map existing users to domain functional roles

**Prerequisite**: Executive sponsorship from CDO + CFO + CTO

### Phase 2: Database Separation & Data Product Registration

**Objective**: Move data from monolithic `ORLEN_ENGLISH_DEMO.RFP` to domain databases.

**Steps**:
1. Create domain databases (`DOWNSTREAM_DB`, `FINANCE_DB`, etc.) with 3-schema pattern (RAW, CURATED, PRODUCTS)
2. Create `SOURCE_DB` and `INTEGRATION_DB` for central layers
3. Migrate tables per migration matrix (§9) — use `CREATE TABLE ... CLONE` for zero-downtime
4. Recreate Dynamic Tables with cross-database references (`SOURCE_DB.SAP_LANDING.SAP_VBRP`)
5. Update Streamlit apps to reference new database paths
6. Create `PRODUCTS` schema views as the stable contract layer
7. Add COMMENTs to all domain objects (bilingual PL+EN, following wiki convention)

**Risk**: Dynamic Tables cannot reference tables in other databases if those tables are in a different share. Validate cross-database DT references during migration.

### Phase 3: Internal Marketplace & Domain Profiles

**Objective**: Make data products discoverable via Internal Marketplace.

**Steps**:
1. Enable Organization Account features (if not already)
2. Create domain profiles (one per business segment) with contact info and description
3. Create shares for each data product (14 listings per catalog in §5)
4. Define custom data product attributes (domain, classification, cadence, provenance)
5. Create and publish org listings with appropriate targeting
6. Validate listing compliance via `VALIDATE_LISTING()` stored procedure
7. Set up listing YAML versioning in `ORLENRFP/listings/` Git directory

### Phase 4: Governance Policies & Quality Monitoring

**Objective**: Enforce data protection and quality standards across domains.

**Steps**:
1. Create tag-based masking policies for PII columns (`ORLEN_PII_MASK`)
2. Create row-access policies for entity-level filtering (RBUKRS in UC3)
3. Deploy Data Metric Functions (DMFs) per domain for freshness, completeness, row count
4. Create DQ metrics views per data product
5. Set up `WEEKLY_CALIBRATION_CHECK` equivalent for each domain (automated quality monitoring)
6. Configure Snowflake Notification Integration for quality alert delivery
7. Enable ACCESS_HISTORY monitoring for listing usage analytics

### Phase 5: Self-Service & Domain Enablement

**Objective**: Empower domain teams to own their data products independently.

**Steps**:
1. Create onboarding guide per domain: "How to publish a data product at ORLEN"
2. Run workshops per domain team (Downstream, Finance, Energy, etc.)
3. Set up domain Slack channels for data product communication
4. Enable Cortex Analyst on all domain semantic views
5. Train UC0 Agent (ORLEN_ANALYST) to query via Uniform Listing Locators
6. Implement listing usage dashboards (via `ORGANIZATION_USAGE.ACCESS_HISTORY`)
7. Establish quarterly domain review cadence with CDO office

---

## 11. Top 10 Challenges & Mitigations

Based on Matthias Nicola's "Data Mesh — Top 10 Challenges" and ORLEN-specific context:

### Challenge 1: Unclear Domain Ownership

**Problem**: Who owns data that spans multiple segments? FX rates (UC4) are generated by Finance but consumed by Downstream, Energy, and Retail.

**Mitigation at ORLEN**: Apply the **"producer owns it"** principle. UC4 FX rates are a Finance data product. The Finance domain publishes it; consumers use it via listing. If consumers need a transformed version (e.g., rolling average), they create a derived product in their own domain.

### Challenge 2: Cross-Domain Dependencies

**Problem**: UC5 Costs depends on UC4 FX rates for PLN conversion. If UC4 is late, UC5 is stale. In a federated model, this dependency crosses domain boundaries.

**Mitigation**: The central `INTEGRATION_DB.FX_RATES` layer provides a stable, SLA-backed FX reference. Both UC4 and UC5 consume from integration rather than depending on each other directly. The integration layer has its own freshness monitoring (NBP API task at 10:00 daily).

### Challenge 3: Governance Consistency vs Domain Autonomy

**Problem**: The CDO wants consistent data classification and masking across all domains. Domain teams want autonomy to define their own policies.

**Mitigation**: **Federated governance model** — central team defines policy *templates* (e.g., `ORLEN_PII_MASK`); domain teams *apply* them. Central team validates compliance via `VALIDATE_LISTING()` before publication. Domains can create additional domain-specific policies (e.g., Energy adds geolocation masking for wind farm coordinates).

### Challenge 4: Data Product Documentation Burden

**Problem**: Requiring COMMENTs on every column, DQ metrics views, semantic views, and listing metadata is a significant overhead for domain teams.

**Mitigation**: 
- Provide templates and automation (JINJA deployment script generates skeleton COMMENTs)
- Use `SYSTEM$CLASSIFY()` for automated PII tagging
- Start with the 3 highest-value data products per domain, then expand
- CDO office provides a "data product accelerator" team for the first 6 months

### Challenge 5: Cost Allocation and Chargeback

**Problem**: Currently all workloads run on `ORLEN_DEV` (single warehouse). No visibility into per-domain cost.

**Mitigation**: Per-domain warehouses with `COST_CENTER_TAG` enable chargeback via UC13 FinOps. The `METERING_DAILY_HISTORY` view, joined with `TAG_REFERENCES`, attributes credits to domains. Budget alerts per warehouse prevent runaway costs.

### Challenge 6: SAP Central Source vs Federated Products

**Problem**: SAP ECC/S4HANA is centrally managed, but domain teams need to define their own business logic on top of SAP data. Who owns the Dynamic Tables?

**Mitigation**: Three-layer ownership model:
- **Platform team** owns `SOURCE_DB.SAP_LANDING` (CDC extraction, schema contracts)
- **Platform team** owns `INTEGRATION_DB.MAPPING` (SAP mapping tables)
- **Domain teams** own their DTs (e.g., `FINANCE_DB.CURATED.UC3_REVENUE_DT`) — they define the business logic (IFRS 10+15 segment mapping, IC elimination)

### Challenge 7: AI Agent Cross-Domain Access

**Problem**: UC0 (ORLEN_ANALYST agent) needs to query all 13 use cases across 7 domains. In a federated model, this means the agent needs access to every listing.

**Mitigation**: Create a dedicated `AI_AGENT_ROLE` that is targeted by all domain listings. The agent queries via Uniform Listing Locators or via Cortex Analyst tools (semantic views). The agent has **read-only** access — no write permissions to any domain. This is the single legitimate cross-domain consumer.

### Challenge 8: NIS2 Compliance Spanning All Domains

**Problem**: NIS2 Article 21 requires cybersecurity governance across the entire organization. The CISO needs visibility into all domains' security posture.

**Mitigation**: UC11 reads directly from `SNOWFLAKE.ACCOUNT_USAGE` (platform-level, not domain-level). The Compliance domain (`COMPLIANCE_DB`) has a special role (`COMPLIANCE_AUDIT_ROLE`) that can read ACCESS_HISTORY, LOGIN_HISTORY, POLICY_REFERENCES across all domains. This is an explicit exception to the "access only via listings" rule — justified by regulatory mandate.

### Challenge 9: Cultural Shift from Centralized CDO

**Problem**: ORLEN has historically operated with a centralized CDO team ("holding management policies" per ORLEN Group Constitution). Domain teams may resist or lack capability to own their data.

**Mitigation**:
- Start with **2 pilot domains** (Finance + Energy — highest maturity, clearest ownership)
- Keep central CDO team as "platform team" + "data product accelerator" for first 12 months
- Gradually transfer ownership as domain teams build capability
- Measure success: time-to-data-product, consumer satisfaction, listing usage counts

### Challenge 10: Incremental Adoption vs Big-Bang Migration

**Problem**: Migrating 14 UCs, 40+ tables, 10 DTs, 15 Streamlit apps, and 10 semantic views simultaneously is high-risk.

**Mitigation**: **Incremental approach** (per Nicola's advice: "Start with the simple cases, then learn and iterate"):
1. **Month 1-2**: Deploy RBAC infrastructure + domain warehouses (no data movement)
2. **Month 3-4**: Migrate **Finance domain** (UC3-UC5, UC13) — highest documentation maturity
3. **Month 5-6**: Migrate **Energy domain** (UC7, UC12) — most live data feeds
4. **Month 7-8**: Migrate **Downstream domain** (UC1, UC2, UC10) — largest data volume
5. **Month 9-10**: Migrate remaining domains (Upstream, Retail, Compliance, AI)
6. **Month 11-12**: Decommission `ORLEN_ENGLISH_DEMO.RFP` monolith; full Internal Marketplace operation

---

## Appendix: Reference Architecture SQL

### A.1 JINJA Template for Domain Deployment

Adapted from Matthias Nicola's federated architecture template for ORLEN's domain model:

### A.2 Example: Deploy Finance Domain

This creates:
- `PROD_FINANCE_DB` with schemas `RAW`, `CURATED`, `PRODUCTS`, `POLICIES`
- Database roles: `PROD_FINANCE_DB_R/W/C`, `PROD_FINANCE_RAW_R/W/C`, etc.
- Functional roles: `PROD_FINANCE_CICD`, `PROD_FINANCE_ETL`, `PROD_FINANCE_ANALYST`
- Warehouse: `PROD_FINANCE_WH` (SMALL) with `PROD_FINANCE_WH_USG/OPR/ADM`

### A.3 Listing Usage Analytics

---

*Compiled: 2026-04-14. Authors: CDO Office & Data Platform Architecture.*
*Sources: Matthias Nicola — "Best Practices for Adopting the Snowflake Internal Marketplace" (Medium, Jan 2026); "Practical Implementation of Federated Architecture with Snowflake Features" (Medium); "Enterprise Data Sharing with Federated Governance" (Medium); "Data Mesh — Top 10 Challenges" (presentation); "The Organizational Side of Data Mesh v3" (presentation); Snowflake blog — "How Snowflake Powers Data Mesh Architecture with an Internal Marketplace" (Umesh Patel, Jan 2025); "Data Mesh Demo Recap" (Snowflake blog, May 2025); ORLEN RFP Hub Data Provenance Wiki; ORLEN Integrated Reports 2020-2022; ORLEN Q1/Q2 2025 Investor Presentations.*
