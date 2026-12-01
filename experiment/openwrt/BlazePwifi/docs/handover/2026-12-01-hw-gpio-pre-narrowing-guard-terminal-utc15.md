# PHX-HARDWARE UTC15 — exact-head GPIO guard verification

**Recorded:** 2026-12-01T15:59Z  
**Task:** PHX-HW-GPIO-PRE-NARROWING-GUARD-20261201T15Z-001  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard  
**Exact docs HEAD tested:** 863a83dd64b91d06d51bc9e69c8542f1e8c0e554  
**Source/test head:** 04b1d4e7da4ac678ff96c094238768ec3b48b5cb  
**Base:** #392@c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e

## Concrete work

The live #393 branch already contains the pre-narrowing GPIO guard in both ESP8266 and ESP32 sketches. Existing firmware commit 036e74a4271b3fecb4538f5cf97588f565b70d6e parses wide decimal values and checks board-role constraints before narrowing, Wi-Fi verification, persistence, GPIO writes and interrupt mapping.

This activation fixed four Hardware-owned host-lab defects that were exposed by that source change:
- 2d926703f681c1955030190a8d73079927b6995b — recognize ESP32 saveConfig(candidate) and test persistence-call removal.
- 2f129c79290a161c4ae3e8574cade422af61b2d0 — target the GPIO-invalid return after the 400 response rather than an earlier timing-validation return.
- 4c35694acd3b3724b36608de01c4719f5b56a55a — align the boot-deny mutation with runtimePinConfigValid and checked coinPulseCapture.begin().
- 04b1d4e7da4ac678ff96c094238768ec3b48b5cb — add test-only stubs for validRuntimePins, runtimePinConfigValid and Serial in the isolated output-sequence fixture.

The output-sequence fixture stub deliberately accepts the scenario; runtime pin policy is independently tested by runtime_pin_config_lab.py.

## Exact-head CI

- Poll [#46685306457](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46685306457): PASS 3/3 — exact-source job 142777527058; ESP32 PSA 3.3.13 job 142777527648; ESP32 PSA 4.0.0 job 142777527555.
- Native synthetic journal [#46685305950](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46685305950): PASS, job 142777550857.
- Full [#46685306761](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46685306761): CI-0701 and handover freshness PASS; QA-owned Controller protocol parity FAIL at step 14, validation job 142777872043. At readback 11/14 target/platform jobs passed and Android, ESP32 and x86_64 remained in progress. No complete 14/14 matrix is claimed; downstream simulation/update/signing/publication skipped.

## Source-lab evidence

- Coin-pulse queue host runtime: ESP8266 10 scenarios PASS; ESP32 8 scenarios PASS.
- Runtime GPIO policy PASS on both boards.
- GPIO mutation tests reject missing invalid return, missing persistence, UART0, duplicate roles, flash pins, boot straps, decimal overflow and widened capture domain; ESP32 also rejects input-only relay role.
- ESP8266 GPIO16 coin INPUT_PULLUP denied; relay/LED allowed.
- ESP32 timing parser: 12 boundary/overflow cases PASS; NVS save failure injection: 13 points PASS; boot fail-closed mutations: 3/3 rejected.
- Output sequencing 4/4 PASS; active-high/active-low OFF preloads precede OUTPUT; unsafe-order mutation rejected.
- Physical acceptance flag explicitly remains 0.

## Controller parity handoff

Candidate ESP8266/ESP32 source each has zero config_revision occurrences; current main has one each. CORE owns the authenticated producer contract/golden vectors; QA owns semantic parity and failure assertions; MASTER owns stack and role-matrix coordination. No placeholder field was added. PR #394 remains a separate cleanup child based on former #393@4ea9fe and is not auto-restacked.

## Disposition

GPIO parsing/role contract and test harness: CI VERIFIED / HOST ONLY. Physical GPIO/electrical pulse recovery, 150 power cuts and 30-device/24-hour soak: NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED. Coin/relay DENIED. PRODUCTION NO-GO.

Next exact action: route the exact-head Full controller-parity failure and current #393/#394 heads to MASTER/CORE/QA; do not modify shared controller semantics. Continue only with another Hardware-owned task after that coordination. No merge, flash, reset, live payment, migration, signing, release tag, deployment or cutover.
