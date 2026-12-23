# DISCOM Regulatory Filing

*A DISCOM's Aggregate Revenue Requirement (ARR), true-up, FPPCA or compliance filing submitted to its SERC as a structured, signed object — the [ArrFiling v0.6](../../schemas/ArrFiling/v0.6/README.md) payload carried over [IES Data Exchange](../../what-ies-provides/discover.md).*

{% hint style="warning" %}
🚧 **Work in progress.** This section is still being finalised and may change before sign-off.
{% endhint %}

**[Implementation Guide →](../use-cases/discom-regulatory-filing/README.md)**

| Field | Value |
|---|---|
| Document | IES/DRF-PROFILE/0.6 |
| Applicability | All distribution licensees and SERCs |
| This version | Built on ArrFiling v0.6, a proposed additive revision of v0.5, over Beckn. Replaces PDF/Excel submission with a machine-verifiable JSON-LD object signed by the DISCOM's `did:web`. The same record can also carry the SERC's order on a filing. |

Whether anything described on this page is running is recorded only in [STATUS.md](../../STATUS.md).

---

## Decisions

*While Status is `Proposed`, this section lists what reviewers are being asked to agree. On merge it becomes a dated record and stays on the page permanently. It is never deleted.*

**Status of these decisions:** Proposed — under review

| # | Decision | Detail | State |
|---|---|---|---|
| A | Version | Publish the schema as ArrFiling `v0.6`, additive to `v0.5`: no v0.5 type, field or enum value is removed or renamed, no field becomes required, and every v0.5 payload that uses only v0.5 fields validates against v0.6. | Proposed |
| B | One record, several bases | One payload holds one petition or one order, or one part of it. A fiscal year may appear in several entries, told apart by `amountBasis`, `statedBy`, `orderReference` and period, so the DISCOM's claim and the SERC's figure sit side by side. The order on a petition is its own payload, linked by `relatedFilings`. | Proposed |
| C | Controlled vocabulary | Beside `category` and `subCategory`, a line may carry a `concept` id from `concepts.json`; non-money figures carry a unit from `units.json`. The printed heading stays in `head`. | Proposed |
| D | Checks ship with the schema | A semantic validator (`validation/validator.py`, codes ARR000 to ARR091) accompanies the schema, as MeterData's validator does. Its normative checks are part of conformance; its advisory checks are not. | Proposed |
| E | Scope | Distribution licensees only. Generation and transmission tariff filings are left to a separate profile. | Proposed |

---

## 1. Scope and Purpose

The stakeholders are the DISCOM and the SERC. Every DISCOM files an ARR petition each year — a detailed cost projection justifying the tariff it wants approved — plus true-ups, FPPCA reconciliations, MYT petitions and compliance returns through the year.

Today these arrive as **PDFs and Excel workbooks**; SERC staff manually re-key the numbers. No canonical machine-readable form means no cross-DISCOM comparison and no automated validation.

This document defines the **DISCOM Regulatory Filing** — a structured `ArrFiling` payload, signed by the DISCOM, delivered to the SERC over Beckn. The signed envelope is the non-repudiable record of submission. It does not change what is filed or when — it standardises the **shape on the wire** and the **trust path**.

## 2. What It Records / Covers

