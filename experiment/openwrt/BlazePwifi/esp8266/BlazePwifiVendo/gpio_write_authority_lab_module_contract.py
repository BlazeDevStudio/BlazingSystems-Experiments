#!/usr/bin/env python3
"""Guard GPIO writer lab ownership and imports against monolithic regressions."""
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


contract = parse_module("gpio_write_authority_lab_contract.py")
cases = parse_module("gpio_write_authority_lab_cases.py")
entry = parse_module("gpio_write_authority_lab.py")

expected_functions = {
    "gpio_write_authority_lab_contract.py": {
        "_assert_no_gpio_write_bypasses",
        "_call_arguments",
        "gpio_write_authority_locations",
    },
    "gpio_write_authority_lab_cases.py": {
        "_expect_gpio_writer_mutation_rejected",
        "main",
    },
}
for filename, expected in expected_functions.items():
    tree = contract if filename.endswith("_contract.py") else cases
    actual = top_level_functions(tree)
    if actual != expected:
        raise SystemExit(
            f"{filename}: function ownership mismatch; "
            f"expected={sorted(expected)} actual={sorted(actual)}"
        )

contract_imports = imported_modules(contract)
cases_imports = imported_modules(cases)
entry_imports = imported_modules(entry)

if contract_imports != {"re", "firmware_source_extract"}:
    raise SystemExit(
        "contract module must remain pure source analysis; "
        f"imports={sorted(contract_imports)}"
    )
if cases_imports != {"pathlib", "gpio_write_authority_lab_contract"}:
    raise SystemExit(
        "case module may depend only on pathlib and the source contract; "
        f"imports={sorted(cases_imports)}"
    )
if entry_imports != {"gpio_write_authority_lab_cases"} or top_level_functions(entry):
    raise SystemExit(
        "CLI entry point must only import the case runner and define no implementation"
    )

entry_nodes = list(entry.body)
if (
    entry_nodes
    and isinstance(entry_nodes[0], ast.Expr)
    and isinstance(entry_nodes[0].value, ast.Constant)
    and isinstance(entry_nodes[0].value.value, str)
):
    entry_nodes = entry_nodes[1:]
if any(not isinstance(node, (ast.ImportFrom, ast.If)) for node in entry_nodes):
    raise SystemExit("CLI entry point contains duplicated implementation or extra setup")

main_guards = [
    node for node in entry_nodes
    if isinstance(node, ast.If)
    and isinstance(node.test, ast.Compare)
    and isinstance(node.test.left, ast.Name)
    and node.test.left.id == "__name__"
    and len(node.test.comparators) == 1
    and isinstance(node.test.comparators[0], ast.Constant)
    and node.test.comparators[0].value == "__main__"
]
if len(main_guards) != 1 or len(main_guards[0].body) != 1:
    raise SystemExit("CLI entry point must invoke exactly one main() under __main__")
call = main_guards[0].body[0]
if not isinstance(call, ast.Expr) or not isinstance(call.value, ast.Call):
    raise SystemExit("CLI main guard must contain a direct main() call")
if (
    not isinstance(call.value.func, ast.Name)
    or call.value.func.id != "main"
    or call.value.args
    or call.value.keywords
):
    raise SystemExit("CLI main guard must call imported main() without arguments")

print("GPIO_WRITE_LAB_MODULE_BOUNDARIES_PASS contract -> cases -> thin CLI entry")
