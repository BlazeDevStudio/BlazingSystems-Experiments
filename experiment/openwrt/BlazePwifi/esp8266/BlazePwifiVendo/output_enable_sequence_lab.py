#!/usr/bin/env python3
"""Source-extracted output-enable sequencing lab for both Vendo boards.

The Arduino output latch must contain the logical OFF level before pinMode()
enables the relay or LED driver. This host lab records the exact call order
from production configureRuntimePins() and rejects the former OUTPUT-then-OFF
sequence, especially because LOW can energize an active-low relay.

Host simulation only: no GPIO voltage, relay contact, coin acceptor, or flash
hardware is measured.
"""
from pathlib import Path
import re
import tempfile

from firmware_source_extract import extract_function, mask_non_code
from output_enable_sequence_lab_cpp import CPP
from firmware_lab_process import COMPILE_TIMEOUT_SECONDS, HARNESS_TIMEOUT_SECONDS, run_with_timeout

ROOT = Path(__file__).resolve().parents[2]
BOARDS = (
    ("ESP8266", ROOT / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino"),
    ("ESP32", ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino"),
)


def extract(source: str, name: str) -> str:
    """Use the shared lexical-safe C/C++ extractor used by Hardware host labs."""
    try:
        return extract_function(source, f"void {name}")
    except AssertionError as exc:
        raise RuntimeError(str(exc)) from exc



def unsafe_mutation(configure: str) -> str:
    # Remove only the two new-pin preloads; retain old-pin shutdown and the
    # post-enable OFF confirmation so the regression isolates the latch race.
    pattern = (
        r"(runCoinPin=coinPin;\s*runRelayPin=relayPin;\s*runLedPin=ledPin;)\s*"
        r"(?://[^\n]*\n\s*)?"
        r"writeLogical\(runRelayPin,false,runRelayActiveHigh\);\s*"
        r"writeLogical\(runLedPin,false,runLedActiveHigh\);"
    )
    mutated, count = re.subn(pattern, r"\1", configure, count=1)
    if count != 1:
        raise RuntimeError("could not inject missing pre-output OFF latch mutation")
    return mutated



GPIO_WRITER_MACROS = ("writeLogical", "digitalWrite", "pinMode")

def assert_gpio_writer_macro_compile_guards(source: str) -> dict:
    """Require compile-time guards after all sketch includes and before declarations.

    The source-extracted host harness does not preprocess the sketch's included
    Arduino/library headers. These guards make an included macro override fail
    the real board compilation before any firmware function is compiled.
    """
    masked = mask_non_code(source)
    logical_chars = []
    original_offsets = []
    index = 0
    while index < len(masked):
        if masked.startswith("\\\r\n", index):
            index += 3
            continue
        if masked.startswith("\\\n", index):
            index += 2
            continue
        logical_chars.append(masked[index])
        original_offsets.append(index)
        index += 1
    logical = "".join(logical_chars)
    includes = list(re.finditer(r"(?m)^[ \t]*#[ \t]*include\b[^\r\n]*", logical))
    if not includes:
        raise RuntimeError("GPIO writer macro guard contract requires an include block")
    first_declaration = re.search(r"(?m)^[ \t]*(?:struct|class|enum)\s+", logical)
    if not first_declaration:
        raise RuntimeError("GPIO writer macro guard contract requires a declaration boundary")
    guards = {}
    for name in GPIO_WRITER_MACROS:
        pattern = re.compile(
            rf"(?m)^[ \t]*#[ \t]*ifdef[ \t]+{re.escape(name)}[ \t]*\r?\n"
            rf"[ \t]*#[ \t]*error[ \t]+[^\r\n]*\r?\n"
            rf"[ \t]*#[ \t]*endif[ \t]*"
        )
        matches = list(pattern.finditer(logical))
        if len(matches) != 1:
            raise RuntimeError(
                f"GPIO writer compile guard must appear exactly once: {name} (found {len(matches)})"
            )
        match = matches[0]
        if match.start() <= includes[-1].end():
            raise RuntimeError(f"GPIO writer compile guard must follow all includes: {name}")
        if match.end() >= first_declaration.start():
            raise RuntimeError(f"GPIO writer compile guard must precede declarations: {name}")
        # Match offsets belong to the normalized view; map them back before
        # reading the original source so masked diagnostic strings are preserved.
        original_start = original_offsets[match.start()]
        original_end = original_offsets[match.end() - 1] + 1
        original = source[original_start:original_end]
        if "GPIO writer macro override:" not in original:
            raise RuntimeError(f"GPIO writer compile guard has no diagnostic: {name}")
        guards[name] = original
    return guards


def compile_macro_header_override_and_expect_rejected(board: str, name: str, guard: str) -> None:
    """Compile a simulated included-header macro and require the sketch guard to stop it."""
    code = (
        f"#define {name}(...) ((void)0)\n"
        + guard
        + "\nint main() { return 0; }\n"
    )
    with tempfile.TemporaryDirectory(prefix="phx-gpio-header-macro-") as tmp:
        source_path = Path(tmp) / "header_macro.cpp"
        binary_path = Path(tmp) / "header_macro"
        source_path.write_text(code, encoding="utf-8")
        result = run_with_timeout(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
             str(source_path), "-o", str(binary_path)],
            timeout_seconds=COMPILE_TIMEOUT_SECONDS,
            label=f"{board} included-header {name} macro compile",
        )
    if result.returncode == 0:
        raise RuntimeError(f"{board}: included-header {name} macro override was not rejected")
    if "GPIO writer macro override:" not in result.stderr:
        raise RuntimeError(
            f"{board}: {name} compile guard failed for an unexpected reason: {result.stderr.strip()}"
        )
    print(f"{board}: included-header {name} macro override rejected by compile-time guard")


def verify_gpio_writer_macro_compile_guard_regressions(board: str, source: str) -> None:
    """Test missing guards and included-header macro overrides for every writer primitive."""
    guards = assert_gpio_writer_macro_compile_guards(source)

    # Exercise LF, CRLF and mixed multi-include continuations. The old normalized
    # match loses the quoted diagnostic, while slicing with normalized offsets
    # points at the wrong bytes in the original source.
    continuation_fixtures = (
        ("LF", "#include \\\n<phx-continued-header.h>\n"),
        ("CRLF", "#include \\\r\n<phx-continued-header.h>\r\n"),
        (
            "mixed-multiple",
            "#include \\\r\n<phx-first-header.h>\r\n"
            "#include \\\n<phx-second-header.h>\n",
        ),
    )
    for label, prefix in continuation_fixtures:
        continued_source = prefix + source
        continued_guards = assert_gpio_writer_macro_compile_guards(continued_source)
        masked = mask_non_code(continued_source)
        logical = re.sub(r"\\\r?\n", "", masked)
        for name, guard in continued_guards.items():
            pattern = re.compile(
                rf"(?m)^[ \t]*#[ \t]*ifdef[ \t]+{re.escape(name)}[ \t]*\r?\n"
                rf"[ \t]*#[ \t]*error[ \t]+[^\r\n]*\r?\n"
                rf"[ \t]*#[ \t]*endif[ \t]*"
            )
            match = pattern.search(logical)
            if match is None or "GPIO writer macro override:" in match.group(0):
                raise RuntimeError(
                    f"{board}: {label} fixture no longer exercises masked diagnostic offsets: {name}"
                )
            original_start = continued_source.index(guard)
            if original_start == match.start():
                raise RuntimeError(
                    f"{board}: {label} fixture did not shift normalized source offsets: {name}"
                )
            legacy_slice = continued_source[match.start():match.end()]
            if legacy_slice == guard:
                raise RuntimeError(
                    f"{board}: {label} fixture did not expose normalized-offset slicing: {name}"
                )
            if continued_source.count(guard) != 1 or not guard.rstrip().endswith("#endif"):
                raise RuntimeError(
                    f"{board}: {label} guard extraction did not preserve the exact original block: {name}"
                )
            mutated = continued_source.replace(guard, "", 1)
            if mutated == continued_source:
                raise RuntimeError(
                    f"{board}: {label} continuation prevented exact {name} guard mutation"
                )
            try:
                assert_gpio_writer_macro_compile_guards(mutated)
            except RuntimeError:
                pass
            else:
                raise RuntimeError(
                    f"{board}: {label} {name} guard mutation was not rejected"
                )
        print(f"{board}: {label} continuation offsets and missing-guard mutations verified")

    for name, guard in guards.items():
        mutated = source.replace(guard, "", 1)
        if mutated == source:
            raise RuntimeError(f"{board}: could not inject missing {name} compile-guard mutation")
        try:
            assert_gpio_writer_macro_compile_guards(mutated)
        except RuntimeError:
            pass
        else:
            raise RuntimeError(f"{board}: missing {name} compile-guard mutation was not rejected")
        compile_macro_header_override_and_expect_rejected(board, name, guard)
        print(f"{board}: missing {name} compile-guard mutation rejected")



def assert_gpio_writer_macros_unmodified(source: str) -> None:
    """Reject local preprocessor overrides of the GPIO writer boundary.

    This source-extracted harness compiles function bodies without the sketch's
    surrounding preprocessor context. A macro can therefore neutralize a real
    writeLogical(), digitalWrite(), or pinMode() call while the extracted
    harness still sees the original call text. Fail closed before extraction.
    """
    masked = mask_non_code(source)
    logical = re.sub(r"\\\r?\n", "", masked)
    names = "|".join(re.escape(name) for name in GPIO_WRITER_MACROS)
    match = re.search(
        rf"(?m)^[ \t]*#[ \t]*(?:define|undef)[ \t]+(?:{names})\b",
        logical,
    )
    if match:
        directive = match.group(0).strip()
        raise RuntimeError(
            "GPIO writer primitive must not be macro-defined or undefined: " + directive
        )

def build_and_run(board: str, write_logical: str, configure: str, expect_pass: bool) -> None:
    code = CPP.replace("@@DIGITAL_WRITE_MACRO@@", "").replace("@@WRITE_LOGICAL@@", write_logical)
    code = code.replace("@@CONFIGURE_MACRO@@", "").replace("@@CONFIGURE@@", configure)
    with tempfile.TemporaryDirectory(prefix="phx-output-sequence-") as tmp:
        source_path = Path(tmp) / "sequence.cpp"
        binary_path = Path(tmp) / "sequence"
        source_path.write_text(code, encoding="utf-8")
        compile_result = run_with_timeout(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2",
             str(source_path), "-o", str(binary_path)],
            timeout_seconds=COMPILE_TIMEOUT_SECONDS,
            label=f"{board} output-sequence compile",
        )
        if compile_result.returncode != 0:
            raise RuntimeError(
                f"{board}: output-sequence harness compile failed: "
                f"{compile_result.stdout}{compile_result.stderr}"
            )
        result = run_with_timeout(
            [str(binary_path)],
            timeout_seconds=HARNESS_TIMEOUT_SECONDS,
            label=f"{board} output-sequence harness",
        )
    if expect_pass and result.returncode != 0:
        raise SystemExit(
            f"{board}: production sequence failed ({result.returncode}): {result.stderr.strip()}"
        )
    if not expect_pass and result.returncode == 0:
        raise SystemExit(f"{board}: unsafe OUTPUT-before-OFF mutation was not rejected")
    if expect_pass:
        print(f"{board}: {result.stdout.strip()}")
    else:
        print(f"{board}: unsafe-order mutation rejected at exit {result.returncode}")



