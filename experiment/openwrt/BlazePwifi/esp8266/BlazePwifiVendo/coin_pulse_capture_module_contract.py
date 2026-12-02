#!/usr/bin/env python3
"""Structural boundary for the timestamped coin-capture lab modules."""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[4]
WORKFLOW_PATH = REPO_ROOT / ".github/workflows/phx-hw-poll-preflight-inhibit.yml"
MODULES = {
    "runner": ROOT / "coin_pulse_capture_contract.py",
    "source_contract": ROOT / "coin_pulse_capture_source_contract.py",
    "mutations": ROOT / "coin_pulse_capture_mutations.py",
    "lifecycle_mutations": ROOT / "coin_pulse_capture_lifecycle_mutations.py",
    "drain_mutations": ROOT / "coin_pulse_capture_drain_mutations.py",
    "admission_mutations": ROOT / "coin_pulse_capture_admission_mutations.py",
    "fail_closed_mutations": ROOT / "coin_pulse_capture_fail_closed_mutations.py",
    "models": ROOT / "coin_pulse_capture_models.py",
}

REQUIRED_WORKFLOW_INPUTS = set(MODULES.values()) | {
    Path(__file__).resolve(),
    ROOT / "firmware_source_extract.py",
    ROOT.parents[1] / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    ROOT.parents[1] / "esp8266/BlazePwifiVendo/CoinPulseCapture.h",
    ROOT.parents[1] / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
    ROOT.parents[1] / "esp32/BlazePwifiVendo32/CoinPulseCapture.h",
    ROOT / "coin_pulse_quarantine_contract.py",
    ROOT.parents[1] / "esp8266/BlazePwifiVendo/CoinPulseQuarantine.h",
    ROOT.parents[1] / "esp32/BlazePwifiVendo32/CoinPulseQuarantine.h",
    ROOT.parents[1] / "docs/handover/2026-12-02-hw-denied-pulse-quarantine-utc12.md",
    ROOT.parents[1] / "docs/handover/2026-12-02-hw-quarantine-ack-return-guard-utc14.md",
    ROOT.parents[1] / "tests/host/coin_pulse_capture_host_test.cpp",
    WORKFLOW_PATH,
}

