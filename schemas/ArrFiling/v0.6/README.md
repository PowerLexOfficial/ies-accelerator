> **Files** — [attributes.yaml](https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/attributes.yaml) · [schema.json](https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/schema.json) · [context.jsonld](https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/context.jsonld) · [vocab.jsonld](https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/vocab.jsonld) · [examples/](https://github.com/India-Energy-Stack/ies-accelerator/tree/main/schemas/ArrFiling/v0.6/examples)

# Aggregate Revenue Requirement (ARR) Filing Schema (v0.6)

This directory contains the **Aggregate Revenue Requirement (ARR) Filing** (v0.6) schema definitions and semantic models for utility regulatory data exchange. It is designed to standardize the structure of ARR filings made by distribution licensees (DISCOMs) to State Electricity Regulatory Commissions (SERCs) in India.

## What v0.6 adds to v0.5

v0.6 is a superset of v0.5: every v0.5 filing that uses only v0.5 fields is a valid v0.6 filing, and all additions are optional.
They come from mapping published petitions and tariff orders of State Commissions into payloads. Not every
Commission's formats have been mapped, and no licensee or Commission has used v0.6 yet.

| Need seen in real filings | v0.6 addition |
|---|---|
| One table shows the licensee's claim and the commission's figure for the same year | `statedBy` on the fiscal year; a year may repeat when `amountBasis`, `statedBy`, `orderReference` or the period differs |
| One petition combines true-up, annual review and ARR for different years | `filingComponents` |
| Estimates of the running year, unaudited actuals, normative figures | `amountBasis`: `ESTIMATED`, `PROVISIONAL`, `NORMATIVE`, `ACTUAL`; `yearType`: `PREVIOUS_YEAR`, `CURRENT_YEAR`, `ENSUING_YEAR` |
| Revenue, subsidy and revenue gap printed below the ARR | `category`: `REVENUE`, `SUBSIDY`, `GAP`; `signConvention` says whether a positive gap amount is a deficit or a surplus, because forms print both |
| Energy sales, losses and rates in the same table | `category: QUANTITY` with `quantity {value, unit}` |
| One measure spelt many ways (`Rs/Unit`, `paise/unit`, `Nos.`), and no rule for which rows are a percentage | `quantity.unit` from the controlled list in [`units.json`](./units.json), each unit with a dimension the row's sub-category and concept must match; `printedUnit` keeps the form's spelling; percentages in percentage points |
| "Less:" rows printed as positive amounts | `effect: DEDUCT` |
| A dash, a blank, "included in O&M" | `amountStatus`: `NOT_FILED`, `NOT_APPLICABLE`, `INCLUDED_ELSEWHERE`, with `includedIn` naming the row |
| A half-year column; ten months after a licence transfer | `periodStart`, `periodEnd` on the fiscal year |
| Serial numbers such as `4.a` or `A` | `serialNumber` may be text |
| The same cost head under different names in each state | `concept`, from the controlled list in [`concepts.json`](./concepts.json) |
| Wires and retail supply filed separately; one licensee with several areas; state totals | `businessSegment`, `licenceArea`, `consolidatedLicensees` |
| Which case, regulations and order a filing belongs to | `caseNumbers`, `regulations` (each with the years it governs), `orderReference`, `orderDate`, `supportingDocuments` |
| One year's figures come from several tables of the document | `sourceTables` on the filing, `sourceTable` on each line, `tableColumns` for each table's heading and precision |
| Several payloads belong to one proceeding (wires and retail, licensees of a joint order, petition and order) | `relatedFilings` |
| The document contradicts itself (a total that does not follow from its rows) | `discrepancy` on the line; the amount stays as printed |
| Printed precision and column headings | `decimals`, `columnLabel`, `sourcePage` |
| Tax, bad debts, capitalisation, carrying cost and similar heads that had only `OTHER` | 37 more `subCategory` values (12 in v0.5, 49 in v0.6) |
| A true-up splits each head's deviation from the approved figure into gain or loss on controllable and uncontrollable factors, then shares it (one third to consumers, the rest kept) | `deviation {amount, controllableGainLoss, uncontrollableGainLoss, reason}` on the line and `comparedWith` on the year; `controllability`, `shareFraction`, `sharedWith`, `regulationClause`; `subCategory: GAIN_LOSS_SHARING` |
| Sales, consumers, load, revenue, billing rate and cost of supply printed per consumer class and supply voltage | `consumerClasses` on the filing (a tree of classes, voltage levels and groups, with codes and the other names printed for each); `breakdown` and `aggregation` on the line, which keeps the total |

The semantic validator in [`validation/`](./validation) checks roll-ups (including `GAP` rows and `DEDUCT` rows),
concepts, quantity rows, `amountStatus`, true-up deviations and breakdowns by consumer class.

---

## Overview

The `ArrFiling` schema unifies diverse state-level regulatory filing formats by structuring them into three relational classes:

1. **`ArrFiling` (Root)** — Describes global metadata about a filing, including filing ID, licensee/DISCOM details, receiving regulatory commission, control period, currency, and unit scale.
2. **`ArrFiscalYear`** — Connects a specific fiscal year to its baseline/control-period classification and amount basis (e.g., Audited actuals, SERC-Approved values, or proposed projections).
3. **`ArrLineItem`** — Represents a single cost, revenue, subtotal, or true-up adjustment line item matching the regulatory sub-forms (e.g. Power Purchase Cost, O&M Expenses, Net ARR).

---

## Directory Structure and Files

| File | Description |
|------|-------------|
| [`attributes.yaml`](./attributes.yaml) | Canonical OpenAPI 3.1.0 schema source of truth, describing all attributes, models, and types. |
| [`schema.json`](./schema.json) | Compiled Draft 2020-12 JSON Schema for standard validation of data payloads. |
| [`context.jsonld`](./context.jsonld) | Compiled JSON-LD context mapping ARR attributes to semantic terms under the `ies:` prefix. |
| [`vocab.jsonld`](./vocab.jsonld) | Compiled JSON-LD vocabulary ontology graph defining classes and properties. |
| [`examples/`](./examples) | JSON-LD absolute-linked regulatory example files. |

---

## Schema Generation and Compilation

The JSON Schema and JSON-LD context/vocabulary are compiled automatically from the core `attributes.yaml` using our generic Python build script.

### To Compile Schemas
To recompile schemas following modifications in `attributes.yaml`, run the following command from the repository root:

```bash
python scripts/generate_schema.py schemas/ArrFiling/v0.6
```

---

## Payload Verification & Validation

Example JSON files are validated for structural compliance against `schema.json` using our dedicated validation script.

### To Validate Example Payloads
Run the following command from the repository root:

```bash
python scripts/validate_schema.py schemas/ArrFiling/v0.6/schema.json schemas/ArrFiling/v0.6/examples
```

### To Run the Semantic Checks
The roll-ups, units, schedules, tariff charges and directives are checked by a second script (codes ARR000 to ARR091; an error exits 1, a warning does not):

```bash
python schemas/ArrFiling/v0.6/validation/validator.py <payload.json | folder>
```

It refuses NaN, repeated keys and empty input, and reports a payload it cannot check as ARR000 instead of failing. All four examples pass with no error. In `arr_filings.json`, copied from v0.5, 25 totals that did not equal their own formulas were recomputed; the [migration note](./MIGRATION_FROM_V0.5.md#the-example-file) lists them.

---

## JSON-LD Integration

All example payloads in the `examples/` directory have been augmented to support standard Linked Data semantic resolution:
1. **`@context`** — Points to the canonical absolute URL `https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/context.jsonld` to resolve terms.
2. **`@type`** — Indicates the profile class shape (e.g., `ArrFiling`), aligning the regulatory datasets to the broader India Energy Stack ecosystem.


---

<!-- FIELD-TABLE:START — auto-generated by scripts/generate_field_tables.py from schema.json; do not edit by hand -->
## Field reference

_Auto-generated from `schema.json`. A field name in **bold** with a trailing **\*** is required; all others are optional. **Type** shows units for QuantitativeValue models. Where a field is derived from a standard, its description begins with **Based on** and the standard reference (from the field's `x-standard` annotation). One table per object._

### ArrFiling

| Field | Type | Description |
|----|-------|-----------------|
| **`objectType`** \* | `ARR_FILING` | Fixed type name of the object; always ARR_FILING. |
| `id` | text | Unique identifier for this filing. |
| **`filingId`** \* | text | Regulatory filing reference number. |
| `filingDate` | date | **Based on** ISO 8601. Date the filing was submitted to the Commission (ISO 8601 date). Left out when the document gives only a month; the month then goes in `filingMonth`. |
| `filingMonth` | text | **Based on** ISO 8601 (calendar month, YYYY-MM). Month the filing was submitted, for a filing the document dates by month only ("November 2025"). When `filingDate` is also given, it falls in this month. |
| `filingDueDate` | date | **Based on** ISO 8601. Date by which the regulation or the Commission required this filing to be made. With filingDate it shows whether the filing was late. |
| `filingType` | `MYT` / `ANNUAL` / `TRUE_UP` / `REVISED` | **Based on** Electricity Act 2003, s.62 and s.64; the Commission's MYT or tariff regulations. MYT - Multi-Year Tariff control period filing (multiple years, mix of actual/proposed) ANNUAL - single year or historical year-by-year approved data TRUE_UP - reconciliation of actuals vs previously approved amounts REVISED - amended filing with corrections Most petitions combine several of these in one case; list the parts in `filingComponents` and set filingType to the part the tariff is determined from. |
| `filingComponents` | list of ArrFilingComponent | Parts of the petition or order when one case carries more than one (true-up, performance review, ARR, MYT), each with the fiscal years it covers. |
| `businessSegment` | `COMBINED` / `WIRES` / `RETAIL_SUPPLY` / `GENERATION` / `TRANSMISSION` | **Based on** Electricity Act 2003, s.42 and s.62(1); Forum of Regulators model MYT distribution tariff regulations (editions of 2011, 2023 and 2025) (separate wheeling and retail supply). Business of the licensee that this revenue requirement is for. COMBINED - the whole distribution business (wires and retail supply together) WIRES - distribution wires (wheeling) business only RETAIL_SUPPLY - retail supply business only GENERATION - own generation of an integrated utility, filed with the distribution ARR TRANSMISSION - own transmission of an integrated utility, filed with the distribution ARR |
| `licenseeType` | `COMPANY` / `DEPARTMENT` / `BOARD` / `CORPORATION` / `LOCAL_BODY` | What kind of body the licensee is: a company, a government department (Goa, Puducherry, the north-eastern departments), a state electricity board, a statutory corporation, or a local body or deemed licensee (a municipal council). |
| `accountsBasis` | `AUDITED_STATUTORY` / `DEPARTMENTAL` / `ASSESSED` / `LOCAL_BODY_ACCOUNTS` | What the 'actual' figures come from: AUDITED_STATUTORY - audited accounts of a company; DEPARTMENTAL - the accounts or budget of a department, which has no separate licensee accounts; ASSESSED - worked by the licensee for the petition without accounts behind them; LOCAL_BODY_ACCOUNTS - the audited statements of an undertaking of a municipal or other local body, which has no company accounts of its own. |
| `commissionCovers` | list of text | States and union territories a joint commission serves, when regulatoryCommission is one (JERC for Goa and the Union Territories, JERC for Manipur and Mizoram). |
| `successorOf` | list of text | Licensees whose business, assets or regulatory assets this licensee took over in a restructuring, by name. |
| `licenceArea` | text | Licence or supply area the filing covers, when one licensee files separately per area. |
| `consolidatedLicensees` | list of text | Licensees whose figures this table totals, when the filing is a consolidated table of several licensees. Absent for a single licensee. |
| `caseNumbers` | list of text | Petition or case numbers the Commission assigned to this filing. |
| `regulations` | list of ArrRegulation | **Based on** Electricity Act 2003, s.61 and s.181(2)(zd). Tariff regulations the filing is made under. One petition often falls under two (the true-up year under the earlier regulations, the ARR year under the new ones). |
| `norms` | list of ArrNorm | Norms the regulations fix and the filing works from (escalation and growth factors, repair and maintenance norm, working-capital months and days, spares, reference rate and spread, depreciation cap, debt-equity ratio, return rate), each with its value, unit and clause, so a reviewer can read what was applied without the working. |
| `orderReference` | text | **Based on** Electricity Act 2003, s.64(3). Tariff order that decided this filing, or the earlier order it answers, with number and date. |
| `orderDate` | date | **Based on** ISO 8601. Date of the Commission's order on this filing. |
| `supportingDocuments` | list of ArrSupportingDocument | Documents the filing is built from or published with (audited accounts, earlier order, business plan, workbook). |
| `sourceTables` | list of ArrSourceTable | Tables or forms of the source document that the line items are taken from or that a discrepancy cites. A fiscal-year entry often brings several together (the ARR table, the revenue table, the gap table); each line names its table in `sourceTable`. |
| `relatedFilings` | list of ArrRelatedFiling | Other ArrFiling payloads of the same proceeding, such as the wires and retail supply parts of a combined filing, the licensees of a consolidated order, or the petition an order answers. |
| `consumerClasses` | list of ArrConsumerClass | Consumer classes, supply voltage levels and their groups that line items are broken down by (see `breakdown`), as a tree in the order the document nests them: "LT Category" > "Domestic" > "Kutir Jyoti", or "HT" > "Industrial" > "33 kV". One entry per class, however many tables print it; the names printed in other tables go in `aliases`. |
| `scheduleRows` | list of ArrScheduleRow | Rows of the schedules that stand below line items: generating stations and other power sources, capital schemes, loans, asset classes, heads of income, sources of funds, kinds of purchase obligation and their groups, as a tree in the order the document nests them. A line's figure for each row goes in its `breakdown`. One entry per row, however many schedules print it. |
| `periodEntries` | list of ArrPeriodEntry | Figures that belong to a span of fiscal years, not to one of them: a bridge of the revenue gap or of the capitalisation over the control period (a review order's "approved gap, plus capital expenditure, plus power purchase, plus carrying cost, equals the revised gap"). A fiscal-year entry holds one year, so a figure for five years together has no place there. Each entry may add other period entries with `formula`, which is checked (ARR085, ARR086). Optional; a filing that prints no multi-year figure leaves it out. |
| `directives` | list of ArrDirective | **Based on** Directions in tariff orders under Electricity Act 2003, s.64(3); penalty for non-compliance under s.142. Directives the Commission gave the licensee in earlier orders, with the compliance the filing reports and the Commission's remark where the document is an order. |
| **`licensee`** \* | text | **Based on** Electricity Act 2003, s.14 (grant of licence); definitions in s.2. Full name of the distribution licensee. |
| `licenseeId` | text | **Based on** W3C DID Core; did:web method, as in the IES register of identifiers. IES identifier of the licensee, the did:web identity it publishes on its own domain. Optional, because a licensee may not have one yet; licensee always gives the name. |
| `licenseeCode` | text | Short code for the licensee. |
| `stateProvince` | text | State or union territory the licensee serves, by its usual name. |
| **`regulatoryCommission`** \* | text | **Based on** Electricity Act 2003, s.82 (State Commission) and s.83 (Joint Commission). SERC or Joint ERC that receives the filing. |
| `regulatoryCommissionId` | text | **Based on** W3C DID Core; did:web method, as in the IES register of identifiers. IES identifier of the Commission, the did:web identity it publishes on its own domain. Optional, because a Commission may not have one yet; regulatoryCommission always gives the name. |
| `controlPeriodStart` | text | **Based on** Electricity Act 2003, s.61(f) (multi year tariff principles); the Commission's MYT regulations. Start fiscal year of the MYT control period the filing belongs to. An annual filing inside a control period may carry it too. |
| `controlPeriodEnd` | text | **Based on** Electricity Act 2003, s.61(f) (multi year tariff principles); the Commission's MYT regulations. End fiscal year of MYT control period. |
| **`currency`** \* | `INR` | **Based on** ISO 4217. Currency of every amount in the filing (ISO 4217). Amounts are in this currency at the scale unitScale gives. |
| **`unitScale`** \* | `CRORE` / `LAKH` / `ABSOLUTE` | Scale of all amounts in the filing. |
| `status` | `DRAFT` / `SUBMITTED` / `UNDER_REVIEW` / `APPROVED` / `REJECTED` / `NOT_DETERMINED` | Stage of the filing before the Commission at the time of this payload. NOT_DETERMINED - the Commission decided not to determine the ARR of the filing (it continued an earlier tariff, or deferred the determination); the payload holds the claim, with no approved figures. It is not a rejection (REJECTED: the filing was refused). |
| `formReference` | text | Regulatory form identifier. |
| `notes` | list of text | Footnotes, regulatory order references, and explanatory notes. |
| **`fiscalYears`** \* | list of ArrFiscalYear | One entry per fiscal year and basis the filing gives, each with its own line items. |

### ArrFiscalYear

| Field | Type | Description |
|----|-------|-----------------|
| **`fiscalYear`** \* | text | Fiscal year label. |
| `yearType` | `BASE_YEAR` / `CONTROL_PERIOD` / `HISTORICAL` / `PREVIOUS_YEAR` / `CURRENT_YEAR` / `ENSUING_YEAR` | BASE_YEAR - reference year in an MYT filing (typically the year before the control period) CONTROL_PERIOD - a year within the MYT control period being filed for HISTORICAL - a past year with finalized data (used in annual/historical filings) PREVIOUS_YEAR - the year before the year of filing, in an annual filing (true-up year) CURRENT_YEAR - the year in which the filing is made (performance review year) ENSUING_YEAR - the year the tariff is being determined for, in an annual filing Choosing between them: the value says the year's role in this filing. In an annual filing use PREVIOUS_YEAR, CURRENT_YEAR and ENSUING_YEAR, and HISTORICAL only for years older than the previous year. In an MYT filing use BASE_YEAR and CONTROL_PERIOD. Whether a year lies inside a control period follows from controlPeriodStart and controlPeriodEnd, so an ensuing year need not also be marked CONTROL_PERIOD. One family per filing: the year just before a control period is BASE_YEAR in an MYT filing (filingType MYT) and PREVIOUS_YEAR in an annual one. A fiscal year that a payload holds in several columns (PROPOSED and APPROVED, ACTUAL and TRUED_UP) takes the same yearType in each. |
| **`amountBasis`** \* | `AUDITED` / `APPROVED` / `PROPOSED` / `TRUED_UP` / `NOT_FILED` / `ESTIMATED` / `PROVISIONAL` / `NORMATIVE` / `ACTUAL` / `COUNTERFACTUAL` | AUDITED - actual costs verified by auditors APPROVED - amounts approved by the SERC in a tariff order PROPOSED - amounts requested by the DISCOM, pending SERC approval TRUED_UP - reconciled amounts after comparing actuals to approved NOT_FILED - placeholder year in a control period, no data yet ESTIMATED - current-year figures built from part-year actuals and an estimate for the rest PROVISIONAL - true-up on unaudited or provisional accounts, to be finalised later Choosing between APPROVED and TRUED_UP: APPROVED is an amount allowed in advance, for a year not yet over (ARR, MYT, review). TRUED_UP is an amount for a completed year in a true-up, the licensee's claim or the Commission's finding according to `statedBy`. NORMATIVE - amounts computed from the norms of the regulation, shown beside actuals ACTUAL - actuals as the document presents them, where it does not say whether they are audited COUNTERFACTUAL - a what-if: the figures recomputed under an assumption nobody claimed or approved ("with approved distribution losses", "had the target been met"). Say the assumption in `assumption`. It is not a claim, an approval or a norm, and the review check (ARR082) never reads it. Whose figure it is goes in `statedBy`: TRUED_UP stated by the LICENSEE is the true-up claim; TRUED_UP stated by the COMMISSION is the amount approved after true-up. "Claimed in truing up" is therefore not a value of its own: file it as TRUED_UP stated by the LICENSEE, and the column "approved in truing up" as TRUED_UP stated by the COMMISSION. A second value would give one fact two spellings. |
| `statedBy` | `LICENSEE` / `COMMISSION` | Party whose figures this entry holds, the licensee in its petition or the Commission in its order. A year may appear once per amountBasis, statedBy, orderReference and period. |
| `assumption` | text | On an entry with amountBasis COUNTERFACTUAL, the assumption the figures are recomputed under, in the document's words. Expected there (ARR084). |
| `orderReference` | text | Order these amounts are taken from, when a year carries amounts from more than one order (for example the MYT order and the latest tariff order). Where two entries of one year are both APPROVED, `supersedes` says which is the later; the review check (ARR082) compares the claim with that one. |
| `columnLabel` | text | Column heading exactly as printed on the form or table. When the entry brings several tables together and their headings differ, use `tableColumns`. |
| `tableColumns` | list of ArrTableColumn | Per source table, the heading and precision of the column this entry is read from, when they differ between the tables of one entry. |
| `comparedWith` | ArrYearReference | The entry of the same fiscal year that this entry's deviations are measured against (the approved figures, for a true-up). |
| `supersedes` | ArrYearReference | The earlier entry of the same fiscal year whose figures this entry replaces. |
| `periodStart` | date | **Based on** ISO 8601. First day the amounts cover, when the entry is for part of the fiscal year (a half-year column, the first ten months after a licence transfer). Absent means the whole fiscal year. |
| `periodEnd` | date | **Based on** ISO 8601. Last day the amounts cover, when the entry is for part of the fiscal year. |
| `decimals` | integer | Number of decimal places the amounts of this entry are printed with. Roll-up checks allow half a unit of this precision per term. |
| **`lineItems`** \* | list of ArrLineItem | The lines of the filing for this year and basis; one per lineItemId. |

### ArrLineItem

| Field | Type | Description |
|----|-------|-----------------|
| **`lineItemId`** \* | text | Stable identifier for this line item across years. Use kebab-case, e.g., "power-purchase-cost", "interest-working-cap". |
| `serialNumber` | integer / string | Serial as printed on the regulatory form. A number where the form numbers its rows; text for serials such as "4.a" or "A". Omit when the form prints none. |
| `concept` | text | Controlled concept this line is an instance of, from concepts.json of this version (for example "power-purchase-cost", "return-on-equity", "revenue-gap"). lineItemId stays free and filing-specific; concept is what makes lines comparable across licensees and States. Omit when no listed concept has the same meaning. |
| **`category`** \* | `VARIABLE` / `FIXED` / `INCOME` / `SUB_TOTAL` / `ARR` / `ADJUSTMENT` / `REVENUE` / `SUBSIDY` / `GAP` / `QUANTITY` / `SCHEDULE` | VARIABLE - costs varying with energy volume (power purchase) FIXED - costs independent of volume (O&M, depreciation, interest, return) INCOME - revenue credits that reduce the ARR (negative amounts, or positive with effect DEDUCT) SUB_TOTAL - computed aggregation of other line items ARR - the final net/aggregate revenue requirement ADJUSTMENT - true-up corrections, pass-throughs, FPPCA adjustments REVENUE - revenue from sale of power at existing or proposed tariff, set against the ARR SUBSIDY - Government subsidy or grant set against the ARR or the gap GAP - revenue gap or surplus: for the year, opening, or closing. Keep the sign as printed and say what it means in `signConvention` QUANTITY - a non-money row of the form (energy, loss, rate); amount is null and `quantity` holds the value SCHEDULE - a money row of a supporting schedule that is not itself a cost or income of the year: capital expenditure, work in progress, fixed assets, a loan or equity balance, receivables. It never enters an ARR roll-up; the costs derived from it (depreciation, interest, return) stay FIXED rows. An opening-to-closing statement puts the roll-forward in the closing row's `formula` |
| `subCategory` | `POWER_PURCHASE` / `NETWORK_COST` / `O_AND_M` / `DEPRECIATION` / `INTEREST` / `RETURN_ON_EQUITY` / `PROVISIONAL` / `OTHER` / `NON_TARIFF_INCOME` / `REVENUE_CREDIT` / `TOTAL` / `NET_ARR` / `TAX` / `BAD_DEBTS` / `CONTINGENCY_RESERVE` / `FEES_AND_LEVIES` / `CAPITALISATION` / `RETURN_ON_CAPITAL` / `CROSS_SUBSIDY_SURCHARGE` / `PRIOR_PERIOD` / `CARRYING_COST` / `REGULATORY_ASSET` / `TARIFF_REVENUE` / `SUBSIDY` / `REVENUE_GAP` / `ENERGY` / `PERFORMANCE` / `RATE` / `GAIN_LOSS_SHARING` / `CAPITAL_EXPENDITURE` / `WORK_IN_PROGRESS` / `FIXED_ASSETS` / `LOAN` / `EQUITY` / `CAPITAL_CONTRIBUTION` / `RECEIVABLES` / `WORKING_CAPITAL` / `CAPACITY` / `STATION_PERFORMANCE` / `FUEL` / `PENSION_TERMINAL` / `OWN_GENERATION` / `TARIFF_CHARGE` / `RENEWABLE_PURCHASE_OBLIGATION` / `SERVICE_STANDARD` / `DEMAND_SIDE_MANAGEMENT` / `DISTRIBUTED_GENERATION` / `PRE_VESTING` / `LOSS_ON_RETIREMENT` | Functional sub-classification for analysis and comparison across DISCOMs. CAPITAL_EXPENDITURE - capital expenditure of the year, by scheme where a schedule gives it WORK_IN_PROGRESS - capital work in progress: opening, expenditure added, capitalised, closing FIXED_ASSETS - gross fixed assets: opening, additions (capitalisation), retirements, closing; CAPITALISATION stays the head for expenses capitalised out of O&M or interest LOAN - loan balances and their movement (opening, drawal, repayment, closing) EQUITY - the equity base and its movement CAPITAL_CONTRIBUTION - consumer contributions, grants and capital subsidy that fund assets RECEIVABLES - amounts billed and not collected (arrears), by consumer class where given WORKING_CAPITAL - the normative working capital the interest on it is worked from: expense months, receivables, spares, less power purchase and security deposits, and the total CAPACITY - capacity of a power source: installed, contracted, the licensee's share (a QUANTITY row, by station) PENSION_TERMINAL - pension and terminal-benefit costs: the contribution of the year, amortisation of past liability, interest on pension bonds OWN_GENERATION - cost of the licensee's own generating stations (fixed and variable cost, hydel and thermal), when it is not power purchase FUEL - fuel a source needs or uses: heat content and quantity of coal, gas or oil, by station (QUANTITY rows) STATION_PERFORMANCE - how a station performs and what it burns: availability, load factor, auxiliary use, heat rate, calorific value and price of fuel (QUANTITY rows, by station) TARIFF_CHARGE - a charge of the rate schedule, existing or proposed (with `chargeType`); the rates by class, slab and voltage go in `breakdown`. A wheeling charge or surcharge that the document determines is a TARIFF_CHARGE row; the figures it is worked from stay RATE rows. The balance sub-categories (CAPITAL_EXPENDITURE to WORKING_CAPITAL above) go with category SCHEDULE, or QUANTITY for a non-money row of the same statement RENEWABLE_PURCHASE_OBLIGATION - the obligation to buy renewable or stored energy, the quantity met and the shortfall SERVICE_STANDARD - a standard of performance or reliability index (interruptions, restoration time) DEMAND_SIDE_MANAGEMENT - a demand-side management or energy-efficiency programme DISTRIBUTED_GENERATION - rooftop solar and other generation at consumer premises (connections, capacity, energy) PRE_VESTING - expenses of the period before the licensee took over the business (a successor licensee's pre-vesting period): a money head, not a QUANTITY LOSS_ON_RETIREMENT - loss on retirement or sale of retired assets, claimed as a cost of the year: a money head, not a QUANTITY GAIN_LOSS_SHARING - a gain or loss on controllable or uncontrollable factors, or the share of it passed to consumers or kept by the licensee, carried into a true-up (with `controllability`, `shareFraction` and `sharedWith`) |
| `head` | text | Short heading as used in the regulatory form. Varies by DISCOM — use the original text from the filing. |
| `particulars` | text | Detailed description or the "Particulars" column value. Useful when head alone is ambiguous (e.g., "Others" head with "Incentive/Disincentive on achievement of norms" as particulars). |
| **`amount`** \* | number / null | Amount in the filing's currency and unitScale. Null means the line item exists in the form but was not filed / not applicable. Under the v0.5 convention negative values are credits or deductions that reduce the ARR. Keep the sign printed on the form. Where the form prints a deduction as a positive amount ("Less: Non-Tariff Income 630.10"), keep it positive and set effect to DEDUCT. |
| `effect` | `ADD` / `DEDUCT` | Whether the amount, with its sign as printed, is added to or deducted from the total it belongs to. Absent means ADD. |
| `signConvention` | `DEFICIT_POSITIVE` / `SURPLUS_POSITIVE` | What a positive amount means on a GAP row, or on another row printed inside a gap table and following its sign (carrying cost on the gap, a refund). Forms differ: "Revenue Gap/(Surplus)" prints a deficit positive (DEFICIT_POSITIVE); "Revenue (Gap)/Surplus" and "Surplus/(Gap)" print a surplus positive (SURPLUS_POSITIVE). The amount keeps the printed sign. Absent on a line means the line's source table's signConvention applies; absent on both means the document does not say. Reading it: under DEFICIT_POSITIVE a positive amount is a deficit (revenue to be recovered) and a negative amount, usually printed in brackets, a surplus; under SURPLUS_POSITIVE it is the other way. Amounts are carried as printed and never flipped to suit a convention; compare two lines only after turning both to one convention. The validator requires the convention on a gap amount that is not zero (ARR077) and checks that the closing gap equals the opening gap plus the gap of the year plus carrying cost, each term turned by its own convention (ARR078). |
| `amountStatus` | `NOT_FILED` / `NOT_APPLICABLE` / `INCLUDED_ELSEWHERE` | Why amount is null. The values are defined by meaning, not by what is printed. NOT_FILED - no figure is given and none can be assumed (a blank cell in a column that is otherwise filled, a subtotal given without its parts). Roll-ups that use it are not checked. NOT_APPLICABLE - nothing under this head for this licensee or year (a dash, "nil", or a blank that the form's own totals treat as nothing). Counts as zero in roll-ups. INCLUDED_ELSEWHERE - the amount is inside another row ("Included in 1"); name that row in `includedIn`. Counts as zero in roll-ups. A printed 0 or 0.00 is amount 0, with no amountStatus. |
| `includedIn` | text | lineItemId of the row that holds this row's amount, when amountStatus is INCLUDED_ELSEWHERE. |
| `includes` | list of text | Other heads this line's amount already contains, so that a reader does not add them twice. Each entry is the lineItemId of a line of the same fiscal year or, where the document names a head that has no line of its own, the head's name as printed. The reverse of `includedIn`: that one sits on the row left without an amount; this one sits on the row that holds the amount. Checked (ARR071) only for an entry that is a lineItemId of the year: the validator warns when that line is also a separate term of the same total and still carries its own amount. A name that is not a lineItemId is accepted as text and not checked. |
| `grossOrNetOfCapitalisation` | `GROSS` / `NET` | On an expense head (O&M, interest, employee cost and the like): whether the figure is printed before or after the expenses capitalised out of it are taken off. GROSS - before deducting capitalised expenses; the capitalisation is a row of its own NET - after deducting capitalised expenses; the capitalisation is not deducted again Absent means the document does not say. Not checked against the capitalisation line, since forms differ in what they capitalise; the validator warns (ARR070) only when it sits on a row that is not an expense or total. |
| `orderReference` | text | **Based on** Electricity Act 2003, s.64(3). Order, paragraph or direction this line's figure is approved or decided under, when it differs from the order of the fiscal year entry (one row allowed by a later order, a figure carried from the MYT order). This is also how an approval kept unchanged from an earlier order is filed (an order that says "the approved amount of the MYT order continues"): the line sits in the entry of the current order and names the earlier order here, so no second field is needed. Leave out when it is the year's own `orderReference`. |
| `sameMoneyAs` | object | Links this line to the line of another payload that holds the same money (an opening gap that is the closing gap of an earlier order, a licensee's cost that is a line of the generator's filing). The validator checks that the link does not point at this payload and that the other payload is listed in `relatedFilings` (ARR075). It does not open the other file, so that the two figures agree is not checked here. |
| `commissionReview` | ArrCommissionReview | What the Commission did with this line in its order. |
| `reasoning` | list of ArrReasoning | The reasons the document gives for this line, in its own words and in the order printed. Each says who gave it (the licensee, the Commission, an objector), what kind of statement it is and where it is printed. Several can sit on one line, such as the licensee's justification, an objector's comment and the Commission's view. |
| `quantity` | ArrQuantity | Value and unit of a non-money figure. |
| `breakdown` | list of ArrBreakdownEntry | The line's figure for each consumer class or voltage level, from a category-wise table. The line itself holds the total as printed (null with amountStatus when no total is printed). Each entry names a class of the filing's `consumerClasses`; a group and its members may both be listed, and `aggregation` says how they make up the total. A schedule works the same way: each entry names a row of the filing's `scheduleRows` (a station, a scheme, a loan, an asset class, a head of income, a source of funds). One line's breakdown uses one of the two. |
| `aggregation` | `SUM` / `PARTIAL` / `WEIGHTED_AVERAGE` / `SAME_FOR_ALL` / `NONE` | How the breakdown makes up the line's total. SUM - the classes add to the total, and the members of a group add to the group. The default, except for QUANTITY rows of subCategory RATE or PERFORMANCE. Where both a class margin and a voltage-level margin are listed (a class x voltage table), each adds to the total. An INCOME line filed negative may list its classes positive. PARTIAL - only some classes are listed; listed members add to their listed group, but the classes need not add to the line total. WEIGHTED_AVERAGE - the total is an average weighted by another measure (average billing rate); it lies between the smallest and largest class value. SAME_FOR_ALL - one value printed on every class (average cost of supply). NONE - not derivable from the classes; nothing is summed. The default for rates and percentages. |
| `chargeType` | `FIXED_CHARGE` / `DEMAND_CHARGE` / `ENERGY_CHARGE` / `MINIMUM_CHARGE` / `TIME_OF_DAY` / `FUEL_SURCHARGE` / `WHEELING_CHARGE` / `CROSS_SUBSIDY_SURCHARGE` / `ADDITIONAL_SURCHARGE` / `STANDBY_CHARGE` / `GREEN_TARIFF` / `BANKING_CHARGE` / `ELECTRICITY_DUTY` / `REBATE` / `PENALTY` / `OTHER` | **Based on** Electricity Act 2003, s.45, s.62(3), s.42(2) and s.42(4). Which charge of the rate schedule a TARIFF_CHARGE row holds, or which charge a REVENUE row is the revenue from. FIXED_CHARGE - per connection or per unit of connected or sanctioned load DEMAND_CHARGE - per unit of billing or contract demand. Where a schedule could be read either way, use the name it prints ("Fixed charges", "Demand charges") ENERGY_CHARGE - per unit of energy, by slab where the schedule has slabs MINIMUM_CHARGE - minimum bill or monthly minimum TIME_OF_DAY - charge or rebate that applies in the hours given in `timeBands`, whatever it is levied on; a rebate is printed positive with effect DEDUCT. Takes precedence over REBATE FUEL_SURCHARGE - fuel and power purchase adjustment surcharge WHEELING_CHARGE - charge for use of the distribution network by open-access users CROSS_SUBSIDY_SURCHARGE - surcharge on open-access users ADDITIONAL_SURCHARGE - additional surcharge on open-access users for stranded fixed cost STANDBY_CHARGE - standby or grid-support charge GREEN_TARIFF - the extra rate a consumer pays to be supplied from renewable sources BANKING_CHARGE - charge on energy an open-access or captive user banks with the licensee, per unit or as a percentage of the energy banked ELECTRICITY_DUTY - duty or tax on electricity levied by the State and collected with the bill, per unit or as a percentage of the charges. It is the State's money, not revenue of the licensee REBATE - rebate or incentive (power factor, load factor, prompt payment, prepaid) PENALTY - penalty (excess demand, low power factor) |
| `timeBands` | list of ArrTimeBand | **Based on** Electricity Act 2003, s.62(3). Hours of the day a time-of-day charge or rebate applies to. A band printed as two stretches (morning and evening peak) lists both. |
| `sourcePage` | text | Where the line was read from in the source document, a page, or a sheet and cell range. |
| `sourceTable` | text | tableId of the entry in the filing's `sourceTables` that this line is printed in. serialNumber is the line's number within that table. |
| `discrepancy` | text | States that the amount is copied as printed although the document itself is inconsistent about it (a total that does not follow from its rows, a figure that differs between two tables), and what the inconsistency is. A roll-up check that fails on such a row is reported as acknowledged. |
| `footnote` | text | The footnote the document prints against this figure, with its marker, when the note qualifies the number ("(A) actual, (S) estimated", "includes the revised depreciation"). It is the note as printed, not a finding; use `discrepancy` for a contradiction and `notes` on the filing for a note that belongs to the whole table. |
| `deviation` | ArrDeviation | Difference from the figure of the entry named in `comparedWith`, with its controllable and uncontrollable parts. |
| `controllability` | `CONTROLLABLE` / `UNCONTROLLABLE` | Whether variations of this head are controllable or uncontrollable under the regulation, when the document classes the head as a whole (a classification table, or a sharing row for the gain or loss of one class). A head whose deviation is split between both classes carries the split in `deviation` instead. |
| `shareFraction` | text | Fraction of a gain or loss this row passes on or keeps, as stated ("1/3", "2/3", "1/1" for passed in full). |
| `sharedWith` | `CONSUMERS` / `LICENSEE` / `TARIFF_RESERVE` | Who this row's share of a gain or loss goes to. CONSUMERS - passed through in tariff or as a rebate LICENSEE - retained or absorbed by the licensee (including a dividend or an incentive) TARIFF_RESERVE - kept in a tariff balancing or similar reserve |
| `regulationClause` | text | Clause of the regulation the document cites for this row (a norm, a classification, a sharing rule). |
| `formReference` | text | Reference to the supporting sub-form or schedule. |
| `componentOf` | text | lineItemId of the parent subtotal this item contributes to. |
| `formula` | text | Human-readable computation formula expressed as references to other lineItemIds. Only present on SUB_TOTAL, ARR and GAP items, on a head the form builds from other rows, and on the closing row of a SCHEDULE statement (closing = opening + additions - deductions), where it is also checked for each schedule row that all its terms list. |
| `calculation` | text | How this line's figure is worked from other lines of the same fiscal year, where the document gives the working. `formula` stays for plain sums of lines. The text must be of this grammar (EBNF; spaces are free around "*", "/", "(", ")" and ","): calculation = expression \| term expression = term , ( " + " \| " - " ) , term , { ( " + " \| " - " ) , term } term = product , [ quotient ] product = factor , { "*" , factor } factor = number \| id \| "avg(" , id , "," , id , ")" quotient = "/" , divisor , { "/" , divisor } \| "/" , "(" , "1" , "-" , id , ")" divisor = number \| id number = digit , { digit } , [ "." , digit , { digit } ] id = word , { "-" , word } word = ( "a".."z" \| "0".."9" ) , { "a".."z" \| "0".."9" } In an expression a term has no gross-up, and a term added with " + " ends in "/ 2". " + " and " - " between terms need a space on each side, so `a-b` is one id. An id that is also a number is read as the line. The text is at most 500 characters. Examples: `rate * balance`; `rate * avg(opening, closing)`; `sales / (1 - loss)`; `a * b - c`; `opening + additions / 2`; `avg(a, b) - c`; `units * 1.05`. Percent rules: a line whose unit is % enters as a fraction (10 means 0.1). The result is compared with the line's printed figure as it stands, so a money result is not scaled. A difference of lines that are all %, into a % line, is compared as fractions on both sides. A product of % lines into a % line cannot be written in percentage points; give it as a fraction (ARR055 then warns) or leave `calculation` out. Checked (ARR061): the result against the line's figure, within half a unit of the last printed digit of each term (`decimals` of the entry or of the table column). Wrong and not acknowledged by `discrepancy`: error; acknowledged: note. Not checked, and only warned: text outside the grammar, a term with no figure, a division by a constant zero or by a line that is zero, a figure too large to work. A name that is not a lineItemId of the year is an error (ARR005). Full table of checks: validation/CHECKS.md. |
| `quantityBasis` | `SCHEDULED` / `DESPATCHED` / `BILLED` / `METERED` / `NORMATIVE` | On a QUANTITY row of energy: how the quantity was measured, when the document gives the same energy on more than one basis. SCHEDULED - as scheduled in advance; DESPATCHED - as despatched; BILLED - as billed by the generator; METERED - as metered; NORMATIVE - as the Commission's norm gives it. |
| `energyPoint` | `GENERATOR_BUS` / `EX_BUS` / `REGIONAL_PERIPHERY` / `STATE_PERIPHERY` / `DISCOM_PERIPHERY` / `DISTRIBUTION_NETWORK` / `CONSUMER_METER` | On a QUANTITY row of energy: where in the chain from generator to consumer the quantity is measured, so that the stages of an energy balance and the loss between them can be read in order. DISTRIBUTION_NETWORK is a stage inside the licensee's network: the voltage level (energy input to 33 kV, 11 kV, LT) is then given by the breakdown's consumerClass of kind VOLTAGE_LEVEL. |
| `billingBasis` | `SANCTIONED_LOAD` / `CONTRACT_DEMAND` / `RECORDED_DEMAND` / `GREATER_OF_CONTRACT_AND_RECORDED` / `CONNECTED_LOAD` / `ENERGY_KWH` / `ENERGY_KVAH` / `PER_CONSUMER` | On a TARIFF_CHARGE row: what the charge is billed on (the load or demand, or the energy in kWh or kVAh). |
| `slabMethod` | `TELESCOPIC` / `WHOLE_CONSUMPTION` | On a TARIFF_CHARGE row with slabs: TELESCOPIC - each slab's rate applies to the units in it; WHOLE_CONSUMPTION - the rate of the slab the total falls in applies to all units. |
| `validFrom` | date | **Based on** ISO 8601. First day the rate or charge applies, when it differs from the fiscal year's. |
| `validTo` | date | **Based on** ISO 8601. Last day the rate or charge applies, when it differs from the fiscal year's. |
| `condition` | object | The condition a rebate, penalty or surcharge applies under, as a threshold on a measure (power factor below 90 %, load factor above 60 %, payment within 7 days). |
| `rateOf` | text | On a line whose figure is a rate (a percentage or a charge per unit) of another line (a fuel surcharge as a percentage of the energy charge; a loss as a percentage of energy input): the lineItemId of that other line, in this filing or in a related filing. The validator warns (ARR091) when no line of this filing has that id; for a line printed in another filing of the proceeding the warning is expected. |
| `businessSegment` | `COMBINED` / `WIRES` / `RETAIL_SUPPLY` / `GENERATION` / `TRANSMISSION` | The business this line belongs to, when the filing covers more than one (a bundled utility's generation, transmission and distribution) and the filing-level segment does not say. |
| `interSegmentTransfer` | yes / no | True on a line that is a charge from one business of the licensee to another (transmission charges paid to the licensee's own transmission business), so it is taken out when the businesses are added up. |
| `subsidyStatus` | `DECLARED` / `RECEIVED` / `ARREARS` / `ADDITIONAL` | **Based on** Electricity Act 2003, s.65. On a SUBSIDY row, whether the amount is announced by the government, received, owed from earlier years, or given beyond the announced amount. |
| `paidBy` | text | **Based on** Electricity Act 2003, s.65. On a SUBSIDY row, the government or body that pays the subsidy, as the document names it. |
| `subsidyScheme` | text | **Based on** Electricity Act 2003, s.65. On a SUBSIDY row, the scheme or consumer group the subsidy is for, as the document names it. |
| `carriedFrom` | text | On an opening balance: the lineItemId of the closing balance it continues from the fiscal year before, in an entry with the same amountBasis and statedBy. The two figures must agree. |
| `shareOf` | text | On a GAIN_LOSS_SHARING row: the lineItemId of the head whose controllable gain or loss (`deviation.controllableGainLoss`) it shares. The row's amount is `shareFraction` of that gain or loss. |
| `pooledAcross` | list of text | On a line whose breakdown holds the shares of every licensee of one pool (the Gujarat DISCOMs' power purchase, the Ahmedabad and Surat areas' common purchase), the licensees the pool is shared among, as the document names them. The entries then add to the pool total, so the line's own `amount` may be this licensee's share, or the pool total, and the check that the classes add to the line (ARR041) is not made. ARR083 warns when the line's amount is neither the sum of the entries nor one of them. Use with `allocatedFromPool`, which names the pool. |
| `memorandum` | yes / no | True on a line printed for information that the document leaves out of its totals (a return on capital employed the licensee computed on a query but did not claim). The line is not a component of any roll-up: it is not summed into its `componentOf` parent, and a `formula` that names it draws a warning (ARR087). Absent or false is an ordinary line. A figure kept from an earlier order is not a memorandum line: see `orderReference`. |
| `printedAs` | `BLANK` / `DASH` / `ZERO` / `NIL` / `NA` | What the source cell printed, beside the reading in `amount` and `amountStatus`: BLANK (no mark), DASH (a dash), ZERO (0 or 0.00), NIL (the word nil), NA (NA, N.A., n/a). The reading is the mapper's (a dash may be NOT_APPLICABLE or zero); this field keeps the print so that it can be checked later. ARR088 warns when the two contradict: ZERO with an amount that is not zero, or a mark with a figure. |
| `allocatedFromPool` | text | On a line whose amount is the licensee's share of a cost bought or incurred centrally for several licensees (a state power-purchase pool, a holding company's cost), the name of the pool as the document gives it. The shares of the licensees are carried as LICENSEE `scheduleRows` of the pooled line. |
| `adjustsYear` | text | On an ADJUSTMENT row or a GAP row, the fiscal year whose true-up, gap or past cost this row recovers, returns or brings forward, when it is not this year's own. |

### ArrYearReference

| Field | Type | Description |
|----|-------|-----------------|
| **`amountBasis`** \* | `AUDITED` / `APPROVED` / `PROPOSED` / `TRUED_UP` / `NOT_FILED` / `ESTIMATED` / `PROVISIONAL` / `NORMATIVE` / `ACTUAL` / `COUNTERFACTUAL` | amountBasis of the entry referred to. |
| `statedBy` | `LICENSEE` / `COMMISSION` | statedBy of the entry referred to, when the year has entries from both parties. |
| `orderReference` | text | orderReference of the entry referred to, when the year has entries from several orders. |
| `periodStart` | date | **Based on** ISO 8601. periodStart of the entry referred to, when it covers part of the year. |
| `periodEnd` | date | **Based on** ISO 8601. periodEnd of the entry referred to, when it covers part of the year. |

### ArrDeviation

| Field | Type | Description |
|----|-------|-----------------|
| `amount` | number / null | The deviation as printed (approved less actual, or the reverse; the check accepts either). Leave out when the table prints no deviation column. |
| `controllableGainLoss` | number / null | Gain or (loss) due to controllable factors, as printed. Leave out when the table has no such column; 0 for a dash meaning nil; null for a blank cell whose value is unknown. The two parts add to the deviation, with either sign. |
| `uncontrollableGainLoss` | number / null | Gain or (loss) due to uncontrollable factors, as printed; absent, 0 and null as for controllableGainLoss. |
| `reason` | text | The reason for the deviation as printed. |
| `sourceTable` | text | tableId in the filing's `sourceTables` of the table that prints the deviation, when it is not the line's own table (a deviation form beside the summary table). Absent means the line's table. |

### ArrConsumerClass

| Field | Type | Description |
|----|-------|-----------------|
| **`classId`** \* | text | Identifier unique within the filing, kebab-case, referenced by breakdown entries and `parent`. |
| **`name`** \* | text | Name as printed in the main category-wise table. |
| **`kind`** \* | `CLASS` / `VOLTAGE_LEVEL` / `DIVISION` / `GROUP` | CLASS - a consumer or tariff class, or a slab or load band of one VOLTAGE_LEVEL - a supply voltage level (EHT, HT, LT, 33 kV), alone or below a class DIVISION - a circle, division, zone or other area of the licensee that a figure is printed for (losses or service standards by circle); its figures are those of the area, not of a consumer class GROUP - a heading that groups classes or levels and carries a subtotal ("LT Category") |
| `tariffCategoryCode` | text | **Based on** Electricity Act 2003, s.62(3). Tariff category code as printed ("LMV-1", "HTMD-1"); a row covering two codes holds both as printed ("LMV-7 & LMV-8"). |
| `voltageLevel` | text | **Based on** Electricity Act 2003, s.62(3). Supply voltage as printed (e.g. 33kV, 11kV, LT, EHT), when the class or level states one. |
| `qualifier` | text | **Based on** Electricity Act 2003, s.62(3). What else defines the class as printed, such as a consumption slab, load band, phase or metering ("Consumption <=50 units/month", "<100 kW", "Unmetered"). |
| `parent` | text | classId of the group or class this one sits under. |
| `aliases` | list of text | Other names the document prints for this class in other tables ("RGP", "Residential"). |

### ArrBreakdownEntry

| Field | Type | Description |
|----|-------|-----------------|
| `consumerClass` | text | classId of an entry in the filing's `consumerClasses`. |
| `scheduleRow` | text | rowId of an entry in the filing's `scheduleRows`. |
| `periodRow` | text | rowId of a scheduleRow of kind PERIOD (a season, a time-of-day block, a month) the figure holds for, beside the class or row the entry names: the rate of a class in summer and in winter. Entries with a periodRow are not summed into the line's figure. |
| `amount` | number / null | Money amount for the class, for a line that holds money, in the filing's unitScale. |
| `quantity` | ArrQuantity | Value and unit of a non-money figure. |
| `effect` | `ADD` / `DEDUCT` | Whether the class's figure is added to or deducted from its group and the line total, as for a line item ("(-) Open Access Charges" printed positive inside a category list). Absent means ADD. |
| `amountStatus` | `NOT_FILED` / `NOT_APPLICABLE` / `INCLUDED_ELSEWHERE` | Why the value is null, as for a line item. |
| `serialNumber` | integer / string | Serial of the class row as printed in the table. |
| `printedAs` | `BLANK` / `DASH` / `ZERO` / `NIL` / `NA` | What the source cell printed for this entry, beside the reading in `amount` or `quantity` and `amountStatus`, as on a line item. |
| `sourceTable` | text | tableId in the filing's `sourceTables` of the category-wise table that prints this figure, when it is not the line's own table (the total from the summary table, the classes from a category table). Absent means the line's table. |
| `sourcePage` | text | Page, or sheet and cell range, of the source document that prints this figure, when it is not the line's own page (the table starts on one page and the class continues on the next, or `sourceTable` is another table). Absent means the line's page. |
| `discrepancy` | text | States that the class's figure is copied as printed although the document is inconsistent about it (its members do not add to it). |
| `footnote` | text | The footnote the document prints against this class's figure, with its marker, as on a line item. |
| `calculation` | text | How this entry's figure is worked from the figures of the same class or schedule row (and the same `periodRow`) in other lines of the fiscal year, in the grammar of the line's `calculation` (`sold * rate * 0.1`, `a - b`, `a / (1 - loss)`). Each name is a lineItemId of the year; its term is that line's own breakdown entry for the same class or row, or the line's figure when the line has no breakdown. Checked (ARR061) to the printed precision of its terms; a term with no figure for this class or row leaves the entry unchecked with a warning, and an expression the grammar does not take is accepted and not checked. A name that is not a lineItemId of the year is an error (ARR005) and so is the entry's own line (ARR076). |

### ArrFilingComponent

| Field | Type | Description |
|----|-------|-----------------|
| **`componentType`** \* | `TRUE_UP` / `PROVISIONAL_TRUE_UP` / `PERFORMANCE_REVIEW` / `ARR` / `MYT` / `BUSINESS_PLAN` / `TARIFF_PROPOSAL` | TRUE_UP - reconciliation of a past year against the approved amounts PROVISIONAL_TRUE_UP - reconciliation of the current year on part-year actuals plus an estimate for the rest PERFORMANCE_REVIEW - annual or mid-term performance review of the current year ARR - revenue requirement of the ensuing year MYT - revenue requirement for a multi-year control period BUSINESS_PLAN - business plan or capital investment plan for the control period TARIFF_PROPOSAL - proposal to revise retail or wheeling tariff |
| `componentYears` | list of text | Fiscal years this part covers, as labelled in the filing's fiscalYears. A year carried by a related filing may be named too. |

### ArrPeriodEntry

| Field | Type | Description |
|----|-------|-----------------|
| **`periodEntryId`** \* | text | Identifier unique within the filing's `periodEntries`, kebab-case, referenced by `formula`. |
| **`label`** \* | text | The row as printed. |
| **`fromYear`** \* | text | First fiscal year the figure covers. |
| **`toYear`** \* | text | Last fiscal year the figure covers; the same as `fromYear` for a single year. Not before `fromYear` (ARR085). |
| `concept` | text | A concept of concepts.json, when the figure is one of them (revenue-gap, carrying-cost). |
| `amount` | number / null | The figure in the filing's unitScale, with the sign as printed. Null with `amountStatus` when none is printed. |
| `amountStatus` | `NOT_FILED` / `NOT_APPLICABLE` / `INCLUDED_ELSEWHERE` | Why amount is null, as for a line item. Not with an amount (ARR085). |
| `amountBasis` | `AUDITED` / `APPROVED` / `PROPOSED` / `TRUED_UP` / `NOT_FILED` / `ESTIMATED` / `PROVISIONAL` / `NORMATIVE` / `ACTUAL` / `COUNTERFACTUAL` | What the figure represents, as for a fiscal-year entry, when the bridge mixes bases. |
| `statedBy` | `LICENSEE` / `COMMISSION` | Party whose figure it is, as for a fiscal-year entry. |
| `formula` | text | How the figure is the sum or difference of other period entries, `id + id - id` over `periodEntryId`s. Checked (ARR085, ARR086). A name that is not a periodEntryId is an error, and so is the entry's own id. |
| `signConvention` | `DEFICIT_POSITIVE` / `SURPLUS_POSITIVE` | For a gap figure, how its sign reads, as for a line item. The amount keeps the printed sign. |
| `sourceTable` | text | tableId in the filing's `sourceTables` that prints the figure. An unknown table is an error (ARR030). |
| `serialNumber` | integer / string | Serial of the row as printed. |
| `decimals` | integer | Number of decimal places the figure is printed with; roll-up checks allow half a unit of it per term. |
| `discrepancy` | text | States that the figure is copied as printed although the document is inconsistent about it (the bridge does not add up). A failed ARR086 is then a note. |

### ArrRegulation

| Field | Type | Description |
|----|-------|-----------------|
| **`title`** \* | text | **Based on** Electricity Act 2003, s.61 and s.181(2)(zd). Title of the regulation with its year, as the document cites it. |
| `appliesToYears` | list of text | **Based on** Electricity Act 2003, s.61 and s.181(2)(zd). Fiscal years the regulation governs, when the filing falls under more than one regulation. A year may be one held by a payload of the same proceeding (see relatedFilings). |

### ArrNorm

| Field | Type | Description |
|----|-------|-----------------|
| **`normType`** \* | `GROWTH_FACTOR` / `K_FACTOR` / `EMPLOYEE_ESCALATION` / `AG_ESCALATION` / `RM_ESCALATION` / `RM_PCT_GFA` / `OM_PER_CONSUMER` / `OM_PER_KM` / `OM_PER_MVA` / `WC_OM_MONTHS` / `WC_SPARES_PCT` / `WC_RECEIVABLE_DAYS` / `WC_REFERENCE_RATE` / `WC_RATE_SPREAD` / `BAD_DEBT_PCT` / `CONTINGENCY_PCT` / `DEPRECIATION_CAP_PCT` / `DEBT_EQUITY_RATIO` / `RETURN_ON_EQUITY_RATE` / `LOAN_INTEREST_RATE` / `DISTRIBUTION_LOSS_TARGET` / `WEIGHTED_AVERAGE_COST_OF_CAPITAL` / `TAX_GROSS_UP_RATE` / `DEPOSIT_INTEREST_RATE` / `CAPITALISATION_SHARE_OF_CAPEX` / `WC_RECEIVABLE_MONTHS` / `OM_PCT_GFA` / `OTHER` | Which norm. OTHER with `name` for one not listed. The unit must suit the type: a percentage for factors, escalation, spares, spread, caps and rates; days or months for working-capital periods; a ratio or percentage for the debt-equity ratio. |
| `name` | text | The norm as the regulation or the document names it; required with OTHER. |
| **`value`** \* | number | Value of the norm, in `unit` (percentage points for a percentage). |
| **`unit`** \* | `kWh` / `MWh` / `LU` / `MU` / `GWh` / `kVAh` / `MVAh` / `kW` / `MW` / `kVA` / `MVA` / `HP` / `MVAr` / `number` / `%` / `ratio` / `INR/kWh` / `INR/kVAh` / `INR/kW/month` / `INR/kVA/month` / `INR/HP/month` / `INR/connection/month` / `INR/MW/month` / `INR/MW/day` / `hours` / `minutes` / `days` / `months` / `years` / `interruptions/consumer` / `hours/consumer` / `minutes/consumer` / `km` / `ckt-km` / `kV` / `kcal/kWh` / `kcal/kg` / `INR/tonne` / `INR/kW/year` / `Mkcal` / `MMT` / `index` / `MkVAh` / `INR lakh per '000 consumers` / `OTHER` | Unit of the value, a code from units.json. |
| `printedUnit` | text | The unit as the document prints it, with unit OTHER. |
| `basis` | text | What the norm applies to (the base it is a percentage or multiple of), in the document's words. |
| `appliesToYears` | list of text | Fiscal years the value holds for; leave out when it holds for every year of the filing. |
| `voltageLevel` | text | Voltage level the value is set for, when it differs by level. |
| `assetClass` | text | Class of asset the value is set for, when it differs by class. |
| `regulationClause` | text | Clause of the regulation that sets the norm, as the document cites it. |
| `sourceTable` | text | tableId of the table in sourceTables that prints the norm, when it is printed in one. |

### ArrSourceTable

| Field | Type | Description |
|----|-------|-----------------|
| **`tableId`** \* | text | Identifier of the table, unique within the filing. Use the number printed on the document. |
| `title` | text | Caption of the table as printed. |
| `sourcePage` | text | Page or sheet where the table is printed. |
| `documentType` | `AUDITED_ACCOUNTS` / `TARIFF_ORDER` / `PETITION` / `BUSINESS_PLAN` / `CAPITAL_INVESTMENT_PLAN` / `POWER_PURCHASE_STATEMENT` / `SUBSIDY_LETTER` / `ALLOCATION_STATEMENT` / `COMPLIANCE_STATEMENT` / `RESOURCE_ADEQUACY_PLAN` / `WORKBOOK` / `OTHER` | Kind of the entry of `supportingDocuments` that prints this table, when the filing lists more than one document. Absent means the filing's main document. |
| `signConvention` | `DEFICIT_POSITIVE` / `SURPLUS_POSITIVE` | Sign convention the table states for its gap rows, when it is the same for the whole table. A line's own signConvention overrides it. |
| `printedUnit` | text | The unit line of the table as printed ("Rs. Crore", "Rs.Cr", "Rs lakh"), when it is spelled otherwise than unitScale or misprinted. |
| `unitScale` | `CRORE` / `LAKH` / `ABSOLUTE` | Scale of the amounts of this table, when it differs from the filing's unitScale (a Rs lakh table in a Rs crore petition). The amounts are carried as printed; a roll-up across tables of different scales is flagged. |

### ArrTableColumn

| Field | Type | Description |
|----|-------|-----------------|
| **`sourceTable`** \* | text | tableId of the source table. |
| `columnLabel` | text | Column heading exactly as printed in that table. |
| `decimals` | integer | Number of decimal places that column prints. |

### ArrRelatedFiling

| Field | Type | Description |
|----|-------|-----------------|
| **`filingReference`** \* | text | The `id` of the related ArrFiling payload. |
| **`relation`** \* | `PART_OF` / `HAS_PART` / `SAME_PROCEEDING` / `SIBLING_ORDER` / `DEPENDS_ON` / `ANSWERS` / `ANSWERED_BY` / `REVISES` / `REVISED_BY` / `FOLLOWS` / `PRECEDES` | PART_OF - this payload is one part of the related one (a wires or retail supply segment of a combined filing; one licensee of a consolidated total) HAS_PART - the related payload is one part of this one SAME_PROCEEDING - both belong to one petition or one order (true-up and ARR payloads of one case; the licensees decided in one joint order) SIBLING_ORDER - the related payload is another order of the same Commission, issued on the same date, for another licensee DEPENDS_ON - this payload relies on the related one's result (a distribution filing on the true-up of the State generator or transmission company) ANSWERS - this payload holds the Commission's order on the related petition payload ANSWERED_BY - the related payload holds the Commission's order on this petition payload REVISES - this payload replaces figures of the related, earlier one REVISED_BY - the related, later payload replaces figures of this one FOLLOWS - this payload is a later proceeding of the same licensee that carries the related one forward (the true-up of a year whose ARR the related payload approved; an opening gap taken from the related order) PRECEDES - the related payload is such a later proceeding |

### ArrSupportingDocument

| Field | Type | Description |
|----|-------|-----------------|
| **`documentType`** \* | `AUDITED_ACCOUNTS` / `TARIFF_ORDER` / `PETITION` / `BUSINESS_PLAN` / `CAPITAL_INVESTMENT_PLAN` / `POWER_PURCHASE_STATEMENT` / `SUBSIDY_LETTER` / `ALLOCATION_STATEMENT` / `COMPLIANCE_STATEMENT` / `RESOURCE_ADEQUACY_PLAN` / `WORKBOOK` / `OTHER` | Kind of document. |
| `title` | text | Title as published. |
| `url` | uri | **Based on** RFC 3986 (URI). Public address of the document. |
| `sha256` | text | **Based on** FIPS 180-4 (SHA-256), lowercase hexadecimal. SHA-256 hash of the document file, in hexadecimal. |

### ArrScheduleRow

| Field | Type | Description |
|----|-------|-----------------|
| **`rowId`** \* | text | Identifier unique within the filing, kebab-case, referenced by breakdown entries and `parent`. |
| **`name`** \* | text | Name as printed in the schedule. |
| **`kind`** \* | `POWER_SOURCE` / `CAPITAL_SCHEME` / `LOAN` / `ASSET_CLASS` / `INCOME_HEAD` / `FUNDING_SOURCE` / `OBLIGATION_TYPE` / `PERIOD` / `LICENSEE` / `GROUP` | POWER_SOURCE - a generating station, a seller, or a purchase arrangement (exchange, banking, deviation settlement) CAPITAL_SCHEME - a capital investment scheme or head of capital works LOAN - a loan or a lender's facility ASSET_CLASS - a class of fixed assets (land, buildings, lines and cables, meters) INCOME_HEAD - a head of non-tariff or other income itemised below its line (delayed payment charges, meter rent) FUNDING_SOURCE - a source of funds for capital expenditure or capitalisation (debt, equity, grant, consumer contribution) OBLIGATION_TYPE - a kind of renewable purchase obligation (wind, hydro, distributed renewable, other) PERIOD - a part of the year for a figure printed by period (a month of a price index, a quarter, a season) LICENSEE - one of several licensees whose figures one petition or order prints side by side GROUP - a heading that groups rows and carries a subtotal ("Central generating stations") |
| `parent` | text | rowId of the group this row sits under. |
| `sourceType` | `STATE_GENERATOR` / `CENTRAL_GENERATOR` / `INDEPENDENT_PRODUCER` / `OWN_GENERATION` / `TRADER` / `POWER_EXCHANGE` / `BANKING` / `DEVIATION_SETTLEMENT` / `OTHER_LICENSEE` / `OTHER` | **Based on** Electricity Act 2003, s.86(1)(b) (regulation of power procurement); source classes follow the State procurement regulations. For a power source, who sells, or for a row that is not a seller, the arrangement (exchange, banking, deviation settlement). The term of the arrangement goes in `contractTerm`. STATE_GENERATOR - the State generating company CENTRAL_GENERATOR - a central sector generating company INDEPENDENT_PRODUCER - an independent or joint-venture producer, captive or co-generation plant OWN_GENERATION - the licensee's own stations TRADER - bilateral purchase through a trading licensee POWER_EXCHANGE - purchase or sale on a power exchange BANKING - energy banked with or returned by another utility DEVIATION_SETTLEMENT - deviation settlement (unscheduled interchange) charges OTHER_LICENSEE - another distribution licensee or the State bulk supplier |
| `timeBands` | list of ArrTimeBand | **Based on** Electricity Act 2003, s.62(3). For a PERIOD row that is a part of the day (a time-of-day slot), the hours it covers. A charge printed by slot gives the hours here once, on the row, instead of on every line. |
| `dispatchStatus` | `MUST_RUN` / `MERIT_ORDER` | For a power source, whether the form treats it as must-run (taken whatever its price) or dispatched in merit order (the forms code this 1 and 2). |
| `energySource` | `COAL` / `LIGNITE` / `GAS` / `DIESEL` / `NUCLEAR` / `HYDRO` / `SMALL_HYDRO` / `SOLAR` / `WIND` / `BIOMASS` / `WASTE_TO_ENERGY` / `STORAGE` / `HYBRID` / `OTHER` | For a power source, the fuel or resource. BIOMASS includes bagasse co-generation; STORAGE covers battery and pumped storage; HYBRID a mix of renewable sources with or without storage. |
| `contractTerm` | `LONG_TERM` / `MEDIUM_TERM` / `SHORT_TERM` | For a power source, the term of the purchase arrangement as the document classes it. |
| `approvalReference` | text | **Based on** Electricity Act 2003, s.86(1)(b) for power procurement; the State's MYT regulations for approval of capital investment. Order or approval the document cites for the row, such as the order approving the power purchase agreement or the capital scheme. Absent means the document cites none. |
| `voltageLevel` | text | Voltage level of the works or assets as printed (e.g. 33kV, 11kV, LT, EHT), when the schedule states one. |
| `lender` | text | For a loan, the lender as printed. |
| `aliases` | list of text | Other names the document prints for this row in other schedules. |
| `decimals` | integer | Number of decimal places the money figures of this row are printed with, when the schedule prints rows at different precision (a station in whole crores beside a scheme to two decimals). The roll-up check of a breakdown allows half a unit of this precision for the row's entry in place of the year's `decimals`. It does not apply to QUANTITY figures, which keep the precision of each number. |

### ArrTimeBand

| Field | Type | Description |
|----|-------|-----------------|
| **`startTime`** \* | text | **Based on** ISO 8601. Start of the stretch as hh:mm on the 24-hour clock. |
| **`endTime`** \* | text | **Based on** ISO 8601. End of the stretch as hh:mm on the 24-hour clock; 24:00 for midnight at the end of the day. An end before the start means the stretch runs past midnight. |

### ArrDirective

| Field | Type | Description |
|----|-------|-----------------|
| **`directiveId`** \* | text | Identifier unique within the filing. Use the number the document gives the directive. |
| **`directiveText`** \* | text | The directive as printed, or its heading where the text is long. |
| `orderReference` | text | Order in which the Commission gave the directive. |
| `complianceStatus` | `COMPLIED` / `PARTLY_COMPLIED` / `NOT_COMPLIED` / `IN_PROGRESS` / `NOT_DUE` / `DROPPED` | State of compliance as the document gives it, the licensee's in a petition, the Commission's finding in an order. IN_PROGRESS - action is under way and no part is yet reported complete NOT_DUE - the time given has not run out DROPPED - the Commission has closed or withdrawn the directive Absent means the document does not say. |
| `reply` | text | The licensee's statement of compliance, as printed or summarised. |
| `commissionRemark` | text | The Commission's observation or fresh direction on the reply, in an order. |
| `sourcePage` | text | Page where the directive is printed. |

### ArrReasoning

| Field | Type | Description |
|----|-------|-----------------|
| **`givenBy`** \* | `LICENSEE` / `COMMISSION` / `STAKEHOLDER` / `CONSUMER_REPRESENTATIVE` / `OTHER` | Who gave the reason. STAKEHOLDER covers objectors and commentators in a public hearing; CONSUMER_REPRESENTATIVE the consumer-representative body where the order names it. |
| **`kind`** \* | `JUSTIFICATION` / `OBJECTION` / `RESPONSE` / `ANALYSIS` / `DECISION` / `ASSUMPTION` / `METHOD` | JUSTIFICATION - why the licensee asks for the figure OBJECTION - a stakeholder's objection or suggestion RESPONSE - the licensee's reply to an objection ANALYSIS - the Commission's examination of the claim DECISION - the Commission's ruling on the figure ASSUMPTION - a premise the figure rests on (growth rate, escalation index, a date of commissioning) METHOD - how the figure was worked, where it is not a calculation the validator can read |
| **`reasoningText`** \* | text | The reason as printed, shortened only by leaving out whole sentences that do not bear on the line. |
| `sourceParagraph` | text | Paragraph number the text is printed under, as printed ("para 4.7"). Where the order numbers sections and not paragraphs, give the section number and say so ("section 5.2.3"); where it numbers neither, give the heading, then the page in `sourcePage`. |
| `sourceTable` | text | tableId in the filing's `sourceTables` that the reasoning refers to, when it is about a table. |
| `sourcePage` | text | Page where the text is printed. |
| `orderReference` | text | Order or letter the reasoning is part of, when it is not the document the filing is read from. |

### ArrCommissionReview

| Field | Type | Description |
|----|-------|-----------------|
| **`treatment`** \* | `ACCEPTED` / `PROVISIONALLY_ACCEPTED` / `MODIFIED` / `DISALLOWED` / `DEFERRED` / `NOT_REVIEWED` | **Based on** Electricity Act 2003, s.62 and s.64(3). ACCEPTED - allowed as claimed PROVISIONALLY_ACCEPTED - allowed for now, subject to a condition the order states (prudence check, true-up) MODIFIED - allowed at a different amount or on a changed basis DISALLOWED - not allowed DEFERRED - left for a later order or true-up NOT_REVIEWED - the order says nothing about the line |
| `reason` | text | The Commission's reason in its own words, as printed or closely quoted. Expected for MODIFIED and DISALLOWED (ARR080). |
| `disallowedAmount` | number | Amount the Commission did not allow, in the filing's unitScale and not negative. Not set when the treatment is ACCEPTED (ARR079). Where the same fiscal year has one claimed (PROPOSED, or TRUED_UP stated by the LICENSEE) and one approved (APPROVED, or TRUED_UP stated by the COMMISSION) entry of this line, it should equal claimed less approved within rounding (ARR082). |
| `orderReference` | text | **Based on** Electricity Act 2003, s.64(3). Order, paragraph or direction in which the Commission reviewed the line, when it differs from the order of the fiscal-year entry. |
| `directiveId` | text | directiveId of the entry of `directives` this treatment follows from. The validator warns when the filing has no such directive (ARR081). |

### ArrQuantity

| Field | Type | Description |
|----|-------|-----------------|
| **`value`** \* | number / null | The value as printed. |
| **`unit`** \* | `kWh` / `MWh` / `LU` / `MU` / `GWh` / `kVAh` / `MVAh` / `kW` / `MW` / `kVA` / `MVA` / `HP` / `MVAr` / `number` / `%` / `ratio` / `INR/kWh` / `INR/kVAh` / `INR/kW/month` / `INR/kVA/month` / `INR/HP/month` / `INR/connection/month` / `INR/MW/month` / `INR/MW/day` / `hours` / `minutes` / `days` / `months` / `years` / `interruptions/consumer` / `hours/consumer` / `minutes/consumer` / `km` / `ckt-km` / `kV` / `kcal/kWh` / `kcal/kg` / `INR/tonne` / `INR/kW/year` / `Mkcal` / `MMT` / `index` / `MkVAh` / `INR lakh per '000 consumers` / `OTHER` | Unit of the value, a code from units.json. |
| `printedUnit` | text | The unit as the form prints it, when its spelling differs from the standard unit ("Rs./Unit", "MUs", "Nos."), and always when unit is OTHER. |

<!-- FIELD-TABLE:END -->