def verify_extractor_lexical_regressions():
    fixture = r'''
void fixture() {
    // A closing brace in a comment must not terminate extraction: }
    // Continued line comments also hide this brace: \\
    } still part of the same comment
    /* Neither should these braces: { } */
    const char *quoted = "brace decoys: { } and escaped quote: \" }";
    const char character = '}';
    const char *raw = R"tag(raw braces { } and quotes " )tag";
    if (true) { actual_poll(); }
}
'''
    extracted = extract(fixture, "fixture")
    if "actual_poll();" not in extracted or not extracted.rstrip().endswith("}"):
        raise RuntimeError("source extractor stopped at a comment/string brace decoy")

    malformed_cases = (
        ("unterminated block comment", "void fixture() { /*"),
        ("unbalanced function", "void fixture() { actual_poll();"),
    )
    for label, malformed in malformed_cases:
        try:
            extract(malformed, "fixture")
        except RuntimeError:
            continue
        raise RuntimeError(f"source extractor accepted {label}")

    nested_fixture = r'''
void fixture(int value = choose(1, 2)) {
    const char *prefixed = u8R"tag(prefixed braces { } and quotes " )tag";
    if (value) { actual_poll(); }
}
'''
    nested = extract(nested_fixture, "fixture")
    if "actual_poll();" not in nested or "prefixed braces" not in nested:
        raise RuntimeError("source extractor failed nested-parameter/prefixed-raw-string fixture")

    print("SOURCE_EXTRACTOR_LEXICAL_REGRESSION_PASS comments strings chars raw-strings nested-parameters malformed-input")


