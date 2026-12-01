# PHX-HARDWARE UTC15 — GPIO lab mutation-anchor follow-up

**Recorded:** 2026-12-01T15:50Z  
**Task:** PHX-HW-GPIO-PRE-NARROWING-GUARD-20261201T15Z-001  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard  
**Base:** #392 at c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e  
**Current source/test SHA:** 4c35694acd3b3724b36608de01c4719f5b56a55a

## Scope

This is a follow-up to the GPIO pre-narrowing guard work already present in the live #393 branch. Two successive Poll failures exposed stale/incorrect Hardware-owned mutation anchors. The current commits modify lab assertions only; no production firmware behavior changed.

## Corrections

- 2d926703f681c1955030190a8d73079927b6995b: recognizes ESP32 saveConfig(candidate) as a persistence call and adds a persistence-call-removal mutation.
- 2f129c79290a161c4ae3e8574cade422af61b2d0: removes the GPIO-invalid return specifically after the GPIO 400 response, rather than deleting the earlier timing-validation return.
- 4c35694acd3b3724b36608de01c4719f5b56a55a: updates the ESP32 timing-lab boot-deny mutation regex to match the current runtimePinConfigValid fail-closed branch and checked coinPulseCapture.begin() branch while preserving them when the deny call is removed.

## Evidence and failure interpretation

- Poll #46682950903 at docs head da4a6f failed in the GPIO lab because the first-return mutation removed the timing-validation return rather than the GPIO-invalid return. The actual GPIO-invalid return remained. This was a test-harness false negative.
- Poll #46683414347 and #46683429356 at source head 2f129c failed in esp32_timing_bounds_lab.py because its deny-removal regex expected the old direct begin() startup sequence. The current setup still calls denyRemoteControl() before setupPortal()/connectSta(); validate_boot_fail_closed_contract() passed before the stale mutation-anchor check failed.
- Native #46683429276 at 2f129c: PASS.
- Full #46682965230 at da4a6f: CI-0701 and handover freshness PASS; validation fails QA-owned Controller protocol parity at step 14. Nine of 14 target jobs passed and five were cancelled after validation failure.
- Full #46683430045 at 2f129c: mandatory handover freshness failed at step 3 because docs had not yet been synchronized to 2f129c. Target jobs were still in progress; no parity or complete target-matrix result is claimed.

## GPIO source contract already present in #393

Both sketches parse raw decimal GPIO values into wide integers before any ESP8266 uint8_t assignment, enforce board maxima, reject invalid role maps before Wi-Fi verification/persistence, and validate runtime pins before GPIO writes/pinMode. ESP8266 additionally rejects flash-reserved pins, boot straps, UART0 pins and GPIO16 as the coin INPUT_PULLUP input while allowing GPIO16 for relay/LED. Both CoinPulseCapture headers retain supported-pin domain checks.

This remains source/host evidence, not physical acceptance.

## Next exact action

Synchronize SHA 4c35694acd3b3724b36608de01c4719f5b56a55a into the Hardware handover and append-only ledger (done in this docs commit), then run exact-head Poll/Native/Full. If Poll passes and Full reaches controller parity, route the producer contract to CORE and semantic assertion to QA. Do not add placeholder config_revision or weaken assertions.

Coin/relay remain DENIED. Physical GPIO/electrical pulse recovery, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. PRODUCTION NO-GO.

No merge, rebase, force-push, flashing, device reset, live payment, production migration, signer provisioning, release tagging, deployment or cutover occurred.
