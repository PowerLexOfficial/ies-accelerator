#!/usr/bin/env python3
"""Semantic checks for ArrFiling payloads that JSON Schema cannot express.

Usage: validator.py <file.json | directory> [--arithmetic=error|warn|off]
       validator.py --write-checks     (rewrite CHECKS.md from the table below)

A file may hold one ArrFiling object or an array of them. Structural validity is
checked separately against schema.json; this script checks references between line
items, roll-up arithmetic and the filing-level conventions described in the schema.
Exit code 1 if any ERROR is reported.

Every check is either normative or advisory.
  normative  failing it makes the payload non-conformant: ERROR (level ARITH for the arithmetic
             checks, which --arithmetic=warn turns into WARN and a `discrepancy` text into NOTE).
  advisory   guidance: WARN, or NOTE where the payload acknowledges it. Never fails a run.
The table CHECKS (code, level, kind, what it finds, what to do) lists them all; CHECKS.md is
generated from it, and so is the grammar of `calculation` (CALCULATION_EBNF). Code, kind and level of each:

  Code    Kind        Level
  ARR000  normative   ERROR
  ARR001  normative   ERROR
  ARR002  normative   ERROR
  ARR003  normative   ERROR
  ARR004  normative   ERROR
  ARR005  normative   ERROR
  ARR006  advisory    WARN
  ARR007  normative   ARITH
  ARR007  advisory    WARN
  ARR008  normative   ARITH
  ARR008  advisory    WARN
  ARR009  advisory    WARN
  ARR010  normative   ERROR
  ARR011  advisory    WARN
  ARR012  advisory    WARN
  ARR013  advisory    WARN
  ARR014  advisory    WARN
  ARR015  normative   ERROR
  ARR017  advisory    WARN
  ARR018  advisory    WARN
  ARR019  advisory    WARN
  ARR020  normative   ERROR
  ARR021  advisory    WARN
  ARR022  advisory    WARN
  ARR023  advisory    WARN
  ARR024  normative   ERROR
  ARR024  advisory    WARN
  ARR025  normative   ERROR
  ARR026  advisory    WARN
  ARR028  normative   ERROR
  ARR028  advisory    WARN
  ARR029  advisory    WARN
  ARR030  normative   ERROR
  ARR031  advisory    WARN
  ARR033  advisory    WARN
  ARR034  normative   ERROR
  ARR035  advisory    WARN
  ARR036  normative   ARITH
  ARR037  normative   ARITH
  ARR038  normative   ERROR
  ARR038  advisory    WARN
  ARR039  normative   ERROR
  ARR040  normative   ERROR
  ARR041  advisory    WARN
  ARR041  normative   ARITH
  ARR042  normative   ARITH
  ARR043  normative   ERROR
  ARR043  advisory    WARN
  ARR044  normative   ERROR
  ARR045  normative   ERROR
  ARR046  normative   ARITH
  ARR047  normative   ERROR
  ARR048  normative   ERROR
  ARR048  advisory    WARN
  ARR049  normative   ERROR
  ARR050  normative   ERROR
  ARR051  normative   ERROR
  ARR052  normative   ERROR
  ARR052  advisory    WARN
  ARR053  normative   ERROR
  ARR054  normative   ERROR
  ARR055  advisory    WARN
  ARR056  advisory    WARN
  ARR057  normative   ERROR
  ARR058  normative   ERROR
  ARR059  advisory    WARN
  ARR060  normative   ARITH
  ARR060  advisory    WARN
  ARR061  normative   ARITH
  ARR061  advisory    WARN
  ARR062  normative   ARITH
  ARR063  advisory    WARN
  ARR064  normative   ERROR
  ARR064  advisory    WARN
  ARR065  advisory    WARN
  ARR066  normative   ERROR
  ARR067  advisory    WARN
  ARR068  normative   ERROR
  ARR069  advisory    WARN
  ARR070  advisory    WARN
  ARR071  normative   ERROR
  ARR071  advisory    WARN
  ARR072  advisory    WARN
  ARR073  normative   ERROR
  ARR074  normative   ERROR
  ARR075  normative   ERROR
  ARR075  advisory    WARN
  ARR076  normative   ERROR
  ARR077  advisory    WARN
  ARR078  advisory    WARN
  ARR078  advisory    NOTE
  ARR079  normative   ERROR
  ARR080  advisory    WARN
  ARR081  advisory    WARN
  ARR082  advisory    WARN
  ARR082  advisory    NOTE
  ARR083  advisory    WARN
  ARR084  advisory    WARN
  ARR085  normative   ERROR
  ARR085  advisory    WARN
  ARR086  normative   ARITH
  ARR086  advisory    WARN
  ARR087  advisory    WARN
  ARR088  advisory    WARN
  ARR089  advisory    WARN
  ARR090  advisory    WARN
  ARR091  advisory    WARN
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\Z")   # \Z, not $: a trailing newline is not a valid id
FISCAL_YEAR = re.compile(r"^FY ([0-9]{4})-([0-9]{2})\Z")
ROLLUP_CATEGORIES = ("SUB_TOTAL", "ARR", "GAP")
# A null amount with one of these statuses contributes nothing to a roll-up; NOT_FILED is unknown.
BUNDLE = ("PART_OF", "HAS_PART", "SAME_PROCEEDING")
NOTHING_HERE = ("NOT_APPLICABLE", "INCLUDED_ELSEWHERE")
# Breakdown entries of these QUANTITY rows are not summed unless the line says how (aggregation).
NOT_ADDITIVE = ("RATE", "PERFORMANCE", "TARIFF_CHARGE", "SERVICE_STANDARD")
# a quantity in one of these kinds of unit is not a sum of its parts (a plant load factor of 80 % over stations at 85 % and 75 %)
NOT_ADDITIVE_DIMENSIONS = ("percent", "ratio", "heat-rate", "calorific-value", "energy-rate", "demand-rate", "fuel-price", "reliability", "index")
# Sub-categories of balances and capital spending: rows of a supporting schedule, never a cost of the year.
BALANCES = ("CAPITAL_EXPENDITURE", "WORK_IN_PROGRESS", "FIXED_ASSETS", "LOAN", "EQUITY", "CAPITAL_CONTRIBUTION", "RECEIVABLES", "WORKING_CAPITAL")


def load_concepts() -> dict[str, dict]:
    path = Path(__file__).resolve().parent.parent / "concepts.json"
    try:
        return {c["id"]: c for c in json.loads(path.read_text(encoding="utf-8"))["concepts"]}
    except (OSError, ValueError, KeyError):
        return {}


CONCEPTS = load_concepts()


def load_units() -> dict[str, str]:
    """units.json of this version: unit code -> dimension."""
    path = Path(__file__).resolve().parent.parent / "units.json"
    try:
        return {u["code"]: u["dimension"] for u in json.loads(path.read_text(encoding="utf-8"))["units"]}
    except (OSError, ValueError, KeyError):
        return {}


def unit_key(text) -> str:
    """A unit's spelling reduced for matching: lower case, no spaces, no full stops ("Rs. / kWh" = "rs/kwh")."""
    return "".join(str(text).lower().split()).replace(".", "")


def load_unit_names() -> dict[str, str]:
    """Every spelling units.json lists (codes and aliases, reduced by unit_key) -> unit code."""
    path = Path(__file__).resolve().parent.parent / "units.json"
    try:
        return {unit_key(n): u["code"] for u in json.loads(path.read_text(encoding="utf-8"))["units"] for n in (u["code"], *u.get("aliases", []), *u.get("converted", {}))}
    except (OSError, ValueError, KeyError):
        return {}


UNITS = load_units()
UNIT_NAMES = load_unit_names()
# the dimensions a QUANTITY row's unit may have, by sub-category; a sub-category not listed takes any unit
UNIT_DIMENSIONS = {"ENERGY": ("energy",), "PERFORMANCE": ("percent", "ratio", "time"), "RATE": ("energy-rate", "demand-rate", "percent", "ratio"),
                   "SERVICE_STANDARD": ("reliability", "time", "percent", "count", "ratio"), "RENEWABLE_PURCHASE_OBLIGATION": ("energy", "percent", "power"),
                   "DISTRIBUTED_GENERATION": ("power", "energy", "count", "percent"), "DEMAND_SIDE_MANAGEMENT": ("energy", "power", "count", "percent"),
                   "CAPACITY": ("power", "percent"), "STATION_PERFORMANCE": ("percent", "heat-rate", "calorific-value", "fuel-price"), "FUEL": ("heat", "mass")}
# sub-categories that are money heads of the year: a QUANTITY row under them has no unit dimension that fits
MONEY_HEADS = ("PRE_VESTING", "LOSS_ON_RETIREMENT")
# lines a gross/net-of-capitalisation flag can sit on: expense heads and the totals of them
EXPENSE_CATEGORIES = ("FIXED", "VARIABLE", "SUB_TOTAL", "ARR", "ADJUSTMENT")
CHARGE_DIMENSIONS = {"ENERGY_CHARGE": ("energy-rate",), "FUEL_SURCHARGE": ("energy-rate",), "WHEELING_CHARGE": ("energy-rate",),
                     "CROSS_SUBSIDY_SURCHARGE": ("energy-rate",), "ADDITIONAL_SURCHARGE": ("energy-rate",),
                     "BANKING_CHARGE": ("energy-rate", "percent"), "ELECTRICITY_DUTY": ("energy-rate", "percent"),
                     "FIXED_CHARGE": ("demand-rate",), "DEMAND_CHARGE": ("demand-rate",), "TIME_OF_DAY": ("energy-rate", "percent")}


def check_units(item: dict, here: str, report: Report) -> None:
    """Units of a line and of its breakdown entries: from the list, of the kind the row's sub-category
    and concept need, of one kind within a line, and percentages in percentage points (ARR051 to ARR055)."""
    def unit_of(holder):
        quantity = holder.get("quantity") if isinstance(holder, dict) else None
        return quantity if isinstance(quantity, dict) and isinstance(quantity.get("unit"), str) else None
    entries = [e for e in item.get("breakdown") or [] if isinstance(e, dict)] if isinstance(item.get("breakdown"), list) else []
    own = unit_of(item)
    held = ([("", own)] if own else []) + [(f" {e.get('consumerClass') or e.get('scheduleRow')}", unit_of(e)) for e in entries if unit_of(e)]
    sub = item.get("subCategory") if isinstance(item.get("subCategory"), str) else None
    concept = (CONCEPTS.get(item["concept"]) or {}) if isinstance(item.get("concept"), str) else {}
    charge = item.get("chargeType") if isinstance(item.get("chargeType"), str) else None
    if item.get("category") == "QUANTITY" and sub in MONEY_HEADS and held:
        report.add("WARN", "ARR052", here, f"a {sub} row is a money head of the year and takes no unit; carry its figure in amount on a FIXED row, not as a QUANTITY")
    listed = [UNITS.get(q["unit"]) for _, q in held if q["unit"] != "OTHER" and UNITS.get(q["unit"])]
    # the kind every entry must be: the line's own; where the line prints no figure, the first entry's
    line_unit = own["unit"] if own else next((q["unit"] for _, q in held if q["unit"] != "OTHER" and UNITS.get(q["unit"])), None)
    line_dimension = None if (own and own["unit"] == "OTHER") else (listed[0] if listed else None)
    for where, quantity in held:
        unit, dimension = quantity["unit"], UNITS.get(quantity["unit"])
        printed = quantity.get("printedUnit")
        named = UNIT_NAMES.get(unit_key(printed)) if isinstance(printed, str) else None
        if named and named != unit:   # the printed spelling is itself a listed unit, and not this one
            report.add("ERROR", "ARR051", here + where, f"printedUnit '{printed}' is the listed unit '{named}', but unit says '{unit}'")
            continue
        if unit == "OTHER":
            if not str(printed or "").strip():
                report.add("ERROR", "ARR051", here + where, "unit OTHER needs printedUnit, the unit as the form prints it")
            elif item.get("category") == "QUANTITY" and sub in UNIT_DIMENSIONS:
                report.add("WARN", "ARR052", here + where, f"a {sub} row takes a unit of {' or '.join(UNIT_DIMENSIONS[sub])}; '{printed}' is not a listed unit, so this is not checked")
            continue
        if dimension is None:
            report.add("ERROR", "ARR051", here + where, f"unit '{unit}' is not in units.json")
            continue
        if item.get("category") != "QUANTITY":
            continue
        if sub in UNIT_DIMENSIONS and dimension not in UNIT_DIMENSIONS[sub]:
            report.add("ERROR", "ARR052", here + where, f"a {sub} row takes a unit of {' or '.join(UNIT_DIMENSIONS[sub])}; '{unit}' is {dimension}")
        elif sub == "TARIFF_CHARGE" and dimension not in CHARGE_DIMENSIONS.get(charge, (dimension,)):
            report.add("WARN", "ARR052", here + where, f"a {charge} is normally in a unit of {' or '.join(CHARGE_DIMENSIONS[charge])}; '{unit}' is {dimension}")
        if concept.get("unitDimension") and dimension != concept["unitDimension"]:
            report.add("ERROR", "ARR053", here + where, f"concept '{item.get('concept')}' is measured in a unit of {concept['unitDimension']}; '{unit}' is {dimension}")
        if where and line_dimension and dimension != line_dimension:
            report.add("ERROR", "ARR054", here + where, f"unit '{unit}' ({dimension}) is not of the line's kind ('{line_unit}', {line_dimension})")
    if item.get("category") == "QUANTITY":
        def fractions(pairs):
            numbers = [q.get("value") for _, q in pairs if q["unit"] == "%"]
            numbers = [v for v in numbers if isinstance(v, (int, float)) and not isinstance(v, bool) and v != 0]
            return numbers if numbers and all(abs(v) < 1 for v in numbers) else []
        below = fractions([h for h in held if h[0]])
        suspect = fractions(held) or (below if own and own["unit"] == "%" else [])   # every figure, or every entry under a line that is not
        if suspect and not (isinstance(item.get("discrepancy"), str) and item["discrepancy"].strip()) and not printed_as_percent(item, [q for _, q in held], report):
            report.add("WARN", "ARR055", here, f"percentages are in percentage points (12.5 for 12.5 per cent); {suspect[0]} looks like a fraction. "
                       "Multiply by 100 if the figure is a fraction; if the document prints it as a percentage (its head or unit says %, per cent), "
                       "keep it and put the printed unit in `quantity.printedUnit` or on the source table, or say so in `discrepancy`")


PERCENT_WORDS = re.compile(r"%|per\s*cent|percent", re.IGNORECASE)


def printed_as_percent(item: dict, quantities: list, report: Report) -> bool:
    """True where the document itself says the figure is a percentage, so a value below 1 is a real small percentage
    and not a fraction (ARR055): a quantity's `printedUnit`, the line's `head`, or the `printedUnit` of its source table
    names a percent ("(%)", "per cent")."""
    texts = [q.get("printedUnit") for q in quantities] + [item.get("head")]
    units = getattr(report, "table_units", {})
    texts += [units.get(item.get("sourceTable"))]
    return any(isinstance(t, str) and PERCENT_WORDS.search(t) for t in texts)


PRINTED_MARKS = ("BLANK", "DASH", "NIL", "NA")


def check_printed_as(holder: dict, here: str, report: Report) -> None:
    """`printedAs` says what the cell printed; it must not contradict the reading beside it (ARR088)."""
    printed = holder.get("printedAs")
    if printed is None:
        return
    quantity = holder.get("quantity") if isinstance(holder.get("quantity"), dict) else None
    number = quantity.get("value") if quantity else holder.get("amount")
    number = number if is_number(number) else None
    if printed == "ZERO" and number != 0:
        report.add("WARN", "ARR088", here, "printedAs ZERO means the cell printed 0 or 0.00, which is an amount of 0 with no amountStatus; "
                   "set the amount to 0, or change printedAs to what was printed (DASH, BLANK, NIL, NA)")
    elif printed in PRINTED_MARKS and number not in (None, 0):
        report.add("WARN", "ARR088", here, f"printedAs {printed} means the cell printed no figure, but the line reads {number}; "
                   "carry the figure the document prints, and remove or correct printedAs")


class Report:
    def __init__(self, arithmetic: str) -> None:
        self.arithmetic = arithmetic
        self.findings: list[tuple[str, str, str, str]] = []

    def add(self, level: str, code: str, where: str, message: str) -> None:
        self.findings.append((level, code, where, message))

    def arith(self, code: str, where: str, message: str, acknowledged: str | None = None) -> None:
        if self.arithmetic == "off":
            return
        if isinstance(acknowledged, str) and acknowledged.strip():   # the row's `discrepancy` says the document itself is inconsistent here
            self.add("NOTE", code, where, f"{message}; acknowledged: {acknowledged}")
        else:
            self.add("ERROR" if self.arithmetic == "error" else "WARN", code, where, message)

    def arith_likely(self, code: str, where: str, message: str, acknowledged: str | None = None) -> None:
        """A miss beyond the likely rounding but inside the worst case: advisory (WARN, NOTE when acknowledged), never an error."""
        if self.arithmetic == "off":
            return
        if isinstance(acknowledged, str) and acknowledged.strip():
            self.add("NOTE", code, where, f"{message}; acknowledged: {acknowledged}")
        else:
            self.add("WARN", code, where, message)

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f[0] == "ERROR")


