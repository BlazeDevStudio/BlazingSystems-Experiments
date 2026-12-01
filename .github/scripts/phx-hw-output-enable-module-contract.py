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


# Keep subprocess execution bounded and shared across Hardware host labs.
OUTPUT_LAB = LAB
POLL_LAB = LAB.with_name("poll_preflight_inhibit_lab.py")
PROCESS = LAB.with_name("firmware_lab_process.py")
PROCESS_REGRESSIONS = LAB.with_name("firmware_lab_process_regressions.py")

output_runner = ast.parse(OUTPUT_LAB.read_text(encoding="utf-8"), filename=str(OUTPUT_LAB))
direct_subprocess_runs = [
    node for node in ast.walk(output_runner)
    if isinstance(node, ast.Call)
    and isinstance(node.func, ast.Attribute)
    and node.func.attr == "run"
    and isinstance(node.func.value, ast.Name)
    and node.func.value.id == "subprocess"
]
if direct_subprocess_runs:
    raise SystemExit(
        "OUTPUT_PROCESS_BOUNDARY_FAIL: output lab still has "
        f"{len(direct_subprocess_runs)} unbounded subprocess.run call(s)"
    )

output_imports = {
    alias.name
    for node in output_runner.body
    if isinstance(node, ast.ImportFrom)
    and node.module == "firmware_lab_process"
    for alias in node.names
}
required_output_imports = {
    "COMPILE_TIMEOUT_SECONDS",
    "HARNESS_TIMEOUT_SECONDS",
    "run_with_timeout",
}
if not required_output_imports.issubset(output_imports):
    raise SystemExit(
        "OUTPUT_PROCESS_BOUNDARY_FAIL: output lab must import shared compile/harness bounds"
    )

timeout_calls = [
    node for node in ast.walk(output_runner)
    if isinstance(node, ast.Call)
    and isinstance(node.func, ast.Name)
    and node.func.id == "run_with_timeout"
]
if len(timeout_calls) != 5:
    raise SystemExit(
        "OUTPUT_PROCESS_BOUNDARY_FAIL: expected five bounded compile/harness call sites "
        f"(found {len(timeout_calls)})"
    )
timeout_kinds = []
for call in timeout_calls:
    timeout_kw = next((kw.value for kw in call.keywords if kw.arg == "timeout_seconds"), None)
    timeout_kinds.append(timeout_kw.id if isinstance(timeout_kw, ast.Name) else None)
if timeout_kinds.count("COMPILE_TIMEOUT_SECONDS") != 3 or timeout_kinds.count("HARNESS_TIMEOUT_SECONDS") != 2:
    raise SystemExit(
        "OUTPUT_PROCESS_BOUNDARY_FAIL: compile/harness call sites use incorrect timeout classes"
    )

if not PROCESS.is_file():
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: missing shared firmware_lab_process.py")
process_module = ast.parse(PROCESS.read_text(encoding="utf-8"), filename=str(PROCESS))
process_functions = {
    node.name for node in process_module.body if isinstance(node, ast.FunctionDef)
}
if not {"_read_bounded_tail", "_process_group_has_members", "run_with_timeout", "compile_and_run"}.issubset(process_functions):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: shared process runner API is incomplete")
if not PROCESS_REGRESSIONS.is_file():
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: missing process regression module")
regression_module = ast.parse(
    PROCESS_REGRESSIONS.read_text(encoding="utf-8"),
    filename=str(PROCESS_REGRESSIONS),
)
regression_functions = {
    node.name for node in regression_module.body if isinstance(node, ast.FunctionDef)
}
if "verify_subprocess_timeout_regressions" not in regression_functions:
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: process failure-injection suite is missing")

required_regression_scenarios = {
    "_verify_injected_phase_timeouts",
    "_verify_bounded_output_tail",
    "_verify_real_timeout_partial_tail",
    "_verify_descendant_held_pipe_timeout",
    "_verify_descendant_closed_pipe_containment",
    "_verify_process_group_permission_fail_closed",
    "_verify_non_posix_rejection",
    "_verify_nonpositive_timeout_rejection",
}
if not required_regression_scenarios.issubset(regression_functions):
    missing = sorted(required_regression_scenarios - regression_functions)
    raise SystemExit(
        "OUTPUT_PROCESS_BOUNDARY_FAIL: named process regression scenarios are missing: "
        + ", ".join(missing)
    )
regression_orchestrator = next(
    (node for node in regression_module.body
     if isinstance(node, ast.FunctionDef) and node.name == "verify_subprocess_timeout_regressions"),
    None,
)
if regression_orchestrator is None:
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: process regression orchestrator is missing")
orchestrated_scenarios = [
    node.value.func.id
    for node in regression_orchestrator.body
    if isinstance(node, ast.Expr)
    and isinstance(node.value, ast.Call)
    and isinstance(node.value.func, ast.Name)
]
if len(orchestrated_scenarios) != len(required_regression_scenarios) or set(orchestrated_scenarios) != required_regression_scenarios:
    raise SystemExit(
        "OUTPUT_PROCESS_BOUNDARY_FAIL: orchestrator must call each named scenario exactly once"
    )

