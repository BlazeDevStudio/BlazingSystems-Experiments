# PHX-HARDWARE — poll-window deferral (2026-12-01 UTC16)

## Status

PR [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) is OPEN / DRAFT / UNMERGED, stacked on PR #388 at 490c71e67c75a9c33b430759459d87689c7c244e.

- Branch: phoenix/hw-poll-window-deferral-20261201-utc16
- Source/test SHA: 95ca6c7d737f5b313b0698fa3117cfb675ccb6c0
- Firmware files: ESP8266 and ESP32 BlazePwifi Vendo sketches
- Host lab: poll_window_deferral_lab.py
- Workflow: phx-hw-poll-preflight-inhibit.yml

## Defect and correction

Both sketches perform a synchronous post("poll") before digitalRead(runCoinPin). The HTTP path can wait 3.5 seconds. The poll is now deferred unless insertMode is false, pendingPulses is zero, and pendingReady is false. While an active coin window or pending journal exists, the loop does not enter that blocking poll and continues through its coin-sampling path. The existing deny-before/after-poll and discarded response are preserved.

## Tests

- Initial RED: Push Poll #46466570604 / exact-source job 142016752874 failed because a mutation altered an earlier unrelated pendingPulses token.
- Correction: commit 95ca6c7 targets the exact guard expression.
- Final PR Poll #46466743238: exact-source 142017371619 PASS; ESP32 PSA 3.3.13 142017371641 PASS; ESP32 PSA 4.0.0 142017370915 PASS.
- Native Synthetic Journal #46466743316 / job 142017467146 PASS.
- Lab output: 8/8 mutation cases rejected; synthetic 2 ms loop / 40 ms pulse model observed 20 nominal samples; model-only.
- Full source-head #46466743405 was in progress at handover preparation; no Full pass is claimed.

## Boundaries

No config_revision, controller API, authentication, ISR, coin credit, relay enable, journal clear, NVS schema, finance, migration, signer, witness or COE destination change. No flash, device reset, live money, production migration, merge, tag or deployment. Coin/relay admission remains DENIED.

Physical GPIO/coin capture, electrical pulse/recovery, 150 power cuts, 30-device/24-hour soak, protected antirollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release acceptance remain NOT TESTED / NOT ACCEPTED.

## Next action

Finish exact-head Full validation on the docs-synchronized PR head. Preserve the CORE/QA-owned config_revision contract boundary; do not add a placeholder field or weaken QA assertions.


## Terminal Full result — 2026-11-30 UTC16 / 2026-12-01 Asia-Manila

Full #46467239008 completed FAILURE on docs head cda5f8199e55020af5228afca2d13706800a8fc8. HND freshness and CI-0701 passed; QA validation job 142019486260 failed at tests/controllers.sh due the unresolved config_revision producer/parity contract (candidate ESP8266/ESP32 each zero; current main each one). All 14/14 target/platform builds passed; all downstream update/simulation/signing/release/candidate/publication stages skipped. Focused Poll #46467239034 and Native #46467239066 passed. This terminal record is docs-only; run Full again on the new docs head. No physical acceptance or production readiness claim.