def parse_formula(formula: str):
    """Return [(sign, lineItemId), ...] or None if the text is not `id (+|- id)*`."""
    tokens = formula.split()
    if not tokens or len(tokens) % 2 == 0:
        return None
    terms, sign = [], 1
    for index, token in enumerate(tokens):
        if index % 2 == 0:
            if not KEBAB.match(token):
                return None
            terms.append((sign, token))
        elif token in ("+", "-"):
            sign = 1 if token == "+" else -1
        else:
            return None
    return terms


def formula_loops(items: list) -> set:
    """Ids of rows whose formula leads back to themselves, directly or through other rows' formulas."""
    graph = {}
    for item in items:
        if isinstance(item, dict) and isinstance(item.get("lineItemId"), str) and isinstance(item.get("formula"), str):
            terms = parse_formula(item["formula"])
            if terms:
                graph[item["lineItemId"]] = [term for _, term in terms]
    inside = set()
    for start in graph:
        stack, seen = list(graph[start]), set()
        while stack:
            node = stack.pop()
            if node == start:
                inside.add(start)
                break
            if node not in seen:
                seen.add(node)
                stack.extend(graph.get(node, []))
    return inside


_ID = r"[a-z0-9]+(?:-[a-z0-9]+)*"
_NUMBER = r"[0-9]+(?:\.[0-9]+)?"
_FACTOR = rf"(?:avg\(\s*{_ID}\s*,\s*{_ID}\s*\)|{_ID}|{_NUMBER})"
CALCULATION = re.compile(rf"{_FACTOR}(?:\s*\*\s*{_FACTOR})*(?:(?:\s*/\s*(?:{_NUMBER}|{_ID}))+|\s*/\s*\(\s*1\s*-\s*{_ID}\s*\))?")


def parse_calculation(text, known=()):
    """([factors], gross_up_id or None) for `a * b`, `a * avg(b, c)`, `a / (1 - b)`; a factor is ('id', x) or ('avg', x, y). None if not of that form."""
    if not isinstance(text, str) or not CALCULATION.fullmatch(text.strip()):
        return None
    text = text.strip()
    constants = []
    if "(" not in text.split("/", 1)[-1] or "/" not in text:
        top, *divisors = text.split("/")
        numbers = [d.strip() for d in divisors if re.fullmatch(_NUMBER, d.strip())]
        if any(float(d) == 0 for d in numbers):
            return None
        constants = [1 / float(d) for d in numbers]
        inverses = [("inv", d.strip()) for d in divisors if not re.fullmatch(_NUMBER, d.strip())]
        gross_up = None
        constants = constants + []
    else:
        inverses = []
        top, _, divisor = text.partition("/")
        gross_up = re.search(_ID, divisor.replace("1", "", 1)).group(0)
    factors = [("num", c) for c in constants] + inverses
    for part in top.split("*"):
        part = part.strip()
        if re.fullmatch(_NUMBER, part) and part not in known:
            factors.append(("num", float(part)))
            continue
        average = re.fullmatch(r"avg\s*\(([^)]*)\)", part)
        if average:
            factors.append(("avg", *re.findall(_ID, average.group(1))))
        else:
            ids = re.findall(_ID, part)
            if not ids:
                return None
            factors.append(("id", ids[0]))
    return factors, gross_up


_SIGN = re.compile(r"\s+([+-])\s+")


def parse_expression(text, known=()):
    """[(sign, factors)] for a calculation of several terms: `a - b`, `a * b - c * d`, `a + b / 2`, `a - b / 2`.
    A term is a product as parse_calculation reads it (no gross-up); `/ 2` binds to the term before it; a term
    added with `+` must be a half (`/ 2`). None if not of that form."""
    if not isinstance(text, str) or len(text) > 500:
        return None
    pieces = _SIGN.split(text.strip())
    if len(pieces) < 3:
        return None
    terms = []
    for index in range(0, len(pieces), 2):
        sign = pieces[index - 1] if index else "+"
        term = pieces[index].strip()
        if index and sign == "+" and not re.search(r"/\s*2(?:\.0+)?$", term):
            return None
        parsed = parse_calculation(term, known)
        if parsed is None or parsed[1] is not None:
            return None
        terms.append((sign, parsed[0]))
    return terms


def _is_percent(item) -> bool:
    quantity = item.get("quantity")
    return isinstance(quantity, dict) and quantity.get("unit") == "%"


RELATIVE_CAP = 0.01   # the most a calculation's factors may be off by, in proportion, before the miss is advisory


def judge_calculation(report: Report, where: str, result, mine, base: float, relative: float, capped: float, acknowledged, label: str = "amount") -> None:
    """ARR061. `relative` is the proportional slack the factors' printed precision allows, `capped` the same with each factor's slack held to
    RELATIVE_CAP (1 per cent). A miss beyond `relative` is an error; one beyond only `capped` is a warning: a factor printed as a whole
    number can leave a large proportional slack (5 per cent is 10 per cent), and that must not swallow a wrong figure unseen."""
    if differs(result, mine, base + relative):
        report.arith("ARR061", where, f"{label} {mine} does not equal its calculation ({round(result, 4)})", acknowledged)
    elif differs(result, mine, base + capped):
        report.arith_likely("ARR061", where, f"{label} {mine} differs from its calculation ({round(result, 4)}) by more than 1 per cent of it for each factor; the printed precision of the factors "
                            "would allow it, which is a wide margin. Check the figures, or say in `discrepancy` that the document is off", acknowledged)


def check_expression(item: dict, here: str, report: Report, by_id: dict, places, terms: list) -> None:
    """A calculation of several terms (differences, a balance plus or minus half a flow): worked out on the printed figures (ARR061)."""
    names = [n for _, factors in terms for f in factors if f[0] != "num" for n in f[1:]]
    missing = [n for n in dict.fromkeys(names) if n not in by_id]
    for n in missing:
        report.add("ERROR", "ARR005", here, f"calculation refers to '{n}', which is not a lineItemId in this fiscal year")
    if missing:
        return
    reads = {n: percent_fraction(by_id[n]) for n in names}
    if any(r is None or r[0] is None for r in reads.values()):
        report.add("WARN", "ARR061", here, "calculation not checked: a line it uses has no figure")
        return
    try:
        float(sum(abs(r[0]) for r in reads.values()))
    except OverflowError:
        report.add("WARN", "ARR061", here, "calculation not checked: a figure is too large")
        return
    total, allowance, capped = 0.0, 0.0, 0.0
    for sign, factors in terms:
        result, relative = 1.0, 0.0
        for factor in factors:
            if factor[0] == "num":
                result *= factor[1]
                continue
            if factor[0] == "inv":
                value, half = reads[factor[1]]
                if value == 0:
                    report.add("WARN", "ARR061", here, f"calculation not checked: it divides by '{factor[1]}', which is zero")
                    return
                result /= value
                relative += half / abs(value)
                continue
            if factor[0] == "id":
                value, half = reads[factor[1]]
            else:
                (v1, h1), (v2, h2) = reads[factor[1]], reads[factor[2]]
                value, half = (v1 + v2) / 2, (h1 + h2) / 2
            result *= value
            relative += half / abs(value) if value else 0
        total += result if sign == "+" else -result
        allowance += abs(result) * relative
        capped += abs(result) * min(relative, RELATIVE_CAP)
    if not (math.isfinite(total) and math.isfinite(allowance)):
        report.add("WARN", "ARR061", here, "calculation not checked: a figure is too large")
        return
    mine = line_value(item)
    if mine is None:
        return
    allow = tolerance([mine], places(item))
    # a difference of percentage lines, itself a percentage line: both sides are read as fractions
    if _is_percent(item) and names and all(_is_percent(by_id[n]) for n in names):
        mine, allow = mine / 100, allow / 100
    judge_calculation(report, here, total, mine, allow, allowance, capped, item.get("discrepancy"))


def band_overlap(bands: list) -> bool:
    """True when two hh:mm stretches of one charge share a minute (a stretch that ends before it starts runs past midnight)."""
    def minutes(text):
        hours, mins = text.split(":")
        return int(hours) * 60 + int(mins)
    spans = []
    for band in bands:
        if not (isinstance(band, dict) and isinstance(band.get("startTime"), str) and isinstance(band.get("endTime"), str)):
            continue
        try:
            start, end = minutes(band["startTime"]), minutes(band["endTime"])
        except ValueError:
            continue
        if not (0 <= start < 1440 and 0 <= end <= 1440):
            continue
        spans.append({m % 1440 for m in range(start, end if end > start else end + 1440)})
    return any(spans[i] & spans[j] for i in range(len(spans)) for j in range(i + 1, len(spans)))


def tolerance(amounts: list, decimals: int | None = None) -> float:
    """Rounding allowance: half a unit of each amount's own printed precision, summed.

    A total rounded to whole crores against components given to two decimals is
    therefore not reported, while a two-decimal filing is held to a few paise.
    """
    allowance = 1e-9
    for amount in amounts:
        if amount == 0:   # zero is exact at any precision
            continue
        if decimals is not None:   # the entry states its printed precision
            allowance += 0.5 * 10 ** -decimals
            continue
        try:
            text = repr(float(amount))
        except OverflowError:   # beyond float range: no meaningful precision
            text = "0.0"
        places = 0 if text.endswith(".0") or "." not in text else min(len(text.split(".")[1]), 6)
        allowance += 0.5 * 10 ** -places
    return allowance


def allowances(halves: list) -> tuple:
    """(likely, worst-case) rounding allowance of a roll-up whose terms each carry the half-unit in `halves`. The worst case is
    every term rounded the same way (the sum); the likely one grows with the square root of the number of terms
    (sqrt(6 x the sum of squares)), so many whole-number terms do not swallow a miss of several units. Up to six terms of one
    size the two agree, so a short sum is held to what it always was."""
    worst = sum(halves)
    return min(worst, math.sqrt(6 * sum(h * h for h in halves))), worst


def differs(total, amount, allow: float) -> bool:
    """True when a roll-up misses its total by more than the rounding allowance (or cannot be compared)."""
    try:
        return abs(total - amount) > allow
    except OverflowError:
        return total != amount


def whole(number):
    """An integer-valued number as int (2 and 2.0 alike), else None."""
    if isinstance(number, bool) or not isinstance(number, (int, float)):
        return None
    try:
        return int(number) if number == int(number) else None
    except (OverflowError, ValueError):
        return None


def serial_key(serial) -> str:
    """Serial numbers compared by value: 1, 1.0 and " 1" are the same printed serial."""
    if whole(serial) is not None:
        return str(whole(serial))
    return str(serial).strip()


def check_tree(filing: dict, where: str, report: Report, field: str, key: str, code: str) -> dict | None:
    """A filing-level tree (consumerClasses, scheduleRows) as {id: (parent, kind)}; None when the filing lists none."""
    listed = filing.get(field)
    if listed is None:
        return None
    if not isinstance(listed, list):
        report.add("ERROR", code, where, f"{field} must be a list")
        return {}
    classes: dict = {}
    for entry in listed:
        if not isinstance(entry, dict) or not isinstance(entry.get(key), str):
            report.add("ERROR", code, where, f"every {field} entry needs a text {key}")
            continue
        class_id, parent = entry[key], entry.get("parent")
        if parent is not None and not isinstance(parent, str):
            report.add("ERROR", code, f"{where} {class_id}", f"parent must be a {key}")
            parent = None
        if class_id in classes:
            report.add("ERROR", code, f"{where} {class_id}", f"{key} appears more than once in {field}")
            continue
        classes[class_id] = (parent, entry.get("kind"))
    looped: set = set()
    for class_id, (parent, _) in classes.items():
        if parent is not None and parent not in classes:
            report.add("ERROR", code, f"{where} {class_id}", f"parent '{parent}' is not a {key} in {field}")
            continue
        path, cursor = [class_id], parent
        while cursor is not None and cursor in classes and cursor not in path:
            path.append(cursor)
            cursor = classes[cursor][0]
        if cursor is not None and cursor in path and not looped & set(path):
            looped.update(path)
            report.add("ERROR", code, f"{where} {class_id}", "parent chain loops back on itself")
    return classes


def check_classes(filing: dict, where: str, report: Report) -> dict | None:
    """consumerClasses as {classId: (parent, kind)}; None when the filing lists none (ARR039)."""
    return check_tree(filing, where, report, "consumerClasses", "classId", "ARR039")


# attributes of a schedule row that describe one kind of row only
ROW_ATTRIBUTES = {"sourceType": ("POWER_SOURCE",), "energySource": ("POWER_SOURCE",), "contractTerm": ("POWER_SOURCE",), "lender": ("LOAN",), "timeBands": ("PERIOD",)}


def row_suits_line(kind, item: dict) -> bool:
    """Whether a schedule row of this kind belongs below this line. Stations, schemes, loans and asset
    classes appear under many lines (cost, energy, rate, balance), so only what cannot be right is refused."""
    category, sub = item.get("category"), item.get("subCategory")
    if kind == "INCOME_HEAD":
        return category in ("INCOME", "REVENUE")
    if kind == "OBLIGATION_TYPE":
        return sub == "RENEWABLE_PURCHASE_OBLIGATION"
    if kind == "FUNDING_SOURCE":
        return category == "SCHEDULE"
    if kind == "PERIOD":
        return category == "QUANTITY"
    if kind in ("POWER_SOURCE", "CAPITAL_SCHEME", "LOAN", "ASSET_CLASS"):
        return category not in ("INCOME", "REVENUE") and sub != "RENEWABLE_PURCHASE_OBLIGATION" or (kind == "POWER_SOURCE" and sub == "RENEWABLE_PURCHASE_OBLIGATION")
    return True


def check_rows(filing: dict, where: str, report: Report) -> dict | None:
    """scheduleRows as {rowId: (parent, kind)}; None when the filing lists none (ARR044). A row sits
    under a GROUP or a row of its own kind, and carries only the attributes of its kind (ARR056)."""
    rows = check_tree(filing, where, report, "scheduleRows", "rowId", "ARR044")
    for entry in filing.get("scheduleRows") if isinstance(filing.get("scheduleRows"), list) else []:
        if not isinstance(entry, dict) or not isinstance(entry.get("rowId"), str) or not isinstance(entry.get("kind"), str):
            continue
        row_id, kind = entry["rowId"], entry["kind"]
        above = (rows or {}).get(entry.get("parent") if isinstance(entry.get("parent"), str) else None)
        if above and isinstance(above[1], str) and above[1] not in ("GROUP", kind):
            report.add("WARN", "ARR056", f"{where} {row_id}", f"a {kind} row sits under '{entry['parent']}', which is a {above[1]}; a parent is a GROUP or a row of the same kind")
        if "decimals" in entry and (whole(entry["decimals"]) is None or whole(entry["decimals"]) < 0):
            report.add("ERROR", "ARR074", f"{where} {row_id}", "decimals is the number of decimal places the row's figures print: a whole number from 0")
        for name, kinds in ROW_ATTRIBUTES.items():
            if entry.get(name) is not None and kind not in kinds:
                report.add("WARN", "ARR056", f"{where} {row_id}", f"{name} describes a {' or '.join(kinds)} row, not a {kind}")
    return rows


def check_periods(item: dict, entries: list, here: str, report: Report, classes: dict | None, rows: dict | None) -> None:
    """Entries with a `periodRow` (a class's rate by season or band): the periodRow is a PERIOD row, the class or row is known, each pair once.
    They are not summed into the line (ARR040, ARR045)."""
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict):
            report.add("ERROR", "ARR040", here, "every breakdown entry must be an object")
            continue
        period = entry.get("periodRow")
        key = entry.get("consumerClass") if entry.get("consumerClass") is not None else entry.get("scheduleRow")
        if not isinstance(key, (str, type(None))) or not isinstance(period, (str, type(None))):
            report.add("ERROR", "ARR040", here, "class, row and periodRow must be text")
            continue
        if period is not None:
            kind = (rows or {}).get(period, (None, None))[1] if isinstance(period, str) else None
            if rows is None or period not in rows:
                report.add("ERROR", "ARR040", here, f"periodRow '{period}' is not listed in scheduleRows")
            elif kind != "PERIOD":
                report.add("ERROR", "ARR045", here, f"periodRow '{period}' is a {kind} row; a periodRow must be a scheduleRow of kind PERIOD")
        if key is not None:
            known = classes if entry.get("consumerClass") is not None else rows
            if known is None or key not in known:
                report.add("ERROR", "ARR040", here, f"breakdown names '{key}', which is not listed in the filing")
        if (key, period) in seen:
            report.add("ERROR", "ARR040", here, f"breakdown lists '{key}' for '{period}' more than once")
        seen.add((key, period))