| Records | Detail | Source |
|---|---|---|
| Filing identity | `filingId`, `licensee`, `regulatoryCommission`, `filingType` (`MYT` / `ANNUAL` / `TRUE_UP` / `REVISED`), `controlPeriodStart/End`, `currency`, `unitScale` | ArrFiling v0.6 |
| Fiscal years | One or more `fiscalYears[]`, tagged `yearType` (`BASE_YEAR` / `CONTROL_PERIOD` / `HISTORICAL`) and `amountBasis` (`AUDITED` / `APPROVED` / `PROPOSED` / `TRUED_UP` and others, §8.2), with `statedBy` naming whose figure it is (`LICENSEE` / `COMMISSION`) | ArrFiling v0.6 |
| Line items | Per-year `lineItems[]` — `category` (`VARIABLE` / `FIXED` / `INCOME` / `SUB_TOTAL` / `ARR` / `ADJUSTMENT`), `subCategory`, `head`, `amount`, `formReference`, `componentOf`; v0.6 adds the categories `REVENUE` / `SUBSIDY` / `GAP` / `QUANTITY` / `SCHEDULE` and an optional `concept` | ArrFiling v0.6 |
| Detail below a line | `breakdown[]` by consumer class or by schedule row (power source, capital scheme, asset class, loan) | ArrFiling v0.6 |
| True-up and review | `deviation`, `comparedWith` and sharing of gains and losses; `reasoning[]` and `commissionReview`; `norms[]`; `directives[]` | ArrFiling v0.6 |
| Tariff schedule | `TARIFF_CHARGE` lines with `chargeType`, `timeBands`, `billingBasis`, `slabMethod` | ArrFiling v0.6 |
| Source | `supportingDocuments[]` (URL and hash), `sourceTables[]`, `sourceTable` and `sourcePage` on a line | ArrFiling v0.6 |

Supporting workbooks ride as separate signed datasets in the same exchange, linked by `filingId`; `supportingDocuments[]` can name each one with its URL and SHA-256 hash.

The filing does not carry metering data, which is exchanged under [Smart Meter Data Exchange](../../use-cases-overview/smart-meter-data-exchange.md), or tariff orders as machine-readable rules, which are the subject of [Policy as Code](tariff-intelligence.md).

## 3. How Each Item is Identified

| Subject | Identifier method | Example |
|---|---|---|
| DISCOM (filer) | `did:web` on owned domain | `did:web:ies.discom.example`; optional in the payload as `licenseeId` |
| SERC (recipient) | `did:web` on owned domain | `did:web:ies.serc.example`; optional in the payload as `regulatoryCommissionId` |
| Filing | `filingId` — DISCOM-minted, stable | `DISCOM-ARR-2026-27` |
| Line item | `lineItemId` — kebab-case, stable across years | `power-purchase-cost` |
| Meaning of a line across DISCOMs | `concept` — id from `concepts.json` | `o-and-m-expenses` |
| Consumer class, schedule row | `classId`, `rowId` — kebab-case, unique in the filing | `domestic`, `stn-a` |

