#!/usr/bin/env python3
"""Run the ArrFiling semantic validator against its committed test cases."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

TESTS = [
    {"file": "valid_myt.json", "expected_pass": True},
    {"file": "invalid_component_of.json", "expected_pass": False, "expected_text": "ARR003"},
    {"file": "invalid_subtotal.json", "expected_pass": False, "expected_text": "ARR007"},
    {"file": "invalid_duplicate_id.json", "expected_pass": False, "expected_text": "ARR001"},
    {"file": "invalid_formula_ref.json", "expected_pass": False, "expected_text": "ARR005"},
    {"file": "invalid_class_drift.json", "expected_pass": False, "expected_text": "ARR015"},
    # v0.6 additions
    {"file": "valid_v06_trueup.json", "expected_pass": True},
    {"file": "invalid_quantity_amount.json", "expected_pass": False, "expected_text": "ARR024"},
    {"file": "invalid_unknown_concept.json", "expected_pass": False, "expected_text": "ARR020"},
    {"file": "invalid_duplicate_year.json", "expected_pass": False, "expected_text": "ARR010"},
    {"file": "invalid_amount_status.json", "expected_pass": False, "expected_text": "ARR025"},
    {"file": "invalid_gap_rollup.json", "expected_pass": False, "expected_text": "ARR007"},
    {"file": "valid_v06_acknowledged_misprint.json", "expected_pass": True, "expected_text": "NOTE [ARR007]"},
    {"file": "invalid_unknown_source_table.json", "expected_pass": False, "expected_text": "ARR030"},
    {"file": "invalid_self_link.json", "expected_pass": False, "expected_text": "ARR034"},
    # v0.6 round 3: true-up sharing (G13) and breakdown by consumer class (G6)
    {"file": "valid_v06_sharing_by_class.json", "expected_pass": True},
    {"file": "invalid_breakdown_sum.json", "expected_pass": False, "expected_text": "ARR041"},
    {"file": "invalid_unknown_class.json", "expected_pass": False, "expected_text": "ARR040"},
    {"file": "invalid_deviation_parts.json", "expected_pass": False, "expected_text": "ARR036"},
    # v0.6 round 4: schedules below a line (G5), rate schedule, obligations, receivables, directives
    {"file": "valid_v06_schedules.json", "expected_pass": True},
    {"file": "invalid_schedule_roll_forward.json", "expected_pass": False, "expected_text": "ARR046"},
    {"file": "invalid_schedule_in_arr.json", "expected_pass": False, "expected_text": "ARR047"},
    {"file": "invalid_unknown_schedule_row.json", "expected_pass": False, "expected_text": "ARR040"},
    {"file": "invalid_mixed_breakdown.json", "expected_pass": False, "expected_text": "ARR045"},
    {"file": "invalid_duplicate_directive.json", "expected_pass": False, "expected_text": "ARR049"},
    {"file": "invalid_unit_dimension.json", "expected_pass": False, "expected_text": "ARR052"},
    {"file": "invalid_concept_unit.json", "expected_pass": False, "expected_text": "ARR053"},
    # v0.6 schema gaps: line notes, month of filing, row precision, entry calculation, linked money
    {"file": "valid_v06_line_notes.json", "expected_pass": True},
    {"file": "invalid_includes_self.json", "expected_pass": False, "expected_text": "ARR071"},
    {"file": "invalid_filing_month.json", "expected_pass": False, "expected_text": "ARR073"},
    {"file": "invalid_row_decimals.json", "expected_pass": False, "expected_text": "ARR074"},
    {"file": "invalid_same_money_self.json", "expected_pass": False, "expected_text": "ARR075"},
    {"file": "invalid_entry_calculation.json", "expected_pass": False, "expected_text": "ARR061"},
    # v0.6 sign rule and review layer
    {"file": "valid_v06_gap_sign.json", "expected_pass": True},
    {"file": "invalid_gap_sign.json", "expected_pass": True, "expected_text": "WARN [ARR077]"},
    {"file": "invalid_gap_roll_forward.json", "expected_pass": True, "expected_text": "WARN [ARR078]"},
    {"file": "invalid_commission_review.json", "expected_pass": False, "expected_text": "ARR079"},
    # v0.6 round 6: pooled tables (G73), what-if basis (G74), period bridge (G75), memorandum lines (G76),
    # latest of two approvals (G77), printed cell (G78)
    {"file": "valid_v06_pooled_table.json", "expected_pass": True, "forbidden_text": "ARR0"},
    {"file": "invalid_pooled_unmarked.json", "expected_pass": False, "expected_text": "ARR041"},
    {"file": "invalid_pooled_share.json", "expected_pass": True, "expected_text": "WARN [ARR083]"},
    {"file": "valid_v06_counterfactual.json", "expected_pass": True, "forbidden_text": "ARR0"},
    {"file": "invalid_counterfactual.json", "expected_pass": True, "expected_text": "WARN [ARR084]"},
    {"file": "valid_v06_period_entries.json", "expected_pass": True, "forbidden_text": "ARR0"},
    {"file": "invalid_period_entries.json", "expected_pass": False, "expected_text": "ARR086"},
    {"file": "valid_v06_memorandum.json", "expected_pass": True, "forbidden_text": "ARR0"},
    {"file": "invalid_memorandum.json", "expected_pass": True, "expected_text": "WARN [ARR087]"},
    {"file": "valid_v06_printed_as.json", "expected_pass": True, "forbidden_text": "ARR0"},
    {"file": "invalid_printed_as.json", "expected_pass": True, "expected_text": "WARN [ARR088]"},
    {"file": "valid_v06_latest_approval.json", "expected_pass": True, "forbidden_text": "ARR0"},
    {"file": "invalid_latest_approval.json", "expected_pass": True, "expected_text": "WARN [ARR082]"},
    # the relaxations of ARR006 and ARR055: one that must pass, one that must still warn (CHECKS.md)
    {"file": "valid_v06_head_from_components.json", "expected_pass": True, "forbidden_text": "ARR006"},
    {"file": "invalid_formula_on_plain_row.json", "expected_pass": True, "expected_text": "WARN [ARR006]"},
    {"file": "valid_v06_subunit_percentage.json", "expected_pass": True, "forbidden_text": "ARR055"},
    # round 7 additions (G81): footnote, entry sourcePage, NOT_DETERMINED, new units, rateOf
    {"file": "valid_v06_round7.json", "expected_pass": True, "forbidden_text": "ARR0"},
    {"file": "invalid_rate_of.json", "expected_pass": True, "expected_text": "WARN [ARR091]"},
    {"file": "valid_v06_subunit_percentage_head.json", "expected_pass": True, "forbidden_text": "ARR055"},
    {"file": "invalid_fraction_percentage.json", "expected_pass": True, "expected_text": "WARN [ARR055]"},
]


def run_validator(filepath):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", os.path.join(HERE, "validator.py"), filepath],
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout + result.stderr


def main():
    success = True
    print("Running ArrFiling v0.6 validator tests...")
    for test in TESTS:
        code, output = run_validator(os.path.join(HERE, "test_cases", test["file"]))
        passed = code == 0
        ok = (passed == test["expected_pass"] and test.get("expected_text", "") in output
              and not (test.get("forbidden_text") and test["forbidden_text"] in output))
        print(f"{'PASS' if ok else 'FAIL'}: {test['file']}")
        if not ok:
            print(output)
            success = False
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