def check_breakdown(item: dict, here: str, report: Report, classes: dict | None, decimals, rows: dict | None = None) -> None:
    """A line's figures by consumer class or by schedule row: entries known and once each, values of
    the line's kind, and the entries making up the total as `aggregation` says (ARR040 to ARR043, ARR045)."""
    entries = item.get("breakdown")
    if not entries:
        return
    if not isinstance(entries, list):
        report.add("ERROR", "ARR040", here, "breakdown must be a list")
        return
    for entry in entries:
        if isinstance(entry, dict) and entry.get("amount") is not None and entry.get("amountStatus") is not None:
            report.add("ERROR", "ARR025", here, "a breakdown entry has an amount and an amountStatus; amountStatus explains a missing amount")
            break
    if any(isinstance(e, dict) and e.get("periodRow") is not None for e in entries):
        if any(isinstance(e, dict) and e.get("periodRow") is None for e in entries):
            report.add("ERROR", "ARR040", here, "a breakdown by period gives a periodRow on every entry")
        if len({k for e in entries if isinstance(e, dict) for k in ("consumerClass", "scheduleRow") if e.get(k) is not None}) > 1:
            report.add("ERROR", "ARR045", here, "a breakdown is by consumer class or by schedule row, not both; use two lines")
        check_periods(item, entries, here, report, classes, rows)
        return
    named = {key for entry in entries if isinstance(entry, dict) for key in ("consumerClass", "scheduleRow") if entry.get(key) is not None}
    if len(named) > 1:
        report.add("ERROR", "ARR045", here, "a breakdown is by consumer class or by schedule row, not both; use two lines")
        return
    key, field = ("scheduleRow", "scheduleRows") if named == {"scheduleRow"} else ("consumerClass", "consumerClasses")
    if key == "scheduleRow":
        classes = rows
        for entry in entries:
            kind = (rows or {}).get(entry.get("scheduleRow") if isinstance(entry, dict) and isinstance(entry.get("scheduleRow"), str) else None, (None, None))[1]
            if isinstance(kind, str) and not row_suits_line(kind, item):
                report.add("WARN", "ARR056", f"{here} {entry['scheduleRow']}", f"a {kind} row does not belong under a {item.get('category')}/{item.get('subCategory')} line")
                break
    if classes is None:
        report.add("ERROR", "ARR040", here, f"breakdown names a {key} but the filing has no {field}")
        return
    is_quantity = item.get("category") == "QUANTITY"
    unit = item["quantity"].get("unit") if isinstance(item.get("quantity"), dict) else None
    values: dict = {}
    other_unit: set = set()
    for entry in entries:
        if not isinstance(entry, dict):
            report.add("ERROR", "ARR040", here, "every breakdown entry must be an object")
            continue
        class_id = entry.get(key)
        if not isinstance(class_id, str) or class_id not in classes:
            report.add("ERROR", "ARR040", here, f"breakdown names '{class_id}', which is not listed in {field}")
            continue
        if class_id in values:
            report.add("ERROR", "ARR040", here, f"breakdown lists '{class_id}' more than once")
            continue
        quantity = entry.get("quantity") if isinstance(entry.get("quantity"), dict) else None
        if is_quantity:
            if entry.get("amount") is not None:
                report.add("ERROR", "ARR043", f"{here} {class_id}", "a QUANTITY line's classes carry their value in quantity; amount must be null")
            if quantity is not None and unit is not None and quantity.get("unit") != unit:
                report.add("WARN", "ARR043", f"{here} {class_id}", f"unit '{quantity.get('unit')}' differs from the line's '{unit}'; its group is not summed")
                other_unit.add(class_id)
            number = quantity.get("value") if quantity else None
        else:
            if entry.get("quantity") is not None:
                report.add("ERROR", "ARR043", f"{here} {class_id}", "quantity is only allowed on the classes of a QUANTITY line")
            number = entry.get("amount")
        if number is None and entry.get("amountStatus") in NOTHING_HERE:
            number = 0
        if isinstance(number, bool) or not isinstance(number, (int, float)):
            number = None
        values[class_id] = (number, entry)

    if is_quantity:
        total = item["quantity"].get("value") if isinstance(item.get("quantity"), dict) else None
        places = None   # `decimals` is the precision of amounts, not of quantities
    else:
        total = 0 if item.get("amount") is None and item.get("amountStatus") in NOTHING_HERE else item.get("amount")
        places = decimals
    if isinstance(total, bool) or not isinstance(total, (int, float)):
        total = None
    own_unit = item["quantity"].get("unit") if is_quantity and isinstance(item.get("quantity"), dict) else None
    default = "NONE" if is_quantity and (item.get("subCategory") in NOT_ADDITIVE or UNITS.get(own_unit) in NOT_ADDITIVE_DIMENSIONS) else "SUM"
    mode = item.get("aggregation") or default
    numbers = [n for c, (n, _) in values.items() if n is not None and c not in other_unit]
    if item.get("pooledAcross") and mode in ("SUM", "PARTIAL") and total is not None and numbers and len(numbers) == len(values):
        top = [n for c, (n, _) in values.items() if classes[c][0] not in values]   # the entries that no listed group above them holds
        allow = tolerance([total, *numbers], places)
        if not any(not differs(total, n, allow) for n in [*numbers, sum(top)]):
            report.add("WARN", "ARR083", here, f"pooledAcross is set but the line's amount {total} is neither the sum of the entries ({round(sum(top), 4)}) nor one of them; "
                       "put this licensee's share, or the pool total, in the line's amount")
    children: dict = {}
    for class_id, (parent, _) in classes.items():
        children.setdefault(parent, []).append(class_id)

    def voltage_margin(class_id):
        """True when the top of this class's tree holds only supply-voltage levels (below any groups)."""
        seen, top = {class_id}, class_id
        while classes[top][0] in classes and classes[top][0] not in seen:
            top = classes[top][0]
            seen.add(top)
        kinds, stack, visited = set(), [top], set()
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            if classes[node][1] != "GROUP":
                kinds.add(classes[node][1])
            stack.extend(children.get(node, []))
        return kinds == {"VOLTAGE_LEVEL"}

    row_decimals = getattr(report, "row_decimals", {}) if key == "scheduleRow" and not is_quantity else {}

    def row_places(class_id):
        """Printed precision of one schedule row's figure: its own `decimals`, else the year's."""
        own = row_decimals.get(class_id)
        return own if own is not None else places

    if mode in ("SUM", "PARTIAL"):
        def nearest(class_id):
            """The closest group or class above this one that the breakdown also lists."""
            seen, cursor = {class_id}, classes[class_id][0]
            while cursor is not None and cursor not in seen:
                if cursor in values:
                    return cursor
                seen.add(cursor)
                cursor = classes.get(cursor, (None, None))[0]
            return None

        def signed(class_id):
            number, entry = values[class_id]
            return -number if number is not None and entry.get("effect") == "DEDUCT" else number
        members: dict = {}
        for class_id in values:
            members.setdefault(nearest(class_id), []).append(class_id)
        checks = []   # (owner, label, target, parts, acknowledgement)
        for owner, group in members.items():
            if owner is not None:
                number, entry = values[owner]
                checks.append((owner, f"'{owner}'", number, group, entry.get("discrepancy")))
            elif mode == "SUM" and not item.get("pooledAcross"):   # a pooled line's entries add to the pool, not to the licensee's line
                # a class x voltage table lists two margins: each adds to the total on its own
                margins: dict = {}
                for class_id in group:
                    margins.setdefault(voltage_margin(class_id), []).append(class_id)
                for margin in margins.values():
                    checks.append((None, "the line total", total, margin, item.get("discrepancy")))
        def standing(class_id, seen=()):
            """A member's figure; for a group filed without one (NOT_FILED), the sum of the members below it."""
            number = signed(class_id)
            if number is None and values[class_id][1].get("amountStatus") == "NOT_FILED" and class_id in members and class_id not in seen:
                below = [standing(m, (*seen, class_id)) for m in members[class_id]]
                return None if any(b is None for b in below) else sum(below)
            return number
        for owner, label, target, group, acknowledged in checks:
            parts = [standing(m) for m in group]
            if target is None or any(p is None for p in parts) or other_unit & {owner, *group}:
                continue
            added = sum(parts)
            likely, allow = allowances([tolerance([n], row_places(m)) for n, m in zip(parts, group)] + [tolerance([target], row_places(owner) if owner else places)])
            # an INCOME line filed negative (v0.5 convention) may list its classes positive
            flip = label == "the line total" and item.get("category") == "INCOME" and not differs(added, -target, allow)
            if not differs(added, target, allow) and differs(added, target, likely) and not flip:
                report.arith_likely("ARR041", here, f"the classes under {label} add to {round(added, 4)}, not {target}: more than rounding of {len(parts)} figures is likely to leave "
                                    f"({round(likely, 4)}), though not more than the worst case ({round(allow, 4)}). Check each figure against the table, or say so in `discrepancy`", acknowledged)
            if differs(added, target, allow) and not flip:
                report.arith("ARR041", here, f"the classes under {label} add to {round(added, 4)}, not {target}. Check each figure against the table. "
                             "If the document itself does not add up, copy it as printed and say so in `discrepancy` on the line or entry. "
                             "If the entries are the shares of several licensees of one pool, set `pooledAcross` on the line. "
                             "If they are only some of the parts, set `aggregation` to PARTIAL or NONE", acknowledged)
    elif mode == "WEIGHTED_AVERAGE" and numbers and total is not None:
        low, high = min(numbers), max(numbers)
        if total < low - tolerance([low], places) or total > high + tolerance([high], places):
            report.arith("ARR042", here, f"weighted average {total} lies outside the class values ({low} to {high})", item.get("discrepancy"))
    elif mode == "SAME_FOR_ALL":
        reference = total if total is not None else (numbers[0] if numbers else None)
        for class_id, (number, entry) in values.items():
            if number is not None and reference is not None and class_id not in other_unit and differs(number, reference, tolerance([number, reference], places)):
                report.arith("ARR042", f"{here} {class_id}", f"value {number} differs from {reference}, which every class should carry",
                             entry.get("discrepancy") or item.get("discrepancy"))


def check_rows_roll_forward(item: dict, terms: list, here: str, report: Report, decimals) -> None:
    """The formula of a SCHEDULE closing row, or of a total broken down by schedule row, checked again
    for every row that it and all its terms list (loan by loan, station by station) (ARR046)."""
    listed = item.get("breakdown") if isinstance(item.get("breakdown"), list) else []
    key = "consumerClass" if any(isinstance(e, dict) and e.get("consumerClass") is not None for e in listed) else "scheduleRow"

    def by_row(line: dict) -> dict | None:
        """The line's figures by row; None when it gives no breakdown, or only part of one."""
        entries = line.get("breakdown") if isinstance(line.get("breakdown"), list) else []
        if not entries or (line is not item and line.get("aggregation") in ("PARTIAL", "NONE")):
            return None if line is not item else {}
        found = {}
        for entry in entries:
            if isinstance(entry, dict) and isinstance(entry.get(key), str):
                number = entry.get("amount")
                if number is None and entry.get("amountStatus") in NOTHING_HERE:
                    number = 0
                number = -number if isinstance(number, (int, float)) and entry.get("effect") == "DEDUCT" else number
                found[entry[key]] = (number, entry)
        if not found and line is not item:   # the term is broken down another way (by class, not by row)
            return None
        return found
    closing, parts = by_row(item), [(sign, by_row(line)) for sign, line in terms]
    if not closing or any(rows is None for _, rows in parts):
        return
    for row_id, (target, entry) in closing.items():
        # a row a term does not list had nothing under it (a loan drawn this year has no opening balance)
        figures = [sign * rows.get(row_id, (0, None))[0] if rows.get(row_id, (0, None))[0] is not None else None for sign, rows in parts]
        numbers = [n for n in figures if isinstance(n, (int, float)) and not isinstance(n, bool)]
        if len(numbers) != len(parts) or isinstance(target, bool) or not isinstance(target, (int, float)):
            continue
        added = sum(numbers)
        if differs(added, target, sum(tolerance([n], decimals) for n in numbers + [target])):
            report.arith("ARR046", f"{here} {row_id}", f"{'closing' if item.get('category') == 'SCHEDULE' else 'total'} {target} does not follow from the row's own {'movements' if item.get('category') == 'SCHEDULE' else 'components'} ({round(added, 4)})",
                         entry.get("discrepancy") or item.get("discrepancy"))


def line_value(item: dict):
    """A line's figure: the quantity's value on a QUANTITY row, else the amount; 'nothing here' is zero."""
    if item.get("category") == "QUANTITY":
        quantity = item.get("quantity")
        number = quantity.get("value") if isinstance(quantity, dict) else None
    elif item.get("amount") is None and item.get("amountStatus") in NOTHING_HERE:
        number = 0
    else:
        number = item.get("amount")
    return None if isinstance(number, bool) or not isinstance(number, (int, float)) else number


def entry_places(entry: dict, item: dict):
    """Printed precision of one line in one entry: its table's column, else the entry's.
    `decimals` is the precision of amounts: a QUANTITY line keeps each number's own."""
    if item.get("category") == "QUANTITY":
        return None
    for column in entry.get("tableColumns") or []:
        if isinstance(column, dict) and column.get("sourceTable") == item.get("sourceTable") and whole(column.get("decimals")) is not None:
            return whole(column.get("decimals"))
    return whole(entry.get("decimals"))


REFERENCE_KEYS = ("amountBasis", "statedBy", "orderReference", "periodStart", "periodEnd")


def check_deviations(filing: dict, where: str, report: Report) -> None:
    """True-up deviations: the controllable and uncontrollable parts add to the deviation (or, with no
    deviation printed, to the difference of the two entries), and the deviation is the difference from
    the entry the year is comparedWith, in either direction (ARR036 to ARR038)."""
    years = [y for y in filing.get("fiscalYears") or [] if isinstance(y, dict)]
    for entry in years:
        label = str(entry.get("fiscalYear", ""))
        here = f"{where} {label}"
        lines = [i for i in entry.get("lineItems") or [] if isinstance(i, dict) and isinstance(i.get("deviation"), dict)]
        reference = entry.get("comparedWith")
        base, compared = None, None
        if reference is not None and not isinstance(reference, dict):
            report.add("ERROR", "ARR038", here, "comparedWith must be an object naming amountBasis and, where needed, statedBy, orderReference or period")
            reference = None
        elif isinstance(reference, dict):
            matches = [other for other in years if other is not entry and str(other.get("fiscalYear", "")) == label
                       and all(other.get(k) == reference[k] for k in REFERENCE_KEYS if k in reference)]
            if not matches:
                report.add("ERROR", "ARR038", here, f"comparedWith {reference} matches no other entry of {label} in this filing")
            elif len(matches) > 1:
                report.add("ERROR", "ARR038", here, f"comparedWith {reference} matches {len(matches)} entries of {label}; add statedBy, orderReference or period")
            else:
                compared = matches[0]
                base = {str(i.get("lineItemId")): i for i in compared.get("lineItems") or [] if isinstance(i, dict)}
        unchecked = []
        for item in lines:
            deviation = item["deviation"]
            spot = f"{here} {item.get('lineItemId')}"
            places = entry_places(entry, item)
            amount = deviation.get("amount")
            amount = None if isinstance(amount, bool) or not isinstance(amount, (int, float)) else amount
            other = (base or {}).get(str(item.get("lineItemId")))
            mine, theirs = line_value(item), (line_value(other) if other else None)
            difference = theirs - mine if mine is not None and theirs is not None else None
            # each figure at the precision of the entry that prints it
            spread = (tolerance([mine], places) + tolerance([theirs], entry_places(compared, other))) if difference is not None else 0
            keys = ("controllableGainLoss", "uncontrollableGainLoss")
            parts = [deviation[k] for k in keys if k in deviation]
            if parts and all(isinstance(p, (int, float)) and not isinstance(p, bool) for p in parts):   # a null part is unknown
                target = amount if amount is not None else difference
                if target is not None:
                    added = sum(parts)
                    allow = sum(tolerance([n], places) for n in parts) + (tolerance([amount], places) if amount is not None else spread)
                    if differs(added, target, allow) and differs(added, -target, allow):
                        what = "the deviation" if amount is not None else "the difference from the compared entry"
                        report.arith("ARR036", spot, f"controllable and uncontrollable parts add to {round(added, 4)}, not {what} {target}", item.get("discrepancy"))
            if amount is None:
                continue
            if reference is None:
                if "comparedWith" not in entry or entry["comparedWith"] is None:   # a malformed one is already an ERROR
                    unchecked.append(str(item.get("lineItemId")))
                continue
            if difference is None:
                continue
            allow = spread + tolerance([amount], places)
            if differs(difference, amount, allow) and differs(-difference, amount, allow):
                report.arith("ARR037", spot, f"deviation {amount} is not the difference from the compared entry ({round(difference, 4)})", item.get("discrepancy"))
        if unchecked:
            report.add("WARN", "ARR038", here, f"deviation not checked: the entry has no comparedWith ({', '.join(unchecked)})")