Subscriber records resolve through the [IES DISCOMs](../../what-ies-provides/register.md#the-directory-dedi) and [Regulators reference registries](../../what-ies-provides/register.md#the-directory-dedi). Resubmissions reuse the same `filingId`; versioning lives on the Beckn envelope (see §11.10).

## 4. Definitions

- **[ARR](../../glossary.md#arr)** — Aggregate Revenue Requirement.
- **[True-up](../../glossary.md#true-up)** — reconciliation of actuals against SERC-approved amounts.
- **FPPCA** — Fuel and Power Purchase Cost Adjustment, a periodic pass-through reconciliation. Proposed addition to the glossary.
- **[MYT](../../glossary.md#myt)** — Multi-Year Tariff framework; **control period** — the fiscal-year span it covers.
- **Line item** — one costed row in the regulatory form.
- **Fiscal-year entry** — the figures of one fiscal year on one basis, stated by one party. Proposed addition to the glossary.
- **Concept** — a controlled meaning, listed in `concepts.json`, that differently named lines of different DISCOMs share. Proposed addition to the glossary.
- **Norm** — a value the regulation fixes (a growth factor, a working-capital period, a depreciation cap). Proposed addition to the glossary.

## 5. Basis of Standards

Fixed order of preference: **IS → CEA → IEC → IEEE** — none apply directly, as filings are SERC instruments. IES adds:

| Standard | Role here |
|---|---|
| **Electricity Act 2003, §61–62/64** | Statutory basis |
| **SERC tariff regulations** | Form and category source (`ArrFiling` is a superset with per-state mapping) |
| **Beckn Protocol v2** | The wire |
| **W3C VC / DID Core** | Issuer key and signature |
| **Electricity Act 2003, §65, §82–83** | State Government subsidy; State and Joint Commissions |
| **Forum of Regulators model MYT distribution tariff regulations** | Separate wheeling and retail supply businesses (`businessSegment`) |
| **ISO 8601, ISO 4217** | Dates and times; currency |
| **JSON Schema (Draft 2020-12), JSON-LD 1.1** | Structure and meaning of the fields |

## 6. Where Indian Standards Do Not Yet Exist

The JSON shape carrying a filing is an IES specification. SERCs' cost taxonomies vary; `ArrFiling`'s category enums are an IES superset with per-SERC mapping — the live area of work. v0.6 adds two controlled lists, `concepts.json` and `units.json`. Rupee units use the ISO 4217 code (`INR/kWh`, `INR/kVA/month`); a rate printed in paise is converted, and `printedUnit` keeps the form's own unit.

## 7. The Records

Three signed artefacts per submission: a **signed Beckn contract** (parties, scope, consent), a **signed `ArrFiling` payload** (inline, or signed URL with workbooks), and a **signed receipt**. Together: a non-repudiable audit trail. Not a holder-bound credential — if public-disclosure norms require it, the SERC republishes via its own BPP, same schema, settlement value `0`.

| Record | Schedule | Nature | Status |
|---|---|---|---|
| ArrFiling | I | Stays the same once filed; a revised filing or the SERC's order is a new record, linked by `relatedFilings` | Illustrative: the schema and validator run on the bundled examples (§11.5) |

## 8. Schedule I — Static Fields of the Filing

Schedule I is a field-and-status view over the real [ArrFiling v0.6](../../schemas/ArrFiling/v0.6/README.md#field-reference) schema. It lists the v0.5 fields and the main v0.6 additions. **Normative Path** is an actual JSON path and **Schema Requires** reflects the current schema. Standards and filing guidance are informative; they do not add fields to this WIP contract.

### 8.1 Filing Identity and Control Period

| **Normative Path** | **Type / Allowed Value** | **Schema Requires** | **Regulatory Basis** *(informative)* | **Filing Guidance** *(informative)* |
|---|---|---|---|---|
| `@context` | text | Optional | JSON-LD 1.1 | Use the ArrFiling v0.6 context when publishing JSON-LD |
| `objectType` | constant `ARR_FILING` | Required | ArrFiling v0.6 | Identifies the payload family |
| `id` | text | Optional | IES identifier | Unique version/object identifier where the transport does not supply one |
| `filingId` | text | Required | SERC filing reference | Stable filing reference used across submission artefacts |
| `filingDate` | date | Optional | SERC procedure | Date the filing is submitted |
| `filingType` | `MYT`, `ANNUAL`, `TRUE_UP`, `REVISED` | Optional | Electricity Act; SERC tariff regulations | Populate to distinguish the filing process |
| `licensee` | text | Required | Electricity Act licence | Full distribution-licensee name |
| `licenseeCode` / `stateProvince` | text / text | Optional | SERC register | Use the regulator-recognised code and state |
| `regulatoryCommission` | text | Required | Electricity Act; SERC register | Commission receiving the filing |
| `controlPeriodStart` / `controlPeriodEnd` | fiscal-year labels | Optional | MYT regulations | Populate for MYT/control-period submissions |
| `currency` | constant `INR` | Required | ISO 4217 | All monetary rows use this currency |
| `unitScale` | `CRORE`, `LAKH`, `ABSOLUTE` | Required | Indian regulatory filing convention | Applies to every `amount` in the filing, except lines of a table whose `sourceTables[]` entry states its own `unitScale` |
| `status` | `DRAFT`, `SUBMITTED`, `UNDER_REVIEW`, `APPROVED`, `REJECTED`, `NOT_DETERMINED` | Optional | SERC workflow | Do not infer approval from transport success |
| `formReference` | text | Optional | State-specific SERC form | Identifies the principal regulatory form |
| `notes[]` | array of text | Optional | SERC filing notes | Carry explanatory footnotes and order references |
| `licenseeId` / `regulatoryCommissionId` | `did:web` | Optional | W3C DID Core | IES identifiers of the two parties, where published |
| `filingComponents[]` | array of `ArrFilingComponent` | Optional | SERC tariff regulations | Populate when one petition carries several parts (true-up, review, ARR) |
| `regulations[]` | array of `ArrRegulation` | Optional | Electricity Act, §61 | Name every regulation the filing falls under, with `appliesToYears` |
| `relatedFilings[]` | `filingReference` and `relation` | Optional | SERC procedure | Link the petition and the order, and revisions; `filingReference` holds the `id` of the other payload |
| `supportingDocuments[]` | `documentType`, `title`, `url`, `sha256` | Optional | RFC 3986; FIPS 180-4 | Reference source documents and workbooks by address and hash |
| `fiscalYears[]` | non-empty array of `ArrFiscalYear` | Required | MYT / annual / true-up structure | Include every fiscal year in scope |

### 8.2 Fiscal-year Classification

| **Normative Path** | **Type / Allowed Value** | **Schema Requires** | **Filing Guidance** *(informative)* |
|---|---|---|---|
| `fiscalYears[].fiscalYear` | text label | Required | Use the SERC's fiscal-year label consistently |
| `fiscalYears[].yearType` | `BASE_YEAR`, `CONTROL_PERIOD`, `HISTORICAL`, `PREVIOUS_YEAR`, `CURRENT_YEAR`, `ENSUING_YEAR` | Optional | Distinguishes reference, projected/control-period and historical rows; annual filings use the last three |
| `fiscalYears[].amountBasis` | `AUDITED`, `APPROVED`, `PROPOSED`, `TRUED_UP`, `NOT_FILED`, `ESTIMATED`, `PROVISIONAL`, `NORMATIVE`, `ACTUAL`, `COUNTERFACTUAL` | Required | States what the year's amounts represent; do not infer it from filing status |
| `fiscalYears[].statedBy` | `LICENSEE`, `COMMISSION` | Optional | Says whose figures these are; expected on `TRUED_UP` entries |
| `fiscalYears[].comparedWith` | `ArrYearReference` | Optional | Names the entry a true-up deviation is measured against |
| `fiscalYears[].lineItems[]` | non-empty array of `ArrLineItem` | Required | Preserve stable `lineItemId` values across years for comparison |

### 8.3 ARR Line Items

| **Normative Path** | **Type / Allowed Value** | **Schema Requires** | **Regulatory Basis** *(informative)* | **Filing Guidance** *(informative)* |
|---|---|---|---|---|
| `lineItems[].lineItemId` | stable text identifier | Required | IES cross-year mapping | Use stable kebab-case identifiers across filings |
| `lineItems[].serialNumber` | integer or text | Optional | SERC form order | Preserve display order from the source form |
| `lineItems[].category` | `VARIABLE`, `FIXED`, `INCOME`, `SUB_TOTAL`, `ARR`, `ADJUSTMENT`, `REVENUE`, `SUBSIDY`, `GAP`, `QUANTITY`, `SCHEDULE` | Required | IES superset of SERC categories | Required analytical class |
| `lineItems[].subCategory` | governed enum | Optional | State-to-common taxonomy mapping | Use the nearest common category without discarding the original heading |
| `lineItems[].head` | text | Optional in v0.6 | Source SERC form | Preserve the filing's original row heading |
| `lineItems[].particulars` | text | Optional | Source SERC form | Add detail when the heading alone is ambiguous |
| `lineItems[].amount` | number or `null` | Required | `currency` + `unitScale` at root | `null` means present but not filed/not applicable; it is not zero. In v0.6 it is also used on `QUANTITY` rows and for an amount included in another row; `amountStatus` gives the reason |
| `lineItems[].formReference` | text | Optional | Supporting form/schedule | Points to the supporting sub-form, not a URL attachment field |
| `lineItems[].componentOf` | parent `lineItemId` | Optional | IES roll-up mapping | Links a component row to its subtotal |
| `lineItems[].formula` | human-readable expression | Optional | Filing computation | Use on subtotal/ARR rows, and in v0.6 on gap and schedule closing rows, to disclose the roll-up; consumers must not treat it as executable code. The semantic validator recomputes one written as `id + id - id` (ARR007) |
| `lineItems[].concept` | id from `concepts.json` | Optional | IES cross-DISCOM mapping | Use one wherever a listed concept has the same meaning |
| `lineItems[].quantity` | `{value, unit}` | Optional | Units of `units.json` | On `QUANTITY` rows, with `amount: null` |
| `lineItems[].effect` | `ADD`, `DEDUCT` | Optional | Source SERC form | `DEDUCT` for a deduction printed as a positive figure |
| `lineItems[].breakdown[]` | array of `ArrBreakdownEntry` | Optional | Electricity Act, §62(3) | By consumer class or schedule row; the line keeps the printed total |
| `lineItems[].commissionReview` | `ArrCommissionReview` | Optional | Electricity Act, §62, §64 | In an order: the SERC's treatment of the line and any amount disallowed |

### 8.4 Example and Validation

Worked examples are in [`schemas/ArrFiling/v0.6/examples/`](../../schemas/ArrFiling/v0.6/examples/README.md). From the repository root:

```bash
python scripts/validate_schema.py schemas/ArrFiling/v0.6/schema.json schemas/ArrFiling/v0.6/examples
python schemas/ArrFiling/v0.6/validation/validator.py schemas/ArrFiling/v0.6/examples
```

The first checks structure. The second checks references, roll-ups, units and true-up arithmetic, and exits 1 on any normative error; the checks are listed in [CHECKS.md](../../schemas/ArrFiling/v0.6/validation/CHECKS.md).

## 9. Schedule II

**Not applicable.** A regulatory filing is complete when it is filed. Every field in Schedule I — including the per-year amounts in `fiscalYears[]` — is fixed at submission and changes only through a revised or trued-up filing, which is a new record with its own `filingId`. Nothing in this use case keeps arriving after issuance, so there is no live half to map.

Year-tagged data is not live data: `fiscalYear` and `amountBasis` say which period an amount describes, not that the amount is still being measured.

Artefacts that travel alongside the filing, and their binding, are in [Annexure D](#annexure-d-related-artefacts-and-derived-views).

## 10. How It Fits Together

```
Today: DISCOM ── PDF/Excel ── email ── SERC ── re-key by hand ──► tariff analysis
With IES: DISCOM ── ArrFiling v0.6 (signed) ──► Beckn ──► SERC ── ingest directly ──► database / archive / analysis
```

The DISCOM is the **BPP**; the SERC is the **BAP** — the inverse of Smart Meter Data Exchange, but Beckn is symmetric and the same ONIX stack, identity and registry are reused. Only the `ArrFiling` payload is new per filing. A SERC ingesting from multiple DISCOMs sees one schema, not n bespoke spreadsheets.

The SERC's order can travel back as a second `ArrFiling` payload, linked to the petition by `relatedFilings` (`ANSWERS`), so the claim and the order can be compared line by line. The steps in between (scrutiny, data-gap queries, public notice, hearing) are not carried in this version (§11.9).

## 11. Points for Confirmation

1. **Cost-category superset** — `category`/`subCategory` enums are converging across SERCs; expect additions, not renames.
2. **Workbook attachments** — the convention (separate dataset vs. embedded) is being agreed.
3. **Cross-filing references** — aligning with the [Policy as Code](tariff-intelligence.md) `policyID` pattern. In v0.6, `relatedFilings` and `orderReference` link a filing to an order.
4. **Public-disclosure republication** — being formalised with the Forum of Regulators.
5. **What has been tested** — v0.6 was tested by mapping public petitions and orders of State Commissions into payloads; not every SERC's formats have been mapped, and the mapped figures were compared with their sources on samples only. No DISCOM or SERC has produced, sent or received a v0.6 payload. Some rows are not yet mapped: parts of tariff schedules, per-contract power purchase, pooled lines and some carrying-cost workings. Does not block A to E.
6. **Controlled lists** — who approves additions to `concepts.json` and `units.json`. A new concept needs no schema change; a new unit does, because the unit codes are a schema enum. Does not block C.
7. **Party identifiers** — whether a later version requires `licenseeId` and `regulatoryCommissionId`. Does not block.
8. **Size of the version** — v0.6 adds 196 fields and 19 types. Reviewers decide whether to accept it as one version or split it into profiles. Blocks A if reviewers prefer profiles.
9. **The proceeding between petition and order** — scrutiny, data-gap queries, admission, public notice, objections and hearing have no record in this version. Does not block.
10. **Revised filings** — whether a revised filing keeps its `filingId` and takes a new payload `id`, linked by `REVISES`. Does not block.
11. **JSON-LD context** — expansion of the examples fails, as in v0.5, because of how the shared generator `scripts/generate_schema.py` writes the context (a term named `@context`, and `@protected` terms redefined). Blocks a JSON-LD conformance claim, not A to E.

---

## Schemas Used in This Use Case

| Schema | Role |
|---|---|
| [ArrFiling v0.6](../../schemas/ArrFiling/v0.6/README.md) | The payload — identity, fiscal years, line items |
| DatasetItem (DDM) | The Beckn envelope (`accessMethod: INLINE` for the filing; `SIGNED_URL` for workbooks) |

## Value Unlock

**SERCs** — direct ingest replaces manual re-keying; comparable analysis becomes a single query; a non-repudiable submission record. **DISCOMs** — one canonical shape across every SERC; clean versioning for resubmissions. **Consumer-rep parties / researchers** — public-disclosure republication gives everyone the same machine-readable record.

---

## Annexure A — Standards Referenced

| Standard | Scope |
|---|---|
| Electricity Act 2003 (§61–62, 64) | Statutory basis for tariff petitions |
| SERC MYT / Annual Tariff Regulations (state-specific) | Form, cost categories, timetable |
| Beckn Protocol v2 | Discovery, contracting, signed audit |
| W3C VC Data Model 2.0; W3C DID Core | Issuer key; envelope signature |
| JSON-LD 1.1 | Wire format and semantic resolution |
| Electricity Act 2003 (§65, §82–83) | Subsidy; State and Joint Commissions |
| Forum of Regulators model MYT distribution tariff regulations | Wheeling and retail supply businesses |
| ISO 8601; ISO 4217 | Dates and times; currency |
| RFC 3986; FIPS 180-4 | Document address; SHA-256 hash |
| JSON Schema (Draft 2020-12) | Structure of the payload |

## Annexure B — Example Payloads

→ **[`schemas/ArrFiling/v0.6/examples/`](../../schemas/ArrFiling/v0.6/examples/README.md)**

## Annexure C — JSON Schema

Canonical: `https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/` — [`schema.json`](https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/schema.json) (Draft 2020-12), [`context.jsonld`](https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/context.jsonld), [`vocab.jsonld`](https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/vocab.jsonld).

## Annexure D — Related Artefacts and Derived Views

Artefacts bound to the filing, and views computed from it downstream. Except where the table says so, none is a field of ArrFiling v0.6.

| **Related Artefact / Relationship** | **Inside ArrFiling v0.6?** | **How it is Bound** | **Status / Treatment** |
|---|---|---|---|
| Structured filing | Yes | `filingId` plus the Schedule I fields | Authoritative machine-readable payload |
| Signed Beckn contract | No | Exchange transaction identifiers and parties | Transport/audit envelope; ArrFiling defines no VC wrapper or `proof` field |
| Signed exchange receipt | No | Beckn request/response transaction | Evidence that the SERC received the payload, not evidence of approval |
| Supporting workbook or dataset | By reference | `supportingDocuments[]` (URL, SHA-256); also linked by `filingId`; row-level `formReference` may name the source form | Separate signed dataset or signed URL; the file itself is not embedded |
| Prior-year filing / true-up source | By reference | `relatedFilings[]` (relation `FOLLOWS`); stable `lineItemId` values support comparison | The earlier filing stays its own record |
| Tariff order / Policy as Code record | No `policyID` field in ArrFiling v0.6 | `orderReference` names the order; a `policyID` may be cited in `notes[]` or exchange metadata | Reference is informative until a governed cross-schema field exists |
| Public-disclosure copy | Same ArrFiling payload | SERC republishes through its own channel/BPP | Publication does not turn the payload into a holder-bound credential |