verify_extractor_lexical_regressions()



def build_macro_override_and_expect_rejected(
    board: str,
    write_logical: str,
    configure: str,
    label: str,
    digital_write_macro: str = "",
    configure_macro: str = "",
) -> None:
    """Compile a real macro-neutralized harness and require OFF sequencing to fail."""
    code = CPP.replace("@@DIGITAL_WRITE_MACRO@@", digital_write_macro)
    code = code.replace("@@WRITE_LOGICAL@@", write_logical)
    code = code.replace("@@CONFIGURE_MACRO@@", configure_macro)
    code = code.replace("@@CONFIGURE@@", configure)
    with tempfile.TemporaryDirectory(prefix="phx-output-macro-") as tmp:
        source_path = Path(tmp) / "macro.cpp"
        binary_path = Path(tmp) / "macro"
        source_path.write_text(code, encoding="utf-8")
        compile_result = run_with_timeout(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2",
             str(source_path), "-o", str(binary_path)],
            timeout_seconds=COMPILE_TIMEOUT_SECONDS,
            label=f"{board} {label} macro compile",
        )
        if compile_result.returncode != 0:
            raise RuntimeError(
                f"{board}: {label} macro harness compile failed: "
                f"{compile_result.stdout}{compile_result.stderr}"
            )
        result = run_with_timeout(
            [str(binary_path)],
            timeout_seconds=HARNESS_TIMEOUT_SECONDS,
            label=f"{board} {label} macro harness",
        )
    if result.returncode == 0:
        raise SystemExit(f"{board}: {label} macro override escaped the compiled output-sequence harness")
    print(f"{board}: {label} macro override rejected by compiled harness (exit {result.returncode})")


