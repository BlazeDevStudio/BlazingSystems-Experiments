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
import subprocess
import tempfile

from firmware_source_extract import mask_non_code

ROOT = Path(__file__).resolve().parents[2]
BOARDS = (
    ("ESP8266", ROOT / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino"),
    ("ESP32", ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino"),
)


def extract(source: str, name: str) -> str:
    """Extract one C++ function while ignoring braces in lexical non-code regions."""
    match = re.search(r"\bvoid\s+" + re.escape(name) + r"\s*\([^)]*\)\s*\{", source)
    if not match:
        raise RuntimeError(f"missing production function: {name}")

    opening = match.end() - 1
    if source[opening] != "{":
        raise RuntimeError(f"missing function body opener: {name}")

    depth = 0
    index = opening
    while index < len(source):
        if source.startswith("//", index):
            # C++ translation splices backslash-newline before recognizing
            # line comments, including CRLF source files.
            index += 2
            while index < len(source):
                newline = source.find("\n", index)
                if newline < 0:
                    index = len(source)
                    break
                line_end = newline - 1 if newline > 0 and source[newline - 1] == "\r" else newline
                continued = line_end > index and source[line_end - 1] == "\\"
                index = newline + 1
                if not continued:
                    break
            continue

        if source.startswith("/*", index):
            close = source.find("*/", index + 2)
            if close < 0:
                raise RuntimeError(f"unterminated block comment in function: {name}")
            index = close + 2
            continue

        if source.startswith('R"', index):
            # C++ raw-string delimiters are at most 16 characters and cannot
            # contain whitespace, parentheses, or a backslash.
            open_paren = source.find("(", index + 2, min(len(source), index + 19))
            if open_paren >= 0:
                delimiter = source[index + 2:open_paren]
                if len(delimiter) > 16 or any(
                    character.isspace() or character in "()\\" for character in delimiter
                ):
                    raise RuntimeError(f"invalid raw-string delimiter in function: {name}")
                terminator = ")" + delimiter + '"'
                close = source.find(terminator, open_paren + 1)
                if close < 0:
                    raise RuntimeError(f"unterminated raw string literal in function: {name}")
                index = close + len(terminator)
                continue

        character = source[index]
        if character in ("'", '"'):
            quote = character
            index += 1
            while index < len(source):
                if source[index] == "\\":
                    index += 2
                    continue
                if source[index] == quote:
                    index += 1
                    break
                index += 1
            else:
                raise RuntimeError(f"unterminated string/character literal in function: {name}")
            continue

        if character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                return source[match.start():index + 1]
            if depth < 0:
                raise RuntimeError(f"unexpected closing brace in function: {name}")
        index += 1

    raise RuntimeError(f"unbalanced production function: {name}")

CPP = r'''
#include <iostream>
#include <vector>

static constexpr int HIGH=1, LOW=0, INPUT_PULLUP=2, OUTPUT=3;
struct Event { int kind; int pin; int value; };
std::vector<Event> events;
void digitalWrite(int pin,int level){ events.push_back({1,pin,level}); }
void pinMode(int pin,int mode){ events.push_back({2,pin,mode}); }
static constexpr int FALLING=4, RISING=5;
int digitalPinToInterrupt(int pin){ return pin; }
void detachInterrupt(int) {}
void attachInterrupt(int,void (*)(void),int) {}
void coinEdgeISR() {}

int runCoinPin=4, runRelayPin=5, runLedPin=14;
bool runRelayActiveHigh=true, runLedActiveHigh=true, runCoinActiveLow=false;
@@DIGITAL_WRITE_MACRO@@
@@WRITE_LOGICAL@@
@@CONFIGURE_MACRO@@
@@CONFIGURE@@

int firstEvent(int kind,int pin,int value,int after=-1){
  for(size_t i=0;i<events.size();++i)
    if((int)i>after && events[i].kind==kind && events[i].pin==pin && events[i].value==value)
      return (int)i;
  return -1;
}

int scenario(bool activeHigh){
  events.clear();
  runCoinPin=4; runRelayPin=5; runLedPin=14;
  runRelayActiveHigh=activeHigh; runLedActiveHigh=activeHigh;
  configureRuntimePins(12,13,15);
  const int offLevel=activeHigh?LOW:HIGH;
  const int relayOff=firstEvent(1,13,offLevel);
  const int relayOutput=firstEvent(2,13,OUTPUT);
  const int ledOff=firstEvent(1,15,offLevel);
  const int ledOutput=firstEvent(2,15,OUTPUT);
  const int relayConfirm=firstEvent(1,13,offLevel,relayOutput);
  const int ledConfirm=firstEvent(1,15,offLevel,ledOutput);
  const int oldRelayOff=firstEvent(1,5,offLevel);
  const int oldLedOff=firstEvent(1,14,offLevel);
  if(relayOff<0 || relayOutput<0 || relayOff>=relayOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL relay OFF must precede OUTPUT mode\n"; return 10;
  }
  if(ledOff<0 || ledOutput<0 || ledOff>=ledOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL LED OFF must precede OUTPUT mode\n"; return 11;
  }
  if(relayConfirm<=relayOutput || ledConfirm<=ledOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL OFF level must be confirmed after OUTPUT mode\n"; return 12;
  }
  if(oldRelayOff<0 || oldLedOff<0 || oldRelayOff>=relayOutput || oldLedOff>=ledOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL old outputs were not disabled before reassignment\n"; return 13;
  }
  return 0;
}

int main(){
  int result=scenario(true); if(result) return result;
  result=scenario(false); if(result) return result;
  std::cout<<"OUTPUT_SEQUENCE_PASS active-high and active-low OFF preloaded before OUTPUT\n";
  return 0;
}
'''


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
    logical = re.sub(r"\\\r?\n", "", masked)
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
        original = source[match.start():match.end()]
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
        result = subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
             str(source_path), "-o", str(binary_path)],
            text=True,
            capture_output=True,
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
        subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2",
             str(source_path), "-o", str(binary_path)],
            check=True,
        )
        result = subprocess.run([str(binary_path)], text=True, capture_output=True)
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
        subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2",
             str(source_path), "-o", str(binary_path)],
            check=True,
        )
        result = subprocess.run([str(binary_path)], text=True, capture_output=True)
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

