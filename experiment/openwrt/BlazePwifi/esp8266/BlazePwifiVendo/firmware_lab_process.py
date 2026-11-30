"""Bounded POSIX subprocess execution shared by source-extracted firmware host labs."""

import codecs
import os
import signal
import subprocess
import tempfile
import threading
import time
from pathlib import Path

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
