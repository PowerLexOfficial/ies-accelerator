# ArrFiling

*A structured, machine-readable version of the Aggregate Revenue Requirement (ARR) filing a distribution licensee submits to its state electricity regulator.*

**Status:** Work in progress (current: **v0.5**; proposed: **v0.6**) · **Filed by** DISCOMs · **Received by** SERCs / Joint Electricity Regulatory Commissions

## What it records

One regulatory filing built from three nested models:

| Model | Purpose |
|-------|---------|
| `ArrFiling` | Root — filing ID, licensee, regulator, filing type (`MYT` / `ANNUAL` / `TRUE_UP` / `REVISED`), control period, currency (INR) + document-wide `unitScale`, status |
| `ArrFiscalYear` | One fiscal year — `yearType` (base / control-period / historical / previous / current / ensuing) crossed with `amountBasis` (audited / approved / proposed / trued-up / not-filed / estimated / provisional / normative / actual / counterfactual); `statedBy` says whose figures they are |
| `ArrLineItem` | One cost, revenue, subtotal or adjustment row — category and cross-DISCOM `subCategory`, form heading, amount (nullable; negative = credit), roll-up via `componentOf` and optional human-readable `formula` |

The shape absorbs real cross-state variation: MYT wide-format and long-run historical filings, differing line-item granularity (one O&M line vs. three), and cost heads that appear or consolidate across years — without forcing filers into one fixed table.

v0.6 adds supporting types for figures by consumer class and schedule row, true-up deviations and sharing, norms, the SERC's treatment of each line and the reasons for it, tariff charges, and directives, so the same record can also hold an order. Two controlled lists ship with it: `concepts.json` (line meanings) and `units.json` (units of non-money values).

## How things are identified

Plain regulatory references, not DIDs: the `filingId` the regulator already assigns, and stable kebab-case `lineItemId`s (`power-purchase-cost`) reused across fiscal years so lines can be compared year over year. Roll-ups are expressed through `componentOf` references rather than nesting. In v0.6 the DISCOM and the SERC may also be named by their IES `did:web` (`licenseeId`, `regulatoryCommissionId`), and a line by a `concept` id shared across DISCOMs.

## Standards basis

Each state's own **SERC tariff regulations** define the filing forms; ArrFiling's `category`/`subCategory` enums are an IES superset across them, still converging. No Indian or international standard predates a machine-readable ARR format — the gap this schema fills is structural. v0.6 field descriptions cite the section of the Electricity Act 2003 they rest on; dates and currency follow ISO 8601 and ISO 4217.

## How it fits together

The payload of the **[DISCOM Regulatory Filing](../../draft/use-cases/discom-regulatory-filing/README.md)** use case: the DISCOM (as provider) delivers the filing as a signed, schema-validated payload over the IES Beckn network to the SERC (as consumer), which ingests it directly instead of a PDF. Supporting workbooks ride as separate signed datasets linked by `filingId`; `supportingDocuments` can name them by URL and SHA-256 hash. Roll-ups, units and schedules are checked by the semantic validator in [`v0.6/validation/`](v0.6/validation/README.md).

## Open points

- The `category`/`subCategory` superset is expected to gain additions as more states are mapped; per-DISCOM mapping from finance-system categories needs sign-off before cross-DISCOM comparison.
- `formula` is optional and inconsistently populated — tooling that recomputes roll-ups must handle its absence.
- No DISCOM or SERC has used the proposed v0.6. It was tested by mapping public petitions and orders; not every SERC's formats have been mapped.
- Who governs additions to `concepts.json` and `units.json`.
- JSON-LD expansion of the examples of both versions fails, because of how the shared generator `scripts/generate_schema.py` writes the context.

## Versions

| Version | Status | Notes |
|---------|--------|-------|
| [v0.6](v0.6/README.md) | Proposed | Additive to v0.5: 19 new types, 196 new fields, semantic validator, controlled concepts and units |
| [v0.5](v0.5/README.md) | **Current** | Three relational models: ArrFiling, ArrFiscalYear, ArrLineItem |

For v0.6 see the [changelog](v0.6/CHANGELOG.md), the [migration note from v0.5](v0.6/MIGRATION_FROM_V0.5.md) and the [proposed taxonomy terms](v0.6/TAXONOMY_ADDITIONS.md).