def percent_fraction(item: dict):
    """(value, half a unit of its printed digits) of a line as a factor: a % line is read as a fraction."""
    number = line_value(item)
    if number is None:
        return None
    half = tolerance([number], None if item.get("category") == "QUANTITY" else None)
    quantity = item.get("quantity")
    if isinstance(quantity, dict) and quantity.get("unit") == "%":
        return number / 100, half / 100
    return number, half


def entry_number(entry):
    """(value, half a unit, is a percentage) of a breakdown entry's figure, or None."""
    if not isinstance(entry, dict):
        return None
    quantity = entry.get("quantity") if isinstance(entry.get("quantity"), dict) else None
    number = quantity.get("value") if quantity else entry.get("amount")
    if isinstance(number, bool) or not isinstance(number, (int, float)):
        return None
    return number, tolerance([number]), bool(quantity and quantity.get("unit") == "%")


def check_row_calculation(item: dict, here: str, report: Report, by_id: dict, factors: list, gross_up) -> bool:
    """A calculation of a line that is broken down, whose factors are broken down by the same classes or rows: it is worked out
    row by row (a station's generation = capacity x availability x hours). True when it was checked that way (ARR061)."""
    def table(line):
        out = {}
        for entry in line.get("breakdown") or [] if isinstance(line.get("breakdown"), list) else []:
            if isinstance(entry, dict):
                key = (entry.get("consumerClass"), entry.get("scheduleRow"), entry.get("periodRow"))
                if all(k is None or isinstance(k, str) for k in key):
                    out[key] = entry
        return out
    if gross_up or not isinstance(item.get("breakdown"), list) or not item["breakdown"]:
        return False
    ids = [f[1] for f in factors if f[0] in ("id", "inv")]
    if not ids or any(f[0] == "avg" for f in factors):
        return False
    mine, theirs = table(item), [table(by_id[n]) for n in ids]
    if not mine or not all(theirs):
        return False
    checked = 0
    for key, entry in mine.items():
        own = entry_number(entry)
        reads = [entry_number(t.get(key)) for t in theirs]
        if own is None or any(r is None for r in reads):
            continue
        result, relative, capped = 1.0, 0.0, 0.0
        for factor in factors:
            if factor[0] == "num":
                result *= factor[1]
        kinds = [f[0] for f in factors if f[0] in ("id", "inv")]
        zero = False
        for (value, half, percent), kind in zip(reads, kinds):
            if percent:
                value, half = value / 100, half / 100
            if kind == "inv":
                if value == 0:
                    zero = True
                    break
                result /= value
            else:
                result *= value
            relative += half / abs(value) if value else 0
            capped += min(half / abs(value), RELATIVE_CAP) if value else 0
        if zero:
            continue
        figure, half = (own[0] / 100, own[1] / 100) if own[2] else (own[0], own[1])
        checked += 1
        name = next(k for k in key if k)
        judge_calculation(report, f"{here} {name}", result, figure, half + 1e-9, abs(result) * relative, abs(result) * capped,
                          entry.get("discrepancy") or item.get("discrepancy"), label="figure")
    if 0 < checked < len(mine):
        report.add("WARN", "ARR061", here, f"{len(mine) - checked} of {len(mine)} entries were not checked row by row: a factor has no figure for them")
    return checked > 0 and checked == len(mine)


def check_calculation(item: dict, here: str, report: Report, by_id: dict, places) -> None:
    """`calculation`: the line's figure is the product, average or gross-up of other lines of the year (ARR061)."""
    parsed = parse_calculation(item["calculation"], by_id)
    if parsed is None:
        terms = parse_expression(item["calculation"], by_id)
        if terms is not None:
            check_expression(item, here, report, by_id, places, terms)
            return
        report.add("WARN", "ARR061", here, "calculation is not of the form 'a * b', 'a - b', 'a + b / 2', 'a * avg(b, c)' or 'a / (1 - b)', so it cannot be checked")
        return
    factors, gross_up = parsed
    names = [n for f in factors if f[0] != "num" for n in f[1:]] + ([gross_up] if gross_up else [])
    missing = [n for n in names if n not in by_id]
    for n in missing:
        report.add("ERROR", "ARR005", here, f"calculation refers to '{n}', which is not a lineItemId in this fiscal year")
    if missing:
        return
    if check_row_calculation(item, here, report, by_id, factors, gross_up):
        return
    reads = {n: percent_fraction(by_id[n]) for n in names}

    if any(r is None or r[0] is None for r in reads.values()):
        report.add("WARN", "ARR061", here, "calculation not checked: a line it uses has no figure")
        return
    result, relative, capped = 1.0, 0.0, 0.0
    try:
        float(sum(abs(r[0]) for r in reads.values()))
    except OverflowError:
        report.add("WARN", "ARR061", here, "calculation not checked: a figure is too large")
        return
    for factor in factors:
        if factor[0] == "num":
            result *= factor[1]
            continue
        if factor[0] == "inv":
            value, half = reads[factor[1]]
            if value == 0:
                report.add("WARN", "ARR061", here, f"calculation not checked: it divides by '{factor[1]}', which is zero")
                return
            result /= value
            relative += half / abs(value)
            capped += min(half / abs(value), RELATIVE_CAP)
            continue
        if factor[0] == "id":
            value, half = reads[factor[1]]
        else:
            (v1, h1), (v2, h2) = reads[factor[1]], reads[factor[2]]
            value, half = (v1 + v2) / 2, (h1 + h2) / 2
        result *= value
        relative += half / abs(value) if value else 0
        capped += min(half / abs(value), RELATIVE_CAP) if value else 0
    if gross_up:
        value, half = reads[gross_up]
        if value == 1:
            report.add("WARN", "ARR061", here, "calculation divides by zero (1 - 1)")
            return
        result /= 1 - value
        relative += half / abs(1 - value)
        capped += min(half / abs(1 - value), RELATIVE_CAP)
    mine = line_value(item)
    if mine is None:
        return
    allow = tolerance([mine], places(item))
    if isinstance(item.get("quantity"), dict) and item["quantity"].get("unit") == "%" and abs(result - mine / 100) < abs(result - mine):
        mine, allow = mine / 100, allow / 100   # the factors are read as fractions: so is a percentage result (85.5 % as 0.855), unless the calculation itself multiplies by 100
    judge_calculation(report, here, result, mine, allow, abs(result) * relative, abs(result) * capped, item.get("discrepancy"))


def check_entry_calculations(item: dict, here: str, report: Report, by_id: dict) -> None:
    """`calculation` on a breakdown entry: worked from the entries of the same class or schedule row (and periodRow) of
    other lines of the year, or from a line's own figure where it has no breakdown. Each entry is checked as a line
    of its own would be (ARR061, ARR005); the entry's own line is refused (ARR076)."""
    entries = item.get("breakdown") if isinstance(item.get("breakdown"), list) else []
    if not any(isinstance(e, dict) and isinstance(e.get("calculation"), str) for e in entries):
        return

    def key_of(entry):
        key = (entry.get("consumerClass"), entry.get("scheduleRow"), entry.get("periodRow"))
        return key if all(k is None or isinstance(k, str) for k in key) else None

    def synthetic(line: dict, source: dict | None) -> dict:
        head = {k: line.get(k) for k in ("lineItemId", "category", "subCategory") if line.get(k) is not None}
        if source is None:
            return {**head, "amount": None, "quantity": None}
        return {**head, **{k: source[k] for k in ("amount", "quantity", "amountStatus", "effect") if source.get(k) is not None}}

    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("calculation"), str):
            continue
        key = key_of(entry)
        name = next((k for k in (key or ()) if k), "?")
        spot = f"{here} {name}"
        if str(item.get("lineItemId")) in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", entry["calculation"]):
            report.add("ERROR", "ARR076", spot, "the calculation of a breakdown entry names the entry's own line; it works from other lines")
            continue
        scope = {}
        for other_id, other in by_id.items():
            if other is item:
                continue
            listed = other.get("breakdown") if isinstance(other.get("breakdown"), list) else []
            if listed:
                match = next((e for e in listed if isinstance(e, dict) and key_of(e) == key), None)
                scope[other_id] = synthetic(other, match)
            else:
                scope[other_id] = {k: v for k, v in other.items() if k not in ("breakdown", "calculation", "formula")}
        target = {**synthetic(item, entry), "calculation": entry["calculation"], "lineItemId": item.get("lineItemId")}
        if isinstance(entry.get("discrepancy"), str):
            target["discrepancy"] = entry["discrepancy"]
        check_calculation(target, spot, report, scope, lambda _line: None)


def check_includes(items: list, where: str, report: Report, by_id: dict) -> None:
    """`includes`: the heads a line already contains (ARR071). A line cannot include itself; a head is named once; and a
    named lineItemId that is also a separate term of the same total, with an amount of its own, is added twice."""
    totals: dict = {}
    for item in items:
        parent = item.get("componentOf")
        if isinstance(parent, str) and parent in by_id:
            totals.setdefault(str(item.get("lineItemId")), set()).add(parent)
        terms = parse_formula(item["formula"]) if isinstance(item.get("formula"), str) else None
        for _, term in terms or ():
            totals.setdefault(term, set()).add(str(item.get("lineItemId")))
    for item in items:
        named = item.get("includes")
        if not isinstance(named, list):
            continue
        item_id, spot = str(item.get("lineItemId")), f"{where} {item.get('lineItemId')}"
        seen = set()
        for name in named:
            if not isinstance(name, str):
                continue
            if name in seen:
                report.add("WARN", "ARR071", spot, f"includes names '{name}' more than once")
            seen.add(name)
            if name == item_id:
                report.add("ERROR", "ARR071", spot, "a line cannot include itself")
                continue
            other = by_id.get(name)
            if other is None or item.get("amount") is None:
                continue   # free text, or nothing to double
            if other.get("amount") is not None and totals.get(item_id, set()) & totals.get(name, set()):
                report.add("WARN", "ARR071", spot, f"includes '{name}', which is also a separate term of the same total and has an amount of its own; it would be added twice")


def check_quantity_formula(item: dict, terms: list, here: str, report: Report) -> None:
    """A formula on a QUANTITY row adds the quantities of other rows (ARR007 as a warning, ARR006 where it cannot be compared):
    only terms that are QUANTITY rows in the row's own unit are compared; anything else is said not to be checked."""
    quantity = item.get("quantity") if isinstance(item.get("quantity"), dict) else {}
    values = []
    for sign, term in terms:
        other = term.get("quantity") if isinstance(term.get("quantity"), dict) else {}
        if term.get("category") != "QUANTITY" or other.get("unit") != quantity.get("unit") or not is_number(other.get("value")):
            report.add("WARN", "ARR006", here, "formula on a QUANTITY row not checked: a term is not a quantity of the same unit with a figure; "
                       "state a working of other units in `calculation`")
            return
        values.append((sign, other["value"]))
    mine = quantity.get("value")
    if not is_number(mine):
        return
    total = sum(sign * v for sign, v in values)
    if differs(total, mine, tolerance([mine, *[v for _, v in values]])):
        report.add("WARN", "ARR007", here, f"quantity {mine} does not equal its formula ({round(total, 4)})")


def check_sharing(items: list, here: str, report: Report) -> None:
    """A sharing row names the head it shares (`shareOf`): its amount is `shareFraction` of that head's controllable
    gain or loss (either sign), and the shares of one head add to one (ARR062, ARR063)."""
    by_id = {i.get("lineItemId"): i for i in items if isinstance(i, dict)}
    shares: dict = {}
    for item in items:
        if not isinstance(item, dict) or item.get("shareOf") is None:
            continue
        spot = f"{here} {item.get('lineItemId')}"
        if not isinstance(item["shareOf"], str):
            continue
        head = by_id.get(item["shareOf"])
        fraction = item.get("shareFraction")
        if head is None:
            report.add("ERROR", "ARR005", spot, f"shareOf refers to '{item['shareOf']}', which is not a lineItemId in this fiscal year")
            continue
        if not isinstance(fraction, str) or "/" not in fraction:
            continue
        halves = fraction.split("/")
        if len(halves) != 2 or not all(x.strip().isdigit() for x in halves) or int(halves[1]) == 0:
            continue
        top, bottom = int(halves[0]), int(halves[1])
        shares.setdefault(item["shareOf"], []).append(top / bottom)
        gain = head.get("deviation", {}).get("controllableGainLoss") if isinstance(head.get("deviation"), dict) else None
        amount = line_value(item)
        if isinstance(gain, (int, float)) and not isinstance(gain, bool) and amount is not None:
            expected = abs(gain) * top / bottom
            if differs(abs(amount), expected, tolerance([amount, gain]) + 1e-9):
                report.arith("ARR062", spot, f"amount {amount} is not {fraction} of the controllable gain or loss {gain}", item.get("discrepancy"))
    for head_id, parts in shares.items():
        if len(parts) > 1 and abs(sum(parts) - 1) > 1e-9:
            report.add("WARN", "ARR063", f"{here} {head_id}", f"the shares of this head add to {round(sum(parts), 4)}, not 1")


