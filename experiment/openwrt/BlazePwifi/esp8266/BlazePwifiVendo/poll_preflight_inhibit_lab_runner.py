"""Compiler and subprocess runner for poll-intake host harnesses."""
from pathlib import Path
import subprocess
import tempfile

from poll_preflight_inhibit_lab_cpp import make_harness, make_blocking_poll_harness

def _assert_expected_exit_code(
    run_result: subprocess.CompletedProcess,
    expect_success: bool,
    label: str,
    expected_exit_code: int | None,
):
    """Require each negative mutation to fail at its intended assertion."""
    if expect_success:
        expected = 0 if expected_exit_code is None else expected_exit_code
        if expected != 0:
            raise AssertionError(
                f"{label}: successful case cannot expect nonzero exit {expected}"
            )
    else:
        if expected_exit_code is None or expected_exit_code <= 0:
            raise AssertionError(
                f"{label}: negative mutation must declare its expected nonzero exit code"
            )
        expected = expected_exit_code

    if run_result.returncode != expected:
        raise AssertionError(
            f"{label}: expected exit code {expected}, got {run_result.returncode}: "
            f"{run_result.stdout}{run_result.stderr}"
        )
    if expected != 0:
        print(f"{label}: mutation rejected at expected exit {expected}")


def compile_blocking_poll_and_run(
    apply_fn: str, deny_fn: str, poll_block: str,
    expect_success: bool, label: str,
    expected_exit_code: int | None = None,
):
    with tempfile.TemporaryDirectory(prefix="phx-blocking-poll-") as temp:
        source = Path(temp) / "blocking_poll.cpp"
        binary = Path(temp) / "blocking_poll"
        source.write_text(
            make_blocking_poll_harness(apply_fn, deny_fn, poll_block),
            encoding="utf-8",
        )
        compile_result = subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
             str(source), "-o", str(binary)],
            text=True, capture_output=True,
        )
        if compile_result.returncode != 0:
            raise AssertionError(
                f"{label}: C++ harness compile failed:\\n"
                f"{compile_result.stdout}\\n{compile_result.stderr}"
            )
        run_result = subprocess.run([str(binary)], text=True, capture_output=True)
        if run_result.stdout.strip():
            print(run_result.stdout.strip())
        if run_result.stderr.strip():
            print(run_result.stderr.strip())
        _assert_expected_exit_code(
            run_result, expect_success, label, expected_exit_code
        )
        return run_result


def compile_and_run(
    apply_fn: str, deny_fn: str, expect_success: bool, label: str,
    expected_exit_code: int | None = None,
):
    with tempfile.TemporaryDirectory(prefix="phx-poll-inhibit-") as temp:
        source = Path(temp) / "poll_inhibit.cpp"
        binary = Path(temp) / "poll_inhibit"
        source.write_text(make_harness(apply_fn, deny_fn), encoding="utf-8")
        compile_result = subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
             str(source), "-o", str(binary)],
            text=True, capture_output=True,
        )
        if compile_result.returncode != 0:
            raise AssertionError(
                f"{label}: C++ harness compile failed:\\n"
                f"{compile_result.stdout}\\n{compile_result.stderr}"
            )
        run_result = subprocess.run([str(binary)], text=True, capture_output=True)
        if run_result.stdout.strip():
            print(run_result.stdout.strip())
        if run_result.stderr.strip():
            print(run_result.stderr.strip())
        _assert_expected_exit_code(
            run_result, expect_success, label, expected_exit_code
        )
        return run_result
