"""C++ host-harness construction and execution for the poll-intake contract."""
from pathlib import Path
import subprocess
import tempfile


def make_harness(apply_fn: str, deny_fn: str) -> str:
    return r"""
#include <string>
#include <iostream>

bool controllerEnabled = true;
bool coinEnabled = true;
bool relayEnabled = true;
bool ledEnabled = true;
bool insertMode = true;
bool fsReady = true;
bool pendingReady = false;
bool runRelayActiveHigh = true;
bool runLedActiveHigh = true;
int runRelayPin = 4;
int runLedPin = 5;
bool relayLevelHigh = false;
bool ledLevelHigh = false;
std::string activeTarget = "target-12345678";
int pendingPulses = 0;
std::string pendingNonce;
std::string pendingTarget;

void writeLogical(int pin, bool on, bool activeHigh) {
    const bool levelHigh = (on == activeHigh);
    if (pin == runRelayPin) relayLevelHigh = levelHigh;
    if (pin == runLedPin) ledLevelHigh = levelHigh;
}

""" + apply_fn + "\n" + deny_fn + r"""

int main() {
    for (int relayPolarity = 0; relayPolarity < 2; ++relayPolarity) {
        for (int ledPolarity = 0; ledPolarity < 2; ++ledPolarity) {
            controllerEnabled = true;
            coinEnabled = true;
            relayEnabled = true;
            ledEnabled = true;
            insertMode = true;
            fsReady = true;
            pendingReady = false;
            runRelayActiveHigh = (relayPolarity != 0);
            runLedActiveHigh = (ledPolarity != 0);
            pendingPulses = 3;
            pendingNonce = "pending-nonce";
            pendingTarget = "pending-target";

            applyOutputs();
            if (relayLevelHigh != runRelayActiveHigh ||
                ledLevelHigh != runLedActiveHigh) return 10;

            denyRemoteControl();
            if (controllerEnabled || coinEnabled || relayEnabled ||
                ledEnabled || insertMode || !activeTarget.empty()) return 11;

            // Hold both independent OFF levels through a simulated 3500 ms HTTP wait.
            if (relayLevelHigh == runRelayActiveHigh ||
                ledLevelHigh == runLedActiveHigh) return 12;
            if (pendingPulses != 3 || pendingNonce != "pending-nonce" ||
                pendingTarget != "pending-target") return 13;
        }
    }
    std::cout << "POLL_INTAKE_GPIO_POLARITY_PASS 4/4\n";
    return 0;
}
"""

