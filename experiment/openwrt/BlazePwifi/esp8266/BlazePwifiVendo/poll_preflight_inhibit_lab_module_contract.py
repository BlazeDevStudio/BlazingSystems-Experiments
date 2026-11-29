#!/usr/bin/env python3
"""Guard poll-lab ownership and import boundaries against monolith/cycle regressions."""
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


def imported_names(tree, module_name):
    return {
        alias.name
        for node in tree.body
        if isinstance(node, ast.ImportFrom) and node.module == module_name
        for alias in node.names
    }


def function_names(tree):
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


contract = module(ROOT / "poll_preflight_inhibit_lab_contract.py")
cpp = module(ROOT / "poll_preflight_inhibit_lab_cpp.py")
runner = module(ROOT / "poll_preflight_inhibit_lab_runner.py")
harness = module(ROOT / "poll_preflight_inhibit_lab_harness.py")
cases = module(ROOT / "poll_preflight_inhibit_lab_cases.py")
entry = module(ROOT / "poll_preflight_inhibit_lab.py")

expected = {
    "poll_preflight_inhibit_lab_contract.py": {
        "_poll_call_matches", "_coin_post_matches", "_assert_unconditional_guard",
        "_assert_no_control_transfer", "poll_guard_locations",
        "startup_guard_location",
    },
    "poll_preflight_inhibit_lab_cpp.py": {
        "make_harness", "make_blocking_poll_harness",
    },
    "poll_preflight_inhibit_lab_runner.py": {
        "_run_with_timeout", "_assert_expected_exit_code",
        "compile_blocking_poll_and_run", "compile_and_run",
    },
    "poll_preflight_inhibit_lab_harness.py": set(),
    "poll_preflight_inhibit_lab_cases.py": {
        "remove_first_code_token", "expect_poll_guard_mutation_rejected",
        "verify_board", "verify_source_extractor_decoy_regressions", "main",
    },
}
for filename, names in expected.items():
    tree = {
        "poll_preflight_inhibit_lab_contract.py": contract,
        "poll_preflight_inhibit_lab_cpp.py": cpp,
        "poll_preflight_inhibit_lab_runner.py": runner,
        "poll_preflight_inhibit_lab_harness.py": harness,
        "poll_preflight_inhibit_lab_cases.py": cases,
    }[filename]
    actual = function_names(tree)
    if actual != names:
        raise SystemExit(
            f"{filename}: function ownership mismatch; "
            f"expected={sorted(names)} actual={sorted(actual)}"
        )

contract_imports = imported_modules(contract)
cpp_imports = imported_modules(cpp)
runner_imports = imported_modules(runner)
harness_imports = imported_modules(harness)
cases_imports = imported_modules(cases)
entry_imports = imported_modules(entry)

if {"subprocess", "tempfile"} & contract_imports:
    raise SystemExit("contract module must remain pure source analysis")
if cpp_imports:
    raise SystemExit("C++ template module must not own imports or process execution")
if not {"pathlib", "subprocess", "tempfile", "poll_preflight_inhibit_lab_cpp"} <= runner_imports:
    raise SystemExit("runner must own Path/subprocess/tempfile and import C++ templates")
if {"poll_preflight_inhibit_lab_contract", "poll_preflight_inhibit_lab_cases"} & runner_imports:
    raise SystemExit("runner must not depend on source contract or case orchestration")
if harness_imports != {
    "poll_preflight_inhibit_lab_cpp", "poll_preflight_inhibit_lab_runner"
}:
    raise SystemExit("compatibility façade must only import C++ templates and runner")
if imported_names(harness, "poll_preflight_inhibit_lab_cpp") != {
    "make_harness", "make_blocking_poll_harness"
}:
    raise SystemExit("compatibility façade must re-export both C++ template builders")
if imported_names(harness, "poll_preflight_inhibit_lab_runner") != {
    "_assert_expected_exit_code", "compile_blocking_poll_and_run", "compile_and_run"
}:
    raise SystemExit("compatibility façade must re-export the runner API")
if {"subprocess", "tempfile"} & cases_imports:
    raise SystemExit("case orchestration must not own compiler/process implementation")
if not {"poll_preflight_inhibit_lab_contract", "poll_preflight_inhibit_lab_harness"} <= cases_imports:
    raise SystemExit("case orchestration must depend on contract and compatibility façade")
case_contract_imports = imported_names(cases, "poll_preflight_inhibit_lab_contract")
if not {
    "_coin_post_matches", "_poll_call_matches", "poll_guard_locations",
    "startup_guard_location",
} <= case_contract_imports:
    raise SystemExit("case orchestration must import every required poll-contract helper")
case_harness_imports = imported_names(cases, "poll_preflight_inhibit_lab_harness")
if not {"compile_and_run", "compile_blocking_poll_and_run"} <= case_harness_imports:
    raise SystemExit("case orchestration must import both runner entry points from façade")
if entry_imports != {"poll_preflight_inhibit_lab_cases"} or function_names(entry):
    raise SystemExit("entry point must only import the case runner; no duplicate implementation")

runner_functions = {
    node.name: node for node in runner.body
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
}
for function_name in ("compile_blocking_poll_and_run", "compile_and_run"):
    parameters = {argument.arg for argument in runner_functions[function_name].args.args}
    if "expected_exit_code" not in parameters:
        raise SystemExit(
            f"{function_name}: expected_exit_code must be explicit for mutation diagnostics"
        )

runner_constants = {
    target.id: value.value
    for node in runner.body
    if isinstance(node, ast.Assign) and len(node.targets) == 1
    and isinstance(node.targets[0], ast.Name)
    and isinstance(node.value, ast.Constant)
    for target, value in [(node.targets[0], node.value)]
}
if runner_constants.get("COMPILE_TIMEOUT_SECONDS") != 30:
    raise SystemExit("runner compile timeout must remain bounded at 30 seconds")
if runner_constants.get("HARNESS_TIMEOUT_SECONDS") != 5:
    raise SystemExit("runner harness timeout must remain bounded at 5 seconds")
for function_name in ("compile_blocking_poll_and_run", "compile_and_run"):
    calls = {
        node.func.id for node in ast.walk(runner_functions[function_name])
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    if "_run_with_timeout" not in calls:
        raise SystemExit(f"{function_name}: subprocess calls must use the bounded timeout helper")
timeout_helper_calls = [
    node for node in ast.walk(runner_functions["_run_with_timeout"])
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    and isinstance(node.func.value, ast.Name) and node.func.value.id == "subprocess"
    and node.func.attr == "run"
]
if len(timeout_helper_calls) != 1 or not any(
    keyword.arg == "timeout" for keyword in timeout_helper_calls[0].keywords
):
    raise SystemExit("timeout helper must pass a finite timeout to subprocess.run")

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
    expected_code = next(
        (keyword.value for keyword in node.keywords if keyword.arg == "expected_exit_code"),
        None,
    )
    if (
        not isinstance(expected_code, ast.Constant)
        or type(expected_code.value) is not int
        or expected_code.value <= 0
    ):
        raise SystemExit(
            f"{node.func.id}: every negative mutation must pin a positive expected_exit_code"
        )

print(
    "POLL_LAB_MODULE_BOUNDARIES_PASS "
    "contract -> cases; cases -> compatibility façade; "
    "facade -> cpp+runner; runner -> cpp; thin CLI"
)