def check_year(year: dict, where: str, report: Report, tables: set | None = None, classes: dict | None = None, rows: dict | None = None) -> None:
    items = year.get("lineItems") or []
    decimals = year.get("decimals")
    decimals = whole(decimals)
    by_table = {c.get("sourceTable"): whole(c.get("decimals")) for c in year.get("tableColumns") or []
                if isinstance(c, dict) and whole(c.get("decimals")) is not None}

    def places(item: dict):
        """Printed precision of one row: its table's column, else the entry's."""
        return by_table.get(item.get("sourceTable"), decimals)

    def allowance(rows: list) -> tuple:
        """(likely, worst-case) rounding allowance over the rows of a roll-up, each at its own printed precision."""
        return allowances([tolerance([value(r)], places(r)) for r in rows if value(r) is not None])

    def value(item: dict):
        """Amount for roll-ups: a null that is 'nothing here' counts as zero."""
        if item.get("amount") is None and item.get("amountStatus") in NOTHING_HERE:
            return 0
        return item.get("amount")

    def sign(item: dict) -> int:
        return -1 if item.get("effect") == "DEDUCT" else 1

    check_sharing(items, where, report)
    loop_members = formula_loops(items)
    by_id: dict[str, dict] = {}
    serials: dict[tuple, str] = {}
    for item in items:
        item_id = item.get("lineItemId", "")
        if item_id in by_id:
            report.add("ERROR", "ARR001", f"{where} {item_id}", "lineItemId appears more than once in this fiscal year")
        by_id[item_id] = item
        if not KEBAB.match(item_id):
            report.add("ERROR", "ARR002", f"{where} {item_id}", "lineItemId must be kebab-case (lowercase letters, digits, hyphens)")

    # Rows of supporting schedules, and subtotals made only of them: they may add among themselves
    # but never into a requirement, revenue or gap row (ARR047).
    balances = {i.get("lineItemId") for i in items if i.get("category") == "SCHEDULE"}
    grew = True
    while grew:
        grew = False
        for item in items:
            if item.get("category") != "SUB_TOTAL" or item.get("lineItemId") in balances:
                continue
            terms = parse_formula(item["formula"]) if isinstance(item.get("formula"), str) else None
            parts = [term for _, term in terms] if terms else [c.get("lineItemId") for c in items
                                                              if c.get("componentOf") == item.get("lineItemId") and c.get("category") != "QUANTITY"]
            if parts and all(part in balances for part in parts):
                balances.add(item.get("lineItemId"))
                grew = True

    for item in items:
        item_id = item.get("lineItemId", "")
        here = f"{where} {item_id}"
        parent = item.get("componentOf")
        if parent is not None:
            if parent not in by_id:
                report.add("ERROR", "ARR003", here, f"componentOf '{parent}' is not a lineItemId in this fiscal year")
            elif by_id[parent].get("category") not in ROLLUP_CATEGORIES and not (
                    item.get("category") == "SCHEDULE" and by_id[parent].get("category") == "SCHEDULE") and not by_id[parent].get("formula"):
                report.add("WARN", "ARR017", here, f"componentOf '{parent}' is not a SUB_TOTAL, ARR or GAP row, nor a head with a formula")
            seen, cursor = {item_id}, parent
            while cursor in by_id:
                if cursor in seen:
                    report.add("ERROR", "ARR004", here, "componentOf chain loops back on itself")
                    break
                seen.add(cursor)
                cursor = by_id[cursor].get("componentOf")

        if item.get("interSegmentTransfer") and not item.get("businessSegment"):
            report.add("WARN", "ARR069", here, "an inter-segment transfer should say which business it belongs to (businessSegment)")
        if isinstance(item.get("rateOf"), str) and item["rateOf"] not in by_id and item["rateOf"] not in getattr(report, "filing_line_ids", ()):
            report.add("WARN", "ARR091", here, f"rateOf refers to '{item['rateOf']}', which is not a lineItemId of this filing; "
                       "fine if it names a line of a related filing, otherwise correct the id")
        start, end = item.get("validFrom"), item.get("validTo")
        if isinstance(start, str) and isinstance(end, str) and end < start:
            report.add("ERROR", "ARR066", here, "validTo is before validFrom")
        if item.get("calculation") is not None:
            check_calculation(item, here, report, by_id, places)
        check_breakdown(item, here, report, classes, places(item), rows)
        check_entry_calculations(item, here, report, by_id)
        if item.get("grossOrNetOfCapitalisation") is not None and item.get("category") not in EXPENSE_CATEGORIES:
            report.add("WARN", "ARR070", here, f"grossOrNetOfCapitalisation says whether an expense head is printed before or after capitalised expenses; a {item.get('category')} row is not one")
        if isinstance(item.get("orderReference"), str) and item["orderReference"].strip() and item["orderReference"].strip() == str(year.get("orderReference") or "").strip():
            report.add("WARN", "ARR072", here, "the line's orderReference is the fiscal year's own; leave it out unless the line is decided under a different order")
        if item.get("subCategory") == "TARIFF_CHARGE" and not item.get("chargeType"):
            report.add("WARN", "ARR048", here, "a TARIFF_CHARGE row should say which charge it is in chargeType")
        bands = item.get("timeBands") if isinstance(item.get("timeBands"), list) else []
        slots = [e.get("periodRow") if isinstance(e.get("periodRow"), str) else e.get("scheduleRow") for e in (item["breakdown"] if isinstance(item.get("breakdown"), list) else []) if isinstance(e, dict) and isinstance(e.get("periodRow") or e.get("scheduleRow"), str)]
        slot_hours = bool(slots) and all(x in getattr(report, "timed_rows", ()) for x in slots)
        if item.get("chargeType") == "TIME_OF_DAY" and not bands and not slot_hours:
            report.add("WARN", "ARR048", here, "a TIME_OF_DAY charge should give its hours in timeBands")
        if any(isinstance(b, dict) and b.get("startTime") is not None and b.get("startTime") == b.get("endTime") for b in bands):
            report.add("ERROR", "ARR048", here, "a time band starts and ends at the same time")
        elif band_overlap(bands):
            report.add("WARN", "ARR048", here, "two time bands of this charge overlap")
        check_units(item, here, report)
        check_printed_as(item, here, report)
        for entry in item.get("breakdown") if isinstance(item.get("breakdown"), list) else []:
            if isinstance(entry, dict):
                check_printed_as(entry, f"{here} {entry.get('consumerClass') or entry.get('scheduleRow')}", report)
        is_balance = item.get("subCategory") in BALANCES
        if (item.get("category") == "SCHEDULE") != is_balance and item.get("category") != "QUANTITY":
            report.add("ERROR", "ARR050", here, "category SCHEDULE goes with the balance sub-categories (capital expenditure, work in progress, "
                       "fixed assets, loan, equity, capital contribution, receivables, working capital), and they with it")
        amount = item.get("amount")
        if item.get("category") == "INCOME" and isinstance(amount, (int, float)) and amount > 0 and item.get("effect") is None:
            report.add("WARN", "ARR014", here, "INCOME rows reduce the ARR: file the amount negative, or keep it as printed and set effect to DEDUCT")
        # Only for INCOME: v0.5 filed income negative, so DEDUCT on top would subtract it twice.
        # Other rows may truly deduct a negative figure ("Less: (Gap)/Surplus from true-up (329.96)").
        if item.get("effect") == "DEDUCT" and item.get("category") == "INCOME" and isinstance(amount, (int, float)) and amount < 0:
            report.add("WARN", "ARR023", here, "effect is DEDUCT but the income amount is negative; a deduction is a positive amount taken off its total")
        table = item.get("sourceTable")
        if table is not None and tables is not None and table not in tables:
            report.add("ERROR", "ARR030", here, f"sourceTable '{table}' is not a tableId in the filing's sourceTables")
        parts = [e for e in item.get("breakdown") or [] if isinstance(e, dict)] if isinstance(item.get("breakdown"), list) else []
        parts += [item["deviation"]] if isinstance(item.get("deviation"), dict) else []
        parts += [r for r in item.get("reasoning") or [] if isinstance(r, dict)] if isinstance(item.get("reasoning"), list) else []
        for part in parts:   # a class figure or deviation printed in another table
            other = part.get("sourceTable")
            if other is not None and tables is not None and other not in tables:
                report.add("ERROR", "ARR030", here, f"sourceTable '{other}' on a breakdown entry, deviation or reasoning is not a tableId in the filing's sourceTables")
        if table is not None and item.get("serialNumber") is not None:
            first = serials.setdefault((str(table), serial_key(item["serialNumber"])), item_id)
            if first != item_id:
                report.add("WARN", "ARR031", here, f"serialNumber {item['serialNumber']} is also on '{first}' in {table}")
        if item.get("includedIn") is not None:
            if item.get("amountStatus") != "INCLUDED_ELSEWHERE":
                report.add("WARN", "ARR028", here, "includedIn is set but amountStatus is not INCLUDED_ELSEWHERE")
            elif item["includedIn"] not in by_id or item["includedIn"] == item_id:
                report.add("ERROR", "ARR028", here, f"includedIn refers to '{item['includedIn']}', which is not another lineItemId in this fiscal year")
        elif item.get("amountStatus") == "INCLUDED_ELSEWHERE":
            report.add("WARN", "ARR028", here, "amountStatus is INCLUDED_ELSEWHERE; name the row that holds the amount in includedIn")
        is_quantity = item.get("category") == "QUANTITY"
        if is_quantity and amount is not None:
            report.add("ERROR", "ARR024", here, "a QUANTITY row carries its value in quantity; amount must be null")
        if is_quantity and item.get("quantity") is None and item.get("amountStatus") is None:
            report.add("WARN", "ARR024", here, "a QUANTITY row has neither quantity nor amountStatus")
        if not is_quantity and item.get("quantity") is not None:
            report.add("ERROR", "ARR024", here, "quantity is only allowed on a QUANTITY row")
        if item.get("amountStatus") is not None and amount is not None:
            report.add("ERROR", "ARR025", here, "amountStatus explains a null amount; this row has an amount")
        concept = item.get("concept")
        if concept is not None and CONCEPTS:
            known = CONCEPTS.get(concept)
            if known is None:
                report.add("ERROR", "ARR020", here, f"concept '{concept}' is not in concepts.json")
            elif (item.get("category") != known["category"]
                  and (item.get("category") not in ROLLUP_CATEGORIES or "GAP" in (item.get("category"), known["category"]))):
                # category only: ids from the published v0.5 examples keep their older subCategory
                report.add("WARN", "ARR021", here,
                           f"concept '{concept}' is normally {known['category']}, this row is {item.get('category')}")

        formula = item.get("formula")
        if item_id in loop_members:
            report.add("ERROR", "ARR057", here, "formula leads back to this row (a row cannot be a term of its own total, directly or through others)")
        children = [c for c in items if c.get("componentOf") == item_id and c.get("category") != "QUANTITY" and not c.get("memorandum")]
        if formula is not None:
            terms = parse_formula(formula)
            sums_rows = bool(terms) and all(t[-1] in {i.get("lineItemId") for i in items} for t in terms) if isinstance(terms, list) else False
            if item.get("category") not in ROLLUP_CATEGORIES + ("SCHEDULE",) and not children and not sums_rows:
                report.add("WARN", "ARR006", here, "formula is only meaningful on a row that is a sum or difference of other rows of the filing (a total, a head built from components, a closing balance)")
            if terms is None:
                report.add("WARN", "ARR009", here, "formula is not of the form 'id + id - id', so it cannot be checked")
                continue
            missing = [term for _, term in terms if term not in by_id]
            for term in missing:
                report.add("ERROR", "ARR005", here, f"formula refers to '{term}', which is not a lineItemId in this fiscal year")
            for _, term in terms:
                if term in by_id and by_id[term].get("memorandum"):
                    report.add("WARN", "ARR087", here, f"formula adds '{term}', a memorandum line that the document leaves out of its totals; "
                               "drop the term, or clear `memorandum` if the line is part of the total after all")
            amounts = [value(by_id[term]) for _, term in terms if term in by_id]
            if item_id not in balances:
                for _, term in terms:   # a balance is not a cost of the year
                    if term in balances:
                        report.add("ERROR", "ARR047", here, f"formula adds '{term}', a SCHEDULE row or a total of them; balances and capital expenditure do not enter a revenue-requirement roll-up")
            elif item.get("category") == "SCHEDULE" and not missing:
                check_rows_roll_forward(item, [(term_sign, by_id[term]) for term_sign, term in terms], here, report, places(item))
            if (item.get("category") in ("SUB_TOTAL", "ARR") and not missing
                    and isinstance(item.get("breakdown"), list)
                    and any(isinstance(e, dict) and e.get("scheduleRow") is not None for e in item["breakdown"])):
                # a schedule prints the total of every station or scheme, not only of the column
                check_rows_roll_forward(item, [(term_sign, by_id[term]) for term_sign, term in terms], here, report, places(item))
            if item.get("category") == "QUANTITY" and not missing:
                check_quantity_formula(item, [(term_sign, by_id[term]) for term_sign, term in terms], here, report)
                continue
            if missing or item.get("amount") is None:
                continue
            for term_sign, term in terms:
                # not on GAP rows: a "Surplus/(Gap)" table adds its "Less: Revenue" row (revenue less requirement)
                if by_id[term].get("effect") == "DEDUCT" and term_sign > 0 and item.get("category") != "GAP":
                    report.add("WARN", "ARR022", here, f"formula adds '{term}', whose effect is DEDUCT")
            unfiled = [term for _, term in terms if value(by_id[term]) is None]
            if unfiled:
                report.add("WARN", "ARR019", here, f"roll-up not checked: {', '.join(unfiled)} has no amount (null is not zero)")
                continue
            listed = {term for _, term in terms}
            for child in children:
                if child.get("lineItemId") not in listed:
                    report.add("WARN", "ARR018", here, f"'{child.get('lineItemId')}' names this row in componentOf but is missing from its formula")
            total = sum(term_sign * value(by_id[term]) for term_sign, term in terms)
            likely, worst = allowance([by_id[term] for _, term in terms] + [item])
            if differs(total, item["amount"], worst):
                report.arith("ARR007", here, f"amount {item['amount']} does not equal its formula ({round(total, 2)})", item.get("discrepancy"))
            elif differs(total, item["amount"], likely):
                report.arith_likely("ARR007", here, f"amount {item['amount']} differs from its formula ({round(total, 2)}) by more than rounding of {len(terms)} terms is likely to leave "
                                    f"({round(likely, 4)}), though not more than the worst case ({round(worst, 4)}). Check the figures; if the document itself is off, say so in `discrepancy`", item.get("discrepancy"))
        elif children and item_id not in balances and any(c.get("lineItemId") in balances for c in children):
            report.add("ERROR", "ARR047", here, "a SCHEDULE row or a total of them names this row in componentOf; balances and capital expenditure do not enter a revenue-requirement roll-up")
        elif children and item.get("category") in ROLLUP_CATEGORIES + ("SCHEDULE",) and item.get("amount") is not None:
            unfiled = [c.get("lineItemId") for c in children if value(c) is None]
            if unfiled:
                report.add("WARN", "ARR019", here, f"roll-up not checked: {', '.join(map(str, unfiled))} has no amount (null is not zero)")
            else:
                total = sum(sign(c) * value(c) for c in children)
                likely, worst = allowance(children + [item])
                if differs(total, item["amount"], worst):
                    report.arith("ARR008", here, f"amount {item['amount']} does not equal the sum of its components ({round(total, 2)})", item.get("discrepancy"))
                elif differs(total, item["amount"], likely):
                    report.arith_likely("ARR008", here, f"amount {item['amount']} differs from the sum of its components ({round(total, 2)}) by more than rounding of {len(children)} terms is likely to leave "
                                        f"({round(likely, 4)}), though not more than the worst case ({round(worst, 4)}). Check the figures; if the document itself is off, say so in `discrepancy`", item.get("discrepancy"))

    check_includes(items, where, report, by_id)
    seen_concepts: dict[str, str] = {}
    for item in items:   # two totals of one year claiming the same meaning cannot be compared across filings
        concept = item.get("concept")
        if isinstance(concept, str) and item.get("category") in ROLLUP_CATEGORIES and item.get("amount") is not None:
            other = seen_concepts.setdefault(concept, str(item.get("lineItemId")))
            if other != str(item.get("lineItemId")):
                report.add("WARN", "ARR029", f"{where} {item.get('lineItemId')}", f"concept '{concept}' is also on '{other}' in this year; only one total should carry it")

    if year.get("amountBasis") == "NOT_FILED" and any(i.get("amount") is not None for i in items):
        report.add("WARN", "ARR013", where, "NOT_FILED year carries amounts; use null for rows that were not filed")


ISO_DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
FILING_MONTH = re.compile(r"^[0-9]{4}-(0[1-9]|1[0-2])\Z")


def check_filing_month(filing: dict, where: str, report: Report) -> None:
    """`filingMonth` is a month YYYY-MM, and a `filingDate` given beside it falls in it (ARR073)."""
    if "filingMonth" not in filing:
        return
    month, date = filing["filingMonth"], filing.get("filingDate")
    if not isinstance(month, str) or not FILING_MONTH.match(month):
        report.add("ERROR", "ARR073", where, "filingMonth is a calendar month written YYYY-MM (2025-11)")
    elif isinstance(date, str) and not date.startswith(month + "-"):
        report.add("ERROR", "ARR073", where, f"filingDate {date} is not in filingMonth {month}")


def check_same_money(filing: dict, where: str, report: Report) -> None:
    """`sameMoneyAs` points at a line of another payload that is listed in relatedFilings (ARR075). The other file is not read."""
    related = {r.get("filingReference") for r in filing.get("relatedFilings") or [] if isinstance(r, dict)}
    for year in filing.get("fiscalYears") or []:
        for item in year.get("lineItems") or []:
            link = item.get("sameMoneyAs") if isinstance(item, dict) else None
            if not isinstance(link, dict):
                continue
            spot = f"{where} {year.get('fiscalYear')} {item.get('lineItemId')}"
            target = link.get("filingReference")
            if isinstance(target, str) and target and target == filing.get("id"):
                report.add("ERROR", "ARR075", spot, "sameMoneyAs points at this payload itself; link lines of one payload with includedIn, formula or carriedFrom")
            elif target not in related:
                report.add("WARN", "ARR075", spot, f"sameMoneyAs names '{target}', which is not in relatedFilings; list the payload there. The other file is not opened, so the two figures are not compared")


GAP_CONCEPTS = ("revenue-gap", "opening-revenue-gap", "closing-revenue-gap")
SIGN_FACTOR = {"DEFICIT_POSITIVE": 1, "SURPLUS_POSITIVE": -1}
# Severity of a gap amount with no sign convention (ARR077). A WARN: no built pilot payload gains
# an ERROR from it, but the committed valid fixture valid_v06_line_notes.json prints a gap with no
# convention, and a rule that turns a v0.6 payload that was valid into an error is not additive.
MISSING_SIGN_LEVEL = "WARN"
COST_CATEGORIES = ("FIXED", "VARIABLE", "ADJUSTMENT", "SUB_TOTAL", "ARR")   # lines a disallowance can be cut from (ARR089, ARR090)
REVIEW_STATUSES = ("ACCEPTED", "MODIFIED", "DISALLOWED", "DEFERRED", "NOT_REVIEWED")


def as_list(x) -> list:
    return x if isinstance(x, list) else []


def is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def gap_convention(item: dict, table_signs: dict):
    """The line's signConvention, else the one of its source table, else None."""
    return item.get("signConvention") or table_signs.get(item.get("sourceTable"))


def closes_on_terms(found: dict, by_id: dict) -> bool:
    """False when the closing gap is built (formula or componentOf) from rows other than the four roll-forward terms."""
    allowed = {i.get("lineItemId") for i in found.values()}
    closing = found["closing"]
    leaves, todo, seen = set(), [closing.get("lineItemId")], set()
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        row = by_id.get(name)
        terms = parse_formula(row["formula"]) if row and isinstance(row.get("formula"), str) else None
        kids = [i.get("lineItemId") for i in by_id.values() if i.get("componentOf") == name]
        parts = [t for _, t in terms] if terms else kids
        if name != closing.get("lineItemId") and name in allowed:
            leaves.add(name)
        elif parts:
            todo.extend(parts)
        else:
            leaves.add(name)
    return leaves <= allowed


