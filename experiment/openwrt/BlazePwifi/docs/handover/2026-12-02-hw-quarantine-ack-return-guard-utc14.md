# PHX-HARDWARE UTC14 — quarantine append/ack return guard regression

**Disposition:** scoped source-contract fix committed and exact-head Poll/Native verified; Full handover freshness repair committed here, exact-head Full pending. PR #400 remains OPEN / DRAFT / UNMERGED. PRODUCTION NO-GO.

## Identity and history

- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- PR: [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400)
- Branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- Base PR: #398 @ `cbe8e2f91178982865333366b93dbff1088003fb`
- IN_PROGRESS marker: `ad3694bf93d406308dc72224620cd8e74c59b9a8`
- Test-first commit: `05a2fd5f5237237a94b5645eb4db6313801b2a8b`
- Source-contract fix: `29c3bfd214171b145bcaa57ec41aae35502d743e`
- Exact tested source/docs head: `2b66b67adc1b8037260f0bdd1481fa1fb62f9152`

## Defect in the test contract

`persistCapturedCoinQuarantine()` performs a local diagnostic append, then acknowledges the in-RAM ISR queue. The previous source contract checked only that the append text occurred before the acknowledgement call. It did not prove that a failed append returned false, nor that acknowledgement failure propagated to the caller. Removing the append guard could therefore be accepted by the static source contract even though the runtime helper would then acknowledge data after an unsuccessful append.

## Test-first evidence

