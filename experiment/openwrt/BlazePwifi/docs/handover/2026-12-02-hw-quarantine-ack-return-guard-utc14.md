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
