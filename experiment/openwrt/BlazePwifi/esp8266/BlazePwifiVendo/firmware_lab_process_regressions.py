"""Failure-injection regressions for the shared firmware host-lab process runner.

Kept separate from the runner implementation so the subprocess boundary stays
small and maintainers can inspect behavior and failure fixtures independently.
"""

import io
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

from firmware_lab_process import (
    COMPILE_TIMEOUT_SECONDS,
    HARNESS_TIMEOUT_SECONDS,
    MAX_PROCESS_OUTPUT_CHARS,
    compile_and_run,
    run_with_timeout,
)

PROCESS_FIXTURE_PAYLOAD_SIZE = 256 * 1024



class _InjectedTimeoutProcess:
    def __init__(self, command, should_timeout):
        self.command = command
        self.stdout = io.BytesIO(b"partial stdout from timeout")
        self.stderr = io.BytesIO(b"partial stderr from timeout")
        self.should_timeout = should_timeout
        self.killed = False
        self.returncode = None

    def wait(self, timeout=None):
        if self.should_timeout and not self.killed:
            raise subprocess.TimeoutExpired(self.command, timeout)
        self.returncode = 0
        return self.returncode

    def kill(self):
        self.killed = True

class _InjectedTimeoutPopen:
    def __init__(self, timeout_on_call):
        self.timeout_on_call = timeout_on_call
        self.calls = 0

    def __call__(self, command, **kwargs):
        self.calls += 1
        return _InjectedTimeoutProcess(
            command,
            should_timeout=self.calls == self.timeout_on_call,
        )

