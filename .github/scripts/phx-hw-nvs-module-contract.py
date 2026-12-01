#!/usr/bin/env python3
"""Structural guard for the ESP32 NVS source-contract / runner boundary.

This checks maintainability only. The source-linked model remains host-only.
"""
import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/esp32_nvs_partial_commit_lab.py"
CONTRACT = LAB.with_name("esp32_nvs_partial_commit_contract.py")
CONTRACT_MODULE = "esp32_nvs_partial_commit_contract"
RUNNER_IMPORTS = {
    "classify",
    "expect_rejected",
    "reject",
    "simulate_reboot_after",
    "validate_boot_config_persistence",
    "validate_source",
}
CONTRACT_FUNCTIONS = {
    "literal_key",
    "parse_save_writes",
    "parse_load_reads",
    "validate_source",
    "classify",
    "simulate_reboot_after",
    "validate_boot_config_persistence",
    "expect_rejected",
    "reject",
}


def top_level_functions(source: str, filename: str):
    tree = ast.parse(source, filename=filename)
    return [
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]


def validate_boundary(runner_source: str, contract_source: str) -> None:
    runner = ast.parse(runner_source, filename=LAB.name)
    contract = ast.parse(contract_source, filename=CONTRACT.name)
    runner_functions = top_level_functions(runner_source, LAB.name)
    contract_functions = top_level_functions(contract_source, CONTRACT.name)

    duplicated = sorted(set(runner_functions) & CONTRACT_FUNCTIONS)
    if duplicated:
        raise AssertionError(
            "NVS_MODULE_BOUNDARY_FAIL: contract logic remains in runner: "
            + ", ".join(duplicated)
        )

    imports = [
        node
        for node in runner.body
        if isinstance(node, ast.ImportFrom) and node.module == CONTRACT_MODULE
    ]
    if len(imports) != 1:
        raise AssertionError(
            "NVS_MODULE_BOUNDARY_FAIL: runner must import the contract module exactly once"
        )
    imported_names = {alias.name for alias in imports[0].names}
    if imported_names != RUNNER_IMPORTS:
        raise AssertionError(
            "NVS_MODULE_BOUNDARY_FAIL: runner contract imports differ from the reviewed set"
        )

    missing = sorted(name for name in CONTRACT_FUNCTIONS if contract_functions.count(name) != 1)
    if missing:
        raise AssertionError(
            "NVS_MODULE_BOUNDARY_FAIL: contract must define each function exactly once: "
            + ", ".join(missing)
        )
    if runner_functions.count("main") != 1:
        raise AssertionError("NVS_MODULE_BOUNDARY_FAIL: runner must define main exactly once")


def expect_rejected(runner_source: str, contract_source: str, label: str) -> None:
    try:
        validate_boundary(runner_source, contract_source)
    except (AssertionError, SyntaxError):
        print(f"ESP32_NVS_{label}_MUTATION_REJECTED")
        return
    raise AssertionError(f"NVS_MODULE_BOUNDARY_FAIL: {label} mutation was accepted")


def main() -> None:
    runner_source = LAB.read_text(encoding="utf-8")
    contract_source = CONTRACT.read_text(encoding="utf-8")
    validate_boundary(runner_source, contract_source)

    expect_rejected(
        runner_source + "\n\ndef validate_source(source):\n    return []\n",
        contract_source,
        "INLINE_CONTRACT",
    )
    expect_rejected(
        runner_source.replace("    validate_source,\n", "", 1),
        contract_source,
        "MISSING_IMPORT",
    )
    expect_rejected(
        runner_source,
        contract_source.replace("def parse_load_reads(", "def parse_load_reads_removed(", 1),
        "MISSING_CONTRACT_FUNCTION",
    )
    print(
        "ESP32_NVS_MODULE_BOUNDARY_PASS "
        f"contract_functions={len(CONTRACT_FUNCTIONS)} runner_imports={len(RUNNER_IMPORTS)}"
    )


if __name__ == "__main__":
    main()
