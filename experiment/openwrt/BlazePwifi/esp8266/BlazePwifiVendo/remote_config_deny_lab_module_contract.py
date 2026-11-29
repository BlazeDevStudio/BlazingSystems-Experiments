#!/usr/bin/env python3
"""Guard remote-config deny-lab module ownership and imports against monolithic regressions."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_module(filename):
    path = ROOT / filename
    return ast.parse(path.read_text(encoding="utf-8"), filename=filename)


def imported_modules(tree):
    result = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            result.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            result.add(node.module.split(".")[0])
    return result


def top_level_functions(tree):
    return {
        node.name for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


contract = parse_module("remote_config_deny_lab_contract.py")
harness = parse_module("remote_config_deny_lab_harness.py")
cases = parse_module("remote_config_deny_lab_cases.py")
entry = parse_module("remote_config_deny_lab.py")

expected_functions = {
    "remote_config_deny_lab_contract.py": {"assert_source_contract"},
    "remote_config_deny_lab_harness.py": {"harness", "compile_and_run"},
    "remote_config_deny_lab_cases.py": {"verify_board", "main"},
}
for filename, expected in expected_functions.items():
    tree = {
        "remote_config_deny_lab_contract.py": contract,
        "remote_config_deny_lab_harness.py": harness,
        "remote_config_deny_lab_cases.py": cases,
    }[filename]
    actual = top_level_functions(tree)
    if actual != expected:
        raise SystemExit(
            f"{filename}: function ownership mismatch; "
            f"expected={sorted(expected)} actual={sorted(actual)}"
        )

contract_imports = imported_modules(contract)
harness_imports = imported_modules(harness)
cases_imports = imported_modules(cases)
entry_imports = imported_modules(entry)

if contract_imports != {"re", "firmware_source_extract"}:
    raise SystemExit(
        "contract module must remain pure source analysis; "
        f"imports={sorted(contract_imports)}"
    )
if harness_imports != {"pathlib", "subprocess", "tempfile"}:
    raise SystemExit(
        "harness module may own only filesystem/compiler-process dependencies; "
        f"imports={sorted(harness_imports)}"
    )
if cases_imports != {
    "pathlib", "re", "firmware_source_extract",
    "remote_config_deny_lab_contract", "remote_config_deny_lab_harness",
}:
    raise SystemExit(
        "case orchestration must depend only on the shared extractor, contract and harness; "
        f"imports={sorted(cases_imports)}"
    )
if {"subprocess", "tempfile"} & (contract_imports | cases_imports):
    raise SystemExit("contract/cases must not own compiler or process execution")
if {"remote_config_deny_lab_contract", "remote_config_deny_lab_cases"} & harness_imports:
    raise SystemExit("harness must not depend on contract or case orchestration")
if not {"remote_config_deny_lab_contract", "remote_config_deny_lab_harness"} <= cases_imports:
    raise SystemExit("case orchestration must depend on contract and harness modules")
if entry_imports != {"remote_config_deny_lab_cases"} or top_level_functions(entry):
    raise SystemExit("CLI entry point must only import the case runner and define no implementation")

entry_nodes = list(entry.body)
if (
    entry_nodes
    and isinstance(entry_nodes[0], ast.Expr)
    and isinstance(entry_nodes[0].value, ast.Constant)
    and isinstance(entry_nodes[0].value.value, str)
):
    entry_nodes = entry_nodes[1:]
if len(entry_nodes) != 2 or not isinstance(entry_nodes[0], ast.ImportFrom):
    raise SystemExit("CLI entry point must contain one import and one main guard")
main_guard = entry_nodes[1]
if (
    not isinstance(main_guard, ast.If)
    or not isinstance(main_guard.test, ast.Compare)
    or not isinstance(main_guard.test.left, ast.Name)
    or main_guard.test.left.id != "__name__"
    or len(main_guard.test.comparators) != 1
    or not isinstance(main_guard.test.comparators[0], ast.Constant)
    or main_guard.test.comparators[0].value != "__main__"
    or len(main_guard.body) != 1
):
    raise SystemExit("CLI entry point must invoke exactly one main() under __main__")
call = main_guard.body[0]
if (
    not isinstance(call, ast.Expr)
    or not isinstance(call.value, ast.Call)
    or not isinstance(call.value.func, ast.Name)
    or call.value.func.id != "main"
    or call.value.args
    or call.value.keywords
):
    raise SystemExit("CLI main guard must call imported main() without arguments")

print("REMOTE_CONFIG_LAB_MODULE_BOUNDARIES_PASS contract -> harness-independent; cases -> contract+harness; thin CLI")
