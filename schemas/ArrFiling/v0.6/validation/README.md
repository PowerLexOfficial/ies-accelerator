# ArrFiling v0.6 Semantic Validator

This directory contains the semantic validator for `ArrFiling v0.6` payloads: the checks that JSON Schema cannot express.

Structural validity is checked separately against [`schema.json`](../schema.json). The validator checks references between
line items, roll-up arithmetic and the filing-level conventions described in the schema. It reads
[`concepts.json`](../concepts.json) and [`units.json`](../units.json) of this version.

## Rules Enforced

Every check has a code (`ARR000` onwards) and is either:

- **normative**: failing it makes the payload non-conformant. The validator reports `ERROR` and exits 1.
- **advisory**: guidance, reported as `WARN`, or `NOTE` where the payload acknowledges it. Advisory findings never fail a run.

Arithmetic checks (a total that does not add, a calculation that does not hold) are normative and report `ERROR` by default.
`--arithmetic=warn` reports them as `WARN`, `--arithmetic=off` turns them off, and a row that carries a `discrepancy` text
(the document itself is inconsistent there) turns them into a `NOTE`.

The full list of checks, what each finds and what to do about it, is in [`CHECKS.md`](./CHECKS.md). That file is generated
from the `CHECKS` table in `validator.py` with `python validator.py --write-checks`.

## CLI Usage

```bash
python validator.py <file.json | directory> [--arithmetic=error|warn|off]
```

A file may hold one ArrFiling object or an array of them; a directory is read for its `*.json` files. Each finding is printed
as `LEVEL [CODE] where: message`, followed by a count of files, errors, warnings and notes. Exit code 1 if any `ERROR` is reported.

## Test Cases

`test_runner.py` runs the validator on each file in `test_cases/` and checks that it passes or fails as
expected and that the expected code (for example `ARR007` or `WARN [ARR077]`) appears in the output.

```bash
python test_runner.py
# or
make test
```
