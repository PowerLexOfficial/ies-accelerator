# Validator checks

Generated from `CHECKS` in `validator.py` by `python validator.py --write-checks`; run it again after changing a check.

A check is **normative** when failing it makes a payload non-conformant: the validator reports ERROR and exits 1. A check is
**advisory** when it is guidance: WARN, or NOTE where the payload acknowledges it. Advisory findings never fail a run.

Level `ARITH` is a normative arithmetic check (a total that does not add, a calculation that does not hold). It is an ERROR
by default, a WARN with `--arithmetic=warn`, is off with `--arithmetic=off`, and is a NOTE (acknowledged) when the row carries a
`discrepancy` text saying the document itself is inconsistent there.

| Code | Kind | Level | What it finds | What to do |
|---|---|---|---|---|
| ARR000 | normative | ERROR | The file is not JSON, holds no filing or something other than an ArrFiling object, has no `fiscalYears` or `lineItems`, or the folder holds no JSON file. | Fix the JSON; validate against schema.json first. |
| ARR001 | normative | ERROR | A lineItemId appears twice in one fiscal-year entry. | Give each line of the entry its own id. |
| ARR002 | normative | ERROR | A lineItemId is not kebab-case. | Use lowercase letters, digits and single hyphens. |
| ARR003 | normative | ERROR | componentOf names a line that is not in the entry. | Name a lineItemId of the same fiscal-year entry. |
| ARR004 | normative | ERROR | The componentOf chain loops back on itself. | Break the loop; a total is never its own component. |
| ARR005 | normative | ERROR | formula, calculation or shareOf names a line that is not in the entry. | Correct the name or add the line. |
| ARR006 | advisory | WARN | A formula sits on a row that is neither a total nor built from other rows (free text, or ids that are not rows of the filing). | Use `calculation`, `particulars` or `reasoning` for a working in words; see Why ARR006 is relaxed. |
| ARR007 | normative | ERROR (arithmetic) | A row's amount differs from its formula by more than the worst-case rounding of its terms. | Check the figures; if the document itself is wrong, copy it and state it in `discrepancy`. |
| ARR007 | advisory | WARN | A row's amount differs from its formula by more than the likely rounding of many terms, but not the worst case. | Check the figures, or add `discrepancy`. |
| ARR008 | normative | ERROR (arithmetic) | A total's amount differs from the sum of its componentOf rows (memorandum rows are not summed) by more than the worst-case rounding. | Check the figures, the effect of each row, or add `discrepancy`. |
| ARR008 | advisory | WARN | As ARR007, for a total of componentOf rows: beyond the likely rounding, inside the worst case. | Check the figures, or add `discrepancy`. |
| ARR009 | advisory | WARN | A formula is not `id + id - id`, so it cannot be checked. | Rewrite it over line ids, or move the words to `particulars`. |
| ARR010 | normative | ERROR | Two entries of one fiscal year share amountBasis, statedBy, orderReference and period. | Tell them apart by statedBy, orderReference or period, or merge them. |
| ARR011 | advisory | WARN | The fiscal-year label is not `FY 2024-25`. | Write the label as FY YYYY-YY. |
| ARR012 | advisory | WARN | An MYT filing has no control period start and end. | Fill controlPeriodStart and controlPeriodEnd. |
| ARR013 | advisory | WARN | A NOT_FILED year carries amounts. | Use null for rows that were not filed. |
| ARR014 | advisory | WARN | An INCOME row is positive with no effect. | File it negative, or keep the printed sign and set effect DEDUCT. |
| ARR015 | normative | ERROR | One lineItemId has different category or subCategory in two years. | Keep one meaning per id, or use a new id. |
| ARR017 | advisory | WARN | componentOf names a row that is not a SUB_TOTAL, ARR or GAP, nor a head with its own `formula`. | Point at the total, state the head's `formula`, or leave componentOf out. |
| ARR018 | advisory | WARN | A row names a total in componentOf but is missing from the total's formula. | Add it to the formula, or remove componentOf. |
| ARR019 | advisory | WARN | A roll-up was not checked because a term has no amount (null is not zero). | Give the term an amount or an amountStatus that counts as nothing. |
| ARR020 | normative | ERROR | concept is not in concepts.json. | Use a listed concept or leave it out. |
| ARR021 | advisory | WARN | A row's category is not the concept's normal category. | Check the concept, or the row's category. |
| ARR022 | advisory | WARN | A formula adds a row whose effect is DEDUCT. | Subtract it in the formula. |
| ARR023 | advisory | WARN | An INCOME row has effect DEDUCT and a negative amount (taken off twice). | Make the amount positive with DEDUCT, or negative with no effect. |
| ARR024 | normative | ERROR | A QUANTITY row has an amount, or another row has a quantity. | Carry quantities in quantity and money in amount. |
| ARR024 | advisory | WARN | A QUANTITY row has neither quantity nor amountStatus. | Give the figure or the reason it is missing. |
| ARR025 | normative | ERROR | A row (or breakdown entry) has an amount and an amountStatus. | amountStatus explains a null amount; remove one. |
| ARR026 | advisory | WARN | A filing component names a year that is not in this or a related filing. | Correct componentYears or relate the filing that holds the year. |
| ARR028 | normative | ERROR | includedIn names a row that is not another line of the entry. | Name the row that holds the amount. |
| ARR028 | advisory | WARN | includedIn and INCLUDED_ELSEWHERE do not go together. | Set both, or neither. |
| ARR029 | advisory | WARN | Two totals of one year carry the same concept. | Only one total should carry it. |
| ARR030 | normative | ERROR | A sourceTable is not a tableId in sourceTables, or a tableId repeats. | List the table in sourceTables or correct the name. |
| ARR031 | advisory | WARN | A serialNumber is used twice in one table. | Check the serial against the table. |
| ARR033 | advisory | WARN | A regulation applies to a year not in the filing or its proceeding. | Correct appliesToYears. |
| ARR034 | normative | ERROR | relatedFilings points at the filing itself. | Point at another payload. |
| ARR035 | advisory | WARN | A field name of an unpublished v0.6 draft is used (regulation, component fiscalYears). | Use regulations, componentYears. |
| ARR036 | normative | ERROR (arithmetic) | A deviation's controllable and uncontrollable parts do not add to it. | Check the split, or add `discrepancy`. |
| ARR037 | normative | ERROR (arithmetic) | A deviation is not the difference from the entry comparedWith names. | Check both entries, or add `discrepancy`. |
| ARR038 | normative | ERROR | comparedWith is malformed or matches no entry or several. | Name amountBasis plus statedBy, orderReference or period so one entry matches. |
| ARR038 | advisory | WARN | A deviation is not checked because the entry has no comparedWith. | Add comparedWith. |
| ARR039 | normative | ERROR | consumerClasses is malformed (ids, parents, loops). | Give each class a unique classId and a parent that is a classId. |
| ARR040 | normative | ERROR | A breakdown is malformed: unknown or repeated class or row, or periodRow without a period row. | List every class or row in consumerClasses or scheduleRows; name each once. |
| ARR041 | advisory | WARN | A breakdown misses its total by more than the likely rounding of many entries, but not the worst case. | Check the figures, or add `discrepancy`. |
| ARR041 | normative | ERROR (arithmetic) | The entries of a breakdown do not add to the line total (or a group to its members) by more than the worst-case rounding. Not made on a line with pooledAcross. | Check the figures; set `pooledAcross` for a pool's shares, `aggregation` PARTIAL or NONE for partial lists, or `discrepancy` if the document is wrong. |
| ARR042 | normative | ERROR (arithmetic) | A weighted average lies outside the class values, or SAME_FOR_ALL classes differ. | Check the figures or aggregation, or add `discrepancy`. |
| ARR043 | normative | ERROR | A class carries amount on a QUANTITY line, or quantity on a money line. | Use quantity for QUANTITY lines and amount for money. |
| ARR043 | advisory | WARN | A class's unit differs from the line's; its group is not summed. | Use one unit per line. |
| ARR044 | normative | ERROR | scheduleRows is malformed (ids, parents, loops). | Give each row a unique rowId and a parent that is a rowId. |
| ARR045 | normative | ERROR | A breakdown mixes consumer classes and schedule rows, or a periodRow is not a PERIOD row. | Use two lines, or a row of kind PERIOD. |
| ARR046 | normative | ERROR (arithmetic) | A schedule row's closing or total does not follow from its own movements. | Check the row's figures, or add `discrepancy`. |
| ARR047 | normative | ERROR | A balance (SCHEDULE row) enters a revenue-requirement roll-up. | Keep balances out of ARR totals. |
| ARR048 | normative | ERROR | A time band starts and ends at the same time. | Give distinct start and end times. |
| ARR048 | advisory | WARN | A tariff charge lacks chargeType or timeBands, or its bands overlap. | Say which charge it is and its hours. |
| ARR049 | normative | ERROR | A directiveId repeats. | Use unique directiveIds. |
| ARR050 | normative | ERROR | category SCHEDULE and the balance sub-categories do not go together. | Use SCHEDULE for balances only, and balances only under SCHEDULE. |
| ARR051 | normative | ERROR | A unit is not in units.json, or OTHER has no printedUnit, or printedUnit contradicts unit. | Use a listed unit; for OTHER give printedUnit. |
| ARR052 | normative | ERROR | A QUANTITY row's unit is of the wrong kind for its sub-category. | Use a unit of the kind the sub-category takes. |
| ARR052 | advisory | WARN | A unit is not listed (so not checked), a charge is in an unusual unit, or a money head is a QUANTITY. | Prefer a listed unit; carry money in amount. |
| ARR053 | normative | ERROR | A unit is not of the concept's dimension. | Use a unit of the concept's dimension. |
| ARR054 | normative | ERROR | A breakdown entry's unit is not of the line's kind. | Use one kind of unit on a line. |
| ARR055 | advisory | WARN | A percentage looks like a fraction (every figure is below 1). | Multiply by 100, or keep a real sub-1 figure and mark it as printed in per cent (head, `printedUnit` or the source table's `printedUnit` says %); see Why ARR055 is relaxed. |
| ARR056 | advisory | WARN | A schedule row sits under the wrong kind of parent, carries an attribute of another kind, or sits below a line it does not suit. | Check the row's kind and parent. |
| ARR057 | normative | ERROR | A formula leads back to its own row. | A row is not a term of its own total. |
| ARR058 | normative | ERROR | controlPeriodEnd is before controlPeriodStart, or periodEnd before periodStart. | Correct the dates. |
| ARR059 | advisory | WARN | A TRUED_UP year has no statedBy, or an ENSUING_YEAR is audited, actual or trued up. | Say who stated it; ensuing years are not yet over. |
| ARR060 | normative | ERROR (arithmetic) | An opening balance differs from the closing balance carriedFrom names. | Check the two years, or add `discrepancy`. |
| ARR060 | advisory | WARN | carriedFrom names a line the year before does not hold, in an entry of the same basis. | Correct the name. |
| ARR061 | normative | ERROR (arithmetic) | A calculation's result differs from the line's figure by more than the printed precision of its factors allows (see the grammar below). | Check the factors, or add `discrepancy`. |
| ARR061 | advisory | WARN | A calculation is not checked (outside the grammar, a term with no figure, a division by zero, a figure too large, or entries not worked row by row), or it is off by more than 1 per cent per factor though the printed precision of a factor (a whole-number percentage) would allow it. | Rewrite in the grammar, or add the missing figure, or check the figures, or add `discrepancy`. |
| ARR062 | normative | ERROR (arithmetic) | A sharing line is not its fraction of the controllable gain or loss. | Check the fraction, or add `discrepancy`. |
| ARR063 | advisory | WARN | The shares of one head do not add to one. | Check the shares. |
| ARR064 | normative | ERROR | norms is malformed, or a norm's unit does not suit its type. | Use a unit of the kind the norm type takes. |
| ARR064 | advisory | WARN | A norm of type OTHER has no name. | Say what the norm is. |
| ARR065 | advisory | WARN | A norm is given twice for the same year, voltage level and asset class. | Keep one. |
| ARR066 | normative | ERROR | validTo is before validFrom. | Correct the dates. |
| ARR067 | advisory | WARN | A roll-up adds lines from tables of different unitScale. | Convert, or note the scales. |
| ARR068 | normative | ERROR | supersedes is malformed or does not match exactly one other entry of the year. | Name amountBasis, statedBy, orderReference or period so one entry matches. |
| ARR069 | advisory | WARN | An inter-segment transfer has no businessSegment. | Say which business it belongs to. |
| ARR070 | advisory | WARN | grossOrNetOfCapitalisation is on a row that is not an expense head. | Leave it off. |
| ARR071 | normative | ERROR | A line includes itself. | Remove the self-reference. |
| ARR071 | advisory | WARN | includes names a head twice, or one that is a separate term of the same total. | Name each head once; do not add what a line already includes. |
| ARR072 | advisory | WARN | A line's orderReference is the year's own. | Leave it out unless the line is decided under a different order. |
| ARR073 | normative | ERROR | filingMonth is not YYYY-MM or does not hold filingDate. | Correct the month or the date. |
| ARR074 | normative | ERROR | A row's decimals is not a whole number from 0. | Give the decimal places the row prints. |
| ARR075 | normative | ERROR | sameMoneyAs points at this payload. | Use includedIn, formula or carriedFrom inside one payload. |
| ARR075 | advisory | WARN | sameMoneyAs names a payload not in relatedFilings. | List it in relatedFilings. |
| ARR076 | normative | ERROR | A breakdown entry's calculation names the entry's own line. | Work from other lines. |
| ARR077 | advisory | WARN | A gap amount that is not zero has no signConvention on the line or its table. | Say whether a positive gap is a deficit or a surplus. |
| ARR078 | advisory | WARN | A closing gap is not the opening plus the year plus carrying cost, or the roll-forward was not checked (a term missing, doubled or without an amount or sign, or the closing gap takes other rows). | Check the roll-forward, or add `discrepancy`; where it was not checked, give the missing term its concept, amount and `signConvention`. |
| ARR078 | advisory | NOTE | The same, acknowledged by a discrepancy. | None. |
| ARR079 | normative | ERROR | A disallowedAmount other than 0 is set on a line the Commission ACCEPTED. | Remove it or change the treatment. |
| ARR080 | advisory | WARN | A MODIFIED or DISALLOWED line has no reason. | Quote the Commission's reason. |
| ARR081 | advisory | WARN | directiveId is not a directive of the filing. | List the directive or correct the id. |
| ARR082 | advisory | WARN | disallowedAmount is not claimed less approved (the claim against the latest approval; two approvals are told apart by `supersedes`). | Set disallowedAmount to the difference, correct the entry, or add `discrepancy`. |
| ARR082 | advisory | NOTE | The same, acknowledged by a discrepancy. | None. |
| ARR083 | advisory | WARN | A line with pooledAcross has an amount that is neither the sum of its entries nor one of them. | Put this licensee's share or the pool total in amount. |
| ARR084 | advisory | WARN | A COUNTERFACTUAL entry has no assumption. | Say what the what-if assumes. |
| ARR085 | normative | ERROR | A period entry has a bad or repeated id, a span that runs backwards, an amount with an amountStatus, or a formula naming an unknown or its own id. | Correct the entry. |
| ARR085 | advisory | WARN | A period entry's formula is not `id + id - id`. | Rewrite it over periodEntryIds. |
| ARR086 | normative | ERROR (arithmetic) | A period entry's amount differs from its formula (a bridge that does not add up). | Check the terms, or add `discrepancy`. |
| ARR086 | advisory | WARN | A bridge is not checked because a term has no figure. | Give the term a figure. |
| ARR087 | advisory | WARN | A formula adds a memorandum line. | Drop the term, or clear memorandum. |
| ARR088 | advisory | WARN | printedAs contradicts the reading (ZERO with a non-zero figure; a blank, dash, nil or NA with a figure). | Correct the reading or printedAs. |
| ARR089 | advisory | WARN | A cost line's treatment does not match its numbers: ACCEPTED with the approved amount not the claimed, or MODIFIED or DISALLOWED with the two equal. | Set the treatment the numbers show, or correct the amount. |
| ARR090 | advisory | WARN | disallowedAmount is on a line that is not a cost (a gap, revenue, income, subsidy or quantity). | Remove it; the line's own amount carries the Commission's figure. |
| ARR091 | advisory | WARN | `rateOf` names a line that is not in this filing (it may be in a related filing). | Correct the id, or ignore where the other line is printed in a related filing of the proceeding. |

## Why ARR006 is relaxed

ARR006 once warned on every `formula` outside a SUB_TOTAL, ARR or GAP row. Real forms print a head (operation and maintenance,
interest and finance charges) as one line that the same form builds from component rows, and the formula is the true statement
of that build; ARR007 then checks it. So a formula is accepted on any row that has `componentOf` children, or whose terms
are all other rows of the filing. It still warns when the formula cannot be a sum of rows of the year (free text, or ids that
are not lines): such a working belongs in `calculation`, `particulars` or `reasoning`. Fixtures: `valid_v06_head_from_components.json`
(must pass), `invalid_formula_on_plain_row.json` (must still warn).

## Why ARR055 is relaxed

ARR055 warns when every percentage of a line is below 1, because a fraction (0.125) filed for 12.5 per cent is the commonest
unit mistake. But some printed figures really are below 1 per cent (a transmission loss of 0.55 %, a bad-debt rate of 0.4044 %),
and a value alone cannot tell the two apart. The warning is therefore not made when the document itself says the figure is a
percentage: the line's `head` contains `%`, `per cent` or `percent` ("Intra-State Transmission Loss (%)"), or a quantity's
`printedUnit`, or the `printedUnit` of the line's source table, does. A `discrepancy` text on the line also silences it (kept
for payloads written before this rule; it is not the proper field, since `discrepancy` says the document contradicts itself).
A fraction filed under a head or table that says nothing about per cent still warns. Fixtures: `valid_v06_subunit_percentage.json`
and `valid_v06_subunit_percentage_head.json` (must pass), `invalid_fraction_percentage.json` (must still warn).

