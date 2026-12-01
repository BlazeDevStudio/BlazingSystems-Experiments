#!/usr/bin/env python3
"""Keep coin-pulse source checks and deterministic models in separate modules.

This is a structural regression guard, not a firmware or hardware test.
"""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNNER = ROOT / "coin_pulse_capture_contract.py"
SOURCE_CONTRACT = ROOT / "coin_pulse_capture_source_contract.py"
RUNTIME_MODEL = ROOT / "coin_pulse_capture_runtime_model.py"

SOURCE_FUNCTIONS = {"assert_capture_source", "expect_rejected", "verify_mutations"}
MODEL_FUNCTIONS = {
    "capture",
    "split_groups",
    "verify_blocked_poll_two_burst_model",
    "verify_edge_during_drain_model",
}


def functions(source: str, label: str) -> set[str]:
    tree = ast.parse(source, filename=label)
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def imports_from(source: str, label: str, module: str) -> set[str]:
    tree = ast.parse(source, filename=label)
    names = set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == module:
            names.update(alias.name for alias in node.names)
    return names


def validate_boundary(runner: str, source_contract: str, runtime_model: str) -> None:
    if functions(runner, "coin_pulse_capture_contract.py") != {"main"}:
        raise AssertionError("runner must own only the CLI main() function")
    if functions(source_contract, "coin_pulse_capture_source_contract.py") != SOURCE_FUNCTIONS:
        raise AssertionError("source-contract module must own the three source-check functions")
    if functions(runtime_model, "coin_pulse_capture_runtime_model.py") != MODEL_FUNCTIONS:
        raise AssertionError("runtime-model module must own the four deterministic model functions")

    if imports_from(runner, "coin_pulse_capture_contract.py", "coin_pulse_capture_source_contract") != {
        "assert_capture_source",
        "verify_mutations",
    }:
        raise AssertionError("runner must import source checks from their owning module")
    if imports_from(runner, "coin_pulse_capture_contract.py", "coin_pulse_capture_runtime_model") != {
        "verify_blocked_poll_two_burst_model",
        "verify_edge_during_drain_model",
    }:
        raise AssertionError("runner must import models from their owning module")
    if "firmware_source_extract" not in {
        node.module
        for node in ast.walk(ast.parse(source_contract))
        if isinstance(node, ast.ImportFrom)
    }:
        raise AssertionError("source-contract module must retain the shared source extractor dependency")


def expect_rejected(label: str, runner: str, source_contract: str, runtime_model: str) -> None:
    try:
        validate_boundary(runner, source_contract, runtime_model)
    except (AssertionError, SyntaxError):
        print(f"COIN_CAPTURE_MODULE_MUTATION_REJECTED {label}")
        return
    raise AssertionError(f"unsafe module-boundary mutation was accepted: {label}")


def main() -> int:
    if not SOURCE_CONTRACT.is_file():
        raise AssertionError("source-contract module is missing")
    if not RUNTIME_MODEL.is_file():
        raise AssertionError("runtime-model module is missing")

    runner = RUNNER.read_text(encoding="utf-8")
    source_contract = SOURCE_CONTRACT.read_text(encoding="utf-8")
    runtime_model = RUNTIME_MODEL.read_text(encoding="utf-8")
    validate_boundary(runner, source_contract, runtime_model)

    source_import = "from coin_pulse_capture_source_contract import assert_capture_source, verify_mutations\n"
    model_import = (
        "from coin_pulse_capture_runtime_model import "
        "verify_blocked_poll_two_burst_model, verify_edge_during_drain_model\n"
    )
    if source_import not in runner or model_import not in runner:
        raise AssertionError("module import mutation anchors are missing")

    mutations = (
        ("runner-skips-source-contract-import", runner.replace(source_import, "", 1), source_contract, runtime_model),
        ("runner-skips-runtime-model-import", runner.replace(model_import, "", 1), source_contract, runtime_model),
        ("runner-inlines-source-check", runner + "\n\ndef assert_capture_source(source, header, board):\n    pass\n", source_contract, runtime_model),
        ("runner-inlines-runtime-model", runner + "\n\ndef capture(edges, debounce_ms, capacity=20):\n    return [], False\n", source_contract, runtime_model),
        ("source-module-absorbs-runtime-model", runner, source_contract + "\n\ndef capture(edges, debounce_ms, capacity=20):\n    return [], False\n", runtime_model),
        ("runtime-module-absorbs-source-check", runner, source_contract, runtime_model + "\n\ndef assert_capture_source(source, header, board):\n    pass\n"),
    )
    for label, mutated_runner, mutated_source, mutated_model in mutations:
        expect_rejected(label, mutated_runner, mutated_source, mutated_model)

    print("COIN_CAPTURE_MODULE_BOUNDARY_PASS source_contract=1 runtime_model=1 runner=thin")
    print("COIN_CAPTURE_MODULE_FAILURE_INJECTION_REJECTED cases=6")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
