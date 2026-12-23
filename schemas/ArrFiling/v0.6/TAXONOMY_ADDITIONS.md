# ArrFiling v0.6: terms for the IES taxonomy

IES publishes every attribute and named type once, in `schemas-ies/taxonomy.md`. This note lists what v0.6
adds to that list, what it reuses, and where a reused word means something else here.

A *term* is a property name or a type name. The count is against the taxonomy page (368 terms, of which the
ArrFiling v0.5 terms are already listed under code ARR) and against the v0.5 property and type names.
The one-line definitions are the first sentence of each description in `attributes.yaml`; where that sentence is cut short, the line is a summary and the full description in `attributes.yaml` governs.

## What a reviewer should check

- **Three reused words were renamed here**: `ArrReasoning.text` is now `reasoningText`,
  `ArrCommissionReview.status` is now `treatment`, and the breakdown entry's `period` is now `periodRow`.
  The table under "Renamed terms" says why. Three more words are kept on purpose: `name` and `value` (generic
  labels inside typed objects) and `serialNumber` (already published in v0.5). A reviewer may overrule any of the
  three decisions; the reasons are in the second table.
- **`status` stays on `ArrFiling`** with its v0.5 meaning (the stage of the filing), which still differs from the
  outage lifecycle the taxonomy lists.
- **Two spellings are close to published terms but mean different things**: `aggregation` (how a
  breakdown adds to its line) against `aggregator` (a demand-response enrolment), and `filingDueDate` against
  `filingDate`. `licenseeId` and `regulatoryCommissionId` add the `did:web` identity of a party the published term names.
  All four are listed below as similar.
- **A term with several carriers has one entry** in the taxonomy, so the carriers must agree. Where they
  differ in detail (`kind`, `orderReference`, `sourceTable`, `printedUnit`) the definition line is a
  summary, and a reviewer should read the descriptions in `attributes.yaml`.
- **Spelling reused from IES conventions:** names are lower camel case, enum values upper snake case. The
  unit codes `kWh`, `kW`, `MU` keep their published spelling, and rupee units use the ISO 4217 code (`INR/kWh`).
- **Terms avoided because the taxonomy defines them otherwise:** `dueDate`, `controllable`, `scheme`,
  `consumerCategory`, `touBuckets`, `energyCharges`, `fixedCharges`.

### Counts (v0.6 against the taxonomy page and v0.5)

| New | Reused | Similar | Carried from v0.5 |
|---|---|---|---|
| 142 | 6 | 4 | 7 |

### New terms (proposed additions)

