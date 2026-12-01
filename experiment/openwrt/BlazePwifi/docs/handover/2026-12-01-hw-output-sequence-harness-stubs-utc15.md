# PHX-HARDWARE UTC15 — output-sequence host fixture isolation

**Recorded:** 2026-12-01T15:55Z  
**Task:** PHX-HW-GPIO-PRE-NARROWING-GUARD-20261201T15Z-001  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard  
**Current source/test SHA:** 04b1d4e7da4ac678ff96c094238768ec3b48b5cb

## Change

The current #393 GPIO guard source is already present in both sketches. This activation has so far corrected three Hardware-owned host-lab false negatives exposed by that guard:

1. 2d926703f681c1955030190a8d73079927b6995b — recognize ESP32 saveConfig(candidate) and test removal of persistence.
2. 2f129c79290a161c4ae3e8574cade422af61b2d0 — remove the return after the GPIO-invalid 400 response, not the earlier timing-validation return.
3. 4c35694acd3b3724b36608de01c4719f5b56a55a — update the ESP32 boot-deny mutation to match runtimePinConfigValid and checked coinPulseCapture.begin() startup.
4. 04b1d4e7da4ac678ff96c094238768ec3b48b5cb — add isolated host-fixture stubs for validRuntimePins, runtimePinConfigValid and Serial so the output-latch test can compile the extracted configureRuntimePins function.

The output-sequence fixture's validRuntimePins stub deliberately returns true: this harness tests OFF-latch ordering only. The real board pin policy remains tested separately by runtime_pin_config_lab.py.

## Evidence

At 4c35694acd3b3724b36608de01c4719f5b56a55a, Poll #46684093305 and #46684116664 failed at step 15 in output_enable_sequence_lab.py because the isolated macro harness lacked declarations for validRuntimePins, runtimePinConfigValid and Serial. Both ESP32 PSA compatibility builds passed at that head. This is a host-fixture compile failure, not a firmware compile failure.

Earlier at 2f129c79290a161c4ae3e8574cade422af61b2d0, the timing lab's parser/range/NVS failure-injection checks passed before its stale deny-mutation anchor failed. Native #46683429276 passed at that earlier source head. It is not exact-head evidence for 04b1d4.

## Next action

Run exact-head Poll, Native and Full on 04b1d4e7da4ac678ff96c094238768ec3b48b5cb and the docs-synchronized head. Inspect each new exact-source failure before changing code. Keep the output latch order assertion strict.

Coin/relay remain DENIED. Physical GPIO/electrical pulse recovery, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. PRODUCTION NO-GO.

No production sketch/header change, merge, rebase, force-push, flashing, reset, live payment, production migration, signing, release tag, deployment or cutover occurred.