- Poll [#46906366779](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46906366779), exact-source job `143549514305`, intentionally FAILED with `unsafe capture mutation was accepted: quarantine-append-failure-not-propagated`.
- This is an expected RED demonstrating a false-negative in the prior source contract, not a runtime firmware failure.

## Implemented correction

- `coin_pulse_capture_source_contract.py` now requires:
  1. `fsReady` guard before append;
  2. failed `blaze_coin_quarantine::append(...)` returns false before acknowledgement;
  3. the result of `coinPulseCapture.acknowledge(...)` is returned to the caller;
  4. those operations remain in the required order.
- `coin_pulse_capture_fail_closed_mutations.py` adds:
  - `quarantine-append-failure-not-propagated`
  - `quarantine-acknowledgement-result-ignored`
- `coin_pulse_capture_admission_mutations.py` raises the minimum fail-closed/return mutation count from 9 to 11.
- `coin_pulse_capture_module_contract.py` and the Poll workflow path filter include this handover, with omission injection.
- No runtime `.ino/.h` source changed.

## Exact-head CI

At `2b66b67adc1b8037260f0bdd1481fa1fb62f9152`:

- Poll [#46907492314](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46907492314): **PASS 3/3**.
  - Exact-source job `143553566920`: PASS.
  - ESP32 PSA 3.3.13 job `143553566711`: PASS.
  - ESP32 PSA 4.0.0 job `143553566453`: PASS.
  - `CAPTURE_FAILURE_INJECTION_REJECTED cases=108`.
  - Both new quarantine mutations rejected on ESP8266 and ESP32.
  - Poll path coverage: required=21 / failure_injections=21.
  - Module boundary PASS.
  - Host queue scenarios: ESP8266=20 / ESP32=18.
  - Quarantine contract: boards=2 / mutations=9.
- Native [#46907492455](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46907492455), job `143553567399`: PASS — SIMULATED / LAB ONLY.
- Pre-sync Full [#46907492357](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46907492357), validation job `143554013241`: FAILED at handover freshness because the prior `PROJECT_HANDOVER.md` checkpoint ended at `106fe622ee4a9c869fe0113c0a60813672bf935b` and did not yet include source commit `29c3bfd...`. This narrow handover and canonical synchronization repair that freshness failure; a new exact-head Full is required. No target-matrix result from the pre-sync run is claimed here.

## Cross-role and production boundary

- PHX-CORE owns the authenticated register/poll response contract, canonical signed bytes and golden vectors.
- PHX-QA owns independent parity and critical financial/crypto test review.
- PHX-MASTER owns stack sequencing and release decisions.
- PHX-HARDWARE consumes only an approved shared contract.
- PR #283 current source no longer contains the original unconditional-clear pattern: failed append returns before `clearPending()`, but `quarantinePending()` has no active callsite. Current main register/poll still lacks the approved controller `response_sig` contract. No change to #283 was made.
- Coin admission and relay remain DENIED.
- Physical GPIO/electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak remain NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- Exact private Drive registry v11 bytes remain NOT RETRIEVED; no Google Drive connector was exposed. No substitute or promotion was used.

**NEXT EXACT ACTION:** run exact-head Poll/Native/Full on the canonical docs synchronization head, verify Full handover freshness, then preserve the controller parity blocker and coordinate CORE/QA/Master. No merge, flash, device reset, migration, release tagging or deployment.


---

# PHX-HARDWARE UTC15 — quarantine result call-site contract regression

**Disposition:** scoped Poll CI VERIFIED 3/3; Native SIMULATED / LAB ONLY; pre-sync Full blocked by expected handover freshness failure; production NO-GO. PR #400 remains OPEN / DRAFT / UNMERGED.

## Identity and exact changes

- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- PR: [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400)
- Branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- Starting docs head: `958ef2e2e3d1a8ee55dc6a536b3c195ff5f12020`
- IN_PROGRESS marker: `b4204e998638658df106c570b226ed541f5482e9`
- Test-first mutation commit: `b769ea708091ed28f8a7a506c555dfddb5019200`
- Per-board threshold commit: `b81df5cc88e0de448e16ea98746c93adc2b9c288`
- Source-contract fix: `ca5391882457121700e5679e07e2675c202d6a9d`

The previous source contract required that each disposition branch call `persistCapturedCoinQuarantine(...)` before fail-closed handling, but did not require that its boolean result be checked. A mutation that inverted `if (!persistCapturedCoinQuarantine(...))` to `if (persistCapturedCoinQuarantine(...))` was accepted.

The test-first mutation module now injects that inversion independently at all seven disposition branches:
1. queue overflow;
2. pending awaiting disposition;
3. admission denied;
4. multiple groups;
5. pending capacity;
6. target changed;
7. pending journal write failed.

The source contract now requires:
- the exact false-result condition;
- `failClosedCoinCaptureStorage()` in the false branch;
- the still coin-denied `failClosedCoinCapture()` path only in the successful local-diagnostic branch;
- branch return before any credit processing.

The per-board fail-closed/return mutation floor increased from 11 to 18. No runtime `.ino/.h` file changed.

## Test-first and exact-source evidence

- Expected RED: Poll [#46910810612](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46910810612), exact-source job `143565388797`, FAILED as intended with `unsafe capture mutation was accepted: quarantine-result-inverted-queue_overflow`.
- Fixed exact-head Poll: [#46911107584](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46911107584), PASS 3/3 at source SHA `ca5391882457121700e5679e07e2675c202d6a9d`.
  - Exact-source job `143566469630`: PASS.
  - ESP32 PSA 3.3.13 job `143566470049`: PASS.
  - ESP32 PSA 4.0.0 job `143566470224`: PASS.
  - Exact log: 122 capture mutation rejections total; all seven new result inversions rejected on both ESP8266 and ESP32.
  - Host scenarios ESP8266=20 / ESP32=18; blocked-poll model cases=5; drain-race model cases=1; quarantine contract boards=2 / mutations=9.
- Native [#46911107672](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46911107672), job `143566569037`: PASS — SIMULATED / LAB ONLY.
- Pre-sync Full [#46911107655](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46911107655): CI-0701 job `143566527606` PASS; validation job `143566782449` FAILED at Mandatory handover freshness because the canonical checkpoint still ended at `958ef2e...` before source commits `b769ea7...`, `b81df5c...`, and `ca53918...`. This is an expected freshness failure. No controller parity or target-matrix result is claimed from this pre-sync run.

## Safety, ownership and next action

- No runtime firmware, controller/API, coin admission, relay, finance, replay, signer, witness, migration, device, production or release behavior changed.
- PHX-CORE retains authenticated register/poll producer, canonical signed bytes, revision/freshness and golden vectors.
- PHX-QA retains independent controller parity and critical financial/crypto review.
- PHX-MASTER retains cross-role sequencing and release authority.
- Coin admission and relay remain DENIED.
- Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- Private Drive registry v11 bytes remain NOT RETRIEVED; no Google Drive read connector is exposed. No historical substitute was used.

**NEXT EXACT ACTION:** complete canonical handover synchronization and verify exact-head Poll/Native/Full; preserve the controller parity failure and request CORE/QA coordination. Do not merge, flash, reset, migrate, tag or deploy.


---

# PHX-HARDWARE UTC15 — exact-head CI reconciliation

**Current disposition:** scoped Hardware Poll CI VERIFIED 3/3; Native SIMULATED / LAB ONLY; Full terminal FAILURE at controller protocol parity with 14/14 target/platform jobs PASS; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.

## Exact tested head

- PR #400 tested docs/head: `8c768badd196462057185b1c7e2517eb948cac8e`
- Source/test commit: `ca5391882457121700e5679e07e2675c202d6a9d`
- Base PR #398: `cbe8e2f91178982865333366b93dbff1088003fb`

## Exact-head workflows

- Poll [#46911738221](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46911738221): PASS 3/3.
  - Exact-source `143568724971`
  - ESP32 PSA 3.3.13 `143568723998`
  - ESP32 PSA 4.0.0 `143568724724`
  - Log: 122 capture mutation rejections; seven new quarantine-result inversions rejected on both boards; host scenarios ESP8266=20 / ESP32=18; blocked-poll=5; drain-race=1; quarantine contract boards=2/mutations=9.
- Native [#46911738514](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46911738514), job `143568757980`: PASS — SIMULATED / LAB ONLY.
- Full [#46911738422](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46911738422):
  - CI-0701 job `143568738784`: PASS.
  - Mandatory handover freshness: PASS.
  - HND-0700: PASS.
  - Static validation, v0.3 foundation, admin security, config API and template gallery: PASS.
  - Controller protocol parity: FAILED, validation job `143568956841`, step 14.
  - All 14/14 target/platform jobs: PASS:
    | Target | Job |
    |---|---:|
    | Android | `143568956460` |
    | ESP32 | `143568956679` |
    | ESP8266 | `143568956740` |
    | Ruijie | `143568957156` |
    | x86_64 | `143568957168` |
    | Orange Pi Zero 3 | `143568957138` |
    | Orange Pi One | `143568957230` |
    | Orange Pi PC | `143568957326` |
    | Orange Pi PC Plus | `143568957016` |
    | Orange Pi PC2 | `143568957198` |
    | Orange Pi Zero | `143568957235` |
    | Orange Pi Zero 2 | `143568957148` |
    | Orange Pi Zero 2W | `143568957178` |
    | Orange Pi One Plus | `143568957140` |
  - Update bundle, v0.4 simulations, production signing, candidate gate, prerelease and release publication: SKIPPED after parity failure.

## Shared blocker and ownership

The live main controller parity script still requires `config_revision`. Main ESP8266 and ESP32 sketches each contain one; the current deny-only candidate sketches contain zero. The current main register/poll producer does not expose an approved controller `response_sig`. This is not authority to add a dummy revision, invent a signature, reuse member signatures or weaken assertions.

- CORE: authenticated register/poll producer, canonical signed bytes, revision/freshness, device/owner/window binding, protected freshness and golden vectors.
- QA: independent semantic parity and negative/deny-only review.
- MASTER: cross-role sequencing and release decision.
- HARDWARE: firmware consumer only after the shared contract is approved.

## Production boundary

No runtime `.ino/.h`, API, coin admission, relay, finance, replay, signer, witness, migration, device or production state changed. Coin and relay remain DENIED. Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. The exact private Drive registry v11 remains NOT RETRIEVED; no Google Drive read connector is exposed.

**NEXT EXACT ACTION:** CORE publishes the approved register/poll response contract and golden vectors; QA independently reviews it; HARDWARE then implements only the approved consumer and reruns exact-head tests. No merge, flash, reset, migration, release tagging or deployment.