| Term | Kind | Carried by | One-line definition |
|---|---|---|---|
| `accountsBasis` | property | ArrFiling | What the 'actual' figures come from: audited company accounts, a department's accounts or budget, the licensee's own assessment, or a local body's statements. |
| `adjustsYear` | property | ArrLineItem | On an ADJUSTMENT row or a GAP row, the fiscal year whose true-up, gap or past cost this row recovers, returns or brings forward, when it is not this year's own |
| `aliases` | property | ArrConsumerClass, ArrScheduleRow | Other names the document prints for a class or schedule row in other tables. |
| `allocatedFromPool` | property | ArrLineItem | On a line whose amount is the licensee's share of a cost bought or incurred centrally for several licensees (a state power-purchase pool, a holding company's cost), the name of the pool as the ... |
| `amountStatus` | property | ArrBreakdownEntry, ArrLineItem, ArrPeriodEntry | Why an amount is null: not filed, not applicable, or included in another row. |
| `appliesToYears` | property | ArrNorm, ArrRegulation | Fiscal years a regulation or a norm governs. |
| `approvalReference` | property | ArrScheduleRow | Order or approval the document cites for the row, such as the order approving the power purchase agreement or the capital scheme |
| `ArrBreakdownEntry` | type | (named type) | The figure of one consumer class or voltage level, or of one schedule row, for a line item |
| `ArrCommissionReview` | type | (named type) | What the Commission did with this line in its order: allowed it, cut it, deferred it or left it unexamined |
| `ArrConsumerClass` | type | (named type) | A consumer class, supply voltage level, or group of them, that figures are broken down by |
| `ArrDeviation` | type | (named type) | A line's variation from the entry named in its year's `comparedWith` (usually the approved amount), as a true-up prints it, and its split into the gain or loss on controllable and on uncontrollable ... |
| `ArrDirective` | type | (named type) | A direction of the Commission to the licensee and what has been done about it |
| `ArrFilingComponent` | type | (named type) | One part of a petition or order that carries several (for example true-up of one year, review of the next and ARR of the third) |
| `ArrNorm` | type | (named type) | A norm the regulation fixes and the filing applies: one value for the years it covers, with the clause that sets it |
| `ArrPeriodEntry` | type | (named type) | A figure that holds for a span of fiscal years, or a bridge from one such figure to another over that span (the revised gap of a review order is the approved gap, plus capital expenditure, plus power ... |
| `ArrQuantity` | type | (named type) | A non-money value with its unit, for rows of the form that are not amounts |
| `ArrReasoning` | type | (named type) | A statement of reasons printed in a section of the document, tied to the line it supports or answers |
| `ArrRegulation` | type | (named type) | A tariff regulation a filing is made under |
| `ArrRelatedFiling` | type | (named type) | A link to another ArrFiling payload of the same proceeding |
| `ArrScheduleRow` | type | (named type) | A row of a schedule that stands below line items, namely a power source, a capital scheme, a loan, an asset class, a head of income, a source of funds, a kind of purchase obligation, a period of the ... |
| `ArrSourceTable` | type | (named type) | A table or form of the source document |
| `ArrSupportingDocument` | type | (named type) | A document the filing is built from or published with |
| `ArrTableColumn` | type | (named type) | The column of one source table that a fiscal-year entry is read from |
| `ArrTimeBand` | type | (named type) | A stretch of the day, in local time |
| `ArrUnit` | type | (named type) | Standard unit of a non-money value, from units.json of this version, which gives each unit a dimension (energy, power, count, percent, ratio, energy-rate, demand-rate, time, reliability, length, ... |
| `ArrYearReference` | type | (named type) | Identifies another fiscal-year entry of the same fiscal year in this filing, by the fields that distinguish entries of one year |
| `assetClass` | property | ArrNorm | Class of asset the value is set for, when it differs by class |
| `assumption` | property | ArrFiscalYear | On an entry with amountBasis COUNTERFACTUAL, the assumption the figures are recomputed under, in the document's words |
| `basis` | property | ArrNorm | What the norm applies to (the base it is a percentage or multiple of), in the document's words |
| `billingBasis` | property | ArrLineItem | On a TARIFF_CHARGE row: what the charge is billed on (the load or demand, or the energy in kWh or kVAh) |
| `breakdown` | property | ArrLineItem | The line's figure for each consumer class or voltage level, from a category-wise table |
| `businessSegment` | property | ArrFiling, ArrLineItem | Business a filing or a single line belongs to: combined distribution, wires, retail supply, own generation or own transmission. |
| `calculation` | property | ArrBreakdownEntry, ArrLineItem | How a line's (or breakdown entry's) figure is worked from other lines, rates and constants of the same year, as text the validator can recompute. |
| `carriedFrom` | property | ArrLineItem | On an opening balance: the lineItemId of the closing balance it continues from the fiscal year before, in an entry with the same amountBasis and statedBy |
| `caseNumbers` | property | ArrFiling | Petition or case numbers the Commission assigned to this filing |
| `chargeType` | property | ArrLineItem | Which charge of the rate schedule a TARIFF_CHARGE row holds, or which charge a REVENUE row is the revenue from |
| `classId` | property | ArrConsumerClass | Identifier unique within the filing, kebab-case, referenced by breakdown entries and `parent` |
| `columnLabel` | property | ArrFiscalYear, ArrTableColumn | Column heading exactly as printed on the form or table. |
| `commissionCovers` | property | ArrFiling | States and union territories a joint commission serves, when regulatoryCommission is one (JERC for Goa and the Union Territories, JERC for Manipur and Mizoram) |
| `commissionRemark` | property | ArrDirective | The Commission's observation or fresh direction on the reply, in an order |
| `commissionReview` | property | ArrLineItem | What the Commission did with this line in its order: allowed it, cut it, deferred it or left it unexamined |
| `comparedWith` | property | ArrFiscalYear | Identifies another fiscal-year entry of the same fiscal year in this filing, by the fields that distinguish entries of one year |
| `complianceStatus` | property | ArrDirective | State of compliance as the document gives it, the licensee's in a petition, the Commission's finding in an order |
| `componentType` | property | ArrFilingComponent | Kind of one part of a petition or order that bundles several: true-up, provisional true-up, performance review, ARR, MYT, business plan or tariff proposal. |
| `componentYears` | property | ArrFilingComponent | Fiscal years this part covers, as labelled in the filing's fiscalYears |
| `concept` | property | ArrLineItem, ArrPeriodEntry | ArrLineItem: Controlled concept this line is an instance of, from concepts.json of this version (for example "power-purchase-cost", "return-on-equity", "revenue-gap"). lineItemId stays free and filing-specific; ...; ArrPeriodEntry: A concept of concepts.json, when the figure is one of them (revenue-gap, carrying-cost) |
| `condition` | property | ArrLineItem | The condition a rebate, penalty or surcharge applies under, as a threshold on a measure (power factor below 90 %, load factor above 60 %, payment within 7 days) |
| `consolidatedLicensees` | property | ArrFiling | Licensees whose figures this table totals, when the filing is a consolidated table of several licensees |
| `consumerClass` | property | ArrBreakdownEntry | classId of an entry in the filing's `consumerClasses` |
| `consumerClasses` | property | ArrFiling | Consumer classes, supply voltage levels and their groups that line items are broken down by (see `breakdown`), as a tree in the order the document nests them: "LT Category" > "Domestic" > "Kutir ... |
| `contractTerm` | property | ArrScheduleRow | For a power source, the term of the purchase arrangement as the document classes it |
| `controllability` | property | ArrLineItem | Whether variations of this head are controllable or uncontrollable under the regulation, when the document classes the head as a whole (a classification table, or a sharing row for the gain or loss ... |
| `controllableGainLoss` | property | ArrDeviation | Gain or (loss) due to controllable factors, as printed |
| `decimals` | property | ArrFiscalYear, ArrPeriodEntry, ArrScheduleRow, ArrTableColumn | Number of decimal places the figures of a fiscal-year entry, table column or schedule row are printed with; sets the rounding allowance of the checks. |
| `deviation` | property | ArrLineItem | A line's variation from the entry named in its year's `comparedWith` (usually the approved amount), as a true-up prints it, and its split into the gain or loss on controllable and on uncontrollable ... |
| `directiveId` | property | ArrCommissionReview, ArrDirective | Identifier of a directive within the filing; a commission review names the directive its treatment follows from. |
| `directives` | property | ArrFiling | Directives the Commission gave the licensee in earlier orders, with the compliance the filing reports and the Commission's remark where the document is an order |
| `directiveText` | property | ArrDirective | The directive as printed, or its heading where the text is long |
| `disallowedAmount` | property | ArrCommissionReview | Amount the Commission did not allow, in the filing's unitScale and not negative |
| `discrepancy` | property | ArrBreakdownEntry, ArrLineItem, ArrPeriodEntry | States that a figure is copied as printed although the document is inconsistent about it (a total that does not follow from its rows, or two tables that differ). |
| `dispatchStatus` | property | ArrScheduleRow | For a power source, whether the form treats it as must-run (taken whatever its price) or dispatched in merit order (the forms code this 1 and 2) |
| `documentType` | property | ArrSourceTable, ArrSupportingDocument | Kind of document: audited accounts, tariff order, petition, business plan, capital investment plan, and similar. |
| `effect` | property | ArrBreakdownEntry, ArrLineItem | Whether a printed amount is added to or deducted from the total it belongs to (ADD, DEDUCT); the sign stays as printed. |
| `endTime` | property | ArrTimeBand | End of the stretch as hh:mm on the 24-hour clock; 24:00 for midnight at the end of the day |
| `energyPoint` | property | ArrLineItem | On a QUANTITY row of energy: where in the chain from generator to consumer the quantity is measured, so that the stages of an energy balance and the loss between them can be read in order |
| `energySource` | property | ArrScheduleRow | For a power source, the fuel or resource |
| `filingComponents` | property | ArrFiling | Parts of the petition or order when one case carries more than one (true-up, performance review, ARR, MYT), each with the fiscal years it covers |
| `filingMonth` | property | ArrFiling | Month the filing was submitted, for a filing the document dates by month only ("November 2025") |
| `filingReference` | property | ArrLineItem.sameMoneyAs, ArrRelatedFiling | ArrLineItem.sameMoneyAs: The `id` of the other ArrFiling payload that holds the same money; it should be listed in `relatedFilings`; ArrRelatedFiling: The `id` of the related ArrFiling payload |
| `footnote` | property | ArrBreakdownEntry, ArrLineItem | The note a form prints against one figure, with its marker ((A) actual, (S) estimated), copied as printed. |
| `fromYear` | property | ArrPeriodEntry | First fiscal year the figure covers |
| `givenBy` | property | ArrReasoning | Who gave the reason |
| `grossOrNetOfCapitalisation` | property | ArrLineItem | On an expense head (O&M, interest, employee cost and the like): whether the figure is printed before or after the expenses capitalised out of it are taken off |
| `includedIn` | property | ArrLineItem | lineItemId of the row that holds this row's amount, when amountStatus is INCLUDED_ELSEWHERE |
| `includes` | property | ArrLineItem | Other heads this line's amount already contains, so that a reader does not add them twice |
| `interSegmentTransfer` | property | ArrLineItem | True on a line that is a charge from one business of the licensee to another (transmission charges paid to the licensee's own transmission business), so it is taken out when the businesses are added ... |
| `kind` | property | ArrConsumerClass, ArrReasoning, ArrScheduleRow | ArrConsumerClass: class, voltage level, division or group; ArrScheduleRow: power source, capital scheme, loan, asset class, income head, funding source, obligation type, period, licensee or group; ArrReasoning: justification, objection, response, analysis, decision, assumption or method. |
| `label` | property | ArrPeriodEntry | The row as printed |
| `lender` | property | ArrScheduleRow | For a loan, the lender as printed |
| `licenceArea` | property | ArrFiling | Licence or supply area the filing covers, when one licensee files separately per area |
| `licenseeType` | property | ArrFiling | What kind of body the licensee is: a company, a government department (Goa, Puducherry, the north-eastern departments), a state electricity board, a statutory corporation, or a local body or deemed ... |
| `memorandum` | property | ArrLineItem | True on a line printed for information that the document leaves out of its totals (a return on capital employed the licensee computed on a query but did not claim) |
| `metric` | property | ArrLineItem.condition | What is measured, in the document's words |
| `norms` | property | ArrFiling | Norms the regulations fix and the filing works from (escalation and growth factors, repair and maintenance norm, working-capital months and days, spares, reference rate and spread, depreciation cap, ... |
| `normType` | property | ArrNorm | Which norm |
| `operator` | property | ArrLineItem.condition | How the measure is compared with the threshold: greater than, greater or equal, less than, less or equal, equal |
| `orderDate` | property | ArrFiling | Date of the Commission's order on this filing |
| `orderReference` | property | ArrCommissionReview, ArrDirective, ArrFiling, ArrFiscalYear, ArrLineItem, ArrReasoning, ArrYearReference | The tariff order (number and date) that a filing, fiscal-year entry, line, directive, reasoning or review refers to, as the document cites it. |
| `paidBy` | property | ArrLineItem | On a SUBSIDY row, the government or body that pays the subsidy, as the document names it |
| `parent` | property | ArrConsumerClass, ArrScheduleRow | Identifier of the group or class a consumer class or schedule row sits under, so the rows form a tree. |
| `periodEnd` | property | ArrFiscalYear, ArrYearReference | Last day the amounts of an entry cover, when the entry is for part of a fiscal year. |
| `periodEntries` | property | ArrFiling | Figures that belong to a span of fiscal years, not to one of them: a bridge of the revenue gap or of the capitalisation over the control period (a review order's "approved gap, plus capital ... |
| `periodEntryId` | property | ArrPeriodEntry | Identifier unique within the filing's `periodEntries`, kebab-case, referenced by `formula` |
| `periodRow` | property | ArrBreakdownEntry | rowId of a scheduleRow of kind PERIOD (a season, a time-of-day block, a month) the figure holds for, beside the class or row the entry names: the rate of a class in summer and in winter |
| `periodStart` | property | ArrFiscalYear, ArrYearReference | First day the amounts of an entry cover, when the entry is for part of a fiscal year. |
| `pooledAcross` | property | ArrLineItem | On a line whose breakdown holds the shares of every licensee of one pool (the Gujarat DISCOMs' power purchase, the Ahmedabad and Surat areas' common purchase), the licensees the pool is shared among, ... |
| `printedAs` | property | ArrBreakdownEntry, ArrLineItem | ArrLineItem: What the source cell printed, beside the reading in `amount` and `amountStatus`: BLANK (no mark), DASH (a dash), ZERO (0 or 0.00), NIL (the word nil), NA (NA, N.A., n/a); ArrBreakdownEntry: What the source cell printed for this entry, beside the reading in `amount` or `quantity` and `amountStatus`, as on a line item |
| `printedUnit` | property | ArrNorm, ArrQuantity, ArrSourceTable | The unit as the form prints it, kept beside the standard unit (or the table's unit line) so a reader can find the printed spelling. |
| `qualifier` | property | ArrConsumerClass | What else defines the class as printed, such as a consumption slab, load band, phase or metering ("Consumption <=50 units/month", "<100 kW", "Unmetered") |
| `quantity` | property | ArrBreakdownEntry, ArrLineItem | A non-money value with its unit, for rows of the form that are not amounts |
| `quantityBasis` | property | ArrLineItem | On a QUANTITY row of energy: how the quantity was measured, when the document gives the same energy on more than one basis |
| `rateOf` | property | ArrLineItem | On a line whose figure is a rate (a percentage or a charge per unit) of another line (a fuel surcharge as a percentage of the energy charge; a loss as a percentage of energy input): the lineItemId of ... |
| `reason` | property | ArrCommissionReview, ArrDeviation | The reason as printed: for a deviation, why the actual differs from the approved figure; for a commission review, the Commission's reason. |
| `reasoning` | property | ArrLineItem | The reasons the document gives for this line, in its own words and in the order printed |
| `reasoningText` | property | ArrReasoning | The reason as printed, shortened only by leaving out whole sentences that do not bear on the line |
| `regulationClause` | property | ArrLineItem, ArrNorm | Clause of the regulation that the document cites for a row or a norm. |
| `regulations` | property | ArrFiling | Tariff regulations the filing is made under |
| `relatedFilings` | property | ArrFiling | Other ArrFiling payloads of the same proceeding, such as the wires and retail supply parts of a combined filing, the licensees of a consolidated order, or the petition an order answers |
| `relation` | property | ArrRelatedFiling | How a related payload stands to this one: part of, has part, same proceeding, sibling order, depends on, answers, answered by, revises, revised by, follows, precedes. |
| `reply` | property | ArrDirective | The licensee's statement of compliance, as printed or summarised |
| `rowId` | property | ArrScheduleRow | Identifier unique within the filing, kebab-case, referenced by breakdown entries and `parent` |
| `sameMoneyAs` | property | ArrLineItem | Links this line to the line of another payload that holds the same money (an opening gap that is the closing gap of an earlier order, a licensee's cost that is a line of the generator's filing) |
| `scheduleRow` | property | ArrBreakdownEntry | rowId of an entry in the filing's `scheduleRows` |
| `scheduleRows` | property | ArrFiling | Rows of the schedules that stand below line items: generating stations and other power sources, capital schemes, loans, asset classes, heads of income, sources of funds, kinds of purchase obligation ... |
| `sha256` | property | ArrSupportingDocument | SHA-256 hash of the document file, in hexadecimal |
| `sharedWith` | property | ArrLineItem | Who this row's share of a gain or loss goes to |
| `shareFraction` | property | ArrLineItem | Fraction of a gain or loss this row passes on or keeps, as stated ("1/3", "2/3", "1/1" for passed in full) |
| `shareOf` | property | ArrLineItem | On a GAIN_LOSS_SHARING row: the lineItemId of the head whose controllable gain or loss (`deviation.controllableGainLoss`) it shares |
| `signConvention` | property | ArrLineItem, ArrPeriodEntry, ArrSourceTable | What a positive amount means on a gap row or a source table: a deficit or a surplus. |
| `slabMethod` | property | ArrLineItem | On a TARIFF_CHARGE row with slabs: TELESCOPIC - each slab's rate applies to the units in it; WHOLE_CONSUMPTION - the rate of the slab the total falls in applies to all units |
| `sourcePage` | property | ArrBreakdownEntry, ArrDirective, ArrLineItem, ArrReasoning, ArrSourceTable | Page, or sheet and cell range, of the source document that a line, table, directive or reasoning was read from. |
| `sourceParagraph` | property | ArrReasoning | Paragraph number the text is printed under, as printed ("para 4.7") |
| `sourceTable` | property | ArrBreakdownEntry, ArrDeviation, ArrLineItem, ArrNorm, ArrPeriodEntry, ArrReasoning, ArrTableColumn | The tableId of the entry in the filing's `sourceTables` that a line, breakdown entry, deviation, norm, reasoning or column is printed in. |
| `sourceTables` | property | ArrFiling | Tables or forms of the source document that the line items are taken from or that a discrepancy cites |
| `sourceType` | property | ArrScheduleRow | For a power source, who sells, or for a row that is not a seller, the arrangement (exchange, banking, deviation settlement) |
| `startTime` | property | ArrTimeBand | Start of the stretch as hh:mm on the 24-hour clock |
| `statedBy` | property | ArrFiscalYear, ArrPeriodEntry, ArrYearReference | Whose figures an entry holds: the licensee in its petition or the Commission in its order. |
| `subsidyScheme` | property | ArrLineItem | On a SUBSIDY row, the scheme or consumer group the subsidy is for, as the document names it |
| `subsidyStatus` | property | ArrLineItem | On a SUBSIDY row, whether the amount is announced by the government, received, owed from earlier years, or given beyond the announced amount |
| `successorOf` | property | ArrFiling | Licensees whose business, assets or regulatory assets this licensee took over in a restructuring, by name |
| `supersedes` | property | ArrFiscalYear | Identifies another fiscal-year entry of the same fiscal year in this filing, by the fields that distinguish entries of one year |
| `supportingDocuments` | property | ArrFiling | Documents the filing is built from or published with (audited accounts, earlier order, business plan, workbook) |
| `tableColumns` | property | ArrFiscalYear | Per source table, the heading and precision of the column this entry is read from, when they differ between the tables of one entry |
| `tableId` | property | ArrSourceTable | Identifier of the table, unique within the filing |
| `threshold` | property | ArrLineItem.condition | Value the measure is compared with, in `unit` |
| `timeBands` | property | ArrLineItem, ArrScheduleRow | Hours of the day, as start and end times, that a time-of-day charge or a time-of-day slot covers. |
| `title` | property | ArrRegulation, ArrSourceTable, ArrSupportingDocument | Title as printed or published: of a regulation with its year, a source table's caption, or a supporting document. |
| `toYear` | property | ArrPeriodEntry | Last fiscal year the figure covers; the same as `fromYear` for a single year |
| `treatment` | property | ArrCommissionReview | What the Commission did with a line in its order: allowed as claimed, allowed for now, modified, disallowed, deferred or not reviewed. |
| `uncontrollableGainLoss` | property | ArrDeviation | Gain or (loss) due to uncontrollable factors, as printed; absent, 0 and null as for controllableGainLoss |
| `url` | property | ArrSupportingDocument | Public address of the document |
| `validTo` | property | ArrLineItem | Last day the rate or charge applies, when it differs from the fiscal year's |

### Terms that reuse a published term

| Term | Published meaning (schemas) | Our use | Clash | Action |
|---|---|---|---|---|
| `name` (reused) | Name of the care-of / reference person used to disambiguate the customer. (EC, MD, ON) | ArrConsumerClass: Name as printed in the main category-wise table; ArrNorm: The norm as the regulation or the document names it; required with OTHER; ArrScheduleRow: Name as printed in the schedule | Yes. Published `name` is the name of a care-of or reference person (EC, MD, ON). v0.6 uses `name` for the printed name of a consumer class, a norm and a schedule row (ArrConsumerClass, ArrNorm, ArrScheduleRow). Same word, same type (string), different thing named. | Keep. `name` is a generic label inside a typed object (consumer class, norm, schedule row): the object says what is named, and `className`, `normName` and `rowName` would add nothing a reader needs. |
| `tariffCategoryCode` (reused) | Billing/tariff category code assigned by the utility. (EC, MD) | Tariff category code as printed ("LMV-1", "HTMD-1"); a row covering two codes holds both as printed ("LMV-7 & LMV-8") | No. Both are the tariff category code the utility prints; v0.6 reads it from the filing's class table. | Keep. |
| `unit` (reused) | kWh / kVAh / kvarh / kW / kvar / kVA / V / A / Hz / PF / NONE / INR / USD (EC, MD) | Standard unit of a non-money value, from units.json of this version, which gives each unit a dimension (energy, power, count, percent, ratio, energy-rate, demand-rate, time, reliability, length, ... | Partly. Published `unit` is a UnitOfMeasure string (kWh, kVA, INR ...) in EC and MD. v0.6 `unit` is a code from `units.json`, which keeps the same spelling for the same unit (kWh, kW, MU) and adds units tariff forms print (INR/kWh, %, index). Not a clash of meaning; the lists differ. | Keep. Say in the proposal that the lists differ and that `units.json` is a superset only where the spelling matches. |
| `validFrom` (reused) | ISO 8601 UTC date-time indicating when the authorization becomes valid. (EC, MDR) | First day the rate or charge applies, when it differs from the fiscal year's | Slight. Published `validFrom` is an ISO 8601 UTC date-time from which an authorisation is valid (EC, MDR). v0.6 `validFrom` is a date from which a rate or charge applies. | Keep; the description says date, not date-time. |
| `value` (reused) | The OBIS code (e.g. 1.0.1.8.0.255) or short code (e.g. kWh imp) representing the register. (EC, MD, MDR, ON) | ArrNorm: Value of the norm, in `unit` (percentage points for a percentage); ArrQuantity: The value as printed | Yes. Published `value` is the register code of a reading (OBIS or short code; number or string) in EC, MD, MDR, ON. v0.6 `value` is a number: a norm's value (ArrNorm) or a quantity (ArrQuantity). | Keep. `value` is a generic number inside ArrNorm and ArrQuantity, next to `unit`; `normValue` and `quantityValue` would repeat the object name. |
| `voltageLevel` (reused) | e.g. 33kV, 11kV, LT, DT. (ON) | ArrConsumerClass: Supply voltage as printed (e.g. 33kV, 11kV, LT, EHT), when the class or level states one; ArrNorm: Voltage level the value is set for, when it differs by level; ArrScheduleRow: Voltage level of the works or assets as printed (e.g. 33kV, 11kV, LT, EHT), when the schedule states one | No. Both name a supply voltage as printed (33kV, 11kV, LT). v0.6 carries it on a consumer class, a norm and a schedule row. | Keep. |
| `aggregation` (similar: aggregator) | Third-party flexibility / demand-response enrolment for this asset. Present when an aggregator is authorised to dispatch or observe the resource. Controllability flag is asset-level; the asset may still be observable even when controllable is false. (EC) | How the breakdown makes up the line's total | No, but the spelling is close. Published `aggregator` is a third-party demand-response enrolment object (EC). v0.6 `aggregation` says how a breakdown adds up to its line (SUM, PARTIAL, WEIGHTED_AVERAGE, SAME_FOR_ALL, NONE). | Keep; a reviewer who finds the two too close may prefer `breakdownMethod`. |
| `filingDueDate` (similar: filingDate) | Date the filing was submitted to the regulatory commission. (ARR) | Date by which the regulation or the Commission required this filing to be made | No. Published `filingDate` is the date a filing was submitted (ARR, v0.5); `filingDueDate` is the date it was required. `dueDate` was not used because the taxonomy defines it as the payment due date of a bill. | Keep. |
| `licenseeId` (similar: licensee) | Full name of the distribution licensee. (ARR) | IES identifier of the licensee, the did:web identity it publishes on its own domain | No. Published `licensee` is the name; this is the did:web identity of the same party. | Add as a new term. |
| `regulatoryCommissionId` (similar: regulatoryCommission) | SERC or Joint ERC that receives the filing. (ARR) | IES identifier of the Commission, the did:web identity it publishes on its own domain | No. Published `regulatoryCommission` is the name; this is the did:web identity of the same party. | Add as a new term. |
| `amount` (carried) | Amount in the filing's currency and unitScale. Null means the line item exists in the form but was not filed / not applicable. Negative values represent credits, deductions, or adjustments that reduce ARR. (ARR) | ArrDeviation: The deviation as printed (approved less actual, or the reverse; the check accepts either); ArrBreakdownEntry: Money amount for the class, for a line that holds money, in the filing's unitScale; ArrPeriodEntry: The figure in the filing's unitScale, with the sign as printed | No. ArrDeviation and ArrBreakdownEntry carry `amount` with the same meaning: money in the filing's currency and unitScale, sign as printed. | Keep. |
| `amountBasis` (carried) | AUDITED - actual costs verified by auditors APPROVED - amounts approved by the SERC in a tariff order PROPOSED - amounts requested by the DISCOM, pending SERC approval TRUED_UP - reconciled amounts after comparing actuals to approved NOT_FILED - placeholder year in a control period, no data yet (ARR) | ArrYearReference: amountBasis of the entry referred to; ArrPeriodEntry: What the figure represents, as for a fiscal-year entry, when the bridge mixes bases | No. ArrYearReference carries it to name another entry of the same year. | Keep. |
| `fiscalYear` (carried) | Fiscal year label. (ARR) | Fiscal year entry of that payload the line is in | No. A nested reference object carries it to name an entry of another payload. | Keep. |
| `formula` (carried) | Human-readable computation formula expressed as references to other lineItemIds. Only present on SUB_TOTAL and ARR items. (ARR) | How the figure is the sum or difference of other period entries, `id + id - id` over `periodEntryId`s | Slight. The v0.5 `formula` is a text over lineItemIds. ArrPeriodEntry.formula is the same kind of text over `periodEntryId`s, and is checked the same way. | Keep. |
| `lineItemId` (carried) | Stable identifier for this line item across years. Use kebab-case, e.g., "power-purchase-cost", "interest-working-cap". (ARR) | lineItemId of the line in that payload | No. A nested reference object carries it to name a line of another payload (`sameMoneyAs`). | Keep. |
| `serialNumber` (carried) | Manufacturer-assigned device serial number from the equipment nameplate. Distinct from id (which is the network-issued DID). (ARR, EC) | ArrBreakdownEntry: Serial of the class row as printed in the table; ArrPeriodEntry: Serial of the row as printed | Yes, and already in v0.5. The taxonomy lists `serialNumber` once, as the manufacturer's meter serial number (ARR, EC). ArrLineItem.serialNumber is the row number printed on a form; v0.6 adds ArrBreakdownEntry.serialNumber with the same row-number meaning. | Keep. Published in v0.5 with the row-number meaning; renaming it to `rowNumber` would break every published payload for a label inside a typed object. |
| `unitScale` (carried) | Scale of all amounts in the filing. (ARR) | Scale of the amounts of this table, when it differs from the filing's unitScale (a Rs lakh table in a Rs crore petition) | No. ArrSourceTable carries it with the same meaning for one table. | Keep. |

## Renamed terms

v0.6 is unpublished, so a word that the taxonomy defines otherwise is renamed in the schema output, as `text`
became `directiveText`.

| Was | Now | Published meaning of the old word | Why renamed |
|---|---|---|---|
| `ArrReasoning.text` | `reasoningText` | Free text of localities in an outage notice (ON) | The same collision as `ArrDirective.text` |
| `ArrCommissionReview.status` | `treatment` | Outage lifecycle state (ARR, MD, ON); `ArrFiling.status` already uses it for a third meaning | A review would have given the word a fourth reading; the values are unchanged |
| `ArrBreakdownEntry.period` | `periodRow` | An outage time window, an object (ON) | The word was also a different type; the new name says the value is the `rowId` of a PERIOD schedule row |

Kept, with the reason: `name` (of a consumer class, a norm, a schedule row) and `value` (of a norm or a quantity)
are generic labels inside typed objects, where the object says what is named; prefixed names would add nothing.
`serialNumber` is already published in v0.5 as the row number printed on a form; renaming it would break published
payloads. A reviewer who prefers `className`, `normName`, `rowName` or `rowNumber` can rename them in a breaking
version.

## Limits of this list

- It compares spelling, not meaning, except where a person has read the published definition. Only the terms in
  the second table were read against the published meaning. A new term could still duplicate a published
  concept under another name; the check cannot find that.
- Nested properties of inline objects (`condition.metric`, `condition.operator`, `condition.threshold`,
  `sameMoneyAs`) are counted as terms.
- The taxonomy page lists the published reference version of each family. Until v0.6 is published the page
  still shows v0.5 for ArrFiling; the new terms appear there only after publication.
- Controlled value lists kept outside the schema (`concepts.json`, `units.json`) are not terms of the
  taxonomy; their values are not listed here.
