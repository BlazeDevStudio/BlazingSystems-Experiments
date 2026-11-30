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


## UTC17 — source-linked poll deadline, uint32 rollover and cadence model

The prior schedule fixture counted a 40 ms pulse at 1000 ms, before the 1500 ms poll-due threshold; that did not demonstrate that the guard prevented a 3.5 s blocking poll from swallowing a pulse. The revised fixture places the pulse at 2000 ms and drives the simulated loop through the same `should_poll` predicate checked against both production loop bodies.

The final model also verifies the exact `millis()-lastPoll>1500` source expression, `uint32_t lastPoll` declaration, the 1500/1502 ms boundary, uint32 rollover, pending-pulse and pending-ready deferral, idle poll blocking, and the next poll deadline after a 3.5 s call. An always-poll mutation demonstrates zero samples where the guarded active-window schedule preserves all 20 synthetic samples. This remains a host model, not GPIO timing or hardware acceptance.

Test-first evidence:
- RED [#46471347207](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46471347207), exact-source `142033704515`: missing schedule helper, expected failure before helper implementation.
- RED [#46472365714](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46472365714), exact-source `142037342402`: inclusive `>=1500` boundary mutation was accepted before the source contract was added.
- GREEN [#46471888229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46471888229): 3/3 exact-source and ESP32 PSA builds.
- GREEN [#46472468903](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46472468903): 3/3 exact-source and ESP32 PSA builds; 12 guard/interval mutations rejected.
- GREEN [#46472834732](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46472834732): 3/3; exact-source `142039005103`, PSA 3.3.13 `142039005739`, PSA 4.0.0 `142039005921`; 14 mutations rejected, uint32 rollover and 20/20 synthetic samples pass.

The cadence scenario is added in the co-commit with this handover. Its exact-head Poll and Full results are pending. No production firmware, controller API, financial path, QA-owned file, journal schema or COE destination changed. Coin/relay admission remains DENIED; physical acceptance and production readiness remain NO-GO.


## Terminal docs-head Full result — UTC18 / 2026-11-30T18:40:55Z

Master task: `PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001` (Hardware subtask: terminal status reconciliation).

- PR #389 remains OPEN / DRAFT / UNMERGED at docs HEAD `f7c8f47b55dc0e40ad139669d1b68a7ddb839ab9`; source/test `66c16bc59841c62bc640fcf7ea04fe3714a2629c`; runtime guard `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`; parent #388@`490c71e67c75a9c33b430759459d87689c7c244e`.
- Poll [#46483285385](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46483285385) exact-source `142076039859`, ESP32 PSA 4.0.0 `142076039492`, PSA 3.3.13 `142076040066`: PASS 3/3.
- Native [#46483285361](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46483285361), job `142079287498`: PASS.
- Full [#46483285454](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46483285454) terminal FAILURE: CI-0701 `142076076679`, HND freshness/HND-0700 pass; validation `142076393548` fails step 14, Controller protocol parity; all 14/14 target/platform jobs pass. The candidate sketches each have zero `config_revision`; current main has one on each board. Downstream update/simulation/signing/release/candidate/publication skipped.
- This is CORE producer-contract and QA parity work. Hardware did not add a dummy field, modify QA assertions, or change firmware runtime. Coin/relay remain DENIED.
- Poll-window raw-sample result remains SIMULATED only. Physical GPIO/pulse/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. HARDWARE ACCEPTED NO; PRODUCTION NO-GO.
- No source/runtime, API, finance, NVS schema, signer, witness, migration, physical flash, device reset or COE destination changed in this status reconciliation.

**Next exact action:** CORE publishes authenticated `config_revision` semantics and golden vectors; QA reconciles parity; MASTER confirms the first-pulse architecture; Hardware implements only after that review.


## Exact docs-head Full result — UTC18 / 2026-11-30T18:48:33Z

Tested docs HEAD: `f1d4ed50a47d04bb70f7c1080c8ac5a6c4e787e5`; source/test `66c16bc59841c62bc640fcf7ea04fe3714a2629c`; runtime guard `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`; parent #388@`490c71e67c75a9c33b430759459d87689c7c244e`.

- Push Poll [#46487742073](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46487742073) PASS 3/3; PR Poll [#46487758921](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46487758921) PASS 3/3; Native [#46487758740](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46487758740), job `142091801509`, PASS.
- Full [#46487758878](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46487758878) terminal FAILURE: CI-0701 `142091804474` and HND freshness/HND-0700 pass; validation `142091955461` fails step 14 Controller protocol parity; all 14/14 target/platform jobs pass; downstream update/simulation/signing/release/candidate/publication skipped.
- Candidate ESP8266/ESP32 each have zero `config_revision`; current main has one per board. CORE owns producer semantics; QA owns parity. No dummy field or assertion weakening.
- The first-pulse gap remains SIMULATED; coin/relay DENIED. Physical pulse/GPIO/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak NOT TESTED. HARDWARE ACCEPTED NO; PRODUCTION NO-GO.

This is a terminal result for `f1d4ed50a47d04bb70f7c1080c8ac5a6c4e787e5`. The commit containing this report is docs-only and requires independent exact-head CI; parent results are not transferred.
