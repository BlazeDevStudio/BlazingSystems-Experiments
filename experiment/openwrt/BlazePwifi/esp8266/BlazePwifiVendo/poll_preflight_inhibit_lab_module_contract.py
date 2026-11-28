#!/usr/bin/env python3
"""Guard the poll-lab module boundaries against future monolith/cycle regressions."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def module(path):
    return ast.parse(path.read_text(encoding="utf-8"), filename=path.name)


def imported_modules(tree):
    result = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            result.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            result.add(node.module.split(".")[0])
    return result


def function_names(tree):
    return {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


contract = module(ROOT / "poll_preflight_inhibit_lab_contract.py")
harness = module(ROOT / "poll_preflight_inhibit_lab_harness.py")
cases = module(ROOT / "poll_preflight_inhibit_lab_cases.py")
entry = module(ROOT / "poll_preflight_inhibit_lab.py")

expected = {
    "poll_preflight_inhibit_lab_contract.py": {
        "_poll_call_matches", "_coin_post_matches", "_assert_unconditional_guard",
        "_assert_no_control_transfer", "poll_guard_locations",
    },
    "poll_preflight_inhibit_lab_harness.py": {
        "make_harness", "make_blocking_poll_harness", "_assert_expected_exit_code",
        "compile_blocking_poll_and_run", "compile_and_run",
    },
    "poll_preflight_inhibit_lab_cases.py": {
        "remove_first_code_token", "expect_poll_guard_mutation_rejected",
        "verify_board", "verify_source_extractor_decoy_regressions", "main",
    },
}
for filename, names in expected.items():
    tree = {"poll_preflight_inhibit_lab_contract.py": contract,
            "poll_preflight_inhibit_lab_harness.py": harness,
            "poll_preflight_inhibit_lab_cases.py": cases}[filename]
    actual = function_names(tree)
    if actual != names:
        raise SystemExit(f"{filename}: function ownership mismatch; expected={sorted(names)} actual={sorted(actual)}")

contract_imports = imported_modules(contract)
harness_imports = imported_modules(harness)
cases_imports = imported_modules(cases)
entry_imports = imported_modules(entry)

harness_functions = {
    node.name: node for node in harness.body
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
}
for function_name in ("compile_blocking_poll_and_run", "compile_and_run"):
    parameters = {argument.arg for argument in harness_functions[function_name].args.args}
    if "expected_exit_code" not in parameters:
        raise SystemExit(
            f"{function_name}: expected_exit_code must be explicit for mutation diagnostics"
        )

call_positions = {
    "compile_blocking_poll_and_run": 3,
    "compile_and_run": 2,
}
for node in ast.walk(cases):
    if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
        continue
    position = call_positions.get(node.func.id)
    if position is None:
        continue
    expect_success = (
        node.args[position] if len(node.args) > position else
        next((keyword.value for keyword in node.keywords if keyword.arg == "expect_success"), None)
    )
    if not isinstance(expect_success, ast.Constant) or expect_success.value is not False:
        continue
    expected = next(
        (keyword.value for keyword in node.keywords if keyword.arg == "expected_exit_code"),
        None,
    )
    if (
        not isinstance(expected, ast.Constant)
        or type(expected.value) is not int
        or expected.value <= 0
    ):
        raise SystemExit(
            f"{node.func.id}: every negative mutation must pin a positive expected_exit_code"
        )

if {"subprocess", "tempfile"} & contract_imports:
    raise SystemExit("contract module must remain pure source analysis")
if {"poll_preflight_inhibit_lab_contract", "poll_preflight_inhibit_lab_cases"} & harness_imports:
    raise SystemExit("harness module must not depend on contract/case orchestration")
if {"poll_preflight_inhibit_lab_harness", "poll_preflight_inhibit_lab_cases"} & contract_imports:
    raise SystemExit("contract module must not depend on harness/case orchestration")
if not {"poll_preflight_inhibit_lab_contract", "poll_preflight_inhibit_lab_harness"} <= cases_imports:
    raise SystemExit("case orchestration must depend on contract and harness modules")
case_contract_imports = {alias.name for node in ast.walk(cases) if isinstance(node, ast.ImportFrom) and node.module == "poll_preflight_inhibit_lab_contract" for alias in node.names}
if not {"_coin_post_matches", "_poll_call_matches", "poll_guard_locations"} <= case_contract_imports:
    raise SystemExit("case orchestration must import every required poll-contract helper")
if {"subprocess", "tempfile"} & cases_imports:
    raise SystemExit("case orchestration must not own compiler/process implementation")
if entry_imports != {"poll_preflight_inhibit_lab_cases"} or function_names(entry):
    raise SystemExit("entry point must only import the case runner; no duplicate implementation")

print("POLL_LAB_MODULE_BOUNDARIES_PASS contract -> harness-independent; cases -> contract+harness; thin entry point")