def check_gap_signs(filing: dict, where: str, report: Report) -> None:
    """Sign of a gap (ARR077) and the roll-forward opening + year + carrying cost = closing (ARR078).

    `signConvention` says what a positive amount means. A gap line (category GAP, or the concepts
    revenue-gap, opening-revenue-gap, closing-revenue-gap) or a carrying cost printed on a gap
    has to say it, on the line or through its source table, once its amount is not zero.
    The roll-forward turns each term to deficit-positive by its own convention before adding,
    so a table that prints the opening gap one way and the closing gap the other still compares.
    """
    table_signs = {t.get("tableId"): t.get("signConvention") for t in as_list(filing.get("sourceTables"))
                   if isinstance(t, dict) and t.get("signConvention")}
    for year in as_list(filing.get("fiscalYears")):
        if not isinstance(year, dict):
            continue
        here = f"{where} {year.get('fiscalYear', '')}"
        items = [i for i in as_list(year.get("lineItems")) if isinstance(i, dict)]
        by_id = {i.get("lineItemId"): i for i in items}
        gap_tables = {i.get("sourceTable") for i in items if i.get("category") == "GAP" and i.get("sourceTable")}

        def on_gap(item: dict) -> bool:
            if item.get("category") == "GAP" or item.get("concept") in GAP_CONCEPTS:
                return True
            if item.get("concept") == "carrying-cost" or item.get("subCategory") == "CARRYING_COST":
                parent = by_id.get(item.get("componentOf"))
                return (parent is not None and parent.get("category") == "GAP") or (item.get("sourceTable") in gap_tables)
            return False

        for item in items:
            amount = item.get("amount")
            if on_gap(item) and is_number(amount) and amount != 0 and gap_convention(item, table_signs) is None:
                report.add(MISSING_SIGN_LEVEL, "ARR077", f"{here} {item.get('lineItemId')}",
                           "a gap amount that is not zero says no signConvention, on the line or on its source table; the reader cannot tell a deficit from a surplus")
        found = {}
        why = None   # why the roll-forward was not run, said once a closing gap exists (a skipped check is not a passed one)
        for key, concept in (("opening", "opening-revenue-gap"), ("year", "revenue-gap"), ("closing", "closing-revenue-gap"), ("carrying", "carrying-cost")):
            same = [i for i in items if i.get("concept") == concept and (key != "carrying" or on_gap(i))]
            found[key] = same[0] if len(same) == 1 else None
            if len(same) > 1 and why is None:
                why = f"{len(same)} lines have the concept {concept}"
            elif not same and why is None:
                why = f"no line has the concept {concept}"
        closing_lines = [i for i in items if i.get("concept") == "closing-revenue-gap"]
        if why or any(v is None for v in found.values()):
            if closing_lines:
                report.add("WARN", "ARR078", f"{here} {closing_lines[0].get('lineItemId')}", f"roll-forward not checked: {why or 'a term is missing'}")
            continue
        terms = {}
        for key, item in found.items():
            amount = item.get("amount")
            if amount is None and item.get("amountStatus") in NOTHING_HERE:
                amount = 0
            convention = gap_convention(item, table_signs)
            if not is_number(amount) or convention not in SIGN_FACTOR:
                why = f"'{item.get('lineItemId')}' has no {'amount' if not is_number(amount) else 'signConvention'}"
                terms = None
                break
            terms[key] = (SIGN_FACTOR[convention] * amount, item)
        if not terms:
            report.add("WARN", "ARR078", f"{here} {found['closing'].get('lineItemId')}", f"roll-forward not checked: {why}")
            continue
        if not closes_on_terms(found, by_id):
            report.add("WARN", "ARR078", f"{here} {found['closing'].get('lineItemId')}",
                       "roll-forward not checked: the closing gap's formula also takes other rows")
            continue
        decimals = whole(year.get("decimals"))
        total = terms["opening"][0] + terms["year"][0] + terms["carrying"][0]
        allow = sum(tolerance([t[1].get("amount")], decimals) for t in terms.values() if is_number(t[1].get("amount")))
        closing = terms["closing"]
        if differs(total, closing[0], allow):
            message = (f"closing gap {closing[1].get('amount')} does not equal opening gap + gap for the year + carrying cost "
                       f"({round(SIGN_FACTOR[gap_convention(closing[1], table_signs)] * total, 2)} in the closing line's own sign)")
            note = closing[1].get("discrepancy")
            if report.arithmetic == "off":
                continue   # not return: the later years' ARR077 is not an arithmetic check
            if isinstance(note, str) and note.strip():
                report.add("NOTE", "ARR078", f"{here} {closing[1].get('lineItemId')}", f"{message}; acknowledged: {note}")
            else:   # a warning in every mode: filings often add rows the four terms do not cover
                report.add("WARN", "ARR078", f"{here} {closing[1].get('lineItemId')}", message)


def latest(candidates: list, own: dict) -> list:
    """The latest of several entries of one fiscal year that hold a line: those that no other candidate supersedes (`supersedes`
    names the entry it replaces). Where several remain and `own`, the entry holding the review, is one of them, the review
    belongs to that entry's order and it is the one used. Otherwise they stay several: ambiguous, not checked."""
    def replaces(newer: dict, older: dict) -> bool:
        reference = newer.get("supersedes")
        return isinstance(reference, dict) and bool(reference) and all(older.get(k) == v for k, v in reference.items() if k in REFERENCE_KEYS)
    left = [c for c in candidates if not any(o is not c and replaces(o[0], c[0]) for o in candidates)]
    if len(left) > 1:
        mine = [c for c in left if c[0] is own]
        return mine if mine else left
    return left


def check_commission_review(filing: dict, where: str, report: Report) -> None:
    """`commissionReview` on a line: reason (ARR080), disallowed amount (ARR079, ARR082), directive (ARR081)."""
    directives = {str(d.get("directiveId")).strip() for d in as_list(filing.get("directives")) if isinstance(d, dict)}
    years = [y for y in as_list(filing.get("fiscalYears")) if isinstance(y, dict)]

    def basis(year: dict):
        kind, by = year.get("amountBasis"), year.get("statedBy")
        if kind == "PROPOSED" or (kind == "TRUED_UP" and by == "LICENSEE"):
            return "claimed"
        if kind == "APPROVED" or (kind == "TRUED_UP" and by == "COMMISSION"):
            return "approved"
        return None

    for year in years:
        for item in as_list(year.get("lineItems")):
            review = item.get("commissionReview") if isinstance(item, dict) else None
            if not isinstance(review, dict):
                continue
            here = f"{where} {year.get('fiscalYear', '')} {item.get('lineItemId')}"
            treatment, amount = review.get("treatment"), review.get("disallowedAmount")
            if treatment in ("DISALLOWED", "MODIFIED") and not (isinstance(review.get("reason"), str) and review["reason"].strip()):
                report.add("WARN", "ARR080", here, f"a {treatment} line should carry the Commission's reason")
            if is_number(amount) and amount != 0 and treatment == "ACCEPTED":   # 0 says nothing was disallowed, which is what ACCEPTED says
                report.add("ERROR", "ARR079", here, "disallowedAmount is set on a line the Commission ACCEPTED; "
                           "change the treatment to MODIFIED or DISALLOWED, or remove the amount")
            if is_number(amount) and amount != 0 and item.get("category") not in COST_CATEGORIES:
                report.add("WARN", "ARR090", here, f"disallowedAmount is a cost the Commission did not allow; a {item.get('category')} line has no disallowance "
                           "(a gap, revenue, income or quantity is re-estimated, not cut). Remove it and let the line's own amount carry the Commission's figure")
            ref = review.get("directiveId")
            if isinstance(ref, str) and ref.strip() not in directives:
                report.add("WARN", "ARR081", here, f"directiveId '{ref}' is not a directiveId in this filing's directives")
            sides: dict = {"claimed": [], "approved": []}   # (year entry, its line) for every entry of this fiscal year
            for other in years:
                side = basis(other)
                if side and other.get("fiscalYear") == year.get("fiscalYear"):
                    sides[side] += [(other, i) for i in as_list(other.get("lineItems")) if isinstance(i, dict) and i.get("lineItemId") == item.get("lineItemId") and is_number(i.get("amount"))]
            claimed_side, approved_side = latest(sides["claimed"], year), latest(sides["approved"], year)
            if len(claimed_side) != 1 or len(approved_side) != 1:
                continue   # not both present, or still more than one candidate: ambiguous, not checked
            claimed, approved = claimed_side[0][1]["amount"], approved_side[0][1]["amount"]
            allow = tolerance([claimed, approved, amount if is_number(amount) else 0], whole(year.get("decimals")))
            if item.get("category") in COST_CATEGORIES:   # treatment against the numbers, on the lines a cost can be cut from
                cut = differs(claimed, approved, allow)
                if treatment == "ACCEPTED" and cut:
                    report.add("WARN", "ARR089", here, f"treatment ACCEPTED, but the approved amount {approved} is not the claimed {claimed}; "
                               "set the treatment to MODIFIED (or DISALLOWED) with the Commission's reason, or correct the amount")
                elif treatment in ("MODIFIED", "DISALLOWED") and not cut:
                    report.add("WARN", "ARR089", here, f"treatment {treatment}, but the approved amount {approved} is the claimed {claimed}; "
                               "set the treatment to ACCEPTED, or correct the claimed or approved amount")
            if not is_number(amount):
                continue
            if item.get("category") == "INCOME" or item.get("effect") == "DEDUCT":   # an income cut is filed negative; the disallowance is not
                claimed, approved = abs(claimed), abs(approved)
            if differs(claimed - approved, amount, allow):
                message = (f"disallowedAmount {amount} does not equal claimed {claimed} less approved {approved} ({round(claimed - approved, 2)}). "
                           f"If the order cut the whole difference, set disallowedAmount to {round(claimed - approved, 2)}. If the claim or the approval is the wrong entry, "
                           "correct that entry (name the later of two approvals in `supersedes`). "
                           "If the order itself prints another figure, keep it and say so in `discrepancy` on the line")
                note = item.get("discrepancy")
                if isinstance(note, str) and note.strip():
                    report.add("NOTE", "ARR082", here, f"{message}; acknowledged: {note}")
                else:
                    report.add("WARN", "ARR082", here, message)


def check_period_entries(filing: dict, where: str, report: Report, tables: set) -> None:
    """`periodEntries`: figures for a span of fiscal years. Ids are unique kebab-case, the span runs forward, an amount and an
    amountStatus are not both given, a table is known (ARR030), and `formula` adds other entries correctly (ARR085, ARR086)."""
    entries = [e for e in as_list(filing.get("periodEntries")) if isinstance(e, dict)]
    if not entries:
        return
    by_id: dict = {}
    for entry in entries:
        entry_id = entry.get("periodEntryId")
        here = f"{where} periodEntries {entry_id}"
        if not isinstance(entry_id, str) or not KEBAB.match(entry_id):
            report.add("ERROR", "ARR085", here, "periodEntryId must be kebab-case (lowercase letters, digits, hyphens)")
            continue
        if entry_id in by_id:
            report.add("ERROR", "ARR085", here, "periodEntryId appears more than once; give each entry its own id")
            continue
        by_id[entry_id] = entry
    for entry_id, entry in by_id.items():
        here = f"{where} periodEntries {entry_id}"
        first, last = FISCAL_YEAR.match(str(entry.get("fromYear"))), FISCAL_YEAR.match(str(entry.get("toYear")))
        if first and last and int(last.group(1)) < int(first.group(1)):
            report.add("ERROR", "ARR085", here, f"toYear {entry['toYear']} is before fromYear {entry['fromYear']}; the span runs forward")
        if entry.get("amount") is not None and entry.get("amountStatus") is not None:
            report.add("ERROR", "ARR085", here, "an entry has an amount and an amountStatus; amountStatus explains a missing amount")
        if entry.get("sourceTable") is not None and entry["sourceTable"] not in tables:
            report.add("ERROR", "ARR030", here, f"sourceTable '{entry['sourceTable']}' is not a tableId in the filing's sourceTables")
        formula = entry.get("formula")
        if formula is None:
            continue
        terms = parse_formula(formula) if isinstance(formula, str) else None
        if terms is None:
            report.add("WARN", "ARR085", here, "formula is not of the form 'id + id - id', so it cannot be checked")
            continue
        missing = [term for _, term in terms if term not in by_id]
        for term in missing:
            report.add("ERROR", "ARR085", here, f"formula refers to '{term}', which is not a periodEntryId in this filing")
        if any(term == entry_id for _, term in terms):
            report.add("ERROR", "ARR085", here, "formula names the entry itself; an entry cannot be a term of its own total")
            continue
        if missing or not is_number(entry.get("amount")):
            continue
        parts = [(term_sign, by_id[term].get("amount")) for term_sign, term in terms]
        if not all(is_number(v) for _, v in parts):
            report.add("WARN", "ARR086", here, "bridge not checked: a term has no figure (null is not zero)")
            continue
        total = sum(term_sign * v for term_sign, v in parts)
        places = whole(entry.get("decimals"))
        allow = sum(tolerance([v], whole(by_id[term].get("decimals")) if whole(by_id[term].get("decimals")) is not None else places) for (_, term), (_, v) in zip(terms, parts)) + tolerance([entry["amount"]], places)
        if differs(total, entry["amount"], allow):
            report.arith("ARR086", here, f"amount {entry['amount']} does not equal its formula ({round(total, 4)}). Check each term against the table; "
                         "if the document itself does not add up, copy it as printed and say so in `discrepancy`", entry.get("discrepancy"))


def runs_backwards(start, end) -> bool:
    """True when both are fiscal years (FY 2024-25) or both ISO dates, and the end is before the start.
    Two values of another or a mixed form are not compared."""
    if not isinstance(start, str) or not isinstance(end, str):
        return False
    return any(form.match(start) and form.match(end) for form in (FISCAL_YEAR, ISO_DATE)) and end < start