regression_imports = {
    alias.name
    for node in regression_module.body
    if isinstance(node, ast.ImportFrom)
    and node.module == "firmware_lab_process"
    for alias in node.names
}
if not {"COMPILE_TIMEOUT_SECONDS", "HARNESS_TIMEOUT_SECONDS", "MAX_PROCESS_OUTPUT_CHARS", "compile_and_run", "run_with_timeout"}.issubset(regression_imports):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: regression module does not use the shared runner API")
test_only_imports = {"io", "sys"}
if any(
    isinstance(node, ast.Import) and any(alias.name in test_only_imports for alias in node.names)
    or isinstance(node, ast.ImportFrom) and node.module == "unittest.mock"
    for node in process_module.body
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: test-only imports remain in the shared process runner")

run_with_timeout_fn = next(
    (node for node in process_module.body
     if isinstance(node, ast.FunctionDef) and node.name == "run_with_timeout"),
    None,
)
if run_with_timeout_fn is None:
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: run_with_timeout is missing")
group_probe_fn = next(
    (node for node in process_module.body
     if isinstance(node, ast.FunctionDef) and node.name == "_process_group_has_members"),
    None,
)
if group_probe_fn is None or not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Attribute)
    and isinstance(node.func.value, ast.Name)
    and node.func.value.id == "os"
    and node.func.attr == "killpg"
    and len(node.args) >= 2
    and isinstance(node.args[1], ast.Constant)
    and node.args[1].value == 0
    for node in ast.walk(group_probe_fn)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: successful parent exit must verify process-group emptiness")
if not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Name)
    and node.func.id == "_process_group_has_members"
    for node in ast.walk(run_with_timeout_fn)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: run_with_timeout must reject residual process-group members")
defaults_by_argument = dict(zip(
    run_with_timeout_fn.args.args[-len(run_with_timeout_fn.args.defaults):],
    run_with_timeout_fn.args.defaults,
))
popen_default = defaults_by_argument.get(next(
    (arg for arg in run_with_timeout_fn.args.args if arg.arg == "popen_factory"),
    None,
))
if not (
    isinstance(popen_default, ast.Attribute)
    and popen_default.attr == "Popen"
    and isinstance(popen_default.value, ast.Name)
    and popen_default.value.id == "subprocess"
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: popen_factory must default to subprocess.Popen")
if not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Name)
    and node.func.id == "popen_factory"
    for node in ast.walk(run_with_timeout_fn)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: run_with_timeout must invoke its injectable Popen factory")
subprocess_attributes = [
    node.attr for node in ast.walk(process_module)
    if isinstance(node, ast.Attribute)
    and isinstance(node.value, ast.Name)
    and node.value.id == "subprocess"
]
if any(name in {"run", "communicate"} for name in subprocess_attributes):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: unbounded subprocess.run/communicate is forbidden")
if any(
    isinstance(node, ast.keyword) and node.arg == "capture_output"
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: capture_output retains unbounded process output")
if not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Attribute)
    and isinstance(node.func.value, ast.Name)
    and node.func.value.id == "threading"
    and node.func.attr == "Thread"
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: stdout/stderr must be drained concurrently")
if not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Attribute)
    and isinstance(node.func.value, ast.Name)
    and node.func.value.id == "os"
    and node.func.attr == "killpg"
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: timeout must terminate the isolated process group")
if not any(
    isinstance(node, ast.Constant) and node.value == "start_new_session"
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: POSIX Popen must isolate a new process session")
if not any(
    isinstance(node, ast.Attribute)
    and isinstance(node.value, ast.Name)
    and node.value.id == "signal"
    and node.attr == "SIGKILL"
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: process-group timeout termination must be forceful")
if not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Attribute)
    and isinstance(node.func.value, ast.Name)
    and node.func.value.id == "time"
    and node.func.attr == "monotonic"
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: overall process/pipe deadline is missing")
if not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Attribute)
    and node.func.attr == "join"
    and any(keyword.arg == "timeout" for keyword in node.keywords)
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: output readers must use bounded joins")
if not any(
    isinstance(node, ast.Name) and node.id == "MAX_PROCESS_OUTPUT_CHARS"
    for node in ast.walk(process_module)
):
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: bounded diagnostic tail limit is missing")

poll_runner = ast.parse(POLL_LAB.read_text(encoding="utf-8"), filename=str(POLL_LAB))
poll_imports = {
    alias.name
    for node in poll_runner.body
    if isinstance(node, ast.ImportFrom)
    and node.module == "firmware_lab_process"
    for alias in node.names
}
if "compile_and_run" not in poll_imports:
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: poll lab does not import the shared process runner")
poll_regression_imports = {
    alias.name
    for node in poll_runner.body
    if isinstance(node, ast.ImportFrom)
    and node.module == "firmware_lab_process_regressions"
    for alias in node.names
}
if "verify_subprocess_timeout_regressions" not in poll_regression_imports:
    raise SystemExit("OUTPUT_PROCESS_BOUNDARY_FAIL: poll lab does not import the dedicated process regression suite")
local_process_helpers = {
    node.name for node in poll_runner.body
    if isinstance(node, ast.FunctionDef)
    and node.name in {"_timeout_output", "run_with_timeout", "compile_and_run"}
}
if local_process_helpers:
    raise SystemExit(
        "OUTPUT_PROCESS_BOUNDARY_FAIL: duplicate poll process helpers remain: "
        + ", ".join(sorted(local_process_helpers))
    )

print("OUTPUT_PROCESS_BOUNDARY_PASS shared-helper streaming-bounded-tail process-tree-timeout process-group-residue poll+output compile=30s harness=5s callsites=5")

