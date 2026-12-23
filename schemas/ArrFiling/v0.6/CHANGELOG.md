# ArrFiling v0.6 Changelog

Version 0.6 is a proposed revision of ArrFiling v0.5. It adds structure for what published petitions and tariff orders print and v0.5 could not hold: the licensee's claim and the Commission's figure for the same year, true-up deviations, figures by consumer class and by schedule row, non-money quantities with units, norms, reasons, the Commission's treatment of each line, and links between the payloads of one proceeding. It also ships a semantic validator.

Every change to the JSON Schema is an addition or a widening. No v0.5 type, field or enum value is removed or renamed, and no field becomes required. What this means for an existing v0.5 payload, and what was checked, is in [MIGRATION_FROM_V0.5.md](./MIGRATION_FROM_V0.5.md).

---

## What's new in v0.6 (vs 0.5)

### 1. Size of the change

v0.5 has three types (`ArrFiling`, `ArrFiscalYear`, `ArrLineItem`) with 32 fields. v0.6 keeps all of them, adds 196 fields and 19 types, and changes the definition of 21 of the 32 v0.5 fields. Of those 21, seven change what a payload may contain; the other 14 gain or reword a description or an `x-standard` citation only.

### 2. v0.5 fields that accept more

| Field | v0.5 | v0.6 |
|---|---|---|
| `ArrFiling.status` | `DRAFT`, `SUBMITTED`, `UNDER_REVIEW`, `APPROVED`, `REJECTED` | adds `NOT_DETERMINED`: the Commission decided not to determine the ARR; the payload holds the claim and no approved figures |
| `ArrFiscalYear.yearType` | `BASE_YEAR`, `CONTROL_PERIOD`, `HISTORICAL` | adds `PREVIOUS_YEAR`, `CURRENT_YEAR`, `ENSUING_YEAR` for the three columns of an annual filing |
| `ArrFiscalYear.amountBasis` | `AUDITED`, `APPROVED`, `PROPOSED`, `TRUED_UP`, `NOT_FILED` | adds `ESTIMATED`, `PROVISIONAL`, `NORMATIVE`, `ACTUAL`, `COUNTERFACTUAL` |
| `ArrLineItem.category` | `VARIABLE`, `FIXED`, `INCOME`, `SUB_TOTAL`, `ARR`, `ADJUSTMENT` | adds `REVENUE`, `SUBSIDY`, `GAP`, `QUANTITY`, `SCHEDULE` |
| `ArrLineItem.subCategory` | 12 values | 49 values: adds 37, among them `TAX`, `BAD_DEBTS`, `CARRYING_COST`, `REGULATORY_ASSET`, `TARIFF_REVENUE`, `REVENUE_GAP`, `ENERGY`, `GAIN_LOSS_SHARING`, `WORKING_CAPITAL`, `TARIFF_CHARGE` |
| `ArrLineItem.serialNumber` | integer | integer or text, for serials such as `4.a` or `A` |
| `ArrLineItem.head` | required | optional, because a numbered row may print no heading |

Descriptions are added to `@context`, `objectType`, `filingDate`, `stateProvince`, `currency`, `status`, `fiscalYears` and `lineItems`, which had none in v0.5. The descriptions of `filingType`, `controlPeriodStart`, `amount` and `formula` are extended:

- `filingType`: a petition that combines several parts lists them in `filingComponents`, and `filingType` names the part the tariff is determined from.
- `controlPeriodStart`: an annual filing inside a control period may carry it.
- `amount`: a deduction printed as a positive figure ("Less: Non-Tariff Income") keeps the printed sign and sets `effect: DEDUCT`. The v0.5 convention, a negative amount, is still accepted.
- `formula`: also allowed on `GAP` rows and on the closing row of a `SCHEDULE` statement.

### 3. Filing level (`ArrFiling`)