def verify_gpio_writer_macro_regressions(
    board: str, source: str, write_logical: str, configure: str
) -> None:
    """Prove local GPIO writer macros are rejected and decoys remain harmless."""
    assert_gpio_writer_macros_unmodified(source)
    mutations = (
        ("writeLogical function-like", "#define writeLogical(...) ((void)0)\n", "", "#define writeLogical(...) ((void)0)\n"),
        ("digitalWrite function-like", "#define digitalWrite(pin,level) ((void)(pin),(void)(level))\n", "#define digitalWrite(pin,level) ((void)(pin),(void)(level))\n", ""),
        ("pinMode function-like", "#define pinMode(...) ((void)0)\n", "", "#define pinMode(...) ((void)0)\n"),
        ("continued digitalWrite", "#define digitalWrite(pin,level) \\\n    ((void)(pin),(void)(level))\n", "#define digitalWrite(pin,level) \\\n    ((void)(pin),(void)(level))\n", ""),
        ("continued macro name", "#define " + "\\\n    digitalWrite(pin,level) ((void)(pin),(void)(level))\n", "", ""),
        ("continued directive keyword", "#" + "\\\n" + "define pinMode(...) ((void)0)\n", "", ""),
        ("undef pinMode", "#undef pinMode\n", "", ""),
    )
    for label, directive, before_write, before_configure in mutations:
        mutated = directive + source
        try:
            assert_gpio_writer_macros_unmodified(mutated)
        except RuntimeError as exc:
            if "GPIO writer primitive must not be macro-defined or undefined" not in str(exc):
                raise
        else:
            raise RuntimeError(f"{board}: {label} macro mutation was not rejected")
        if before_write or before_configure:
            build_macro_override_and_expect_rejected(
                board, write_logical, configure, label,
                digital_write_macro=before_write,
                configure_macro=before_configure,
            )
        print(f"{board}: {label} source mutation rejected")

    decoy = (
        'const char *macroDecoy = "#define digitalWrite(...) ((void)0)";\n'
        "// #undef pinMode\n"
        + source
    )
    assert_gpio_writer_macros_unmodified(decoy)
    print(f"{board}: GPIO writer macro comment/string decoys ignored")


for board, path in BOARDS:
    source = path.read_text(encoding="utf-8")
    verify_gpio_writer_macro_compile_guard_regressions(board, source)
    assert_gpio_writer_macros_unmodified(source)
    write_logical = extract(source, "writeLogical")
    configure = extract(source, "configureRuntimePins")
    verify_gpio_writer_macro_regressions(board, source, write_logical, configure)
    build_and_run(board, write_logical, configure, expect_pass=True)
    build_and_run(board, write_logical, unsafe_mutation(configure), expect_pass=False)

print("PHX-HARDWARE: 4/4 output-enable sequence checks PASS; physical GPIO/relay behavior NOT TESTED")

