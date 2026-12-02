#!/usr/bin/env python3
"""Structural boundary for the timestamped coin-capture lab modules."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULES = {
    "runner": ROOT / "coin_pulse_capture_contract.py",
    "source_contract": ROOT / "coin_pulse_capture_source_contract.py",
    "mutations": ROOT / "coin_pulse_capture_mutations.py",
    "fail_closed_mutations": ROOT / "coin_pulse_capture_fail_closed_mutations.py",
    "models": ROOT / "coin_pulse_capture_models.py",
}
EXPECTED_FUNCTIONS = {
    "runner": {"main"},
    "source_contract": {"assert_capture_source"},
    "mutations": {"expect_rejected", "verify_mutations"},
    "fail_closed_mutations": {"verify_fail_closed_return_mutations"},
    "models": {
        "capture",
        "split_groups",
        "verify_blocked_poll_two_burst_model",
        "verify_edge_during_drain_model",
    },
}


def top_level_functions(source: str, label: str) -> set[str]:
    tree = ast.parse(source, filename=label)
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def imports_from(source: str, label: str, module: str) -> set[str]:
    tree = ast.parse(source, filename=label)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == module:
            names.update(alias.name for alias in node.names)
    return names


def validate_boundary(sources: dict[str, str]) -> None:
    actual = {
        label: top_level_functions(sources[label], path.name)
        for label, path in MODULES.items()
    }
    if actual != EXPECTED_FUNCTIONS:
        raise AssertionError(f"coin capture function ownership changed: {actual!r}")

    if imports_from(
        sources["source_contract"],
        MODULES["source_contract"].name,
        "firmware_source_extract",
    ) != {"extract_function", "mask_non_code"}:
        raise AssertionError("source-contract module must own firmware source extraction")

    if imports_from(
        sources["mutations"],
        MODULES["mutations"].name,
        "coin_pulse_capture_source_contract",
    ) != {"assert_capture_source"}:
        raise AssertionError("mutation module must delegate source assertions")

    if imports_from(
        sources["mutations"],
        MODULES["mutations"].name,
        "firmware_source_extract",
    ) != {"extract_function"}:
        raise AssertionError("mutation module must use the shared source extractor directly")

    if imports_from(
        sources["mutations"],
        MODULES["mutations"].name,
        "coin_pulse_capture_fail_closed_mutations",
    ) != {"verify_fail_closed_return_mutations"}:
        raise AssertionError("mutation coordinator must delegate return-removal injections")

    if imports_from(
        sources["fail_closed_mutations"],
        MODULES["fail_closed_mutations"].name,
        "firmware_source_extract",
    ) != {"extract_function"}:
        raise AssertionError("fail-closed mutation module must use the shared source extractor")

    if any(
        imports_from(
            sources["fail_closed_mutations"],
            MODULES["fail_closed_mutations"].name,
            module,
        )
        for module in (
            "coin_pulse_capture_mutations",
            "coin_pulse_capture_source_contract",
            "coin_pulse_capture_models",
        )
    ):
        raise AssertionError("fail-closed mutation module must not depend on its coordinator or sibling labs")

    if imports_from(
        sources["runner"],
        MODULES["runner"].name,
        "coin_pulse_capture_source_contract",
    ) != {"assert_capture_source"}:
        raise AssertionError("CLI runner must delegate source checks")

    if imports_from(
        sources["runner"],
        MODULES["runner"].name,
        "coin_pulse_capture_mutations",
    ) != {"verify_mutations"}:
        raise AssertionError("CLI runner must delegate failure injections")

    if imports_from(
        sources["runner"],
        MODULES["runner"].name,
        "coin_pulse_capture_models",
    ) != {
        "verify_blocked_poll_two_burst_model",
        "verify_edge_during_drain_model",
    }:
        raise AssertionError("CLI runner must delegate deterministic models")

    if any(
        imports_from(sources["models"], MODULES["models"].name, module)
        for module in (
            "coin_pulse_capture_source_contract",
            "coin_pulse_capture_mutations",
            "firmware_source_extract",
        )
    ):
        raise AssertionError("pure model module must not depend on source or mutation modules")


def main() -> int:
    missing = [label for label, path in MODULES.items() if not path.is_file()]
    if missing:
        raise AssertionError(f"coin capture lab modules missing: {', '.join(missing)}")

    sources = {
        label: path.read_text(encoding="utf-8")
        for label, path in MODULES.items()
    }
    validate_boundary(sources)
    print("COIN_PULSE_CAPTURE_MODULE_BOUNDARY_PASS source=1 mutations=1 fail_closed=1 models=1 runner=thin")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