| Need seen in filings | Fields added |
|---|---|
| A filing dated by month only; whether a filing was late | `filingMonth`, `filingDueDate` |
| One petition combines a true-up, a review and an ARR for different years | `filingComponents` |
| Wires and retail supply filed separately; one licensee filing per supply area; consolidated tables | `businessSegment`, `licenceArea`, `consolidatedLicensees` |
| The licensee and the Commission by their IES identifier (`did:web`), beside the name | `licenseeId`, `regulatoryCommissionId` |
| Licensees that are departments, boards or local bodies; joint commissions; restructured licensees | `licenseeType`, `accountsBasis`, `commissionCovers`, `successorOf` |
| The case, the regulations and the order a filing belongs to | `caseNumbers`, `regulations`, `orderReference`, `orderDate` |
| Norms the regulation fixes and the filing applies | `norms` |
| Documents and tables the figures are read from | `supportingDocuments`, `sourceTables` |
| Several payloads of one proceeding | `relatedFilings` |
| Figures by consumer class, and by rows of a supporting schedule | `consumerClasses`, `scheduleRows` |
| Figures that belong to a span of years (a bridge of the gap over a control period) | `periodEntries` |
| Directives of the Commission and the compliance reported | `directives` |

### 4. Fiscal-year entry (`ArrFiscalYear`)

- `statedBy` (`LICENSEE`, `COMMISSION`) says whose figures an entry holds. One fiscal year may now appear in several entries, told apart by `amountBasis`, `statedBy`, `orderReference` and period (validator check ARR010).
- `comparedWith` names the entry a true-up deviation is measured against; `supersedes` names an entry this one replaces.
- `periodStart` and `periodEnd` hold a part-year column.
- `columnLabel`, `tableColumns` and `decimals` keep the printed heading and precision; roll-up checks use `decimals` for their rounding allowance.
- `orderReference` names the order the entry's figures come from; `assumption` states the assumption of a `COUNTERFACTUAL` entry.

### 5. Line item (`ArrLineItem`)

| Group | Fields added |
|---|---|
| Meaning across States | `concept`, a controlled id from [`concepts.json`](./concepts.json) |
| Sign and missing figures | `effect` (`ADD`, `DEDUCT`), `signConvention` (`DEFICIT_POSITIVE`, `SURPLUS_POSITIVE`), `amountStatus` (`NOT_FILED`, `NOT_APPLICABLE`, `INCLUDED_ELSEWHERE`), `includedIn`, `includes`, `printedAs` |
| Non-money rows | `quantity` (`value`, `unit`, `printedUnit`), `quantityBasis`, `energyPoint` |
| Detail below a line | `breakdown`, `aggregation`, `pooledAcross`, `allocatedFromPool` |
| How a figure is worked | `calculation`, `carriedFrom`, `rateOf`, `memorandum`, `adjustsYear` |
| True-up | `deviation`, `controllability`, `shareFraction`, `sharedWith`, `shareOf`, `regulationClause` |
| Review by the Commission | `commissionReview`, `reasoning`, `orderReference` |
| Tariff schedule | `chargeType`, `timeBands`, `billingBasis`, `slabMethod`, `validFrom`, `validTo`, `condition` |
| Subsidy | `subsidyStatus`, `paidBy`, `subsidyScheme` |
| Bundled utilities | `businessSegment`, `interSegmentTransfer`, `grossOrNetOfCapitalisation` |
| Provenance | `sourcePage`, `sourceTable`, `discrepancy`, `footnote`, `sameMoneyAs` |

### 6. New types

