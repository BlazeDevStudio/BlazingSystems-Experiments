#!/usr/bin/env python3
"""Source-extracted regression for fail-closed coin-intake inhibition before blocking poll.

This is a host simulation. It compiles the actual writeLogical(), applyOutputs(), and
denyRemoteControl() bodies from both sketches against a tiny digitalWrite boundary,
checks both relay polarities, and rejects unsafe source-order/state mutations.
It does not claim electrical or physical hardware acceptance.
"""
from pathlib import Path
import re
import subprocess
import tempfile

from firmware_source_extract import extract_braced, extract_function, has_empty_string_assignment, mask_non_code


BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def _poll_call_matches(source: str):
    # Match the literal argument in source, but accept it only when the call
    # identifier itself is code rather than a comment/string decoy.
    pattern = re.compile(r'\bpost\s*\(\s*"poll"\s*\)')
    masked = mask_non_code(source)
    return [
        match for match in pattern.finditer(source)
        if masked[match.start():match.start() + 4] == "post"
    ]


def _preprocessor_conditional_spans(source: str):
    """Return source ranges enclosed by #if/#ifdef/#ifndef through matching #endif."""
    masked = mask_non_code(source)
    stack = []
    spans = []
    directive = re.compile(r"(?m)^[ \t]*#[ \t]*(if|ifdef|ifndef|endif)\b")
    for match in directive.finditer(masked):
        kind = match.group(1)
        if kind in ("if", "ifdef", "ifndef"):
            stack.append(match.start())
        elif stack:
            spans.append((stack.pop(), match.end()))
    spans.extend((start, len(masked)) for start in stack)
    return spans


def assert_deny_calls_unconditional(source: str, signature: str):
    """Reject deny callsites hidden inside any preprocessor conditional."""
    function = extract_function(source, signature)
    function_offset = source.find(function)
    if function_offset < 0:
        raise AssertionError(f"cannot locate extracted function: {signature}")
    masked_function = mask_non_code(function)
    calls = list(re.finditer(r"\bdenyRemoteControl\s*\(\s*\)\s*;", masked_function))
    if not calls:
        raise AssertionError(f"{signature} is missing denyRemoteControl call")
    conditional_spans = _preprocessor_conditional_spans(source)
    for call in calls:
        absolute = function_offset + call.start()
        if any(start <= absolute < end for start, end in conditional_spans):
            raise AssertionError(
                "denyRemoteControl callsite must not be preprocessor-conditional"
            )


def poll_guard_locations(source: str):
    # A function-like preprocessor macro can preserve every visible callsite
    # while replacing the deny operation with a no-op before C++ compilation.
    # Reject both definitions and undefinitions, including continued directives.
    masked_source = mask_non_code(source)
    logical_preprocessor = re.sub(r"\\\r?\n", "", masked_source)
    if re.search(
        r"(?m)^[ \t]*#[ \t]*(?:define|undef)[ \t]+denyRemoteControl\b",
        logical_preprocessor,
    ):
        raise AssertionError(
            "denyRemoteControl must not be macro-defined or undefined"
        )
    loop = extract_function(source, "void loop()")
    assert_deny_calls_unconditional(source, "void loop()")
    masked_loop = mask_non_code(loop)
    condition = re.search(
        r"if\s*\(\s*WiFi\.status\(\)\s*==\s*WL_CONNECTED\s*&&\s*"
        r"millis\(\)\s*-\s*lastPoll\s*>\s*1500\s*\)",
        masked_loop,
    )
    if not condition:
        raise AssertionError("missing bounded synchronous poll condition")
    brace = masked_loop.find("{", condition.end())
    poll_block = extract_braced(loop, brace)
    masked_poll_block = mask_non_code(poll_block)
    loop_poll_matches = _poll_call_matches(loop)
    poll_matches = _poll_call_matches(poll_block)
    if len(loop_poll_matches) != len(poll_matches):
        raise AssertionError("synchronous poll request exists outside the bounded guarded block")
    if not poll_matches:
        raise AssertionError("missing synchronous poll request")

    # Until CORE publishes an authenticated poll/configuration contract, the
    # response must be explicitly discarded and no remote config may be applied
    # anywhere in this loop. This closes a transient relay-enable window between
    # the pre-poll and post-poll deny calls.
    for match in poll_matches:
        prefix = masked_poll_block[max(0, match.start() - 32):match.start()]
        suffix = masked_poll_block[match.end():]
        if not re.search(r"\(\s*void\s*\)\s*$", prefix):
            raise AssertionError("poll response must be explicitly discarded until authenticated contract approval")
        if not re.match(r"\s*;", suffix):
            raise AssertionError("poll response must not be consumed before post-poll deny")
    if re.search(r"\bapplyRemoteConfig\s*\(", masked_loop):
        raise AssertionError("remote configuration must remain unapplied until authenticated contract approval")

    first_pre_guard = -1
    last_post_guard = -1
    for index, match in enumerate(poll_matches):
        previous_end = 0 if index == 0 else poll_matches[index - 1].end()
        next_start = (
            poll_matches[index + 1].start()
            if index + 1 < len(poll_matches)
            else len(poll_block)
        )
        pre_guard = masked_poll_block.rfind(
            "denyRemoteControl();", previous_end, match.start()
        )
        if pre_guard < 0:
            raise AssertionError(
                f"coin intake is not denied before blocking poll request {index + 1}"
            )
        post_guard = masked_poll_block.find(
            "denyRemoteControl();", match.end(), next_start
        )
        if post_guard < 0:
            raise AssertionError(
                f"post-poll deny guard is missing for request {index + 1}"
            )
        if index == 0:
            first_pre_guard = pre_guard
        last_post_guard = post_guard

    global_last_poll = brace + poll_matches[-1].start()
    sample = masked_loop.find("digitalRead(runCoinPin)")
    if sample < 0 or sample <= global_last_poll:
        raise AssertionError(
            "coin input sampling moved before/inside the blocking poll sequence"
        )
    return loop, first_pre_guard, poll_matches[0].start(), last_post_guard

