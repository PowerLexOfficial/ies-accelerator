# Migrating ArrFiling payloads from v0.5 to v0.6

## Short answer

A payload that validates against the v0.5 `schema.json` and uses only the fields v0.5 declares also validates against the v0.6 `schema.json`, with no change to its content. Nothing has to be done to it to pass the v0.6 JSON Schema.

Conformance to v0.6 is wider than the JSON Schema: v0.6 also ships a semantic validator, and its normative checks (level `ERROR`) apply to every v0.6 payload. A v0.5 payload whose totals do not add up passes the schema and fails the validator. The published v0.5 example is such a payload (see [The example file](#the-example-file) below).

## What was checked

1. **The two schemas, side by side.** Every type, field, type constraint, enum and `required` list of `schemas/ArrFiling/v0.5/schema.json` was compared with `schemas/ArrFiling/v0.6/schema.json`. Result:
   - all 3 v0.5 types and all 32 v0.5 fields are present in v0.6, with the same names;
   - every v0.5 enum value is present in v0.6;
   - no type constraint is narrowed. `serialNumber` widens from integer to integer or text;
   - the `required` lists of `ArrFiling` and `ArrFiscalYear` are unchanged; `ArrLineItem` drops `head` from its list;
   - neither schema sets `additionalProperties`, and the only combinator v0.6 adds (`oneOf` on `ArrBreakdownEntry`) sits inside a new type.
2. **The v0.5 example against the v0.6 schema.** `python scripts/validate_schema.py schemas/ArrFiling/v0.6/schema.json schemas/ArrFiling/v0.5/examples` passes for both filings in `arr_filings.json`.
3. **The v0.5 example against the v0.6 validator.** `python schemas/ArrFiling/v0.6/validation/validator.py schemas/ArrFiling/v0.5/examples/arr_filings.json` reports 25 errors and 16 warnings and exits 1.

One case is not covered by "additive". v0.5 did not forbid fields it does not declare. A v0.5 payload that used such a field under a name v0.6 now declares (`concept`, `quantity`, `effect` and so on) must meet the v0.6 definition of that field.

## Steps

1. **Context.** Set `@context` to `https://india-energy-stack.github.io/ies-accelerator/schemas/ArrFiling/v0.6/context.jsonld`. `@context` is a plain string in both schemas, so this does not affect schema validation. JSON-LD expansion does not work with either context at present (see the [changelog](./CHANGELOG.md#id-11.-known-issues)).
2. **Schema.** Validate against the v0.6 `schema.json`. A payload that passed v0.5 passes.
3. **Semantic checks.** Run `validation/validator.py` on the payload and clear every `ERROR`. Arithmetic errors (ARR007, ARR008 and the other checks marked "arithmetic" in [`CHECKS.md`](./validation/CHECKS.md)) mean a total does not equal its terms. Correct the figure where it was mis-keyed. Where the source document itself is inconsistent, keep the printed figure and say so in `discrepancy`; the finding then becomes a `NOTE`.
4. **Optional.** Use the new fields where the source document gives the information: `statedBy` on each fiscal-year entry, `concept` on lines, `sourceTable` and `sourcePage`, `quantity` for non-money rows, `breakdown` for class and schedule detail. None is needed to stay valid.

## Changes a consumer of payloads must allow for

The schema change is additive for a producer of v0.5 payloads. It is not neutral for software that reads payloads, because v0.6 payloads can carry content that v0.5 payloads could not.

| Change | What a reader must do |
|---|---|
| New enum values in `status`, `yearType`, `amountBasis`, `category` and `subCategory` | Accept values it does not know, such as `NOT_DETERMINED`, `ENSUING_YEAR`, `COUNTERFACTUAL` or `QUANTITY`. |
| `head` is optional | Not assume every line has a heading. |
| `serialNumber` may be text | Accept `"4.a"` or `"A"` as well as integers. |
| A fiscal year may appear in several entries | Tell entries apart by `fiscalYear`, `amountBasis`, `statedBy`, `orderReference`, `periodStart` and `periodEnd`, not by `fiscalYear` alone (ARR010 rejects two entries that share all of them). |
| Deductions | Read `effect`. v0.5 files a deduction as a negative amount; v0.6 also accepts the printed positive amount with `effect: DEDUCT`. A sum that ignores `effect` is wrong on v0.6 payloads. One row uses one of the two conventions, not both (ARR023 warns on an `INCOME` row that is negative and `DEDUCT`). |
| Gap rows | Read `signConvention` before comparing two gap amounts. The amount is kept as printed. |
| `QUANTITY` rows | Expect `amount: null` with the figure in `quantity`. They are not money and are not summed. |
| `SCHEDULE` rows | Expect balances (capital work in progress, loans, receivables) that never enter an ARR roll-up (ARR047). |
| `memorandum` lines | Leave them out of totals. |

## Names that are not v0.5 renames

v0.6 introduces the names `reasoningText` (on `ArrReasoning`), `treatment` (on `ArrCommissionReview`), `periodRow` (on `ArrBreakdownEntry`) and `directiveText` (on `ArrDirective`). They sit on types that v0.5 does not have, so no v0.5 payload uses the fields they name. Earlier drafts of v0.6, which were not published, used `text`, `status`, `period` and `text` for the same fields; the new names avoid reusing a published IES term with another meaning. In the same way `regulations` and `componentYears` replace a single `regulation` text and a component's `fiscalYears` from those drafts; the validator warns (ARR035) when a payload uses the draft names. A payload written against an unpublished draft must rename these fields; a v0.5 payload is not affected.

## The example file

`examples/arr_filings.json` of v0.6 is the v0.5 file with two kinds of change and no other:

- `@context` of both filings points at the v0.6 context.
- 25 subtotal and ARR amounts that did not equal their own formulas are recomputed from their terms. Under the v0.6 validator the v0.5 file gives 24 ARR007 errors (amount differs from its formula) and one ARR008 error (amount differs from the sum of its components). The v0.6 copy gives none.

| Filing | Fiscal year | Line | v0.5 amount | v0.6 amount |
|---|---|---|---|---|
| `ABRC/ARR/XXDCL/MYT/2024-29` | FY 2023-24 | `network-and-sldc-cost` | 4574.13 | 2835.18 |
| | FY 2023-24 | `aggregate-arr` | 7251.77 | 20810.96 |
| | FY 2024-25 | `network-and-sldc-cost` | 5077.75 | 2951.39 |
| | FY 2024-25 | `supply-cost` | 7277.36 | 7228.81 |
| | FY 2024-25 | `aggregate-arr` | 30111.89 | 10180.2 |
| | FY 2025-26 | `network-and-sldc-cost` | 3657.42 | 5424.37 |
| | FY 2025-26 | `supply-cost` | 10537.44 | 18499.97 |
| | FY 2025-26 | `aggregate-arr` | 15110.2 | 23924.34 |
| | FY 2026-27 | `network-and-sldc-cost` | 3997.86 | 2306.09 |
| | FY 2026-27 | `supply-cost` | 13964.48 | 12735.51 |
| | FY 2026-27 | `aggregate-arr` | 36623.27 | 15041.6 |
| `JXRC/ARR/YYED/HISTORICAL/2012-2024` | FY 2011-12 | `net-arr` | 1892.41 | 739.25 |
| | FY 2012-13 | `net-arr` | 1086.07 | 808.96 |
| | FY 2013-14 | `net-arr` | 1212.25 | 1599.63 |
| | FY 2014-15 | `net-arr` | 1854.02 | 455.72 |
| | FY 2015-16 | `net-arr` | 1013.38 | 2480.26 |
| | FY 2016-17 | `net-arr` | 2106.04 | 2092.35 |
| | FY 2017-18 | `net-arr` | 2760.65 | 626.14 |
| | FY 2018-19 | `net-arr` | 1655.66 | 1228.53 |
| | FY 2019-20 | `net-arr` | 1243.32 | 2084.22 |
| | FY 2020-21 | `net-arr` | 1228.67 | 2963.49 |
| | FY 2021-22 | `net-arr` | 2064.83 | 1299.15 |
| | FY 2022-23 | `total-revenue-requirement` | 1637.61 | 2694.8 |
| | FY 2022-23 | `net-arr` | 2525.21 | 2642.35 |
| | FY 2023-24 | `net-arr` | 4965.08 | 4705.4 |

The figures of both filings are illustrative. The recomputed totals make the file consistent with its own formulas; they are not taken from any order.

The 16 warnings are the same for both files and are left as published: 13 ARR019 (a roll-up not checked because a term is null), two ARR013 (the `NOT_FILED` years FY 2027-28 and FY 2028-29 carry amounts of 0 where v0.6 expects `null` with `amountStatus`) and one ARR014 (an `INCOME` row filed positive without `effect`).

## Not covered

- Moving a v0.6 payload back to v0.5. v0.5 does not define the new fields, so a v0.5 reader ignores them; a payload that uses a new enum value, a text `serialNumber` or a line without `head` does not validate against v0.5.
- JSON-LD expansion of v0.5 or v0.6 payloads.
