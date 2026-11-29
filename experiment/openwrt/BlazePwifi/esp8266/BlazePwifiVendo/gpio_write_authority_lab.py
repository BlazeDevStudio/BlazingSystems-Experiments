#!/usr/bin/env python3
"""Reject bypasses around the single logical GPIO writer on both Vendo boards."""
from pathlib import Path

from firmware_source_extract import mask_non_code
from gpio_write_authority_lab_contract import gpio_write_authority_locations

ROOT = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": ROOT / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def _expect_gpio_writer_mutation_rejected(
    name: str, label: str, mutated_source: str, expected: str
):
    try:
        gpio_write_authority_locations(mutated_source)
    except AssertionError as exc:
        if expected not in str(exc):
            raise AssertionError(
                f"{name}: {label} failed for an unexpected reason: {exc}"
            ) from exc
    else:
        raise AssertionError(f"{name}: {label} mutation was not rejected")


def verify_gpio_write_authority_mutations():
    """Reject direct and alternate GPIO output paths on both board source fixtures."""
    alternative_calls = (
        ("analogWrite", "analogWrite(runRelayPin,255);"),
        ("digitalWriteFast", "digitalWriteFast(runRelayPin,HIGH);"),
        ("ledcWrite", "ledcWrite(0,255);"),
        ("ledcWriteChannel", "ledcWriteChannel(0,255);"),
        ("dacWrite", "dacWrite(runRelayPin,255);"),
        ("gpio_set_level", "gpio_set_level((gpio_num_t)runRelayPin,1);"),
        ("gpio_ll_set_level", "gpio_ll_set_level(&GPIO,runRelayPin,1);"),
        ("gpio_hal_set_level", "gpio_hal_set_level(&GPIO,runRelayPin,1);"),
        ("tone", "tone(runRelayPin,1000);"),
        ("noTone", "noTone(runRelayPin);"),
        ("shiftOut", "shiftOut(runRelayPin,runLedPin,MSBFIRST,0xFF);"),
    )
    register_writes = (
        ("esp8266-gpos", "GPOS = (1U << runRelayPin);"),
        ("esp8266-gpoc", "GPOC = (1U << runRelayPin);"),
        ("esp32-out-w1ts", "GPIO.out_w1ts = (1U << runRelayPin);"),
        ("esp32-out-w1tc", "GPIO.out_w1tc = (1U << runRelayPin);"),
        ("esp8266-gpos-or-assign", "GPOS |= (1U << runRelayPin);"),
        ("esp8266-gpoc-or-assign", "GPOC |= (1U << runRelayPin);"),
        ("esp32-out-w1ts-val", "GPIO.out_w1ts.val = (1U << runRelayPin);"),
        ("esp32-out-w1tc-val", "GPIO.out_w1tc.val = (1U << runRelayPin);"),
        ("esp32-out1-w1ts-val", "GPIO.out1_w1ts.val = (1U << runRelayPin);"),
        ("esp32-out1-w1tc-val", "GPIO.out1_w1tc.val = (1U << runRelayPin);"),
        ("esp32-out-w1ts-or-assign", "GPIO.out_w1ts |= (1U << runRelayPin);"),
        ("esp32-out1-w1tc-or-assign", "GPIO.out1_w1tc |= (1U << runRelayPin);"),
    )
    rejected = 0

    for name, path in SKETCHES.items():
        if not path.is_file():
            raise SystemExit(f"missing sketch: {path}")
        source = path.read_text(encoding="utf-8")
        gpio_write_authority_locations(source)

        existing_mutations = (
            (
                "direct-logical-writer",
                source.replace(
                    "void denyRemoteControl(){",
                    "void denyRemoteControl(){\n  writeLogical(runRelayPin,true,runRelayActiveHigh);",
                    1,
                ),
                "writeLogical calls must be limited to configureRuntimePins and applyOutputs",
            ),
            (
                "raw-digital-write",
                source.replace(
                    "void denyRemoteControl(){",
                    "void denyRemoteControl(){\n  digitalWrite(runRelayPin,HIGH);",
                    1,
                ),
                "digitalWrite must be centralized in writeLogical",
            ),
            (
                "startup-on-write",
                source.replace(
                    "writeLogical(runRelayPin,false,runRelayActiveHigh);",
                    "writeLogical(runRelayPin,true,runRelayActiveHigh);",
                    1,
                ),
                "configureRuntimePins may only write logical OFF",
            ),
            (
                "ungated-output",
                source.replace(
                    "writeLogical(runRelayPin,accepting,runRelayActiveHigh)",
                    "writeLogical(runRelayPin,true,runRelayActiveHigh)",
                    1,
                ),
                "applyOutputs must retain the exact accepting-gated GPIO call set",
            ),
        )
        for label, mutated, expected in existing_mutations:
            if mutated == source:
                raise AssertionError(f"{name}: {label} mutation anchor missing")
            _expect_gpio_writer_mutation_rejected(name, label, mutated, expected)
            rejected += 1
            print(f"GPIO_WRITE_AUTHORITY_MUTATION_REJECTED {name} {label}")

        symbol_aliases = (
            (
                "macro-digitalWrite-alias",
                "#define GPIO_WRITE digitalWrite\nvoid bypass(){ GPIO_WRITE(runRelayPin,HIGH); }",
                "digitalWrite may only be referenced once, inside writeLogical",
            ),
            (
                "function-pointer-digitalWrite-alias",
                "void bypass(){ auto writer = &digitalWrite; writer(runRelayPin,HIGH); }",
                "digitalWrite may only be referenced once, inside writeLogical",
            ),
            (
                "macro-alternative-writer-alias",
                "#define GPIO_WRITE analogWrite\nvoid bypass(){ GPIO_WRITE(runRelayPin,255); }",
                "alternative GPIO writer API 'analogWrite' must remain absent; use writeLogical",
            ),
            (
                "function-pointer-alternative-writer-alias",
                "void bypass(){ auto writer = &analogWrite; writer(runRelayPin,255); }",
                "alternative GPIO writer API 'analogWrite' must remain absent; use writeLogical",
            ),
            (
                "macro-writeLogical-alias",
                "#define GPIO_WRITE writeLogical\nvoid bypass(){ GPIO_WRITE(runRelayPin,true,runRelayActiveHigh); }",
                "writeLogical may only be referenced by its definition and approved direct callsites",
            ),
            (
                "function-pointer-writeLogical-alias",
                "void bypass(){ auto writer = &writeLogical; writer(runRelayPin,true,runRelayActiveHigh); }",
                "writeLogical may only be referenced by its definition and approved direct callsites",
            ),
        )
        for label, statement, expected in symbol_aliases:
            mutated = source.replace(
                "void denyRemoteControl(){",
                "void denyRemoteControl(){\n  " + statement,
                1,
            )
            if mutated == source:
                raise AssertionError(f"{name}: {label} mutation anchor missing")
            _expect_gpio_writer_mutation_rejected(name, label, mutated, expected)
            rejected += 1
            print(f"GPIO_WRITE_INDIRECT_ALIAS_MUTATION_REJECTED {name} {label}")

        for label, statement in alternative_calls:
            mutated = source.replace(
                "void denyRemoteControl(){",
                "void denyRemoteControl(){\n  " + statement,
                1,
            )
            if mutated == source:
                raise AssertionError(f"{name}: {label} mutation anchor missing")
            _expect_gpio_writer_mutation_rejected(
                name,
                label,
                mutated,
                f"alternative GPIO writer API '{label}' must remain absent",
            )
            rejected += 1
            print(f"GPIO_WRITE_BYPASS_MUTATION_REJECTED {name} {label}")

        for label, statement in register_writes:
            mutated = source.replace(
                "void denyRemoteControl(){",
                "void denyRemoteControl(){\n  " + statement,
                1,
            )
            if mutated == source:
                raise AssertionError(f"{name}: {label} mutation anchor missing")
            _expect_gpio_writer_mutation_rejected(
                name,
                label,
                mutated,
                "direct GPIO output register writes must remain absent",
            )
            rejected += 1
            print(f"GPIO_WRITE_REGISTER_MUTATION_REJECTED {name} {label}")

        # Comments and string literals must not create false-positive bypasses.
        decoy_source = (
            source
            + "\n// analogWrite(runRelayPin,255); GPOS = (1U << runRelayPin);"
            + '\nconst char *gpioWriterDecoy = "ledcWrite(0,255); GPIO.out_w1ts = BIT(runRelayPin);";'
            + "\n// #define GPIO_WRITE digitalWrite; auto writer = &analogWrite;"
            + '\nconst char *gpioAliasDecoy = "#define GPIO_WRITE analogWrite; auto writer = &digitalWrite;";'
        )
        gpio_write_authority_locations(decoy_source)
        print(f"GPIO_WRITE_BYPASS_COMMENT_STRING_DECOYS_IGNORED {name}")

    print(f"GPIO_WRITE_AUTHORITY_MUTATIONS_REJECTED={rejected}")
    if rejected != 66:
        raise AssertionError(f"expected 66 GPIO writer mutations, got {rejected}")
    print("PHYSICAL_GPIO_RELAY_ACCEPTANCE=0")
    print("PHYSICAL_POWER_CUT_ACCEPTANCE=0")


if __name__ == "__main__":
    verify_gpio_write_authority_mutations()
