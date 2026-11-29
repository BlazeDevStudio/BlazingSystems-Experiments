#!/usr/bin/env python3
"""Guard output-enable lab module ownership and imports against monolithic regressions."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_module(filename):
    path = ROOT / filename
    if not path.is_file():
        raise SystemExit(f"OUTPUT_ENABLE_MODULE_MISSING {filename}")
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


contract = parse_module("output_enable_sequence_lab_contract.py")
harness = parse_module("output_enable_sequence_lab_harness.py")
cases = parse_module("output_enable_sequence_lab_cases.py")
entry = parse_module("output_enable_sequence_lab.py")

expected_functions = {
    "contract": {
        "verify_shared_extractor_contract",
        "unsafe_mutation",
        "active_write_mutation",
        "polarity_coupling_mutation",
    },
    "harness": {"build_and_run"},
    "cases": {"main"},
}
for label, tree in (("contract", contract), ("harness", harness), ("cases", cases)):
    actual = top_level_functions(tree)
    if actual != expected_functions[label]:
        raise SystemExit(
            f"OUTPUT_ENABLE_FUNCTION_OWNERSHIP_FAIL {label}: "
            f"expected={sorted(expected_functions[label])} actual={sorted(actual)}"
        )

expected_imports = {
    "contract": {"re", "firmware_source_extract"},
    "harness": {"pathlib", "subprocess", "tempfile"},
    "cases": {
        "pathlib",
        "firmware_source_extract",
        "output_enable_sequence_lab_contract",
        "output_enable_sequence_lab_harness",
    },
    "entry": {"output_enable_sequence_lab_cases"},
}
actual_imports = {
    "contract": imported_modules(contract),
    "harness": imported_modules(harness),
    "cases": imported_modules(cases),
    "entry": imported_modules(entry),
}
for label, expected in expected_imports.items():
    if actual_imports[label] != expected:
        raise SystemExit(
            f"OUTPUT_ENABLE_IMPORT_BOUNDARY_FAIL {label}: "
            f"expected={sorted(expected)} actual={sorted(actual_imports[label])}"
        )

if {"subprocess", "tempfile"} & (actual_imports["contract"] | actual_imports["cases"]):
    raise SystemExit("OUTPUT_ENABLE_CONTRACT_CASES_OWN_PROCESS_EXECUTION")
if {"output_enable_sequence_lab_contract", "output_enable_sequence_lab_cases"} & actual_imports["harness"]:
    raise SystemExit("OUTPUT_ENABLE_HARNESS_DEPENDS_ON_POLICY_OR_ORCHESTRATION")
if not {
    "output_enable_sequence_lab_contract",
    "output_enable_sequence_lab_harness",
} <= actual_imports["cases"]:
    raise SystemExit("OUTPUT_ENABLE_CASES_MISSING_REQUIRED_MODULE_DEPENDENCIES")

entry_nodes = list(entry.body)
if (
    entry_nodes
    and isinstance(entry_nodes[0], ast.Expr)
    and isinstance(entry_nodes[0].value, ast.Constant)
    and isinstance(entry_nodes[0].value.value, str)
):
    entry_nodes = entry_nodes[1:]
if len(entry_nodes) != 2 or not isinstance(entry_nodes[0], ast.ImportFrom):
    raise SystemExit("OUTPUT_ENABLE_ENTRY_NOT_THIN_IMPORT_AND_MAIN_GUARD")
guard = entry_nodes[1]
if (
    not isinstance(guard, ast.If)
    or not isinstance(guard.test, ast.Compare)
    or not isinstance(guard.test.left, ast.Name)
    or guard.test.left.id != "__name__"
    or len(guard.test.comparators) != 1
    or not isinstance(guard.test.comparators[0], ast.Constant)
    or guard.test.comparators[0].value != "__main__"
    or len(guard.body) != 1
):
    raise SystemExit("OUTPUT_ENABLE_ENTRY_MAIN_GUARD_INVALID")
call = guard.body[0]
if (
    not isinstance(call, ast.Expr)
    or not isinstance(call.value, ast.Call)
    or not isinstance(call.value.func, ast.Name)
    or call.value.func.id != "main"
    or call.value.args
    or call.value.keywords
):
    raise SystemExit("OUTPUT_ENABLE_ENTRY_MUST_CALL_IMPORTED_MAIN_ONCE")

print("OUTPUT_ENABLE_MODULE_BOUNDARIES_PASS contract -> harness-independent; cases -> contract+harness; thin CLI")
