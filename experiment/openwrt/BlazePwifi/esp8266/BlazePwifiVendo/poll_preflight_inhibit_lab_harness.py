"""Compatibility façade for the poll-intake host-lab runner."""
from poll_preflight_inhibit_lab_cpp import make_harness, make_blocking_poll_harness
from poll_preflight_inhibit_lab_runner import (
    _assert_expected_exit_code,
    compile_blocking_poll_and_run,
    compile_and_run,
)