def check_filing(filing: dict, where: str, report: Report) -> None:
    ids = [str(t.get("tableId")) for t in filing.get("sourceTables") or [] if isinstance(t, dict)]
    tables: set = set(ids)   # no sourceTables: every sourceTable is unknown
    if ids:
        tables = set(ids)
        for repeated in sorted({i for i in ids if ids.count(i) > 1}):
            report.add("ERROR", "ARR030", where, f"tableId '{repeated}' appears more than once in sourceTables")
    seen_years: set[tuple] = set()
    consumer_classes = check_classes(filing, where, report)
    schedule_rows = check_rows(filing, where, report)
    report.row_decimals = {r.get("rowId"): whole(r.get("decimals")) for r in filing.get("scheduleRows") or []
                           if isinstance(r, dict) and isinstance(r.get("rowId"), str) and whole(r.get("decimals")) is not None and whole(r.get("decimals")) >= 0}
    check_filing_month(filing, where, report)
    report.filing_line_ids = {i.get("lineItemId") for y in filing.get("fiscalYears") or [] if isinstance(y, dict)
                              for i in y.get("lineItems") or [] if isinstance(i, dict)}
    report.table_units = {t.get("tableId"): t.get("printedUnit") for t in filing.get("sourceTables") or [] if isinstance(t, dict)}
    report.timed_rows = {r.get("rowId") for r in filing.get("scheduleRows") or [] if isinstance(r, dict) and isinstance(r.get("rowId"), str) and r.get("timeBands")}
    for r in filing.get("scheduleRows") or []:
        if isinstance(r, dict) and isinstance(r.get("timeBands"), list):
            if any(isinstance(b, dict) and b.get("startTime") is not None and b.get("startTime") == b.get("endTime") for b in r["timeBands"]):
                report.add("ERROR", "ARR048", f"{where} {r.get('rowId')}", "a time band starts and ends at the same time")
            elif band_overlap(r["timeBands"]):
                report.add("WARN", "ARR048", f"{where} {r.get('rowId')}", "two time bands of this row overlap")
    directives = filing.get("directives") if isinstance(filing.get("directives"), list) else []
    directive_ids = [str(d.get("directiveId")).strip() for d in directives if isinstance(d, dict)]
    for repeated in sorted({str(i) for i in directive_ids if directive_ids.count(i) > 1}):
        report.add("ERROR", "ARR049", where, f"directiveId '{repeated}' appears more than once in directives")
    classes: dict[str, tuple] = {}
    for year in filing.get("fiscalYears") or []:
        label = str(year.get("fiscalYear", ""))
        here = f"{where} {label}"
        key = (label, str(year.get("amountBasis")), year.get("statedBy"), year.get("orderReference"), year.get("periodStart"), year.get("periodEnd"))
        if key in seen_years:
            report.add("ERROR", "ARR010", here, f"fiscal year appears twice with the same amountBasis ({key[1]}), statedBy, orderReference and period")
        seen_years.add(key)
        if year.get("amountBasis") == "TRUED_UP" and not year.get("statedBy"):
            report.add("WARN", "ARR059", here, "a TRUED_UP year should say who stated it (statedBy): the licensee's claim and the Commission's order differ")
        if year.get("yearType") == "ENSUING_YEAR" and year.get("amountBasis") in ("AUDITED", "ACTUAL", "TRUED_UP"):
            report.add("WARN", "ARR059", here, f"an ENSUING_YEAR cannot be {year.get('amountBasis')}: the year has not ended")
        if year.get("amountBasis") == "COUNTERFACTUAL" and not (isinstance(year.get("assumption"), str) and year["assumption"].strip()):
            report.add("WARN", "ARR084", here, "a COUNTERFACTUAL entry is a what-if; say the assumption it is recomputed under in `assumption` (for example 'with the approved distribution loss')")
        match = FISCAL_YEAR.match(label)
        if not match or (int(match.group(1)) + 1) % 100 != int(match.group(2)):
            report.add("WARN", "ARR011", here, "fiscal year label is not of the form 'FY 2024-25'")
        check_year(year, here, report, tables, consumer_classes, schedule_rows)
        for column in year.get("tableColumns") or []:
            if isinstance(column, dict) and tables is not None and column.get("sourceTable") not in tables:
                report.add("ERROR", "ARR030", here, f"tableColumns names '{column.get('sourceTable')}', which is not a tableId in sourceTables")
        for item in year.get("lineItems") or []:
            pair = (item.get("category"), item.get("subCategory"))
            first = classes.setdefault(item.get("lineItemId", ""), pair)
            if first != pair:
                report.add("ERROR", "ARR015", f"{here} {item.get('lineItemId')}",
                           f"category/subCategory {pair} differs from {first} used for the same lineItemId in another year")

    check_deviations(filing, where, report)
    check_carried(filing, where, report)
    check_norms(filing, where, report)
    check_scales(filing, where, report)
    check_supersedes(filing, where, report)
    check_same_money(filing, where, report)
    check_gap_signs(filing, where, report)
    check_commission_review(filing, where, report)
    check_period_entries(filing, where, report, tables)
    has_period = bool(filing.get("controlPeriodStart") or filing.get("controlPeriodEnd"))
    if filing.get("filingType") == "MYT" and not (filing.get("controlPeriodStart") and filing.get("controlPeriodEnd")):
        report.add("WARN", "ARR012", where, "MYT filing should carry controlPeriodStart and controlPeriodEnd")
    start, end = filing.get("controlPeriodStart"), filing.get("controlPeriodEnd")
    if runs_backwards(start, end):
        report.add("ERROR", "ARR058", where, "controlPeriodEnd is before controlPeriodStart")
    for entry in filing.get("fiscalYears") or []:
        if isinstance(entry, dict) and runs_backwards(entry.get("periodStart"), entry.get("periodEnd")):
            report.add("ERROR", "ARR058", f"{where} {entry.get('fiscalYear')}", "periodEnd is before periodStart")
    components = [c for c in filing.get("filingComponents") or [] if isinstance(c, dict)]
    labels = {str(y.get("fiscalYear")) for y in filing.get("fiscalYears") or []}
    related = [r for r in filing.get("relatedFilings") or [] if isinstance(r, dict)]
    # Only a payload of the same proceeding may hold years this one names; that is not checked here.
    bundled = any(r.get("relation") in BUNDLE and r.get("filingReference") not in (None, filing.get("id")) for r in related)
    if "regulation" in filing:
        report.add("WARN", "ARR035", where, "'regulation' was replaced by 'regulations' (a list of {title, appliesToYears})")
    if any("fiscalYears" in c for c in components):
        report.add("WARN", "ARR035", where, "a component's 'fiscalYears' was renamed 'componentYears'")
    for component in components:
        for label in component.get("componentYears") or []:
            if label not in labels and not bundled:
                report.add("WARN", "ARR026", where, f"component {component.get('componentType')} names {label}, which is not a fiscal year of this filing or of a related filing")
    for regulation in filing.get("regulations") or []:
        for label in (regulation.get("appliesToYears") or []) if isinstance(regulation, dict) else []:
            if label not in labels and not bundled:
                report.add("WARN", "ARR033", where, f"regulation applies to {label}, which is not a fiscal year of this filing or of a payload of the same proceeding")
    for link in related:
        if link.get("filingReference") is not None and link.get("filingReference") == filing.get("id"):
            report.add("ERROR", "ARR034", where, "relatedFilings refers to this filing itself")
    # v0.6: a control period on a non-MYT filing is normal (an annual filing inside a control period)


CALCULATION_EBNF = """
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
"""

# Every check the validator makes: (code, level, kind, what it finds, what to do).
# level ERROR / ARITH (an arithmetic check: ERROR, or WARN with --arithmetic=warn, or NOTE when `discrepancy` acknowledges it) are
# normative; WARN / NOTE are advisory. Run --write-checks after a change, so that CHECKS.md stays in step.
CHECKS = [
    ("ARR000", "ERROR", "normative", "The file is not JSON, holds no filing or something other than an ArrFiling object, has no `fiscalYears` or `lineItems`, or the folder holds no JSON file.", "Fix the JSON; validate against schema.json first."),
    ("ARR001", "ERROR", "normative", "A lineItemId appears twice in one fiscal-year entry.", "Give each line of the entry its own id."),
    ("ARR002", "ERROR", "normative", "A lineItemId is not kebab-case.", "Use lowercase letters, digits and single hyphens."),
    ("ARR003", "ERROR", "normative", "componentOf names a line that is not in the entry.", "Name a lineItemId of the same fiscal-year entry."),
    ("ARR004", "ERROR", "normative", "The componentOf chain loops back on itself.", "Break the loop; a total is never its own component."),
    ("ARR005", "ERROR", "normative", "formula, calculation or shareOf names a line that is not in the entry.", "Correct the name or add the line."),
    ("ARR006", "WARN", "advisory", "A formula sits on a row that is neither a total nor built from other rows (free text, or ids that are not rows of the filing).", "Use `calculation`, `particulars` or `reasoning` for a working in words; see Why ARR006 is relaxed."),
    ("ARR007", "ARITH", "normative", "A row's amount differs from its formula by more than the worst-case rounding of its terms.", "Check the figures; if the document itself is wrong, copy it and state it in `discrepancy`."),
    ("ARR007", "WARN", "advisory", "A row's amount differs from its formula by more than the likely rounding of many terms, but not the worst case.", "Check the figures, or add `discrepancy`."),
    ("ARR008", "ARITH", "normative", "A total's amount differs from the sum of its componentOf rows (memorandum rows are not summed) by more than the worst-case rounding.", "Check the figures, the effect of each row, or add `discrepancy`."),
    ("ARR008", "WARN", "advisory", "As ARR007, for a total of componentOf rows: beyond the likely rounding, inside the worst case.", "Check the figures, or add `discrepancy`."),
    ("ARR009", "WARN", "advisory", "A formula is not `id + id - id`, so it cannot be checked.", "Rewrite it over line ids, or move the words to `particulars`."),
    ("ARR010", "ERROR", "normative", "Two entries of one fiscal year share amountBasis, statedBy, orderReference and period.", "Tell them apart by statedBy, orderReference or period, or merge them."),
    ("ARR011", "WARN", "advisory", "The fiscal-year label is not `FY 2024-25`.", "Write the label as FY YYYY-YY."),
    ("ARR012", "WARN", "advisory", "An MYT filing has no control period start and end.", "Fill controlPeriodStart and controlPeriodEnd."),
    ("ARR013", "WARN", "advisory", "A NOT_FILED year carries amounts.", "Use null for rows that were not filed."),
    ("ARR014", "WARN", "advisory", "An INCOME row is positive with no effect.", "File it negative, or keep the printed sign and set effect DEDUCT."),
    ("ARR015", "ERROR", "normative", "One lineItemId has different category or subCategory in two years.", "Keep one meaning per id, or use a new id."),
    ("ARR017", "WARN", "advisory", "componentOf names a row that is not a SUB_TOTAL, ARR or GAP, nor a head with its own `formula`.", "Point at the total, state the head's `formula`, or leave componentOf out."),
    ("ARR018", "WARN", "advisory", "A row names a total in componentOf but is missing from the total's formula.", "Add it to the formula, or remove componentOf."),
    ("ARR019", "WARN", "advisory", "A roll-up was not checked because a term has no amount (null is not zero).", "Give the term an amount or an amountStatus that counts as nothing."),
    ("ARR020", "ERROR", "normative", "concept is not in concepts.json.", "Use a listed concept or leave it out."),
    ("ARR021", "WARN", "advisory", "A row's category is not the concept's normal category.", "Check the concept, or the row's category."),
    ("ARR022", "WARN", "advisory", "A formula adds a row whose effect is DEDUCT.", "Subtract it in the formula."),
    ("ARR023", "WARN", "advisory", "An INCOME row has effect DEDUCT and a negative amount (taken off twice).", "Make the amount positive with DEDUCT, or negative with no effect."),
    ("ARR024", "ERROR", "normative", "A QUANTITY row has an amount, or another row has a quantity.", "Carry quantities in quantity and money in amount."),
    ("ARR024", "WARN", "advisory", "A QUANTITY row has neither quantity nor amountStatus.", "Give the figure or the reason it is missing."),
    ("ARR025", "ERROR", "normative", "A row (or breakdown entry) has an amount and an amountStatus.", "amountStatus explains a null amount; remove one."),
    ("ARR026", "WARN", "advisory", "A filing component names a year that is not in this or a related filing.", "Correct componentYears or relate the filing that holds the year."),
    ("ARR028", "ERROR", "normative", "includedIn names a row that is not another line of the entry.", "Name the row that holds the amount."),
    ("ARR028", "WARN", "advisory", "includedIn and INCLUDED_ELSEWHERE do not go together.", "Set both, or neither."),
    ("ARR029", "WARN", "advisory", "Two totals of one year carry the same concept.", "Only one total should carry it."),
    ("ARR030", "ERROR", "normative", "A sourceTable is not a tableId in sourceTables, or a tableId repeats.", "List the table in sourceTables or correct the name."),
    ("ARR031", "WARN", "advisory", "A serialNumber is used twice in one table.", "Check the serial against the table."),
    ("ARR033", "WARN", "advisory", "A regulation applies to a year not in the filing or its proceeding.", "Correct appliesToYears."),
    ("ARR034", "ERROR", "normative", "relatedFilings points at the filing itself.", "Point at another payload."),
    ("ARR035", "WARN", "advisory", "A field name of an unpublished v0.6 draft is used (regulation, component fiscalYears).", "Use regulations, componentYears."),
    ("ARR036", "ARITH", "normative", "A deviation's controllable and uncontrollable parts do not add to it.", "Check the split, or add `discrepancy`."),
    ("ARR037", "ARITH", "normative", "A deviation is not the difference from the entry comparedWith names.", "Check both entries, or add `discrepancy`."),
    ("ARR038", "ERROR", "normative", "comparedWith is malformed or matches no entry or several.", "Name amountBasis plus statedBy, orderReference or period so one entry matches."),
    ("ARR038", "WARN", "advisory", "A deviation is not checked because the entry has no comparedWith.", "Add comparedWith."),
    ("ARR039", "ERROR", "normative", "consumerClasses is malformed (ids, parents, loops).", "Give each class a unique classId and a parent that is a classId."),
    ("ARR040", "ERROR", "normative", "A breakdown is malformed: unknown or repeated class or row, or periodRow without a period row.", "List every class or row in consumerClasses or scheduleRows; name each once."),
    ("ARR041", "WARN", "advisory", "A breakdown misses its total by more than the likely rounding of many entries, but not the worst case.", "Check the figures, or add `discrepancy`."),
    ("ARR041", "ARITH", "normative", "The entries of a breakdown do not add to the line total (or a group to its members) by more than the worst-case rounding. Not made on a line with pooledAcross.", "Check the figures; set `pooledAcross` for a pool's shares, `aggregation` PARTIAL or NONE for partial lists, or `discrepancy` if the document is wrong."),
    ("ARR042", "ARITH", "normative", "A weighted average lies outside the class values, or SAME_FOR_ALL classes differ.", "Check the figures or aggregation, or add `discrepancy`."),
    ("ARR043", "ERROR", "normative", "A class carries amount on a QUANTITY line, or quantity on a money line.", "Use quantity for QUANTITY lines and amount for money."),
    ("ARR043", "WARN", "advisory", "A class's unit differs from the line's; its group is not summed.", "Use one unit per line."),
    ("ARR044", "ERROR", "normative", "scheduleRows is malformed (ids, parents, loops).", "Give each row a unique rowId and a parent that is a rowId."),
    ("ARR045", "ERROR", "normative", "A breakdown mixes consumer classes and schedule rows, or a periodRow is not a PERIOD row.", "Use two lines, or a row of kind PERIOD."),
    ("ARR046", "ARITH", "normative", "A schedule row's closing or total does not follow from its own movements.", "Check the row's figures, or add `discrepancy`."),
    ("ARR047", "ERROR", "normative", "A balance (SCHEDULE row) enters a revenue-requirement roll-up.", "Keep balances out of ARR totals."),
    ("ARR048", "ERROR", "normative", "A time band starts and ends at the same time.", "Give distinct start and end times."),
    ("ARR048", "WARN", "advisory", "A tariff charge lacks chargeType or timeBands, or its bands overlap.", "Say which charge it is and its hours."),
    ("ARR049", "ERROR", "normative", "A directiveId repeats.", "Use unique directiveIds."),
    ("ARR050", "ERROR", "normative", "category SCHEDULE and the balance sub-categories do not go together.", "Use SCHEDULE for balances only, and balances only under SCHEDULE."),
    ("ARR051", "ERROR", "normative", "A unit is not in units.json, or OTHER has no printedUnit, or printedUnit contradicts unit.", "Use a listed unit; for OTHER give printedUnit."),
    ("ARR052", "ERROR", "normative", "A QUANTITY row's unit is of the wrong kind for its sub-category.", "Use a unit of the kind the sub-category takes."),
    ("ARR052", "WARN", "advisory", "A unit is not listed (so not checked), a charge is in an unusual unit, or a money head is a QUANTITY.", "Prefer a listed unit; carry money in amount."),
    ("ARR053", "ERROR", "normative", "A unit is not of the concept's dimension.", "Use a unit of the concept's dimension."),
    ("ARR054", "ERROR", "normative", "A breakdown entry's unit is not of the line's kind.", "Use one kind of unit on a line."),
    ("ARR055", "WARN", "advisory", "A percentage looks like a fraction (every figure is below 1).", "Multiply by 100, or keep a real sub-1 figure and mark it as printed in per cent (head, `printedUnit` or the source table's `printedUnit` says %); see Why ARR055 is relaxed."),
    ("ARR056", "WARN", "advisory", "A schedule row sits under the wrong kind of parent, carries an attribute of another kind, or sits below a line it does not suit.", "Check the row's kind and parent."),
    ("ARR057", "ERROR", "normative", "A formula leads back to its own row.", "A row is not a term of its own total."),
    ("ARR058", "ERROR", "normative", "controlPeriodEnd is before controlPeriodStart, or periodEnd before periodStart.", "Correct the dates."),
    ("ARR059", "WARN", "advisory", "A TRUED_UP year has no statedBy, or an ENSUING_YEAR is audited, actual or trued up.", "Say who stated it; ensuing years are not yet over."),
    ("ARR060", "ARITH", "normative", "An opening balance differs from the closing balance carriedFrom names.", "Check the two years, or add `discrepancy`."),
    ("ARR060", "WARN", "advisory", "carriedFrom names a line the year before does not hold, in an entry of the same basis.", "Correct the name."),
    ("ARR061", "ARITH", "normative", "A calculation's result differs from the line's figure by more than the printed precision of its factors allows (see the grammar below).", "Check the factors, or add `discrepancy`."),
    ("ARR061", "WARN", "advisory", "A calculation is not checked (outside the grammar, a term with no figure, a division by zero, a figure too large, or entries not worked row by row), or it is off by more than 1 per cent per factor though the printed precision of a factor (a whole-number percentage) would allow it.", "Rewrite in the grammar, or add the missing figure, or check the figures, or add `discrepancy`."),
    ("ARR062", "ARITH", "normative", "A sharing line is not its fraction of the controllable gain or loss.", "Check the fraction, or add `discrepancy`."),
    ("ARR063", "WARN", "advisory", "The shares of one head do not add to one.", "Check the shares."),
    ("ARR064", "ERROR", "normative", "norms is malformed, or a norm's unit does not suit its type.", "Use a unit of the kind the norm type takes."),
    ("ARR064", "WARN", "advisory", "A norm of type OTHER has no name.", "Say what the norm is."),
    ("ARR065", "WARN", "advisory", "A norm is given twice for the same year, voltage level and asset class.", "Keep one."),
    ("ARR066", "ERROR", "normative", "validTo is before validFrom.", "Correct the dates."),
    ("ARR067", "WARN", "advisory", "A roll-up adds lines from tables of different unitScale.", "Convert, or note the scales."),
    ("ARR068", "ERROR", "normative", "supersedes is malformed or does not match exactly one other entry of the year.", "Name amountBasis, statedBy, orderReference or period so one entry matches."),
    ("ARR069", "WARN", "advisory", "An inter-segment transfer has no businessSegment.", "Say which business it belongs to."),
    ("ARR070", "WARN", "advisory", "grossOrNetOfCapitalisation is on a row that is not an expense head.", "Leave it off."),
    ("ARR071", "ERROR", "normative", "A line includes itself.", "Remove the self-reference."),
    ("ARR071", "WARN", "advisory", "includes names a head twice, or one that is a separate term of the same total.", "Name each head once; do not add what a line already includes."),
    ("ARR072", "WARN", "advisory", "A line's orderReference is the year's own.", "Leave it out unless the line is decided under a different order."),
    ("ARR073", "ERROR", "normative", "filingMonth is not YYYY-MM or does not hold filingDate.", "Correct the month or the date."),
    ("ARR074", "ERROR", "normative", "A row's decimals is not a whole number from 0.", "Give the decimal places the row prints."),
    ("ARR075", "ERROR", "normative", "sameMoneyAs points at this payload.", "Use includedIn, formula or carriedFrom inside one payload."),
    ("ARR075", "WARN", "advisory", "sameMoneyAs names a payload not in relatedFilings.", "List it in relatedFilings."),
    ("ARR076", "ERROR", "normative", "A breakdown entry's calculation names the entry's own line.", "Work from other lines."),
    ("ARR077", "WARN", "advisory", "A gap amount that is not zero has no signConvention on the line or its table.", "Say whether a positive gap is a deficit or a surplus."),
    ("ARR078", "WARN", "advisory", "A closing gap is not the opening plus the year plus carrying cost, or the roll-forward was not checked (a term missing, doubled or without an amount or sign, or the closing gap takes other rows).", "Check the roll-forward, or add `discrepancy`; where it was not checked, give the missing term its concept, amount and `signConvention`."),
    ("ARR078", "NOTE", "advisory", "The same, acknowledged by a discrepancy.", "None."),
    ("ARR079", "ERROR", "normative", "A disallowedAmount other than 0 is set on a line the Commission ACCEPTED.", "Remove it or change the treatment."),
    ("ARR080", "WARN", "advisory", "A MODIFIED or DISALLOWED line has no reason.", "Quote the Commission's reason."),
    ("ARR081", "WARN", "advisory", "directiveId is not a directive of the filing.", "List the directive or correct the id."),
    ("ARR082", "WARN", "advisory", "disallowedAmount is not claimed less approved (the claim against the latest approval; two approvals are told apart by `supersedes`).", "Set disallowedAmount to the difference, correct the entry, or add `discrepancy`."),
    ("ARR082", "NOTE", "advisory", "The same, acknowledged by a discrepancy.", "None."),
    ("ARR083", "WARN", "advisory", "A line with pooledAcross has an amount that is neither the sum of its entries nor one of them.", "Put this licensee's share or the pool total in amount."),
    ("ARR084", "WARN", "advisory", "A COUNTERFACTUAL entry has no assumption.", "Say what the what-if assumes."),
    ("ARR085", "ERROR", "normative", "A period entry has a bad or repeated id, a span that runs backwards, an amount with an amountStatus, or a formula naming an unknown or its own id.", "Correct the entry."),
    ("ARR085", "WARN", "advisory", "A period entry's formula is not `id + id - id`.", "Rewrite it over periodEntryIds."),
    ("ARR086", "ARITH", "normative", "A period entry's amount differs from its formula (a bridge that does not add up).", "Check the terms, or add `discrepancy`."),
    ("ARR086", "WARN", "advisory", "A bridge is not checked because a term has no figure.", "Give the term a figure."),
    ("ARR087", "WARN", "advisory", "A formula adds a memorandum line.", "Drop the term, or clear memorandum."),
    ("ARR088", "WARN", "advisory", "printedAs contradicts the reading (ZERO with a non-zero figure; a blank, dash, nil or NA with a figure).", "Correct the reading or printedAs."),
    ("ARR089", "WARN", "advisory", "A cost line's treatment does not match its numbers: ACCEPTED with the approved amount not the claimed, or MODIFIED or DISALLOWED with the two equal.", "Set the treatment the numbers show, or correct the amount."),
    ("ARR090", "WARN", "advisory", "disallowedAmount is on a line that is not a cost (a gap, revenue, income, subsidy or quantity).", "Remove it; the line's own amount carries the Commission's figure."),
    ("ARR091", "WARN", "advisory", "`rateOf` names a line that is not in this filing (it may be in a related filing).", "Correct the id, or ignore where the other line is printed in a related filing of the proceeding."),
]
# end of CHECKS

