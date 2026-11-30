"""Bounded POSIX subprocess execution shared by source-extracted firmware host labs."""

import codecs
import io
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import patch

COMPILE_TIMEOUT_SECONDS = 30
HARNESS_TIMEOUT_SECONDS = 5
MAX_PROCESS_OUTPUT_CHARS = 4000


def _read_bounded_tail(stream):
    """Drain a binary pipe while retaining only its final diagnostic characters."""
    decoder = codecs.getincrementaldecoder("utf-8")("replace")
    tail = ""
    while True:
        chunk = stream.read(4096)
        if not chunk:
            break
        decoded = decoder.decode(chunk)
        if decoded:
            tail = (tail + decoded)[-MAX_PROCESS_OUTPUT_CHARS:]
    final = decoder.decode(b"", final=True)
    if final:
        tail = (tail + final)[-MAX_PROCESS_OUTPUT_CHARS:]
    return tail


def _kill_process_tree(process):
    """Kill the isolated process group so descendants cannot keep pipes open."""
    pid = getattr(process, "pid", None)
    if os.name == "posix" and isinstance(pid, int):
        try:
            os.killpg(pid, signal.SIGKILL)
            return
        except ProcessLookupError:
            return
        except OSError:
            pass
    try:
        process.kill()
    except OSError:
        pass


def _process_group_has_members(process):
    """Return whether the isolated POSIX process group still contains members."""
    pid = getattr(process, "pid", None)
    if os.name != "posix" or not isinstance(pid, int) or pid <= 0:
        return False
    try:
        os.killpg(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # An uninspectable group is not proven empty; never accept success here.
        return True
    return True


def run_with_timeout(
    command,
    timeout_seconds: int,
    label: str,
    popen_factory=subprocess.Popen,
):
    """Bound POSIX process runtime and pipe-drain time, including inherited child pipes."""
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")

    if os.name != "posix" or not hasattr(os, "killpg") or not hasattr(signal, "SIGKILL"):
        raise RuntimeError(
            f"{label}: process-tree execution requires POSIX process-group containment"
        )

    popen_options = {
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "bufsize": 0,
    }
    if os.name == "posix":
        # Make the child a process-group leader so timeout cleanup includes
        # descendants that inherit stdout/stderr and otherwise hold readers open.
        popen_options["start_new_session"] = True
    process = popen_factory(command, **popen_options)
    captured = {"stdout": "", "stderr": ""}
    capture_errors = {}

    def drain(name, pipe):
        try:
            captured[name] = _read_bounded_tail(pipe)
        except Exception as exc:
            capture_errors[name] = exc
        finally:
            pipe.close()

    readers = (
        threading.Thread(target=drain, args=("stdout", process.stdout), daemon=True),
        threading.Thread(target=drain, args=("stderr", process.stderr), daemon=True),
    )
    for reader in readers:
        reader.start()

    deadline = time.monotonic() + timeout_seconds
    timeout_cause = None
    returncode = None
    try:
        returncode = process.wait(timeout=timeout_seconds)
    except subprocess.TimeoutExpired as exc:
        timeout_cause = exc

    # A parent may exit successfully while a grandchild still owns an inherited
    # pipe. Include reader completion in the same wall-clock timeout.
    for reader in readers:
        remaining = max(0.0, deadline - time.monotonic())
        reader.join(timeout=remaining)

    if timeout_cause is not None or any(reader.is_alive() for reader in readers):
        _kill_process_tree(process)
        try:
            returncode = process.wait(timeout=1.0)
        except subprocess.TimeoutExpired:
            try:
                process.kill()
            except OSError:
                pass
            try:
                returncode = process.wait(timeout=1.0)
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError(
                    f"{label}: process did not terminate after timeout cleanup"
                ) from exc

        for reader in readers:
            reader.join(timeout=1.0)
        if any(reader.is_alive() for reader in readers):
            raise RuntimeError(
                f"{label}: stdout/stderr readers remained blocked after process-tree termination"
            )

        details = []
        if captured["stdout"]:
            details.append("partial stdout:\n" + captured["stdout"])
        if captured["stderr"]:
            details.append("partial stderr:\n" + captured["stderr"])
        suffix = "\n".join(details) if details else "no partial output captured"
        cause = timeout_cause or subprocess.TimeoutExpired(command, timeout_seconds)
        raise AssertionError(
            f"{label}: timed out after {timeout_seconds}s\n{suffix}"
        ) from cause

    # The pipe readers can finish even when a descendant deliberately redirects
    # stdout/stderr. A successful parent exit is not enough: the isolated group
    # must be empty before a host-lab command is considered complete.
    if _process_group_has_members(process):
        _kill_process_tree(process)
        raise AssertionError(
            f"{label}: process exited successfully while descendants remained in its isolated process group"
        )

    if capture_errors:
        name, error = next(iter(capture_errors.items()))
        raise RuntimeError(f"{label}: failed to capture {name}: {error}") from error

    return subprocess.CompletedProcess(
        command,
        returncode,
        captured["stdout"],
        captured["stderr"],
    )


def compile_and_run(
    harness_source: str,
    expect_success: bool,
    label: str,
    popen_factory=subprocess.Popen,
):
    """Compile a generated C++ harness and run it under separate hard bounds."""
    with tempfile.TemporaryDirectory(prefix="phx-firmware-lab-") as temp:
        source = Path(temp) / "firmware_lab.cpp"
        binary = Path(temp) / "firmware_lab"
        source.write_text(harness_source, encoding="utf-8")
        compile_result = run_with_timeout(
            [
                "g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                str(source), "-o", str(binary),
            ],
            timeout_seconds=COMPILE_TIMEOUT_SECONDS,
            label=f"{label} compile",
            popen_factory=popen_factory,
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
            popen_factory=popen_factory,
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
    """Inject phase timeouts and prove successful/failed output remains bounded."""
    class InjectedTimeoutProcess:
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

    class InjectedTimeoutPopen:
        def __init__(self, timeout_on_call):
            self.timeout_on_call = timeout_on_call
            self.calls = 0

        def __call__(self, command, **kwargs):
            self.calls += 1
            return InjectedTimeoutProcess(
                command,
                should_timeout=self.calls == self.timeout_on_call,
            )

    for timeout_on_call, stage, expected_timeout in (
        (1, "compile", COMPILE_TIMEOUT_SECONDS),
        (2, "harness", HARNESS_TIMEOUT_SECONDS),
    ):
        runner = InjectedTimeoutPopen(timeout_on_call)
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

    payload_size = 256 * 1024
    output_script = (
        "import sys; "
        f"sys.stdout.write('O' * {payload_size}); sys.stdout.flush(); "
        f"sys.stderr.write('E' * {payload_size}); sys.stderr.flush()"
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

    timeout_script = (
        "import sys,time; "
        f"sys.stdout.write('S' * {payload_size}); sys.stdout.flush(); "
        f"sys.stderr.write('T' * {payload_size}); sys.stderr.flush(); "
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
