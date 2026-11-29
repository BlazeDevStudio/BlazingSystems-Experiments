"""Host C++ harness and compiler runner for remote-config deny tests."""
from pathlib import Path
import subprocess
import tempfile


def harness(write_fn: str, outputs_fn: str, deny_fn: str, apply_fn: str) -> str:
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
int runRelayPin = 26;
int runLedPin = 2;
int relayLevel = -1;
int ledLevel = -1;
std::string activeTarget = "target-00112233";

void digitalWrite(int pin, int level) {
    if (pin == runRelayPin) relayLevel = level;
    if (pin == runLedPin) ledLevel = level;
}

""" + write_fn + "\n" + outputs_fn + "\n" + deny_fn + "\n" + apply_fn + r"""

int main() {
    const String responses[] = {
        "",
        "{\"enabled\":1,\"coin_enabled\":1,\"relay_enabled\":1,\"led_enabled\":1}",
        "{\"config_revision\":99,\"coin_pin\":0,\"relay_pin\":0,\"led_pin\":0}"
    };
    for (int polarity = 0; polarity < 2; ++polarity) {
        for (const auto &response : responses) {
            controllerEnabled = true;
            coinEnabled = true;
            relayEnabled = true;
            ledEnabled = true;
            insertMode = true;
            fsReady = true;
            pendingReady = false;
            activeTarget = "target-00112233";
            runRelayActiveHigh = (polarity != 0);
            runLedActiveHigh = (polarity != 0);
            relayLevel = -1;
            ledLevel = -1;

            applyRemoteConfig(response);

            if (controllerEnabled || coinEnabled || relayEnabled ||
                ledEnabled || insertMode || !activeTarget.empty()) return 10;
            if (relayLevel != (runRelayActiveHigh ? LOW : HIGH)) return 11;
            if (ledLevel != (runLedActiveHigh ? LOW : HIGH)) return 12;
            if (!fsReady || pendingReady) return 13;
        }
    }
    std::cout << "REMOTE_CONFIG_DENY_PASS 6/6 payload-polarity cases\n";
    return 0;
}
"""


def compile_and_run(source: str, expect_success: bool, label: str) -> None:
    with tempfile.TemporaryDirectory(prefix="phx-remote-config-deny-") as temp:
        cpp = Path(temp) / "remote_config.cpp"
        binary = Path(temp) / "remote_config"
        cpp.write_text(source, encoding="utf-8")
        compiled = subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
             str(cpp), "-o", str(binary)],
            text=True, capture_output=True,
        )
        if compiled.returncode:
            raise AssertionError(
                f"{label}: C++ compile failed:\n{compiled.stdout}\n{compiled.stderr}"
            )
        result = subprocess.run([str(binary)], text=True, capture_output=True)
        if expect_success and result.returncode:
            raise AssertionError(
                f"{label}: safe-state test failed ({result.returncode}): "
                f"{result.stdout}{result.stderr}"
            )
        if not expect_success and result.returncode == 0:
            raise AssertionError(f"{label}: fail-open mutation escaped")