def make_blocking_poll_harness(apply_fn: str, deny_fn: str, poll_block: str) -> str:
    """Execute the actual extracted poll block with a deterministic host HTTP wait."""
    return r"""
#include <iostream>
#include <string>
using String = std::string;
constexpr int HIGH = 1;
constexpr int LOW = 0;

bool controllerEnabled = true;
bool coinEnabled = true;
bool relayEnabled = true;
bool ledEnabled = true;
bool insertMode = true;
bool fsReady = true;
bool pendingReady = false;
bool runRelayActiveHigh = true;
bool runLedActiveHigh = true;
int runRelayPin = 4;
int runLedPin = 5;
int runCoinPin = 6;
bool relayLevelHigh = false;
bool ledLevelHigh = false;
std::string activeTarget = "target-12345678";
int pendingPulses = 3;
std::string pendingNonce = "pending-nonce";
std::string pendingTarget = "pending-target";

int wifiFailures = 0;
unsigned long nowMs = 2000;
unsigned long lastPoll = 0;
int pollCalls = 0;
bool invalidPollAction = false;
bool inPollWait = false;
bool coinLineActive = false;
int coinSamplesDuringWait = 0;
int coinSamplesAfterWait = 0;
int pulseSamples = 0;
int coinPulseTicks = 0;
int acceptedPulseTicks = 0;
bool unsafeRelayDuringWait = false;
bool unsafeAdmissionDuringWait = false;
bool pendingEvidenceChangedDuringWait = false;

void writeLogical(int pin, bool on, bool activeHigh) {
    const bool levelHigh = (on == activeHigh);
    if (pin == runRelayPin) relayLevelHigh = levelHigh;
    if (pin == runLedPin) ledLevelHigh = levelHigh;
}

unsigned long millis() { return nowMs; }

int digitalRead(int pin) {
    if (pin == runCoinPin) {
        if (inPollWait) ++coinSamplesDuringWait;
        else {
            ++coinSamplesAfterWait;
            if (coinLineActive) ++pulseSamples;
        }
    }
    return coinLineActive ? LOW : HIGH;
}

// RED fixture: this stub returns immediately, so the new 3500 ms assertion
// must fail until the modeled blocking wait and pulse injection are implemented.
String post(const String &action) {
    ++pollCalls;
    if (action != "poll") {
        invalidPollAction = true;
        return "";
    }

    const unsigned long waitStarted = nowMs;
    inPollWait = true;
    for (int elapsed = 0; elapsed < 3500; ++elapsed) {
        nowMs = waitStarted + static_cast<unsigned long>(elapsed + 1);
        coinLineActive = (elapsed >= 1600 && elapsed < 1680);
        if (coinLineActive) {
            ++coinPulseTicks;
            if (relayLevelHigh == runRelayActiveHigh || coinEnabled ||
                insertMode || controllerEnabled) {
                ++acceptedPulseTicks;
            }
        }
        if (relayLevelHigh == runRelayActiveHigh ||
            ledLevelHigh == runLedActiveHigh) {
            unsafeRelayDuringWait = true;
        }
        if (controllerEnabled || coinEnabled || relayEnabled ||
            ledEnabled || insertMode) {
            unsafeAdmissionDuringWait = true;
        }
        if (pendingPulses != 3 || pendingNonce != "pending-nonce" ||
            pendingTarget != "pending-target") {
            pendingEvidenceChangedDuringWait = true;
        }
    }
    coinLineActive = false;
    inPollWait = false;
    return "";
}
""" + apply_fn + chr(10) + deny_fn + r"""
int main() {
    for (int relayPolarity = 0; relayPolarity < 2; ++relayPolarity) {
        for (int ledPolarity = 0; ledPolarity < 2; ++ledPolarity) {
            controllerEnabled = true;
            coinEnabled = true;
            relayEnabled = true;
            ledEnabled = true;
            insertMode = true;
            fsReady = true;
            pendingReady = false;
            runRelayActiveHigh = (relayPolarity != 0);
            runLedActiveHigh = (ledPolarity != 0);
            activeTarget = "target-12345678";
            pendingPulses = 3;
            pendingNonce = "pending-nonce";
            pendingTarget = "pending-target";
            nowMs = 2000;
            lastPoll = 0;
            pollCalls = 0;
            invalidPollAction = false;
            inPollWait = false;
            coinLineActive = false;
            coinSamplesDuringWait = 0;
            coinSamplesAfterWait = 0;
            pulseSamples = 0;
            coinPulseTicks = 0;
            acceptedPulseTicks = 0;
            unsafeRelayDuringWait = false;
            unsafeAdmissionDuringWait = false;
            pendingEvidenceChangedDuringWait = false;

            applyOutputs();
            if (relayLevelHigh != runRelayActiveHigh ||
                ledLevelHigh != runLedActiveHigh) return 10;

            const unsigned long started = millis();
""" + poll_block + r"""
            if (pollCalls != 1 || invalidPollAction) return 13;
            if (millis() - started != 3500) {
                std::cerr << "BLOCKING_POLL_WAIT_RED elapsed_ms="
                          << (millis() - started) << " expected=3500" << std::endl;
                return 14;
            }
            if (lastPoll != millis()) return 15;
            if (coinPulseTicks != 80) return 16;
            if (coinSamplesDuringWait != 0) return 17;
            const int rawAfterWait = digitalRead(runCoinPin);
            if (rawAfterWait != HIGH || coinSamplesAfterWait != 1 ||
                pulseSamples != 0) return 18;
            if (acceptedPulseTicks != 0 || unsafeRelayDuringWait ||
                unsafeAdmissionDuringWait) return 19;
            if (pendingEvidenceChangedDuringWait || pendingPulses != 3 ||
                pendingNonce != "pending-nonce" ||
                pendingTarget != "pending-target") return 20;
            if (controllerEnabled || coinEnabled || relayEnabled ||
                ledEnabled || insertMode || !activeTarget.empty()) return 21;
            if (relayLevelHigh == runRelayActiveHigh ||
                ledLevelHigh == runLedActiveHigh) return 22;
        }
    }
    std::cout << "BLOCKING_POLL_WAIT_PASS 3500ms pulse_ticks=80 samples_during_wait=0 accepted=0 polarity_combinations=4" << std::endl;
    return 0;
}
"""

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
