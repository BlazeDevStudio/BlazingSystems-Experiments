# PHX-HARDWARE — validated coin interrupt attachment

**Recorded:** 2026-12-01T13:56:00Z

**Task:** PHX-HW-INTERRUPT-ATTACH-FAIL-CLOSED-20261201T13Z-001  
**Role:** PHX-HARDWARE  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard  
**HEAD:** f5a7943040d7142d20e323979fb516c207968e13  
**Stack base:** #392@c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e

## Source changes

- CoinPulseCapture::begin() returns bool and validates negative pins, null ISR handlers and negative interrupt mappings.
- The queue retains the resolved interrupt ID; invalid re-attachment detaches the previous ISR using that stored ID and preserves already queued timestamps.
- Both ESP8266 and ESP32 setup paths check the result and call the existing failClosedCoinCapture() helper on failure.
- Source guard and host tests cover invalid pin, null handler, unmapped mapping and preservation of a queued edge on failed re-attachment.
- Host harness remains outside Arduino sketch package directories. Runtime: 8 scenarios per board. Source failure injection: 46 total rejections, 23 per board.

## Test-first and CI evidence

- RED Poll [#46660141823](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46660141823), exact-source job 142687165516: expected failure because old header had no bool begin() definition.
- Source fix commit: 499fa5662461072977a0de56de7f9f50a5d3c65c.
- Test harness corrections: ba7be1ae0a25cc02048e86d53657000e5528a00c, 28b77e2001fe45373b686039092c2fe4a6ec0404, fbd25cfe21e7da607776f6e8f5b27fea8d3cf4c3, 50862e3c3589fdb42ce200f7998e2c11ae881dad, 3bf1bf83df3c62876ecbd6a754149366b3ecdff6, f5a7943040d7142d20e323979fb516c207968e13.
- Exact-head Poll [#46661603156](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46661603156): **3/3 PASS** — exact-source 142692352210; PSA 3.3.13 142692352826; PSA 4.0.0 142692353120.
- Native [#46661603121](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46661603121): **PASS**, job 142692424137.
- Pre-sync Full [#46661603227](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46661603227): CI-0701 PASS; handover freshness failed at job 142692659249 step 3 because docs did not yet include this head. Downstream validation skipped. This is not a controller-parity result; Full must be rerun after this sync.

## Safety, blockers and next action

No protocol, financial, journal, receipt, replay, HMAC, credit, relay or migration contract changed. Invalid attachment fails closed. attachInterrupt() returns void, so actual Arduino-core attachment success is not proven by this precondition check. Host tests are not physical hardware acceptance.

Coin and relay remain DENIED. Physical GPIO/electrical acceptance, 150 power cuts, 30-device/24-hour soak remain NOT TESTED. Controller parity, protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain open.

**Next exact action:** run exact-head Poll/Native/Full after this documentation sync; then wait for CORE's authenticated producer contract and QA semantic parity plus MASTER stack selection before further Hardware consumer/API work.


## PHX-HARDWARE UTC13 — Full terminal readback (2026-12-01T14:02:30Z)

- Full [#46662151449](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46662151449) reached terminal **FAIL** at exact docs/source HEAD 7d06a168ed1308255c0f6f1bd69a5d82a02883f3. CI-0701 job 142694523290 PASS; mandatory handover freshness PASS at validation job 142694661864 step 3; controller protocol parity FAIL at step 14 in that validation job. All **14/14 target/platform jobs PASS**: Android, ESP8266, ESP32, x86_64, Orange Pi One, Zero 3, PC, Ruijie and optional board jobs. Update bundle and V04 simulations were skipped after validation failure.
- The parity gate invokes tests/controllers.sh, blob 53a7af25fdee9a650e10e870c4204e0fb43239c6, line 21: lexical grep for config_revision. Current candidate sketch blobs ea2b30579fb26086c5a9ce0182933f3f66b966a7 / 44632fa8c978e47ed6a72fac5b7adc4be07429d9 contain 0 occurrences; main blobs bfb94920eb0a189ca01d52e5443954fa133f5423 / 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0 contain 1 each. This is a CORE/QA contract dependency, not fixed by this Hardware PR.
- No firmware/source code changed after 7d06a168; this terminal update is documentation-only. Poll [#46662151303](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46662151303) remains 3/3 PASS and Native [#46662151506](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46662151506) PASS at 7d06.
- Task-local result: interrupt attachment hardening is **CI VERIFIED**, not HARDWARE ACCEPTED. Coin/relay DENIED. Physical GPIO/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- Next exact action: CORE publishes authenticated controller producer semantics and golden vectors; QA independently validates parity; MASTER confirms canonical stack; HARDWARE implements only the approved consumer contract.
