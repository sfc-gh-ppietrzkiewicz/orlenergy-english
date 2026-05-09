# Orlen Data Platform — Migration Architecture Wiki

**Document type:** Enterprise Architecture Reference  
**Purpose:** Pre-migration design considerations and strategic plan for federated data mesh on Snowflake  
**Status:** Draft — provisional until Discovery Phase register is complete  
**Audience:** Enterprise Architects, Data Platform Leads, BU Data Owners, Governance Council

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Discovery Phase — What We Must Learn First](#2-discovery-phase)
3. [Regulatory & Sovereignty Framework](#3-regulatory--sovereignty-framework)
4. [Data Zone Classification Model](#4-data-zone-classification-model)
5. [Snowflake Multi-Account Topology](#5-snowflake-multi-account-topology)
6. [Source Integration Patterns](#6-source-integration-patterns)
7. [Five-Layer Data Architecture](#7-five-layer-data-architecture)
8. [Federated Data Mesh Operating Model](#8-federated-data-mesh-operating-model)
9. [Governance Stack Design](#9-governance-stack-design)
10. [Multi-Cloud Network Architecture](#10-multi-cloud-network-architecture)
11. [Dev / UAT / Prod Environment Strategy](#11-dev--uat--prod-environment-strategy)
12. [Internal Data Marketplace Design](#12-internal-data-marketplace-design)
13. [Migration Phasing & Sequencing](#13-migration-phasing--sequencing)
14. [Risk Register](#14-risk-register)
15. [Glossary](#15-glossary)
16. [Decision Log](#16-decision-log)

---

## 1. Executive Summary

Orlen's data platform ambition is to build a federated data mesh on Snowflake, enabling self-service analytics, cross-subsidiary data sharing, and an internal data marketplace — while meeting the strictest regulatory and security requirements in the European energy sector.

The starting point is a heterogeneous landscape of legacy sources (Teradata, SAP on-prem, SAP BDC, Oracle Hyperion, and others yet to be identified) spread across a conglomerate with dozens of subsidiaries, operating across AWS, GCP, and Azure, under multiple regulatory jurisdictions.

**Core principle: Regulation is not a constraint bolted on later. It is the architecture.**

This document is a living pre-migration reference. Many architectural decisions documented here are provisional until the Discovery Phase (Section 2) produces its register of sources, regulatory obligations, and BU ownership maps.

---

## 2. Discovery Phase

> No target architecture can be finalized before Discovery is complete. Attempting to do so introduces compliance risk and rework.

### 2.1 Source Inventory Register

For every source system across every subsidiary:

| Field | Description |
|---|---|
| System name | Application or database name |
| Technology | Teradata / SAP ECC / SAP S4 / Oracle / etc. |
| Subsidiary | Legal entity that owns/operates it |
| Business Unit | BU responsible for the data |
| Data domains | Business entities it contains |
| Cloud eligibility | Full / Aggregated-only / On-prem-only / Clean-room-only |
| Regulatory flag | NIS2 / GDPR / Energy sector / None |
| Migration status | In-scope / Out-of-scope / TBD |
| SAP migration plan | Staying on-prem / Migrating to BDC / Unknown |

### 2.2 Regulatory Matrix

A matrix mapping each subsidiary and each dataset type to applicable regulatory obligations:

- Applicable regulation (NIS2, GDPR, Polish energy sector law, other national law)
- Data classification: Personal / Sensitive / Strategic / Commercial / Public
- Permitted processing locations: On-prem only / Private cloud / Any cloud
- Cross-border transfer restrictions: Yes / No / Conditions
- Aggregation requirement: None / Required / Minimum level defined

### 2.3 BU Ownership Map

For a data mesh to function, every dataset must have a named BU owner with accountability. Discovery must produce:

- BU owner per source system
- Named Data Product Owner candidate per domain
- Escalation path for contested ownership
- BU readiness assessment: awareness of data product accountability model

### 2.4 Network Topology Assessment

- Inter-subsidiary connectivity: what goes over what, what crosses borders
- Existing PrivateLink / Direct Connect / VPN coverage
- Bandwidth and latency between source systems and cloud landing zones
- Regulatory restrictions on data traversal (data that cannot leave a country or region)

### 2.5 Discovery Workshop Format

Recommended: structured workshop per subsidiary BU (2-3 hours each). Outputs feed directly into the registers above. Do not attempt to do this via questionnaire alone — BU owners rarely know the answers without facilitated discussion.

---

## 3. Regulatory & Sovereignty Framework

### 3.1 Applicable Regulatory Landscape

#### EU NIS2 Directive (2022/2555)
- Applies to critical infrastructure operators, including energy sector
- Obligations: incident reporting, supply chain security, access controls, encryption, business continuity, audit trails
- Impact on architecture: governs how data from critical operational systems can be processed and where

#### GDPR
- Applies to any personal data across all subsidiaries operating in EU
- Key obligations: purpose limitation, data minimisation, right to erasure, cross-border transfer restrictions
- Impact: masking policies, dev/UAT data handling, data retention, cross-subsidiary data sharing

#### Polish Energy Sector Regulation
- Certain operational data for strategic assets (refineries, fuel infrastructure, power assets) may be classified as critical to national energy security
- May prohibit cloud processing entirely for specific datasets
- Must be assessed per asset class — exceptions must be proven, not assumed

#### Subsidiary-Level Jurisdiction
- Subsidiaries in non-EU countries have different legal frameworks
- Cross-border data flows between EU and non-EU subsidiaries require legal basis (adequacy decision, SCCs, or BCRs)

---

## 4. Data Zone Classification Model

All datasets must be classified into one of four zones before any architecture decision is made.

### Zone A — On-Prem Only
- **Definition:** Data that cannot leave on-premises infrastructure due to regulation, contractual obligation, or strategic classification
- **Processing:** Federated query only, or aggregated summaries pushed periodically
- **Governance:** Highest tier — access log, purpose registration, no PII in any derived output without explicit legal basis

### Zone B — Private Cloud
- **Definition:** Cloud-eligible but requires dedicated infrastructure, no shared tenancy
- **Implementation:** Snowflake Business Critical, Tri-Secret Secure (customer-managed encryption keys), dedicated VPC, PrivateLink only
- **Governance:** Second-highest tier — full audit, masking mandatory, no sharing outside approved accounts

### Zone C — Standard Cloud
- **Definition:** Cloud-eligible with standard enterprise controls
- **Implementation:** Snowflake Business Critical minimum, PrivateLink, standard RBAC and masking policies
- **Governance:** Standard enterprise tier — tagging, classification, quality monitoring

### Zone D — Partner / Shared Data
- **Definition:** Data that must be shared across subsidiaries or with external partners without raw data exchange
- **Implementation:** Snowflake Data Clean Rooms, zero-copy shares via Internal Listings
- **Governance:** Per-agreement — clean room query constraints, no row-level exposure

---

## 5. Snowflake Multi-Account Topology

### 5.1 Design Principles

- Regulatory isolation takes precedence over operational convenience
- Environments (dev/UAT/prod) are **always separate accounts**, never schemas or databases
- Domain accounts reflect organizational ownership, not technical convenience
- The governance account is a hub — it syncs metadata, not data

### 5.2 Account Structure

### 5.3 Account Naming Convention

Pattern: `{org}-{domain}-{zone}-{env}`  
Example: `orlen-trading-zoneb-prod`, `orlen-upstream-zonec-dev`

### 5.4 Cross-Account Data Sharing

- Use Snowflake Internal Listings (declarative sharing) for all cross-account data product publishing
- Never replicate data across accounts unless sharing is insufficient
- Governance account has read access (via shares) to all domain lineage and policy objects — not to business data

---

## 6. Source Integration Patterns

### Pattern A — CDC for Cloud-Eligible Operational Sources

- **Applicable sources:** Teradata, Oracle, on-prem SQL databases (Zone C eligible)
- **Tools:** Qlik Replicate, Debezium, Striim, or Fivetran (assess per source)
- **Flow:** Source → CDC agent → Landing Account (raw) → Staged layer
- **Key rules:**
  - Land raw CDC events with source-fidelity intact
  - Do not apply business rules at ingestion
  - Partition by ingestion timestamp, not source timestamp
  - Maintain full CDC history in Landing zone

### Pattern B — Zero-Copy for SAP BDC

- **Applicable sources:** SAP systems migrating to SAP Business Data Cloud
- **Mechanism:** Native Snowflake-SAP BDC partnership — no physical data movement
- **Prerequisite:** SAP BDC migration must be complete for the relevant system
- **Key rules:**
  - No ETL pipeline required — query directly from SAP BDC
  - Monitor BDC migration timelines — delays push integrations to Pattern C temporarily
  - Agree schema and field mapping with SAP BDC team before consuming in Curated layer

### Pattern C — Aggregated Snapshots for Regulated On-Prem SAP

- **Applicable sources:** SAP systems staying on-prem (Zone A / Zone B)
- **Mechanism:** Pre-agreed aggregation logic executed on-prem; push summary tables to Snowflake
- **Key rules:**
  - Aggregation level must be legally sufficient to remove the regulatory obligation — **document the legal basis**
  - Aggregation logic and output schema are a contractual interface — changes require governance approval
  - Push via PrivateLink or dedicated secure channel — never over public internet
  - Maintain version history of aggregation logic changes for audit purposes

### Pattern D — Clean Rooms for Cross-Subsidiary Sensitive Data

- **Applicable scenarios:** Joint analytics where two subsidiaries need combined insights but data cannot be merged
- **Mechanism:** Snowflake Data Clean Rooms — query on intersection, no raw data exchange
- **Key rules:**
  - Define allowed query types upfront — a clean room is not a general-purpose join
  - Each party must independently classify their data before entering
  - Output validation: clean room results must be checked for re-identification risk before export

### Pattern E — Federated Query for Immovable Sources

- **Applicable sources:** Zone A systems where even aggregates are restricted
- **Mechanism:** Snowflake external tables on network-connected on-prem storage, or Iceberg integration
- **Key rules:**
  - Use sparingly — latency is high, network costs are significant
  - Suitable for low-frequency analytical queries only, not operational or real-time
  - Requires dedicated network path — no ad-hoc VPN
  - Query pushdown optimization critical for performance

---

## 7. Five-Layer Data Architecture

### Layer Design Principles

- Each layer has a clearly defined owner and accountability model
- No layer skips permitted (e.g., curated layer cannot be sourced directly from raw)
- Each layer has its own quality contract and monitoring
- Data products are published from the Presentation layer only

### Layer Definitions

| Layer | Owner | Purpose |
|---|---|---|
| **Raw / Landing** | Platform | Source fidelity preservation. Exact copy of what arrived. No business rules. |
| **Staged** | Platform + Domain | Technical normalization. Deduplication. Schema standardization. Technical quality checks. |
| **Curated** | Domain | Business rules applied. Golden records constructed. Data product contracts defined here. |
| **Refined** | Domain + Governance | Cross-domain joins. Ontology-aligned entities. Requires Business Ontology Working Group output. |
| **Presentation** | Domain | Consumption-ready data products. Versioned. SLA-bound. Published to Internal Marketplace. |

### Cross-Cutting Concerns

- **Lineage:** Every transformation step must emit OpenLineage events. Aggregated in Governance Account.
- **Tagging:** All objects tagged at landing. Tags propagate downstream. Policy enforcement automatic.
- **Quality scoring:** Every published product has a live quality score visible in the marketplace.

> **Critical note:** The transition from Curated to Refined requires a Business Ontology Working Group agreement across domains before data can be joined meaningfully. Without this, the "12 definitions of a customer" problem emerges. This working group must exist and produce output before the Refined layer is built.

---

## 8. Federated Data Mesh Operating Model

### 8.1 Four Pillars

#### Domain Ownership
The hardest cultural shift. BUs must accept accountability as data product owners — including SLA ownership, quality ownership, and deprecation decisions.

- Named Data Product Owner per domain (senior BU role, not IT role)
- DPO accountable to consumers — not to IT
- Domain team must have sufficient size for ongoing product maintenance

#### Data as a Product
Every published dataset is treated as a software product:
- Schema contract (versioned, backwards-compatible changes only)
- SLA (freshness, availability, quality score)
- Deprecation policy (minimum 90-day notice to consumers)
- Changelog
- Certified vs experimental status

#### Self-Serve Data Infrastructure
- Platform team provides: account infrastructure, pipeline templates, governance tooling, onboarding playbooks
- Domain teams operate: their pipelines, product schemas, quality rules
- Key metric: % of new data products delivered without platform team involvement

#### Federated Computational Governance
- **Policy is defined centrally** (what), **enforced at the platform layer** (how), **audited by governance**
- Masking policies, row access policies, tagging taxonomy — consistent across all accounts
- Collibra holds the policy definition; Snowflake enforces it

### 8.2 Organisational Prerequisites

Before technical implementation:
- Data Governance Council (cross-BU, meets monthly minimum)
- Business Ontology Working Group (cross-BU, responsible for shared entity definitions)
- Platform team (dedicated, not shared with IT helpdesk)
- Data Product Owners identified and mandated per domain

---

## 9. Governance Stack Design

### 9.1 Tool Selection

**Recommended: Collibra**

Rationale:
- Strongest workflow engine for data access request management
- Policy management with legal basis tracking (critical for GDPR)
- Native Snowflake integration via certified connector
- Regulatory compliance templates (GDPR, NIS2 alignment)
- Business glossary with stewardship workflow

**Alternative: IBM Knowledge Catalog** — preferable if heavy IBM stack investment exists.

> The tool matters less than the governance operating model. Neither delivers value without an enforcing council and mandatory policy registration.

### 9.2 Governance Stack Components

| Capability | Tool | Integration Point |
|---|---|---|
| Business glossary | Collibra | Linked to Snowflake object tags |
| Ontology management | Collibra | Business Ontology Working Group input |
| Data lineage (technical) | Snowflake native + OpenLineage | Aggregated in Governance Account |
| Data lineage (business) | Collibra | Linked to technical lineage |
| Data classification | Snowflake auto-classification | Tags synced to Collibra |
| Policy definition | Collibra | Policies synced to Snowflake masking/row access |
| Policy enforcement | Snowflake | Tag-driven automatic application |
| Access request workflow | Collibra | Auto-provisioning via Snowflake API |
| Data quality monitoring | Snowflake DMFs | Quality score in Collibra and Marketplace |
| Audit trail | Snowflake ACCESS_HISTORY | Exported to Governance Account |
| Cross-cloud metadata | OpenMetadata / DataHub | Aggregates Snowflake + other platform metadata |

### 9.3 Tag-Based Policy Propagation Pattern

This is the core governance scaling mechanism:

**No manual policy application. No per-column ticket. Scales to thousands of columns.**

---

## 10. Multi-Cloud Network Architecture

### 10.1 Principles

- **Private connectivity first** — no data over public internet
- **Intra-region preference** — land data in same cloud region as source before cross-region movement
- **Network policy enforcement** at Snowflake account level (IP allowlisting per account)
- Regulated zone accounts accessible only from defined source IPs — no exceptions

### 10.2 Connectivity by Cloud

| Cloud | Private Connectivity | Notes |
|---|---|---|
| AWS | PrivateLink | One endpoint per Snowflake account |
| GCP | Private Service Connect | One endpoint per Snowflake account |
| Azure | Private Link | One endpoint per Snowflake account |
| On-prem to cloud | Direct Connect / ExpressRoute / Cloud Interconnect | Dedicated circuits required for Zone A/B sources |

### 10.3 Cross-Cloud Data Portability

- Snowflake Iceberg tables on shared object storage (S3 / GCS / ADLS) as neutral format
- Cross-cloud auto-fulfillment via Snowflake Internal Marketplace (where region pairs are supported)
- Fallback: Iceberg snapshot export → cross-cloud object storage replication → Iceberg load
- **Design mandate:** every data product in the marketplace must be deliverable in Iceberg format

### 10.4 Network Policy Per Account Type

| Account Type | Network Policy |
|---|---|
| Zone A Interface | On-prem source IPs only |
| Zone B Dedicated | On-prem + dedicated VPC CIDR only |
| Zone C Domain | Corporate network CIDR + approved cloud VPCs |
| Governance | Internal platform team IPs only |
| Marketplace | Broad internal corporate network |

---

## 11. Dev / UAT / Prod Environment Strategy

### 11.1 Environment Isolation Rules

- **Prod vs non-prod: always separate Snowflake accounts** — this is a regulatory boundary
- No PII or raw operational data in dev or UAT — GDPR baseline and security requirement
- Synthetic data generation required for dev/UAT environments containing personal data entities
- Zone A and Zone B data: dev/UAT may only use masked or synthetic data derived from prod

### 11.2 Promotion Model

Data product schema changes follow a software release model:

### 11.3 Infrastructure as Code

- Schema objects: Snowflake DCM (Database Change Management) — manifest-driven, version-controlled
- Account infrastructure: Terraform or Snowflake CLI — GitOps workflow
- Pipeline code: domain team Git repository, environment-specific configuration via secrets management
- Policy objects: Collibra-controlled, deployed via governance sync — not manually

### 11.4 Secrets and Credentials

- No credentials in code — secrets management via Snowflake Secret objects or external vault
- Service account per domain, per environment — no shared credentials across domains
- Rotation policy: 90 days (standard), 30 days (Zone B), immutable (Zone A)

---

## 12. Internal Data Marketplace Design

### 12.1 Architecture Overview

The Internal Data Marketplace is the consumption interface for the entire platform. It is built on top of Snowflake Internal Listings, augmented with governance and discovery tooling.

### 12.2 Product Catalog Requirements

Every listed data product must provide:
- Name, version, owner (BU and Data Product Owner contact)
- Description in business language
- Schema documentation (field definitions linked to Collibra business glossary)
- SLA: freshness guarantee, availability target
- Quality score: live DMF result (completeness, validity, freshness)
- Regulatory classification and handling notes
- Sample queries (certified)
- Deprecation status and timeline

### 12.3 Access Model

### 12.4 Product Tiers

| Tier | Definition | Governance |
|---|---|---|
| **Certified** | Governance Council approved. SLA-bound. Versioned. | Full |
| **Provisional** | Domain-published, not yet certified. Self-certified quality. | Domain |
| **Experimental** | In development. No SLA. May break. | Data Product Owner |
| **Deprecated** | Announced for removal. Successor product listed. | Platform |

### 12.5 Cross-Platform Discoverability

- Collibra as primary discovery interface for business users
- Snowflake Marketplace UI for technical consumers
- OpenMetadata / DataHub for platform-level metadata aggregation across all clouds
- REST API for programmatic discovery integration with external BI tools

---

## 13. Migration Phasing & Sequencing

### Phase 0 — Discovery (Prerequisite to all phases)

**Deliverables:**
- Source Classification Register (all subsidiaries)
- Regulatory Matrix
- BU Ownership Map
- Network Topology Assessment
- Quick Wins List (cloud-eligible, high-value, willing BU owner)
- Pilot Domain Selection

**Success criteria:** No source system or dataset proceeds to architecture design without appearing in the register.

---

### Phase 1 — Foundation

**Deliverables:**
- Snowflake account fleet provisioned (all zones, all environments)
- Private network connectivity established (PrivateLink / Direct Connect per cloud)
- Governance account live — Collibra connected, tag taxonomy defined
- Platform operating model documented — team roles, onboarding playbook
- Dev/UAT/Prod promotion process tooled (DCM, GitOps pipelines)
- Data Product Owner role defined and first owners named

**Success criteria:** A domain team can be handed a runbook and onboard a data product without platform team involvement beyond initial support.

---

### Phase 2 — Pilot Domain

**Deliverables:**
- One domain fully implemented end-to-end (landing → presentation → marketplace)
- Governance patterns validated (tagging, masking, access workflow)
- Lineage end-to-end visible in Governance Account
- Quality monitoring live for all domain products
- Reference implementation documented for reuse

**Success criteria:** Pilot domain data products live in marketplace with certified status, consumed by at least two downstream teams.

---

### Phase 3 — Regulated Integrations

**Deliverables:**
- SAP BDC zero-copy integrations live (for SAP systems that have completed BDC migration)
- Aggregated snapshot pipelines live for Zone A SAP systems
- At least one clean room use case operational
- Federated query capability available for Zone A immovable sources

**Success criteria:** Every integration pattern is in production use at least once.

---

### Phase 4 — Domain Rollout

**Deliverables:**
- All domains onboarded using Phase 2 reference patterns
- Platform team in enabling role (not delivery role)
- Domain teams operating independently

**Success criteria:** 80% of new data products delivered without platform team involvement.

---

### Phase 5 — Marketplace & Self-Service

**Deliverables:**
- Internal marketplace open to all consumers
- Self-service access request workflow operational
- Governance maturity review complete
- Ontology coverage assessment — all published products linked to business glossary
- Cross-cloud discoverability live

**Success criteria:** Consumer can discover, request, and access a certified data product within one business day without human intervention.

---

## 14. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| BUs refuse data product ownership | High | Critical | Executive mandate before program launch |
| Regulatory assessment reveals undiscoverable data | Medium | Critical | Phase 0 completed before any architecture decision is final |
| SAP BDC migration timelines slip | High | High | Pattern C (aggregated snapshots) as mandatory fallback for all SAP sources |
| Ontology working group produces no output | High | High | Limit Refined layer to pilot domain only until ontology exists |
| Governance tool deployed without enforcement | Medium | High | Collibra policy application is contractual requirement, not optional |
| PII in lower environments | Medium | Critical | Synthetic data generation tooled before any domain onboarding |
| Network assessment reveals blocked data flows | Medium | High | Phase 0 network topology before any integration design |
| Platform team becomes delivery bottleneck | Medium | High | Self-serve infrastructure investment, domain team training |
| Cross-cloud auto-fulfillment gaps | Low | Medium | Iceberg fallback pattern mandated for all published products |
| Key-person dependency on platform team | Medium | Medium | Documentation standards, pair-working, knowledge transfer plan |

---

## 15. Glossary

**BDC (SAP Business Data Cloud):** SAP's cloud data platform, offering native Snowflake integration via zero-copy sharing.

**CDC (Change Data Capture):** A pattern for capturing incremental data changes from a source system rather than full table snapshots.

**Clean Room:** A secure computation environment where multiple parties can run analytics on combined data without either party seeing the other's raw data.

**Curated Layer:** The domain-owned layer where business rules are applied and golden records are constructed.

**Data Mesh:** An organisational and architectural approach where domain teams own and publish data products, with federated governance and self-serve platform infrastructure.

**Data Product Owner (DPO):** A business-side role in a BU accountable for a data product's quality, SLA, schema evolution, and consumer relationships. Distinct from the GDPR Data Protection Officer.

**DCM (Database Change Management):** Snowflake's infrastructure-as-code framework for managing schema objects via versioned manifest files.

**DMF (Data Metric Function):** Snowflake's native data quality monitoring capability, enabling automated quality scoring on tables.

**Federated Governance:** A governance model where policies are defined centrally and enforced at the platform layer, but domain teams retain autonomy over their data products within those constraints.

**Iceberg (Apache Iceberg):** An open table format for large analytical datasets, enabling cross-cloud and cross-engine interoperability.

**Internal Data Marketplace:** The consumption interface through which data consumers discover, request, and access certified data products.

**NIS2:** EU Directive 2022/2555 on measures for a high common level of cybersecurity across the Union.

**Ontology:** A formal, shared representation of business entities and their relationships, used to ensure consistent meaning across domains.

**OpenLineage:** An open standard for data lineage metadata, enabling interoperable lineage across different tools and platforms.

**Presentation Layer:** The consumption-ready layer of data products, published to the Internal Data Marketplace.

**Refined Layer:** The cross-domain layer where ontology-aligned entities are constructed from multiple domain curated layers.

**PrivateLink:** Cloud provider technology for private connectivity between services without traversing public internet.

**Staged Layer:** The technical normalization layer — deduplication, schema standardization, format validation.

**Tri-Secret Secure:** Snowflake's encryption model where keys are held jointly by Snowflake, the customer, and a cloud HSM — no single party can decrypt data alone.

**Zero-Copy Sharing:** Sharing data between Snowflake accounts without physically copying data — consumers query the provider's storage directly via metadata.

---

## 16. Decision Log

| Date | Decision | Rationale | Owner | Status |
|---|---|---|---|---|
| TBD | Collibra as governance tool | Policy-centric workflow engine best fit for regulated environment | Governance Council | Proposed |
| TBD | Separate accounts for prod vs non-prod | Regulatory isolation boundary requirement | Platform Architect | Proposed |
| TBD | Iceberg as cross-cloud portability format | Vendor-neutral, open standard | Platform Architect | Proposed |
| TBD | Tag-based policy propagation as standard | Manual policy application does not scale | Governance Council | Proposed |
| TBD | Pilot domain selection | TBD after Discovery Phase | Program Sponsor | Pending Discovery |
| TBD | Pattern C as SAP BDC fallback | SAP BDC timelines uncertain | Platform Architect | Proposed |

---

*This document is maintained by the Enterprise Architecture team. Updates require review by the Data Governance Council. All decisions marked "Proposed" are provisional pending Discovery Phase completion.*
