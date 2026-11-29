#!/usr/bin/env python3
"""Failure-injection tests for bounded poll-lab compiler and harness execution."""
import subprocess
import unittest
from unittest.mock import patch

from poll_preflight_inhibit_lab_runner import _run_with_timeout, compile_and_run


class PollRunnerTimeoutTests(unittest.TestCase):
    def test_compile_timeout_is_reported_with_partial_output(self):
        timeout = subprocess.TimeoutExpired(
            ["g++"], 30, output="partial compile output", stderr="compiler stalled"
        )
        with patch(
            "poll_preflight_inhibit_lab_runner.subprocess.run",
            side_effect=timeout,
        ) as run:
            with self.assertRaisesRegex(AssertionError, "timed out after 30s") as raised:
                compile_and_run("", "", True, "compile-timeout")
            self.assertIn("partial compile output", str(raised.exception))
            self.assertEqual(run.call_args.kwargs.get("timeout"), 30)

    def test_nonpositive_timeout_is_rejected_before_process_start(self):
        with patch("poll_preflight_inhibit_lab_runner.subprocess.run") as run:
            with self.assertRaisesRegex(ValueError, "timeout must be positive"):
                _run_with_timeout(["must-not-run"], 0, "invalid-timeout")
            run.assert_not_called()

    def test_harness_timeout_is_reported_after_successful_compile(self):
        compiled = subprocess.CompletedProcess(
            args=["g++"], returncode=0, stdout="", stderr=""
        )
        timeout = subprocess.TimeoutExpired(
            ["blocking_poll"], 5, output="partial harness output", stderr="harness stalled"
        )
        with patch(
            "poll_preflight_inhibit_lab_runner.subprocess.run",
            side_effect=[compiled, timeout],
        ) as run:
            with self.assertRaisesRegex(AssertionError, "timed out after 5s") as raised:
                compile_and_run("", "", True, "harness-timeout")
            self.assertIn("partial harness output", str(raised.exception))
            self.assertEqual(run.call_args_list[0].kwargs.get("timeout"), 30)
            self.assertEqual(run.call_args_list[1].kwargs.get("timeout"), 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