EXPECTED_FUNCTIONS = {
    "runner": {"main"},
    "source_contract": {"assert_capture_source"},
    "mutations": {"expect_rejected", "verify_mutations"},
    "lifecycle_mutations": {"verify_lifecycle_mutations"},
    "drain_mutations": {"verify_drain_mutations"},
    "admission_mutations": {"verify_admission_mutations"},
    "fail_closed_mutations": {"verify_fail_closed_return_mutations", "block_after"},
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


def require_imports(sources: dict[str, str], label: str, module: str, expected: set[str]) -> None:
    actual = imports_from(sources[label], MODULES[label].name, module)
    if actual != expected:
        raise AssertionError(f"{label} imports from {module}: expected {expected!r}, got {actual!r}")


def reject_imports(sources: dict[str, str], label: str, modules: tuple[str, ...]) -> None:
    for module in modules:
        if imports_from(sources[label], MODULES[label].name, module):
            raise AssertionError(f"{label} must not depend on {module}")


def validate_boundary(sources: dict[str, str]) -> None:
    actual = {
        label: top_level_functions(sources[label], path.name)
        for label, path in MODULES.items()
    }
    if actual != EXPECTED_FUNCTIONS:
        raise AssertionError(f"coin capture function ownership changed: {actual!r}")

    require_imports(sources, "source_contract", "firmware_source_extract", {"extract_function", "mask_non_code"})
    require_imports(sources, "mutations", "coin_pulse_capture_source_contract", {"assert_capture_source"})
    require_imports(sources, "mutations", "coin_pulse_capture_lifecycle_mutations", {"verify_lifecycle_mutations"})
    require_imports(sources, "mutations", "coin_pulse_capture_drain_mutations", {"verify_drain_mutations"})
    require_imports(sources, "mutations", "coin_pulse_capture_admission_mutations", {"verify_admission_mutations"})

    for label in ("lifecycle_mutations", "drain_mutations"):
        require_imports(sources, label, "firmware_source_extract", {"extract_function"})
        reject_imports(sources, label, (
            "coin_pulse_capture_mutations",
            "coin_pulse_capture_source_contract",
            "coin_pulse_capture_models",
            "coin_pulse_capture_fail_closed_mutations",
        ))

    require_imports(sources, "admission_mutations", "firmware_source_extract", {"extract_function"})
    require_imports(
        sources,
        "admission_mutations",
        "coin_pulse_capture_fail_closed_mutations",
        {"verify_fail_closed_return_mutations"},
    )
    reject_imports(sources, "admission_mutations", (
        "coin_pulse_capture_mutations",
        "coin_pulse_capture_source_contract",
        "coin_pulse_capture_models",
    ))

    require_imports(sources, "fail_closed_mutations", "firmware_source_extract", {"extract_function"})
    reject_imports(sources, "fail_closed_mutations", (
        "coin_pulse_capture_mutations",
        "coin_pulse_capture_source_contract",
        "coin_pulse_capture_models",
        "coin_pulse_capture_lifecycle_mutations",
        "coin_pulse_capture_drain_mutations",
        "coin_pulse_capture_admission_mutations",
    ))

    require_imports(sources, "runner", "coin_pulse_capture_source_contract", {"assert_capture_source"})
    require_imports(sources, "runner", "coin_pulse_capture_mutations", {"verify_mutations"})
    require_imports(sources, "runner", "coin_pulse_capture_models", {
        "verify_blocked_poll_two_burst_model",
        "verify_edge_during_drain_model",
    })
    reject_imports(sources, "models", (
        "coin_pulse_capture_source_contract",
        "coin_pulse_capture_mutations",
        "firmware_source_extract",
    ))


def required_workflow_paths() -> set[str]:
    return {path.relative_to(REPO_ROOT).as_posix() for path in REQUIRED_WORKFLOW_INPUTS}


def validate_workflow_path_coverage(workflow_text: str) -> None:
    actual = set(re.findall(r"^[ \t]*-[ \t]*'([^']+)'[ \t]*$", workflow_text, re.M))
    missing = sorted(required_workflow_paths() - actual)
    if missing:
        raise AssertionError(
            "Poll workflow path filter omits required coin-capture inputs: " + ", ".join(missing)
        )


def verify_workflow_path_failure_injections(workflow_text: str) -> int:
    paths = sorted(required_workflow_paths())
    for path in paths:
        mutated, count = re.subn(
            r"(?m)^[ \t]*-[ \t]*'" + re.escape(path) + r"'[ \t]*$",
            "",
            workflow_text,
            count=1,
        )
        if count != 1:
            raise AssertionError(f"workflow path failure-injection anchor missing: {path}")
        try:
            validate_workflow_path_coverage(mutated)
        except AssertionError:
            continue
        raise AssertionError(f"workflow path omission was not detected: {path}")
    return len(paths)


def main() -> int:
    missing = [label for label, path in MODULES.items() if not path.is_file()]
    if missing:
        raise AssertionError(f"coin capture lab modules missing: {', '.join(missing)}")

    sources = {
        label: path.read_text(encoding="utf-8")
        for label, path in MODULES.items()
    }
    validate_boundary(sources)
    workflow_text = WORKFLOW_PATH.read_text(encoding="utf-8")
    validate_workflow_path_coverage(workflow_text)
    path_mutations = verify_workflow_path_failure_injections(workflow_text)
    print(f"POLL_PATH_FILTER_COVERAGE_PASS required={len(required_workflow_paths())} failure_injections={path_mutations}")
    print(
        "COIN_PULSE_CAPTURE_MODULE_BOUNDARY_PASS "
        "source=1 lifecycle=1 drain=1 admission=1 fail_closed=1 models=1 runner=thin"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