def _verify_injected_phase_timeouts():
    """Exercise compile and harness timeout paths with injected child processes."""
    for timeout_on_call, stage, expected_timeout in (
        (1, "compile", COMPILE_TIMEOUT_SECONDS),
        (2, "harness", HARNESS_TIMEOUT_SECONDS),
    ):
        runner = _InjectedTimeoutPopen(timeout_on_call)
        try:
            compile_and_run(
                "int main() { return 0; }",
                True,
                "timeout-fixture",
                popen_factory=runner,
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

def _verify_bounded_output_tail():
    """Prove successful stdout and stderr capture retains only the configured diagnostic tail."""
    output_script = (
        "import sys; "
        f"sys.stdout.write('O' * {PROCESS_FIXTURE_PAYLOAD_SIZE}); sys.stdout.flush(); "
        f"sys.stderr.write('E' * {PROCESS_FIXTURE_PAYLOAD_SIZE}); sys.stderr.flush()"
    )
    output_result = run_with_timeout(
        [sys.executable, "-c", output_script],
        timeout_seconds=5,
        label="bounded-output-fixture",
    )
    expected_stdout = "O" * MAX_PROCESS_OUTPUT_CHARS
    expected_stderr = "E" * MAX_PROCESS_OUTPUT_CHARS
    if output_result.stdout != expected_stdout or output_result.stderr != expected_stderr:
        raise AssertionError(
            "successful process diagnostics must retain only the final "
            f"{MAX_PROCESS_OUTPUT_CHARS} characters per stream; "
            f"got stdout={len(output_result.stdout)} stderr={len(output_result.stderr)}"
        )
    print("FIRMWARE_LAB_OUTPUT_TAIL_BOUND_PASS")

def _verify_real_timeout_partial_tail():
    """Prove a real timeout preserves bounded partial stdout and stderr diagnostics."""
    timeout_script = (
        "import sys,time; "
        f"sys.stdout.write('S' * {PROCESS_FIXTURE_PAYLOAD_SIZE}); sys.stdout.flush(); "
        f"sys.stderr.write('T' * {PROCESS_FIXTURE_PAYLOAD_SIZE}); sys.stderr.flush(); "
        "time.sleep(5)"
    )
    try:
        run_with_timeout(
            [sys.executable, "-c", timeout_script],
            timeout_seconds=0.2,
            label="real-timeout-tail-fixture",
        )
    except AssertionError as exc:
        message = str(exc)
        stdout_marker = "partial stdout:\n"
        stderr_marker = "\npartial stderr:\n"
        if stdout_marker not in message or stderr_marker not in message:
            raise AssertionError(f"real timeout lost partial stream diagnostics: {message}") from exc
        stdout_tail = message.split(stdout_marker, 1)[1].split(stderr_marker, 1)[0]
        stderr_tail = message.split(stderr_marker, 1)[1]
        if stdout_tail != "S" * MAX_PROCESS_OUTPUT_CHARS:
            raise AssertionError("real timeout stdout tail is not bounded/exact")
        if stderr_tail != "T" * MAX_PROCESS_OUTPUT_CHARS:
            raise AssertionError("real timeout stderr tail is not bounded/exact")
    else:
        raise AssertionError("real subprocess timeout failure injection was not rejected")
    print("FIRMWARE_LAB_REAL_TIMEOUT_PARTIAL_TAIL_PASS")

def _verify_descendant_held_pipe_timeout():
    """Reject a child that exits while a descendant keeps inherited pipes open."""
    # A successful parent can leave descendants holding inherited pipes open.
    # The overall timeout must include pipe draining, not only parent.wait().
    if os.name == "posix":
        descendant_script = (
            "import os,time; pid=os.fork(); "
            "(time.sleep(4),os._exit(0)) if pid == 0 else "
            "(os.write(1,b'parent-exited\\\\n'),os._exit(0))"
        )
        started = time.monotonic()
        try:
            run_with_timeout(
                [sys.executable, "-c", descendant_script],
                timeout_seconds=0.3,
                label="descendant-held-pipe-fixture",
            )
        except AssertionError as exc:
            message = str(exc)
            elapsed = time.monotonic() - started
            if "timed out after 0.3s" not in message or "parent-exited" not in message:
                raise AssertionError(
                    f"descendant-held pipe timeout lost expected evidence: {message}"
                ) from exc
            if elapsed > 2.5:
                raise AssertionError(
                    f"descendant-held pipes exceeded the overall timeout: {elapsed:.2f}s"
                ) from exc
        else:
            raise AssertionError(
                "process returned success while a descendant still held stdout/stderr open"
            )
        print("FIRMWARE_LAB_DESCENDANT_PIPE_TIMEOUT_FAILURE_INJECTION_REJECTED")

def _verify_descendant_closed_pipe_containment():
    """Reject a surviving process-group member even after inherited pipes are closed."""
    # A successful parent may leave a descendant running after it closes both
    # inherited output pipes. Pipe-drain completion alone is not process-tree
    # completion, so the isolated process group must also be empty.
    if os.name == "posix":
        with tempfile.TemporaryDirectory(prefix="phx-descendant-closed-pipes-") as tmp:
            group_path = Path(tmp) / "process-group"
            marker_path = Path(tmp) / "descendant-survived"
            descendant_script = "\n".join((
                "import os,time",
                f"group_path = {str(group_path)!r}",
                f"marker_path = {str(marker_path)!r}",
                "pid = os.fork()",
                "if pid == 0:",
                "    devnull = os.open(os.devnull, os.O_WRONLY)",
                "    os.dup2(devnull, 1)",
                "    os.dup2(devnull, 2)",
                "    with open(group_path, 'w', encoding='ascii') as handle:",
                "        handle.write(str(os.getpgrp()))",
                "    time.sleep(0.6)",
                "    with open(marker_path, 'w', encoding='ascii') as handle:",
                "        handle.write('survived')",
                "    os._exit(0)",
                "deadline = time.monotonic() + 1.0",
                "while not os.path.exists(group_path) and time.monotonic() < deadline:",
                "    time.sleep(0.005)",
                "os._exit(0)",
            ))
            try:
                run_with_timeout(
                    [sys.executable, "-c", descendant_script],
                    timeout_seconds=2.0,
                    label="descendant-closed-pipe-fixture",
                )
            except AssertionError as exc:
                if "descendants remained in its isolated process group" not in str(exc):
                    raise
                if marker_path.exists():
                    raise AssertionError(
                        "descendant survived after process-group cleanup"
                    ) from exc
            else:
                deadline = time.monotonic() + 1.0
                while not marker_path.exists() and time.monotonic() < deadline:
                    time.sleep(0.01)
                if marker_path.exists():
                    raise AssertionError(
                        "process returned success while a descendant survived after closing inherited pipes"
                    )
                raise AssertionError(
                    "process returned success without detecting residual process group"
                )
            finally:
                if group_path.exists():
                    try:
                        os.killpg(
                            int(group_path.read_text(encoding="ascii")),
                            signal.SIGKILL,
                        )
                    except ProcessLookupError:
                        pass
        print("FIRMWARE_LAB_DESCENDANT_CLOSED_PIPE_FAILURE_INJECTION_REJECTED")

def _verify_process_group_permission_fail_closed():
    """Fail closed when process-group emptiness cannot be inspected."""
    # If the OS denies process-group inspection, the runner cannot prove that
    # descendants are gone. A successful direct child must therefore fail closed.
    if os.name == "posix":
        with patch(
            "os.killpg",
            side_effect=PermissionError("injected process-group probe denial"),
        ) as killpg:
            try:
                run_with_timeout(
                    [sys.executable, "-c", "pass"],
                    timeout_seconds=2.0,
                    label="process-group-probe-permission-fixture",
                )
            except AssertionError as exc:
                if "descendants remained in its isolated process group" not in str(exc):
                    raise AssertionError(
                        "permission-denied process-group probe did not fail closed"
                    ) from exc
            else:
                raise AssertionError(
                    "process returned success when process-group emptiness could not be verified"
                )
            if killpg.call_count != 2:
                raise AssertionError(
                    f"expected probe and cleanup attempts, got {killpg.call_count}"
                )
        print("FIRMWARE_LAB_PROCESS_GROUP_PERMISSION_FAILURE_INJECTION_REJECTED")

def _verify_non_posix_rejection():
    """Reject unsupported non-POSIX process-tree execution before process creation."""
    # This helper promises process-tree containment, which the current
    # implementation can only prove with POSIX sessions and process groups.
    # Simulate a non-POSIX host and require rejection before process creation.
    def unexpected_non_posix_factory(*args, **kwargs):
        raise AssertionError("non-POSIX containment check reached process creation")

    with patch.object(os, "name", "nt"):
        try:
            run_with_timeout(
                ["unused"],
                1,
                "non-posix-process-tree-fixture",
                popen_factory=unexpected_non_posix_factory,
            )
        except RuntimeError as exc:
            if "requires POSIX process-group containment" not in str(exc):
                raise AssertionError(
                    f"non-POSIX rejection was not explicit: {exc}"
                ) from exc
        else:
            raise AssertionError(
                "non-POSIX process-tree execution was not rejected before subprocess creation"
            )
    print("FIRMWARE_LAB_NON_POSIX_PROCESS_TREE_FAIL_CLOSED")

def _verify_nonpositive_timeout_rejection():
    """Reject zero or negative timeout values before process creation."""
    def unexpected_factory(*args, **kwargs):
        raise AssertionError("nonpositive timeout reached subprocess factory")

    try:
        run_with_timeout(
            ["unused"],
            0,
            "invalid timeout",
            popen_factory=unexpected_factory,
        )
    except ValueError:
        pass
    else:
        raise AssertionError("nonpositive subprocess timeout was not rejected")
    print("FIRMWARE_LAB_NONPOSITIVE_TIMEOUT_REJECTED")

def verify_subprocess_timeout_regressions():
    """Run each process-boundary failure injection as an independently readable scenario."""
    _verify_injected_phase_timeouts()
    _verify_bounded_output_tail()
    _verify_real_timeout_partial_tail()
    _verify_descendant_held_pipe_timeout()
    _verify_descendant_closed_pipe_containment()
    _verify_process_group_permission_fail_closed()
    _verify_non_posix_rejection()
    _verify_nonpositive_timeout_rejection()


if __name__ == "__main__":
    verify_subprocess_timeout_regressions()