| Type | Holds | Used by |
|---|---|---|
| `ArrFilingComponent` | One part of a combined petition or order, with its years | `filingComponents` |
| `ArrRegulation` | A tariff regulation and the years it governs | `regulations` |
| `ArrNorm` | A norm: type, value, unit, clause, years | `norms` |
| `ArrSupportingDocument` | A document: type, title, URL, SHA-256 hash | `supportingDocuments` |
| `ArrSourceTable` | A table of the source document: id, title, page, scale, sign convention | `sourceTables` |
| `ArrTableColumn` | The heading and precision of one table's column for an entry | `tableColumns` |
| `ArrRelatedFiling` | A link to another ArrFiling payload, with its relation | `relatedFilings` |
| `ArrConsumerClass` | A consumer class, voltage level, division or group, as a tree | `consumerClasses` |
| `ArrScheduleRow` | A power source, capital scheme, loan, asset class, income head, funding source, obligation type, period, licensee or group, as a tree | `scheduleRows` |
| `ArrBreakdownEntry` | A line's figure for one class or one schedule row | `breakdown` |
| `ArrPeriodEntry` | A figure for a span of fiscal years | `periodEntries` |
| `ArrYearReference` | A pointer to another entry of the same fiscal year | `comparedWith`, `supersedes` |
| `ArrDeviation` | A true-up deviation and its controllable and uncontrollable parts | `deviation` |
| `ArrQuantity` | A non-money value with its unit | `quantity` |
| `ArrUnit` | The 45 unit codes of [`units.json`](./units.json) | `ArrQuantity.unit`, `ArrNorm.unit` |
| `ArrTimeBand` | A stretch of the day | `timeBands` |
| `ArrDirective` | A directive of the Commission and its compliance | `directives` |
| `ArrReasoning` | A reason printed for a line, who gave it, and where | `reasoning` |
| `ArrCommissionReview` | The Commission's treatment of a line and the amount disallowed | `commissionReview` |

### 7. Controlled lists

Two lists ship with the schema and are read by the validator:

- [`concepts.json`](./concepts.json) holds 118 concepts. Each has an id, a label, a definition and the expected `category` and `subCategory`; quantity concepts also carry a unit dimension. `lineItemId` stays free and filing-specific; `concept` is what makes lines comparable across licensees.
- [`units.json`](./units.json) holds 45 unit codes, each with a dimension (energy, power, energy-rate, demand-rate, percent and others). Rupee units use the ISO 4217 code (`INR/kWh`, `INR/kVA/month`); a rate printed in paise is converted, and `printedUnit` keeps the form's own unit; a percentage is in percentage points.

`concept` is a string checked against the list by the validator (ARR020), not a schema enum, so the list can grow without a schema version.

### 8. Semantic validator

[`validation/`](./validation/README.md) holds `validator.py`, which checks what JSON Schema cannot: references between lines, roll-up arithmetic, units against sub-categories and concepts, breakdowns against totals, schedule roll-forwards, true-up deviations and sharing, carried balances, period bridges, tariff time bands, directives and the Commission's review. Its codes run from ARR000 to ARR091. Each code is normative (an `ERROR`, exit code 1) or advisory (a `WARN`, or a `NOTE` where the payload states a `discrepancy`). The full table is [`validation/CHECKS.md`](./validation/CHECKS.md); `validation/test_runner.py` runs the fixtures in `validation/test_cases/`.

### 9. Examples

- `examples/arr_filings.json` is the v0.5 example with `@context` pointing at the v0.6 context and 25 subtotal and ARR amounts recomputed so that each equals its own formula. The migration note lists them.
- `examples/arr_filing_trueup_claimed_approved.json`: one true-up year stated by the licensee and by the Commission, with revenue, subsidy, gap and quantity rows.
- `examples/arr_filing_trueup_sharing_by_class.json`: a true-up with deviations, sharing of gains and losses, and figures by consumer class.
- `examples/arr_filing_schedules_tariff_directives.json`: power purchase by source, capital schedules, loans, arrears by consumer class, a proposed rate schedule with time-of-day bands, renewable purchase obligation and directives.

Figures in the examples are illustrative. All four pass `scripts/validate_schema.py` and give no validator error.

### 10. Terms

New property and type names are proposed additions to the [IES term taxonomy](../../../schemas-ies/taxonomy.md). Six reuse a published term: `name`, `value`, `unit`, `voltageLevel`, `tariffCategoryCode` and `validFrom`. Four new names were chosen so that they do not reuse a published term that means something else: `reasoningText` (not `text`), `treatment` (not `status`), `periodRow` (not `period`) and `directiveText` (not `text`). None of them replaces a v0.5 field.

### 11. Known issues

- JSON-LD expansion of the examples fails, as it does in v0.5. Two causes, both written by the shared generator `scripts/generate_schema.py`: the `ArrFiling` scope defines a term named `@context`, and the scoped contexts redefine terms the outer context marks `@protected`. Validation against `schema.json` and the semantic validator are not affected.
- The published v0.5 example gives 25 errors under the v0.6 validator; see the migration note.
