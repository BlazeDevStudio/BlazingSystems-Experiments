#!/usr/bin/env python3
"""Structural guard for the output-enable lab's C++ fixture module boundary.

This test deliberately fails while the C++ harness remains embedded in the
Python runner. It verifies organization only; it does not execute firmware.
"""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/output_enable_sequence_lab.py"
FIXTURE = LAB.with_name("output_enable_sequence_lab_cpp.py")


def assigned_names(node):
    targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
    names = []
    for target in targets:
        if isinstance(target, ast.Name):
            names.append(target.id)
    return names


runner = ast.parse(LAB.read_text(encoding="utf-8"), filename=str(LAB))
if any("CPP" in assigned_names(node) for node in runner.body):
    raise SystemExit("OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL: CPP is still defined inline in the runner")

imports = [
    node for node in runner.body
    if isinstance(node, ast.ImportFrom)
    and node.module == "output_enable_sequence_lab_cpp"
    and any(alias.name == "CPP" for alias in node.names)
]
if len(imports) != 1:
    raise SystemExit("OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL: runner must import CPP exactly once from the adjacent fixture module")

if not FIXTURE.is_file():
    raise SystemExit(f"OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL: missing fixture module {FIXTURE.name}")

fixture = ast.parse(FIXTURE.read_text(encoding="utf-8"), filename=str(FIXTURE))
assignments = [node for node in fixture.body if "CPP" in assigned_names(node)]
if len(assignments) != 1:
    raise SystemExit("OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL: fixture module must define CPP exactly once")

cpp = ast.literal_eval(assignments[0].value)
if not isinstance(cpp, str) or not cpp.strip():
    raise SystemExit("OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL: CPP must be a non-empty literal string")

markers = (
    "@@DIGITAL_WRITE_MACRO@@",
    "@@WRITE_LOGICAL@@",
    "@@CONFIGURE_MACRO@@",
    "@@CONFIGURE@@",
)
for marker in markers:
    if cpp.count(marker) != 1:
        raise SystemExit(f"OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL: expected one {marker} placeholder")

print("OUTPUT_FIXTURE_MODULE_CONTRACT_PASS runner-imports-adjacent-fixture markers=4")
