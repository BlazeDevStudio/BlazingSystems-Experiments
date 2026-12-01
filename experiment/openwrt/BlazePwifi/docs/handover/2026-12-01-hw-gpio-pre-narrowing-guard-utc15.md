# PHX-HARDWARE UTC15 — GPIO pre-narrowing guard and validation-lab correction

**Recorded:** 2026-12-01T15:37:17Z  
**Task:** PHX-HW-GPIO-PRE-NARROWING-GUARD-20261201T15Z-001  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard  
**Base:** #392 at c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e  
**Current source/test SHA:** 2d926703f681c1955030190a8d73079927b6995b

## Selection and scope

MASTER UTC14 selected the canonical first-pulse review spine #389 → #392 → #393. The live #393 branch had already received a test-first GPIO pin-width correction. This activation did not duplicate its firmware change; it repaired a false-negative in the Hardware-owned validation lab so both board variants can be checked consistently.

## Firmware source readback

The current #393 source contains:
- Bounded decimal parsing into wide integers before any ESP8266 uint8_t assignment.
- ESP8266 input bounds 0..16 and ESP32 bounds 0..33.
- Board-role checks before Wi-Fi verification and persistence.
- Runtime role validation before GPIO writes and pinMode.
- ESP8266 rejection of flash pins, boot straps, UART0 pins, and GPIO16 as a coin INPUT_PULLUP input; GPIO16 remains permitted for relay/LED roles.
- CoinPulseCapture begin() pin-domain checks on both boards.

Relevant existing source commits:
- RED: 911a5af77108974d5a4078d82f161e08ccdf754d.
- Firmware correction: 036e74a4271b3fecb4538f5cf97588f565b70d6e.
- Contract alignment: 3e88a2cad39cf06e686a7358b34a65b5f4b2d66d.
- Parser test alignment: 579a09e81fe34bf290a38a03a6c6672f8f808ecc.
- Scoped rejection guard: 2eb05f4f6fd782a8d835685e271eff74fc0ac582.

These are source and host-lab checks only. They do not prove physical GPIO capability or board wiring.

## Defect fixed in this activation

At pre-correction HEAD 2eb05f4f6fd782a8d835685e271eff74fc0ac582, Poll failed in runtime_pin_config_lab.py on ESP32. The contract searched for saveConfig() but the real ESP32 save path calls saveConfig(candidate), so the persistence-order assertion falsely reported that invalid GPIO could reach persistence.

Commit 2d926703f681c1955030190a8d73079927b6995b:
- Recognizes both saveCfg( and saveConfig( call forms.
- Adds a mutation test that removes the board-specific persistence call and requires the source contract to reject it.
- Changes no firmware sketch/header, controller API, journal, finance or COE source.

## Pre-correction exact-head evidence

At 2eb05f4f6fd782a8d835685e271eff74fc0ac582:
- Poll [#46678620061](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46678620061): FAIL, exact-source job 142753406488. ESP8266 policy/mutation cases completed; ESP32 failed only at the argument-bearing persistence marker. Both ESP32 PSA compatibility jobs passed.
- Native [#46678620203](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46678620203): PASS, job 142753420504.
- Full [#46678620218](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46678620218): FAIL at mandatory handover freshness, validation job 142753747148 step 3. ESP32 toolchain installation also hit external HTTP 618 in job 142753747183; 13/14 target/platform jobs passed. No downstream update bundle, V04 simulation, signing or release evidence is claimed.

## Current status and next action

Corrected-head Poll/Native/Full evidence is pending at source/test SHA 2d926703f681c1955030190a8d73079927b6995b and the following documentation-synchronized head.

- Coin admission: DENIED.
- Relay admission: DENIED.
- Physical GPIO/electrical pulse recovery: NOT TESTED.
- 150 power cuts and 30-device/24-hour soak: NOT TESTED.
- Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED.
- Production: NO-GO.

Next: run exact-head Poll, Native and Full; verify the ESP32 source contract passes; retry only transient toolchain downloads. If Full reaches controller parity, route it to CORE/QA. Do not add a placeholder config_revision or weaken QA assertions.

No merge, rebase, force-push, flashing, reset, live payment, production migration, signer provisioning, release tagging, deployment or cutover occurred.
