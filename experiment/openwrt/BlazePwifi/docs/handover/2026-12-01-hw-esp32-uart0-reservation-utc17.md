# PHX-HARDWARE UTC17 — ESP32 UART0 runtime-pin reservation

**Recorded:** 2026-12-01T17:02Z  
**Master source:** [UTC16 ESP32 UART0 reservation report](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/blob/37558258b4468195f9aa75e4663ff6bfa32a7d92/coordination/phoenix/PHX_MASTER_UTC16_20261201_HW393_ESP32_UART0_RESERVATION_AND_COE26_REVALIDATION.md)  
**Task ID:** null (Master did not assign one)  
**Related P0 task:** PHX-HW-GPIO-PRE-NARROWING-GUARD-20261201T15Z-001  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard`  
**Exact source/test HEAD:** `75f42049b76948ed47ccb256fc68d9ca88b12cab`  
**Base:** #392@ `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e`

## Source change

ESP32 `validRuntimePins` now rejects GPIO1/TX and GPIO3/RX in coin, relay and LED positions because `Serial.begin(115200)` uses UART0 defaults. ESP32 `CoinPulseCapture::isSupportedCoinPin` also rejects both before interrupt mapping/attachment. GPIO2 remains accepted for the default LED-only role. No UART remap, controller API, finance or CORE change was made.

## Test-first and regression tests

- Test-first RED: commit `08e34f2`, Poll exact-source job `142818575789` failed because the ESP32 UART0 exclusions were absent.
- Source fix: `b626b8fbf0975d4d266768b6c40d66bdcc0fbbaa`.
- Mutation matcher correction: `55d9584` and `75f42049b76948ed47ccb256fc68d9ca88b12cab`; exact word boundaries avoid confusing GPIO1 with GPIO15.
- Runtime lab covers GPIO1/GPIO3 in all six runtime-role positions, combined-guard removal, and compiled `configureRuntimePins` with GPIO/pinMode counters requiring zero effects on invalid tuples.
- Capture lab requires exact GPIO1/GPIO3 tokens and mutation-tests removal of each guard on both boards.
- Compiled host test includes GPIO1/GPIO3 in the ESP32 invalid pin set; `begin()` must reject before mapping/attachment.

## Exact-head CI at `75f42049b76948ed47ccb256fc68d9ca88b12cab`

- Poll [#46697743199](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46697743199): **PASS 3/3** — exact source `142822365429`, PSA 3.3.13 `142822364907`, PSA 4.0.0 `142822365339`.
- Native [#46697743289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46697743289): **PASS**, job `142822472575`.
- Full [#46697743151]: CI-0701 PASS; mandatory handover freshness failed because this source/test HEAD was not yet recorded; target/platform matrix **14/14 PASS**. The prior docs-head Full #46695204187 passed freshness/HND-0700 and failed QA-owned Controller parity step 14; 14/14 targets passed.

## Disposition

GPIO UART0 exclusion: **CI VERIFIED / HOST ONLY**. Independent QA verification: **PENDING**. Physical serial-line/electrical behavior, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and release signoff: **NOT ACCEPTED**. Coin/relay DENIED. HARDWARE ACCEPTED NO. PRODUCTION READY NO-GO.

**Next exact action:** rerun exact-head Poll/Native/Full on the docs successor; confirm handover freshness and HND-0700 pass, then allow Full to reach the QA-owned parity gate. Request independent QA verification. Keep #393 DRAFT; no merge, flash, reset, migration, signing, release or deployment.