## Why ARR041 does not apply to a pooled line

The Gujarat orders print one table for the four State DISCOMs together; the licensee's own line is its share and the shares add
to the pool, not to the licensee's line. `pooledAcross` on the line names the pool; ARR041 is then not made, and ARR083 checks that
the line's amount is the pool total or one of the shares.

## The `calculation` expression

The text of `calculation` on a line, and on a breakdown entry, must be of this grammar (EBNF; spaces are free around `*`, `/`, `(`,
`)` and `,`). In an expression a term has no gross-up, and a term added with ` + ` ends in `/ 2`. ` + ` and ` - ` between terms need a
space on each side, so `a-b` is one id. A number that is also a lineItemId is read as the line. At most 500 characters.

```
calculation = expression | term
expression  = term , ( " + " | " - " ) , term , { ( " + " | " - " ) , term }
term        = product , [ quotient ]
product     = factor , { "*" , factor }
factor      = number | id | "avg(" , id , "," , id , ")"
quotient    = "/" , divisor , { "/" , divisor } | "/" , "(" , "1" , "-" , id , ")"
divisor     = number | id
number      = digit , { digit } , [ "." , digit , { digit } ]
id          = word , { "-" , word }
word        = ( "a".."z" | "0".."9" ) , { "a".."z" | "0".."9" }
```

Examples: `rate * balance`; `rate * avg(opening, closing)`; `sales / (1 - loss)`; `a * b - c`; `opening + additions / 2`;
`avg(a, b) - c`; `units * 1.05`.

Percent rules. A line whose unit is `%` enters a calculation as a fraction (10 is 0.1). The result is compared with the line's
printed figure as it stands, so a money result is not scaled. A difference of lines that are all `%`, into a `%` line, is compared
as fractions on both sides. A product of `%` lines into a `%` line cannot be written in percentage points; file it as a
fraction (ARR055 then warns) or leave `calculation` out.

Checked (ARR061): the result against the figure, within half a unit of the last printed digit of each term (`decimals` of the entry
or of the table column). Wrong: ARR061 error; acknowledged by `discrepancy`: note.

Not checked, and only warned (ARR061): text outside the grammar; a term with no figure (null is not zero); a division by a constant
zero or by a line that is zero; a figure too large to work. A name that is not a lineItemId of the year is an error (ARR005), and the
entry's own line in an entry calculation is an error (ARR076). Nothing is checked about whether the calculation is the right method.
