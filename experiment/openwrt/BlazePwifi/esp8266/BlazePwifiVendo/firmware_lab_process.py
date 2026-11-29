"""Bounded subprocess execution shared by source-extracted firmware host labs."""

import subprocess
import tempfile
from pathlib import Path

COMPILE_TIMEOUT_SECONDS = 30
HARNESS_TIMEOUT_SECONDS = 5
MAX_TIMEOUT_OUTPUT_CHARS = 4000


def _timeout_output(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def run_with_timeout(command, timeout_seconds: int, label: str, runner=subprocess.run):
    """Run one process with a hard timeout and bounded partial-output diagnostics."""
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    try:
        return runner(
            command,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = _timeout_output(exc.stdout)
        stderr = _timeout_output(exc.stderr)
        details = []
        if stdout:
            details.append("partial stdout:\n" + stdout[-MAX_TIMEOUT_OUTPUT_CHARS:])
        if stderr:
            details.append("partial stderr:\n" + stderr[-MAX_TIMEOUT_OUTPUT_CHARS:])
        suffix = "\n".join(details) if details else "no partial output captured"
        raise AssertionError(
            f"{label}: timed out after {timeout_seconds}s\n{suffix}"
        ) from exc


def compile_and_run(harness_source: str, expect_success: bool, label: str, runner=subprocess.run):
    """Compile a generated C++ harness and run it under separate hard bounds."""
    with tempfile.TemporaryDirectory(prefix="phx-firmware-lab-") as temp:
        source = Path(temp) / "firmware_lab.cpp"
        binary = Path(temp) / "firmware_lab"
        source.write_text(harness_source, encoding="utf-8")
        compile_result = run_with_timeout(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
             str(source), "-o", str(binary)],
            timeout_seconds=COMPILE_TIMEOUT_SECONDS,
            label=f"{label} compile",
            runner=runner,
        )
        if compile_result.returncode != 0:
            raise AssertionError(
                f"{label}: C++ harness compile failed:\n"
                f"{compile_result.stdout}\n{compile_result.stderr}"
            )
        run_result = run_with_timeout(
            [str(binary)],
            timeout_seconds=HARNESS_TIMEOUT_SECONDS,
            label=f"{label} harness",
            runner=runner,
        )
        if expect_success and run_result.returncode != 0:
            raise AssertionError(
                f"{label}: safe-state harness failed ({run_result.returncode}): "
                f"{run_result.stdout}{run_result.stderr}"
            )
        if expect_success:
            print(run_result.stdout, end="")
        if not expect_success and run_result.returncode == 0:
            raise AssertionError(f"{label}: fail-open mutation was not detected")
        return run_result


def verify_subprocess_timeout_regressions():
    """Inject compile/harness timeouts and reject invalid timeout configuration."""
    class InjectedTimeoutRunner:
        def __init__(self, timeout_on_call):
            self.timeout_on_call = timeout_on_call
            self.calls = 0

        def __call__(self, command, **kwargs):
            self.calls += 1
            if self.calls == self.timeout_on_call:
                raise subprocess.TimeoutExpired(
                    command,
                    kwargs["timeout"],
                    output=b"partial stdout from timeout",
                    stderr=b"partial stderr from timeout",
                )
            return subprocess.CompletedProcess(command, 0, "", "")

    for timeout_on_call, stage, expected_timeout in (
        (1, "compile", COMPILE_TIMEOUT_SECONDS),
        (2, "harness", HARNESS_TIMEOUT_SECONDS),
    ):
        runner = InjectedTimeoutRunner(timeout_on_call)
        try:
            compile_and_run(
                "int main() { return 0; }",
                True,
                "timeout-fixture",
                runner=runner,
            )
        except AssertionError as exc:
            message = str(exc)
            required = (
                f"timeout-fixture {stage}: timed out after {expected_timeout}s",
                "partial stdout from timeout",
                "partial stderr from timeout",
            )
            for token in required:
                if token not in message:
                    raise AssertionError(
                        f"{stage} timeout fixture lost diagnostic {token!r}: {message}"
                    ) from exc
        else:
            raise AssertionError(f"{stage} timeout failure injection was not rejected")
        if runner.calls != timeout_on_call:
            raise AssertionError(
                f"{stage} timeout fixture made {runner.calls} calls, expected {timeout_on_call}"
            )
        print(f"FIRMWARE_LAB_{stage.upper()}_TIMEOUT_FAILURE_INJECTION_REJECTED")

    # Successful process output must be bounded too, not only timeout diagnostics.
    import sys
    payload_size = MAX_TIMEOUT_OUTPUT_CHARS + 257
    output_script = (
        "import sys; "
        f"sys.stdout.write('O' * {payload_size}); "
        f"sys.stderr.write('E' * {payload_size})"
    )
    output_result = run_with_timeout(
        [sys.executable, "-c", output_script],
        timeout_seconds=5,
        label="bounded-output-fixture",
    )
    expected_stdout = "O" * MAX_TIMEOUT_OUTPUT_CHARS
    expected_stderr = "E" * MAX_TIMEOUT_OUTPUT_CHARS
    if output_result.stdout != expected_stdout or output_result.stderr != expected_stderr:
        raise AssertionError(
            "successful process diagnostics must retain only the final "
            f"{MAX_TIMEOUT_OUTPUT_CHARS} characters per stream; "
            f"got stdout={len(output_result.stdout)} stderr={len(output_result.stderr)}"
        )
    print("FIRMWARE_LAB_OUTPUT_TAIL_BOUND_PASS")

    def unexpected_runner(*args, **kwargs):
        raise AssertionError("nonpositive timeout reached subprocess runner")

    try:
        run_with_timeout(["unused"], 0, "invalid timeout", runner=unexpected_runner)
    except ValueError:
        pass
    else:
        raise AssertionError("nonpositive subprocess timeout was not rejected")
    print("FIRMWARE_LAB_NONPOSITIVE_TIMEOUT_REJECTED")