CHECKS_INTRO = """# Validator checks

Generated from `CHECKS` in `validator.py` by `python validator.py --write-checks`; run it again after changing a check.

A check is **normative** when failing it makes a payload non-conformant: the validator reports ERROR and exits 1. A check is
**advisory** when it is guidance: WARN, or NOTE where the payload acknowledges it. Advisory findings never fail a run.

Level `ARITH` is a normative arithmetic check (a total that does not add, a calculation that does not hold). It is an ERROR
by default, a WARN with `--arithmetic=warn`, is off with `--arithmetic=off`, and is a NOTE (acknowledged) when the row carries a
`discrepancy` text saying the document itself is inconsistent there.
"""

CHECKS_REASONS = """## Why ARR006 is relaxed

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
"""

CHECKS_GRAMMAR = """## The `calculation` expression

The text of `calculation` on a line, and on a breakdown entry, must be of this grammar (EBNF; spaces are free around `*`, `/`, `(`,
`)` and `,`). In an expression a term has no gross-up, and a term added with ` + ` ends in `/ 2`. ` + ` and ` - ` between terms need a
space on each side, so `a-b` is one id. A number that is also a lineItemId is read as the line. At most 500 characters.

```
{ebnf}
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
"""

def docstring_table() -> str:
    """The Code / Kind / Level table the module docstring carries."""
    return "\n".join(["  Code    Kind        Level"] + [f"  {c}  {k:<10}  {lv}" for c, lv, k, _, _ in CHECKS])


LEVEL_LABEL = {"ERROR": "ERROR", "ARITH": "ERROR (arithmetic)", "WARN": "WARN", "NOTE": "NOTE"}


def checks_markdown() -> str:
    """CHECKS.md, written from CHECKS, the reasons and the grammar."""
    lines = [CHECKS_INTRO, "| Code | Kind | Level | What it finds | What to do |", "|---|---|---|---|---|"]
    for code, level, kind, summary, fix in CHECKS:
        lines.append(f"| {code} | {kind} | {LEVEL_LABEL[level]} | {summary} | {fix} |")
    return "\n".join(lines) + "\n\n" + CHECKS_REASONS + "\n" + CHECKS_GRAMMAR.format(ebnf=CALCULATION_EBNF.strip())



def _refuse_constant(name):
    raise ValueError(f"{name} is not a JSON number")


def _no_duplicate_keys(pairs):
    keys = [k for k, _ in pairs]
    repeated = sorted({k for k in keys if keys.count(k) > 1})
    if repeated:
        raise ValueError(f"duplicate key(s) {', '.join(repeated)}")
    return dict(pairs)


PERCENT_NORMS = ("GROWTH_FACTOR", "K_FACTOR", "EMPLOYEE_ESCALATION", "AG_ESCALATION", "RM_ESCALATION", "RM_PCT_GFA", "WC_SPARES_PCT", "WC_REFERENCE_RATE",
                 "WC_RATE_SPREAD", "BAD_DEBT_PCT", "CONTINGENCY_PCT", "DEPRECIATION_CAP_PCT", "RETURN_ON_EQUITY_RATE", "LOAN_INTEREST_RATE", "DISTRIBUTION_LOSS_TARGET")
NORM_DIMENSIONS = {**{t: {"percent"} for t in PERCENT_NORMS}, "WC_OM_MONTHS": {"time"}, "WC_RECEIVABLE_DAYS": {"time"}, "DEBT_EQUITY_RATIO": {"ratio", "percent"}}


def check_norms(filing: dict, where: str, report: Report) -> None:
    """Norms: the unit suits the type (ARR064), and one norm is not given twice for a year, voltage level and asset class (ARR065)."""
    norms = filing.get("norms")
    if norms is None:
        return
    if not isinstance(norms, list):
        report.add("ERROR", "ARR064", where, "norms must be a list")
        return
    seen: dict = {}
    for index, norm in enumerate(norms):
        if not isinstance(norm, dict):
            report.add("ERROR", "ARR064", f"{where} norms[{index}]", "a norm must be an object")
            continue
        spot = f"{where} norms[{index}] {norm.get('normType')}"
        wanted = NORM_DIMENSIONS.get(norm.get("normType")) if isinstance(norm.get("normType"), str) else None
        unit = norm.get("unit")
        if wanted and isinstance(unit, str) and unit != "OTHER" and UNITS.get(unit) not in wanted:
            report.add("ERROR", "ARR064", spot, f"unit '{unit}' ({UNITS.get(unit)}) does not suit this norm; expected {', '.join(sorted(wanted))}")
        if norm.get("normType") == "OTHER" and not norm.get("name"):
            report.add("WARN", "ARR064", spot, "a norm of type OTHER should say what it is in name")
    def text(x):
        return x if isinstance(x, str) else None
    keyed = []
    for index, norm in enumerate(norms):
        if not isinstance(norm, dict):
            continue
        listed = norm.get("appliesToYears")
        years = {y for y in listed if isinstance(y, str)} if isinstance(listed, list) and listed else {"*"}
        keyed.append((index, tuple(text(norm.get(k)) for k in ("normType", "name", "voltageLevel", "assetClass", "basis")), years))
    for n, (index, key, years) in enumerate(keyed):
        for other, other_key, other_years in keyed[n + 1:]:
            if key == other_key and (years & other_years or "*" in years or "*" in other_years):
                report.add("WARN", "ARR065", f"{where} norms[{other}] {key[0]}", f"{key[0]} is given again for years it already covers (norms[{index}])")


def check_scales(filing: dict, where: str, report: Report) -> None:
    """A roll-up whose terms come from tables of different unitScale is not added as printed (ARR067)."""
    scale = {t.get("tableId"): t.get("unitScale") for t in filing.get("sourceTables") or [] if isinstance(t, dict) and t.get("unitScale")}
    if not scale:
        return
    default = filing.get("unitScale")
    for entry in filing.get("fiscalYears") or []:
        if not isinstance(entry, dict):
            continue
        items = {i.get("lineItemId"): i for i in entry.get("lineItems") or [] if isinstance(i, dict)}
        for item in items.values():
            terms = parse_formula(item["formula"]) if isinstance(item.get("formula"), str) else None
            if not terms:
                continue
            scales = {scale.get((items.get(t) or {}).get("sourceTable"), default) for _, t in terms} | {scale.get(item.get("sourceTable"), default)}
            if len(scales) > 1:
                report.add("WARN", "ARR067", f"{where} {entry.get('fiscalYear')} {item.get('lineItemId')}", f"its formula adds lines from tables of different scales ({', '.join(sorted(str(x) for x in scales))}); convert before adding")


def check_supersedes(filing: dict, where: str, report: Report) -> None:
    """`supersedes` names exactly one other entry of the same fiscal year (ARR068)."""
    years = [y for y in filing.get("fiscalYears") or [] if isinstance(y, dict)]
    for entry in years:
        reference = entry.get("supersedes")
        if reference is None:
            continue
        here = f"{where} {entry.get('fiscalYear')}"
        if not isinstance(reference, dict):
            report.add("ERROR", "ARR068", here, "supersedes must be an object naming amountBasis and, where needed, statedBy, orderReference or period")
            continue
        if not reference or any(k not in REFERENCE_KEYS for k in reference):
            report.add("ERROR", "ARR068", here, f"supersedes must name at least one of {', '.join(REFERENCE_KEYS)} and nothing else")
            continue
        matches = [o for o in years if o is not entry and o.get("fiscalYear") == entry.get("fiscalYear") and all(o.get(k) == reference[k] for k in REFERENCE_KEYS if k in reference)]
        if len(matches) != 1:
            report.add("ERROR", "ARR068", here, f"supersedes {reference} matches {len(matches)} other entries of {entry.get('fiscalYear')}; it must match one")
        elif matches[0].get("supersedes") is not None and isinstance(matches[0]["supersedes"], dict) and all(entry.get(k) == matches[0]["supersedes"][k] for k in REFERENCE_KEYS if k in matches[0]["supersedes"]):
            report.add("ERROR", "ARR068", here, "two entries supersede each other")


def check_carried(filing: dict, where: str, report: Report) -> None:
    """An opening balance with `carriedFrom` equals the closing balance of the year before, in an entry of the same basis (ARR060)."""
    years = [y for y in filing.get("fiscalYears") or [] if isinstance(y, dict)]
    for entry in years:
        match = FISCAL_YEAR.match(str(entry.get("fiscalYear", "")))
        if not match:
            continue
        start = int(match.group(1))
        before = f"FY {start - 1}-{start % 100:02d}"
        earlier = [y for y in years if y.get("fiscalYear") == before and y.get("amountBasis") == entry.get("amountBasis") and y.get("statedBy") == entry.get("statedBy")]
        for item in entry.get("lineItems") or []:
            if not isinstance(item, dict) or item.get("carriedFrom") is None or len(earlier) != 1:
                continue
            spot = f"{where} {entry.get('fiscalYear')} {item.get('lineItemId')}"
            source = next((i for i in earlier[0].get("lineItems") or [] if isinstance(i, dict) and i.get("lineItemId") == item["carriedFrom"]), None)
            if source is None:
                report.add("WARN", "ARR060", spot, f"carriedFrom '{item['carriedFrom']}' is not a line of {before} with the same basis")
                continue
            mine, theirs = line_value(item), line_value(source)
            if mine is not None and theirs is not None and differs(mine, theirs, tolerance([mine, theirs]) + 1e-9):
                report.arith("ARR060", spot, f"opening {mine} does not equal the closing {theirs} of {before} ({item['carriedFrom']})", item.get("discrepancy"))


def check_file(path: Path, report: Report) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"), parse_constant=_refuse_constant, object_pairs_hook=_no_duplicate_keys)
    except (OSError, ValueError) as error:
        report.add("ERROR", "ARR000", path.name, f"cannot read JSON: {error}")
        return
    filings = data if isinstance(data, list) else [data]
    if not filings:
        report.add("ERROR", "ARR000", path.name, "no filing in the file")
    for index, filing in enumerate(filings):
        if not isinstance(filing, dict):
            report.add("ERROR", "ARR000", f"{path.name}[{index}]", "expected an ArrFiling object")
            continue
        if filing.get("objectType") != "ARR_FILING":
            report.add("ERROR", "ARR000", f"{path.name}[{index}]", "objectType is not ARR_FILING")
        years = filing.get("fiscalYears")
        if not isinstance(years, list) or not years:
            report.add("ERROR", "ARR000", f"{path.name}[{index}]", "fiscalYears is not a list with at least one entry")
        else:
            for entry in years:
                if not isinstance(entry, dict) or not isinstance(entry.get("lineItems"), list) or not entry["lineItems"]:
                    report.add("ERROR", "ARR000", f"{path.name}[{index}]", "a fiscal year has no lineItems")
        try:
            check_filing(filing, f"{path.name}[{index}]", report)
        except Exception as error:   # a payload the schema would refuse must be reported, not crash the run
            report.add("ERROR", "ARR000", f"{path.name}[{index}]", f"could not be checked ({type(error).__name__}: {error}); validate it against schema.json first")


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):   # a Windows console may not print Hindi or the rupee sign
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    arithmetic = "error"
    targets = []
    if argv == ["--write-checks"]:
        (Path(__file__).resolve().parent / "CHECKS.md").write_text(checks_markdown(), encoding="utf-8")
        return 0
    for arg in argv:
        if arg.startswith("--arithmetic="):
            arithmetic = arg.split("=", 1)[1]
        else:
            targets.append(arg)
    if len(targets) != 1 or arithmetic not in ("error", "warn", "off"):
        print(__doc__)
        return 2
    target = Path(targets[0])
    files = sorted(p for p in target.glob("*.json")) if target.is_dir() else [target]
    report = Report(arithmetic)
    if not files:
        report.add("ERROR", "ARR000", target.name or str(target), "the folder holds no JSON file")
    for path in files:
        check_file(path, report)
    for level, code, where, message in report.findings:
        print(f"{level} [{code}] {where}: {message}")
    notes = sum(1 for f in report.findings if f[0] == "NOTE")
    warnings = len(report.findings) - report.errors - notes
    print(f"ArrFiling semantic check: {len(files)} file(s), {report.errors} error(s), {warnings} warning(s), {notes} acknowledged note(s)")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