def make_harness(write_fn: str, apply_fn: str, deny_fn: str, pending_guard: str) -> str:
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
int pendingPulses = 1;
int WL_CONNECTED = 3;
int wifiStatus = WL_CONNECTED;
struct WifiStub { int status() const { return wifiStatus; } } WiFi;
unsigned long lastSend = 0;
unsigned long millis() { return 1000; }
int pendingPostCalls = 0;
bool runRelayActiveHigh = true;
bool runLedActiveHigh = true;
int runRelayPin = 4;
int runLedPin = 5;
bool relayLevelHigh = false;
bool ledLevelHigh = false;
std::string activeTarget = "target-12345678";

constexpr int HIGH = 1;
constexpr int LOW = 0;

void digitalWrite(int pin, int level) {
    const bool levelHigh = (level == HIGH);
    if (pin == runRelayPin) relayLevelHigh = levelHigh;
    if (pin == runLedPin) ledLevelHigh = levelHigh;
}

""" + write_fn + "\n" + apply_fn + "\n" + deny_fn + "\nvoid attemptPendingPost(){ if(" + pending_guard + ") ++pendingPostCalls; }\n" + r"""

int main() {
    for (int polarity = 0; polarity < 2; ++polarity) {
        controllerEnabled = true;
        coinEnabled = true;
        relayEnabled = true;
        ledEnabled = true;
        insertMode = true;
        fsReady = true;
        pendingReady = false;
        runRelayActiveHigh = (polarity != 0);
        runLedActiveHigh = (polarity != 0);

        applyOutputs();
        if (relayLevelHigh != runRelayActiveHigh) return 10;
        if (ledLevelHigh != runLedActiveHigh) return 22;

        denyRemoteControl();
        if (controllerEnabled || coinEnabled || relayEnabled ||
            ledEnabled || insertMode || !activeTarget.empty()) return 11;

        // Hold the state through a simulated 3500 ms synchronous HTTP wait.
        if (relayLevelHigh == runRelayActiveHigh ||
            ledLevelHigh == runLedActiveHigh) return 12;

        // Simulate 80 samples during the 3.5-second synchronous wait.
        // The acceptor relay is already de-energized, so no pulse is admitted.
        int acceptedDuringWait = 0;
        for (int tick = 0; tick < 80; ++tick) {
            const bool pulse = (tick >= 36 && tick < 38);
            const bool relayEnergized = (relayLevelHigh == runRelayActiveHigh);
            if (pulse && relayEnergized) ++acceptedDuringWait;
        }
        if (acceptedDuringWait != 0) return 13;

        // The exact firmware pending-send predicate must fail closed when any
        // controller authorization component is absent.
        pendingPulses = 1;
        pendingReady = true;
        lastSend = 0;
        wifiStatus = WL_CONNECTED;
        controllerEnabled = false; coinEnabled = true; insertMode = true;
        pendingPostCalls = 0; attemptPendingPost();
        if (pendingPostCalls != 0) return 14;
        controllerEnabled = true; coinEnabled = false; insertMode = true;
        pendingPostCalls = 0; attemptPendingPost();
        if (pendingPostCalls != 0) return 15;
        controllerEnabled = true; coinEnabled = true; insertMode = false;
        pendingPostCalls = 0; attemptPendingPost();
        if (pendingPostCalls != 0) return 16;
        controllerEnabled = true; coinEnabled = true; insertMode = true;
        pendingReady = false; pendingPostCalls = 0; attemptPendingPost();
        if (pendingPostCalls != 0) return 17;
        pendingReady = true; wifiStatus = 0; pendingPostCalls = 0; attemptPendingPost();
        if (pendingPostCalls != 0) return 18;
        wifiStatus = WL_CONNECTED; pendingPostCalls = 0; attemptPendingPost();
        if (pendingPostCalls != 1) return 19;

        // A full deny must preserve the pending evidence but prevent dispatch.
        pendingPostCalls = 0;
        denyRemoteControl();
        if (pendingPulses != 1 || !pendingReady) return 20;
        attemptPendingPost();
        if (pendingPostCalls != 0) return 21;
        std::cout << "PENDING_SEND_DENY_GUARD_PASS\n";
        std::cout << "SIMULATED_WAIT_TICKS=80 COIN_ACCEPTED=0\n";
    }
    std::cout << "POLL_INTAKE_GPIO_POLARITY_PASS 2/2\n";
    return 0;
}
"""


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
    with tempfile.TemporaryDirectory(prefix="phx-poll-inhibit-") as temp:
        source = Path(temp) / "poll_inhibit.cpp"
        binary = Path(temp) / "poll_inhibit"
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
                f"{label}: C++ harness compile failed:\n{compile_result.stdout}\n{compile_result.stderr}"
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
        print(f"POLL_LAB_{stage.upper()}_TIMEOUT_FAILURE_INJECTION_REJECTED")

    def unexpected_runner(*args, **kwargs):
        raise AssertionError("nonpositive timeout reached subprocess runner")

    try:
        run_with_timeout(["unused"], 0, "invalid timeout", runner=unexpected_runner)
    except ValueError:
        pass
    else:
        raise AssertionError("nonpositive subprocess timeout was not rejected")
    print("POLL_LAB_NONPOSITIVE_TIMEOUT_REJECTED")

def remove_first_code_token(source: str, token: str) -> str:
    masked = mask_non_code(source)
    start = masked.find(token)
    if start < 0:
        raise AssertionError(f"missing code token for mutation: {token}")
    return source[:start] + source[start + len(token):]


def verify_deny_macro_override_mutations(name: str, source: str):
    expected = "denyRemoteControl must not be macro-defined or undefined"
    mutations = (
        ("function-like", "#define denyRemoteControl() ((void)0)\n"),
        ("continued", "#define denyRemoteControl() \\\n    ((void)0)\n"),
        ("undef", "#undef denyRemoteControl\n"),
    )
    for label, directive in mutations:
        mutated = source.replace("void loop()", directive + "void loop()", 1)
        if mutated == source:
            raise AssertionError(f"{name}: deny macro mutation anchor missing")
        try:
            poll_guard_locations(mutated)
        except AssertionError as exc:
            if expected not in str(exc):
                raise AssertionError(
                    f"{name}: {label} deny macro mutation failed for an unexpected reason: {exc}"
                ) from exc
        else:
            raise AssertionError(
                f"{name}: {label} deny macro mutation was not rejected"
            )
        print(f"DENY_PREPROCESSOR_{label.upper()}_MUTATION_REJECTED {name}")


def verify_deny_preprocessor_conditional_mutations(name: str, source: str):
    loop = extract_function(source, "void loop()")
    masked_loop = mask_non_code(loop)
    call = re.search(r"\bdenyRemoteControl\s*\(\s*\)\s*;", masked_loop)
    if not call:
        raise AssertionError(f"{name}: cannot locate poll-loop deny call for conditional mutation")
    token = loop[call.start():call.end()]
    mutations = (
        ("if-zero", f"#if 0\n{token}\n#endif"),
        ("ifdef", f"#ifdef PHX_TEST_DISABLE_DENY\n{token}\n#endif"),
        ("continued-if", "#if " + "\\" + "\n  0\n" + token + "\n#endif"),
    )
    for label, wrapped in mutations:
        mutated_loop = loop[:call.start()] + wrapped + loop[call.end():]
        mutated_source = source.replace(loop, mutated_loop, 1)
        if mutated_source == source:
            raise AssertionError(f"{name}: {label} conditional mutation anchor missing")
        try:
            poll_guard_locations(mutated_source)
        except AssertionError as exc:
            if "preprocessor-conditional" not in str(exc):
                raise AssertionError(
                    f"{name}: {label} conditional mutation failed for an unexpected reason: {exc}"
                ) from exc
        else:
            raise AssertionError(
                f"{name}: {label} conditional deny mutation was not rejected"
            )
        print(f"DENY_PREPROCESSOR_{label.upper()}_MUTATION_REJECTED {name}")

    # A #if-looking string/comment is not a directive and must not cause a false positive.
    decoy = '    const char *phxPreprocessorDecoy = "#if 0"; // #ifdef PHX_TEST_DISABLE_DENY\n'
    decoy_loop = loop[:call.start()] + decoy + loop[call.start():]
    decoy_source = source.replace(loop, decoy_loop, 1)
    poll_guard_locations(decoy_source)
    print(f"DENY_PREPROCESSOR_DECOYS_IGNORED {name}")


def verify_board(name: str, path: Path):
    source = path.read_text(encoding="utf-8")
    verify_deny_macro_override_mutations(name, source)
    verify_deny_preprocessor_conditional_mutations(name, source)
    loop, pre_guard, poll_at, post_guard = poll_guard_locations(source)
    if not (pre_guard < poll_at < post_guard):
        raise AssertionError(f"{name}: invalid poll guard order")

    write_fn = extract_function(source, "void writeLogical(")
    apply_fn = extract_function(source, "void applyOutputs()")
    deny_fn = extract_function(source, "void denyRemoteControl()")
    write_code = mask_non_code(write_fn)
    deny_code = mask_non_code(deny_fn)
    apply_code = mask_non_code(apply_fn)
    if len(re.findall(r"\bdigitalWrite\s*\(", write_code)) != 1:
        raise AssertionError(f"{name}: writeLogical must own exactly one digitalWrite call")
    required = (
        "controllerEnabled=false;",
        "coinEnabled=false;",
        "relayEnabled=false;",
        "insertMode=false;",
        "applyOutputs();",
    )
    for token in required:
        if token not in deny_code:
            raise AssertionError(f"{name}: denyRemoteControl missing {token!r}")
    if not has_empty_string_assignment(deny_fn, "activeTarget"):
        raise AssertionError(f"{name}: denyRemoteControl does not clear active target")
    assert_deny_preserves_pending(deny_fn)
    pending_guard = assert_pending_submission_guard(source)
    pending_mutations = (
        (r"\bcontrollerEnabled\s*&&\s*", "controllerEnabled"),
        (r"\bcoinEnabled\s*&&\s*", "coinEnabled"),
        (r"\binsertMode\s*&&\s*", "insertMode"),
        (r"\bpendingPulses\s*&&\s*", "pendingPulses"),
        (r"\bpendingReady\s*&&\s*", "pendingReady"),
        (r"\bWiFi\.status\(\)\s*==\s*WL_CONNECTED\s*&&\s*", "WiFi status"),
    )
    for pattern, label in pending_mutations:
        mutated_guard, count = re.subn(pattern, "", pending_guard, count=1)
        if count != 1:
            raise AssertionError(f"{name}: cannot create {label} pending-send mutation")
        mutated_loop = loop.replace(pending_guard, mutated_guard, 1)
        mutated_source = source.replace(loop, mutated_loop, 1)
        expect_rejected(
            lambda mutated_source=mutated_source: assert_pending_submission_guard(mutated_source),
            f"{name} missing {label} pending-send guard",
        )
    mutated_pending_deny = deny_fn.replace("applyOutputs();", "pendingPulses=0; applyOutputs();", 1)
    expect_rejected(lambda: assert_deny_preserves_pending(mutated_pending_deny),
                    f"{name} pending journal mutation")
    if "bool accepting=controllerEnabled && coinEnabled && insertMode && fsReady && !pendingReady;" not in apply_code:
        raise AssertionError(f"{name}: relay acceptance predicate changed unexpectedly")
    if "if(relayEnabled)" not in apply_code or "writeLogical(runRelayPin,false,runRelayActiveHigh)" not in apply_code:
        raise AssertionError(f"{name}: relay-off GPIO branch is not explicit")

    safe = make_harness(write_fn, apply_fn, deny_fn, pending_guard)
    compile_and_run(safe, True, f"{name} safe pre-poll state")

    # Reproduce the actual preprocessor bypass: the function body remains
    # intact, but a macro defined before loop() turns its callsite into a no-op.
    macro_mutated_harness = safe.replace(
        "int main() {",
        "#define denyRemoteControl() ((void)0)\nint main() {",
        1,
    )
    if macro_mutated_harness == safe:
        raise AssertionError(f"{name}: macro-neutralized harness anchor missing")
    compile_and_run(
        macro_mutated_harness,
        False,
        f"{name} macro-neutralized deny callsite",
    )
    print(f"DENY_MACRO_NEUTRALIZED_HARNESS_REJECTED {name}")
    conditional_mutated_harness = safe.replace(
        "        denyRemoteControl();",
        "#if 0\n        denyRemoteControl();\n#endif",
        1,
    )
    if conditional_mutated_harness == safe:
        raise AssertionError(f"{name}: conditional-disabled harness anchor missing")
    compile_and_run(
        conditional_mutated_harness,
        False,
        f"{name} preprocessor-disabled deny callsite",
    )
    print(f"DENY_PREPROCESSOR_DISABLED_HARNESS_REJECTED {name}")
    mutated_write = write_fn.replace("(on==activeHigh)", "(on!=activeHigh)", 1)
    if mutated_write == write_fn:
        raise AssertionError(f"{name}: cannot create GPIO writer polarity mutation")
    mutated_writer = make_harness(mutated_write, apply_fn, deny_fn, pending_guard)
    compile_and_run(mutated_writer, False, f"{name} inverted GPIO writer polarity mutation")
    print(f"GPIO_WRITER_SOURCE_BODY_PASS {name}")
    print(f"GPIO_WRITER_POLARITY_MUTATION_REJECTED {name}")

    # Failure injection: remove all four actuation-deny assignments. The
    # source-extracted GPIO model must detect that the relay stays energized.
    mutated_deny = deny_fn
    for token in ("controllerEnabled=false;", "coinEnabled=false;",
                  "relayEnabled=false;", "insertMode=false;"):
        mutated_deny = remove_first_code_token(mutated_deny, token)
    mutated_deny_harness = make_harness(write_fn, apply_fn, mutated_deny, pending_guard)
    compile_and_run(mutated_deny_harness, False, f"{name} deny-state mutation")

    # Failure injection: remove the pre-poll guard while retaining the
    # post-poll guard. The source-order assertion must reject this regression.
    mutated_loop = loop
    loop_start = mutated_loop.find("void loop()")
    pre_guard_global = loop_start + mask_non_code(mutated_loop[loop_start:]).find("denyRemoteControl();")
    if pre_guard_global < loop_start:
        raise AssertionError(f"{name}: pre-poll guard not found for mutation")
    mutated_loop = mutated_loop[:pre_guard_global] + mutated_loop[pre_guard_global + len("denyRemoteControl();"):]
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: missing pre-poll guard mutation was not rejected")

    # Failure injection: removing the post-poll deny must also be rejected.
    masked_loop = mask_non_code(loop)
    poll_match = _poll_call_matches(loop)[0]
    post_guard = masked_loop.find("denyRemoteControl();", poll_match.end())
    if post_guard < 0:
        raise AssertionError(f"{name}: post-poll guard not found for mutation")
    mutated_loop = loop[:post_guard] + loop[post_guard + len("denyRemoteControl();"):]
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: missing post-poll guard mutation was not rejected")

    # Failure injection: a poll request outside the bounded guarded block
    # must be rejected, not hidden by the first guarded site.
    poll_matches = _poll_call_matches(loop)
    poll_at = poll_matches[0].start() if poll_matches else -1
    sample_at = mask_non_code(loop).find("digitalRead(runCoinPin)", poll_at)
    if poll_at < 0 or sample_at < 0:
        raise AssertionError(f"{name}: cannot place unguarded second-poll mutation")
    mutated_loop = loop[:sample_at] + '    post("poll");\n    ' + loop[sample_at:]
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: unguarded second-poll mutation was not rejected")

    print(f"POLL_INTAKE_GUARD_PASS {name}")
    print(f"POLL_INTAKE_DENY_MUTATION_REJECTED {name}")
    print(f"POLL_PREPOLL_ORDER_MUTATION_REJECTED {name}")
    print(f"PENDING_SEND_GUARD_MUTATIONS_REJECTED {name} 6/6")


def verify_source_extractor_decoy_regressions():
    # A source guard must select real definitions, not comments or literals.
    cases = {
        "block-comment decoy": (
            "/* void loop() { fake_poll(); } */\\n"
            "void loop() { actual_poll(); }\\n"
        ),
        "string-literal decoy": (
            'const char *note = "void loop() { quoted_decoy(); }";\\n'
            "void loop() { actual_poll(); }\\n"
        ),
        "raw-string brace": (
            'void loop() { const char *payload = R"tag( } " // /* { )tag"; '
            "actual_poll(); }\\n"
        ),
    }
    for label, source in cases.items():
        try:
            extracted = extract_function(source, "void loop()")
        except AssertionError as exc:
            raise AssertionError(f"{label}: source extractor failed: {exc}") from exc
        if "actual_poll();" not in extracted:
            raise AssertionError(
                f"{label}: source extractor selected a non-code decoy or truncated the function"
            )


    poll_source = r'''
void loop() {
    // post("poll"); denyRemoteControl();
    const char *note = "post(\"poll\");";
    if (WiFi.status() == WL_CONNECTED && millis() - lastPoll > 1500) {
        denyRemoteControl();
        (void)post("poll");
        denyRemoteControl();
    }
    digitalRead(runCoinPin);
}
'''
    poll_guard_locations(poll_source)
    # Failure injection: both response consumption and independent remote-config
    # application must be rejected until the authenticated contract is approved.
    unsafe_poll_source = poll_source.replace(
        '        (void)post("poll");',
        '        String response = post("poll");\n        applyRemoteConfig(response);',
    )
    try:
        poll_guard_locations(unsafe_poll_source)
    except AssertionError:
        pass
    else:
        raise AssertionError("poll-response consumption mutation was not rejected")
    unsafe_config_source = poll_source.replace(
        '        (void)post("poll");',
        '        (void)post("poll");\n        applyRemoteConfig(staleResponse);',
    )
    try:
        poll_guard_locations(unsafe_config_source)
    except AssertionError:
        pass
    else:
        raise AssertionError("remote-config application mutation was not rejected")
    print("POLL_RESPONSE_USE_MUTATION_REJECTED")
    print("POLL_REMOTE_CONFIG_MUTATION_REJECTED")
    if not has_empty_string_assignment('void f() { activeTarget = ""; }', "activeTarget"):
        raise AssertionError("empty-target assignment was not recognized")
    if has_empty_string_assignment('void f() { /* activeTarget = ""; */ }', "activeTarget"):
        raise AssertionError("comment-only empty-target decoy was accepted")


def assert_deny_preserves_pending(deny_fn: str):
    code = mask_non_code(deny_fn)
    if re.search(r"\b(pendingPulses|pendingReady|pendingNonce|pendingTarget|pendingSequenceState)\s*=", code):
        raise AssertionError("denyRemoteControl must preserve pending journal state")
    if re.search(r"\b(clearPending|persistPendingSequence|savePending)\s*\(", code):
        raise AssertionError("denyRemoteControl must not dispose or rewrite pending evidence")


def assert_pending_submission_guard(source: str) -> str:
    """Return the actual enclosing condition for the sole pending coin POST."""
    source_masked = mask_non_code(source)
    source_calls = [
        match for match in re.finditer(r'\bpost\s*\(\s*"coin"\s*,', source)
        if source_masked[match.start():match.start() + 4] == "post"
    ]
    if len(source_calls) != 1:
        raise AssertionError(f"expected one pending coin POST callsite, found {len(source_calls)}")

    loop = extract_function(source, "void loop()")
    masked_loop = mask_non_code(loop)
    loop_calls = [
        match for match in re.finditer(r'\bpost\s*\(\s*"coin"\s*,', loop)
        if masked_loop[match.start():match.start() + 4] == "post"
    ]
    if len(loop_calls) != 1:
        raise AssertionError("pending coin POST must be inside loop exactly once")
    call_at = loop_calls[0].start()
    enclosing = []

    for candidate in re.finditer(r"\bif\s*\(", masked_loop):
        open_paren = masked_loop.find("(", candidate.start())
        depth = 0
        close_paren = -1
        for position in range(open_paren, len(masked_loop)):
            if masked_loop[position] == "(":
                depth += 1
            elif masked_loop[position] == ")":
                depth -= 1
                if depth == 0:
                    close_paren = position
                    break
        if close_paren < 0:
            continue
        brace = close_paren + 1
        while brace < len(masked_loop) and masked_loop[brace].isspace():
            brace += 1
        if brace >= len(masked_loop) or masked_loop[brace] != "{":
            continue
        block = extract_braced(loop, brace)
        if brace <= call_at < brace + len(block):
            enclosing.append((len(block), loop[open_paren + 1:close_paren]))

    if not enclosing:
        raise AssertionError("pending coin POST is not inside a guarded if block")
    condition = min(enclosing, key=lambda item: item[0])[1]
    code = mask_non_code(condition)
    required = (
        (r"\bcontrollerEnabled\s*&&\s*coinEnabled\s*&&\s*insertMode\b", "controller/coin/insert authorization"),
        (r"\bpendingPulses\s*&&\s*pendingReady\b", "durable pending state"),
        (r"\bWiFi\.status\(\)\s*==\s*WL_CONNECTED\b", "connected transport"),
        (r"\blastSend\s*==\s*0\b", "initial retry"),
        (r"\bmillis\(\)\s*-\s*lastSend\s*>\s*900\b", "bounded retry interval"),
    )
    for pattern, label in required:
        if not re.search(pattern, code):
            raise AssertionError(f"pending coin POST lacks {label} guard")
    return condition


def assert_startup_guard(source: str):
    setup = extract_function(source, "void setup()")
    assert_deny_calls_unconditional(source, "void setup()")
    code = mask_non_code(setup)
    required = re.compile(
        r"configureRuntimePins\s*\([^;]*\)\s*;\s*"
        r"denyRemoteControl\s*\(\s*\)\s*;\s*"
        r"setupPortal\s*\(\s*\)\s*;\s*"
        r"connectSta\s*\(\s*\)\s*;"
    )
    if not required.search(code):
        raise AssertionError("setup must configure pins, deny outputs, then start portal/network")


def assert_register_discard(source: str):
    connect = extract_function(source, "void connectSta()")
    masked = mask_non_code(connect)
    match = re.search(r"\(\s*void\s*\)\s*post\s*\(", masked)
    if not match or not re.match(r'\(\s*void\s*\)\s*post\s*\(\s*"register"\s*\)\s*;', connect[match.start():]):
        raise AssertionError("register response must be explicitly discarded")
    if re.search(r"\bapplyRemoteConfig\s*\(", masked):
        raise AssertionError("register response must not be applied as remote configuration")
    deny = masked.find("denyRemoteControl();", match.end())
    if deny < 0:
        raise AssertionError("register discovery must leave controller denied")


def assert_remote_config_deny(source: str):
    apply = extract_function(source, "void applyRemoteConfig(")
    masked = mask_non_code(apply)
    if not re.search(r"\(\s*void\s*\)\s*response\s*;", masked):
        raise AssertionError("remote configuration response must be discarded")
    if not re.search(r"\bdenyRemoteControl\s*\(\s*\)\s*;", masked):
        raise AssertionError("remote configuration compatibility stub must deny")
    if re.search(r"\bjson(?:String|True|Int)\s*\(", masked):
        raise AssertionError("unauthenticated remote configuration parser remains active")
    if re.search(r"\b(controllerEnabled|coinEnabled|relayEnabled|ledEnabled)\s*=\s*(?:true|1)\b", masked):
        raise AssertionError("remote configuration stub can re-enable actuation")


def expect_rejected(check, label: str):
    try:
        check()
    except AssertionError:
        return
    raise AssertionError(f"{label}: unsafe mutation was not rejected")


def verify_startup_and_registration_mutations(name: str, source: str):
    assert_startup_guard(source)
    assert_register_discard(source)
    assert_remote_config_deny(source)

    setup = extract_function(source, "void setup()")
    expect_rejected(
        lambda: assert_startup_guard(source.replace(setup, setup.replace("denyRemoteControl();", "", 1), 1)),
        f"{name} missing startup deny",
    )
    expect_rejected(
        lambda: assert_startup_guard(source.replace(
            setup, setup.replace("denyRemoteControl();", "if(WiFi.status()==WL_CONNECTED) denyRemoteControl();", 1), 1
        )),
        f"{name} conditional startup deny",
    )
    expect_rejected(
        lambda: assert_startup_guard(source.replace(
            setup,
            setup.replace("denyRemoteControl();", "", 1).replace("connectSta();", "connectSta(); denyRemoteControl();", 1),
            1
        )),
        f"{name} late startup deny",
    )
    disabled_setup = setup.replace(
        "denyRemoteControl();",
        "#if 0\n  denyRemoteControl();\n#endif",
        1,
    )
    expect_rejected(
        lambda: assert_startup_guard(source.replace(setup, disabled_setup, 1)),
        f"{name} preprocessor-disabled startup deny",
    )

    connect = extract_function(source, "void connectSta()")
    expect_rejected(
        lambda: assert_register_discard(source.replace(
            connect, connect.replace('(void)post("register");', 'String response=post("register"); applyRemoteConfig(response);', 1), 1
        )),
        f"{name} consumed register response",
    )

    apply = extract_function(source, "void applyRemoteConfig(")
    expect_rejected(
        lambda: assert_remote_config_deny(source.replace(apply, apply.replace("denyRemoteControl();", "", 1), 1)),
        f"{name} missing remote-config deny",
    )
    expect_rejected(
        lambda: assert_remote_config_deny(source.replace(apply, apply.replace("(void)response;", "(void)response; controllerEnabled=true;", 1), 1)),
        f"{name} remote-config actuation enable",
    )
    print(f"STARTUP_DENY_AND_REGISTER_DISCARD_PASS {name}")
    print(f"STARTUP_AND_CONFIG_MUTATIONS_REJECTED {name} 7/7")



def verify_gpio_writer_handover():
    marker = "PHX-HARDWARE UTC14 GPIO WRITER SOURCE-BODY REGRESSION"
    required = (
        BLAZEPWIFI / "PROJECT_HANDOVER.md",
        BLAZEPWIFI / "docs/handover/CURRENT_STATE.md",
        BLAZEPWIFI / "docs/handover/CHANGE_LEDGER.md",
        BLAZEPWIFI / "docs/handover/2026-11-29-hw-poll-harness-real-gpio-writer-utc14.md",
    )
    for path in required:
        content = path.read_text(encoding="utf-8")
        if marker not in content:
            raise AssertionError(f"missing GPIO writer source-body checkpoint: {path}")
        if not re.search(r"source/test SHA:.*[0-9a-f]{40}", content, re.IGNORECASE):
            raise AssertionError(f"GPIO writer handover lacks exact source/test SHA: {path}")
        if "pull/382" not in content:
            raise AssertionError(f"GPIO writer handover lacks PR #382 reference: {path}")
    print("GPIO_WRITER_HANDOVER_SYNC_PASS PROJECT_HANDOVER CURRENT_STATE CHANGE_LEDGER")


def verify_handover_record():
    marker = "PHX-HARDWARE UTC13 PENDING DISPATCH DENY"
    required = (
        BLAZEPWIFI / "PROJECT_HANDOVER.md",
        BLAZEPWIFI / "docs/handover/CURRENT_STATE.md",
        BLAZEPWIFI / "docs/handover/CHANGE_LEDGER.md",
        BLAZEPWIFI / "docs/handover/2026-11-29-hw-pending-dispatch-deny-utc13.md",
    )
    for path in required:
        content = path.read_text(encoding="utf-8")
        if marker not in content:
            raise AssertionError(f"missing post-source handover checkpoint: {path}")
        if not re.search(r"source/test SHA:.*[0-9a-f]{40}", content, re.IGNORECASE):
            raise AssertionError(f"handover lacks exact source/test SHA: {path}")
        if "pull/382" not in content:
            raise AssertionError(f"handover lacks PR reference: {path}")
    print("HANDOVER_SYNC_PASS PROJECT_HANDOVER CURRENT_STATE CHANGE_LEDGER")



def main():
    verify_subprocess_timeout_regressions()
    verify_source_extractor_decoy_regressions()
    verify_handover_record()
    verify_gpio_writer_handover()
    for name, path in SKETCHES.items():
        if not path.is_file():
            raise SystemExit(f"missing sketch: {path}")
        verify_board(name, path)
        verify_startup_and_registration_mutations(name, source=path.read_text(encoding="utf-8"))
    print("POLL_INTAKE_GUARD_SIMULATED_ONLY=1")
    print("PHYSICAL_COIN_RELAY_ACCEPTANCE=0")
    print("PHYSICAL_POWER_CUT_ACCEPTANCE=0")


if __name__ == "__main__":
    main()
