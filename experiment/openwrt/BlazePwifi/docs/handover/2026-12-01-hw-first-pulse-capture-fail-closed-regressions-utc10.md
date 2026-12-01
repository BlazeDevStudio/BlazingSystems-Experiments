# PHX-HARDWARE UTC10 — timestamped capture fail-closed regression expansion

Recorded: 2026-12-01T10:54Z



## PHX-HARDWARE UTC10 — timestamped capture fail-closed regression expansion (2026-12-01T10:54Z)

**Task:** PHX-HW-FIRST-PULSE-RESTACK-20261201T09Z-001  
**PR:** [#392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-20261201-utc09`  
**Base:** #389 at `32547c0ca8d5d64894df95423edcbd19878528f6`  
**Source/test head:** `8321a04b5f5e14855dbab03a8e6cd2bb38da9a6a` (fail-closed contract regex correction `8321a04b5f5e14855dbab03a8e6cd2bb38da9a6a`).

### Work completed

- Preserved the clean #392 restack from current #389; #391 remains untouched historical review material.
- Both ESP8266 and ESP32 sketches use a fixed 20-event buffer with an individual timestamp per accepted edge. Startup order is `configureRuntimePins → denyRemoteControl → coinPulseCapture.begin → setupPortal/connectSta`.
- Loop-side grouping uses captured edge timestamps. A multi-group batch before prior journal reconciliation fails closed rather than merging two separate bursts into one pending record. Events captured during an unauthenticated/idle deny-only poll are discarded and never credited.
- Extended `coin_pulse_capture_contract.py` to require fail-closed handling for target/session mismatch, pending-journal write failure and pending capacity, and to verify the shared failure helper denies outputs. Added mutation checks for all four weakened paths.
- The first test-contract attempt `e70a3a09b2a6182d74862339af34de8d9c0add38` failed due double-escaped Python regex literals (test-harness syntax error). Corrected in `8321a04b5f5e14855dbab03a8e6cd2bb38da9a6a`; this was not a firmware compile/runtime failure.

### Exact CI evidence at source/test head 8321a04

- Poll [#46630927041](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46630927041): exact-source job `142584936642` PASS; ESP32 PSA 4.0.0 job `142584936144` PASS; ESP32 PSA 3.3.13 job `142584936658` PASS — **3/3 PASS**.
- Capture contract output: `CAPTURE_FAILURE_INJECTION_REJECTED cases=26` (13 per board); `TWO_BURST_BLOCKED_POLL_MODEL_PASS edges=4 groups=2 group_sizes=2,2 credited=0 MODEL_ONLY=1`; queue accepts 20 and latches overflow on 21; debounce rollover model PASS. The exact-source job also passed ledger-prefix verification and all other Hardware host contracts.
- Native Synthetic Journal [#46630927070](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46630927070), job `142584936260`: PASS.
- Full [#46630927077](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46630927077): validation job `142585230155` failed step 3, Mandatory handover freshness, because this Project Handover had not yet been synchronized after the source/test changes. At last inspection, 5/14 target jobs had passed and 9 were still running; no controller-parity result is claimed for this run because validation stopped at the freshness gate.
- Prior docs-head Full [#46627588761](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46627588761) likewise failed freshness; all 14/14 target/platform jobs passed there, but that result is not transferred to this SHA.

### Remaining integration and safety gates

- Candidate ESP8266/ESP32 controller sketches still lack the CORE-owned authenticated `config_revision` producer contract required by QA. No dummy field or weakened assertion was added.
- Master architecture §7.50 requires physical GPIO/electrical acceptance, 150 real power cuts and a 30-device/24-hour soak separately from this host model. These remain NOT TESTED.
- Protected signer/witness, anti-rollback authority, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- #239 Phase-A deny, #254 ControllerAuthV1Lab and #283 parallel sketch work remain separate OPEN/DRAFT/UNMERGED lineages. Master has not authorized a canonical stack merge.
- Coin admission and relay admission remain DENIED. No flash, reset, live payment, production migration, signer provisioning, release, deployment or cutover.
- Private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` remains unavailable: exact-title Library search did not return the JSON and no Google Drive file-read connector is exposed. The November 9 checkpoint references the canonical Drive ID but is not a substitute for the registry.
- Canonical `CHANGE_LEDGER.md` remains unchanged at blob `011a47f9c4000aee53fc32e3020b6102bec15b0e`. The GitHub file-content endpoint returned an empty body for this >1 MB blob, including ranged reads; it was not overwritten or reconstructed. The exact-source append-only ledger verifier passed against the PR base.

**Classification:** capture source and host contract CI VERIFIED at exact-source job; two-burst and queue models SIMULATED; Poll 3/3 and Native PASS; Full blocked at handover freshness; HARDWARE ACCEPTED NO; PRODUCTION READY NO.

**Next exact action:** rerun exact-head Poll/Native/Full after this documentation synchronization; retain controller parity as CORE/QA-owned; keep coin and relay denied.

