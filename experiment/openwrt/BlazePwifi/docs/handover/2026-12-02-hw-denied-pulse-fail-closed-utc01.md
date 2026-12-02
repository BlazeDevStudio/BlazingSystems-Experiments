# PHX-HARDWARE UTC01 — unexpected coin pulse while admission is denied

**Recorded:** 2026-12-02T01:46Z  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Role:** PHX-HARDWARE  
**Task ID:** null (no Master task ID assigned)  
**PR:** [#397](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/397) — OPEN / DRAFT / UNMERGED  
**Parent:** [#396](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/396) at `460cb25bab8f39df06cbc823be48a92c19dc3710`  
**Branch:** `phoenix/hw-first-pulse-capture-restack-denied-pulse-latch-20261202-utc01`  
**Source/test fix:** `c501f3c5226e3dfd27f33341250dfaa5c7bae41f`  
**Latest source/docs predecessor:** `533fbef32ac936bfe971f3e7e63c56248e60e196`

## Source-audited hazard

Both Vendo sketches drained timestamped ISR edges captured while the synchronous idle poll blocked the main loop. When `insertMode` was false, storage was unavailable, or no active target existed, the processor logged the edges as “not credited” and returned without latching a fault. The existing blocked-poll model independently reproduces a 40 ms pulse falling entirely inside the 3.5 s idle-poll window as a raw-loop sample gap; this is MODEL_ONLY, not physical evidence.

## Test-first and implementation

- Test-only RED commit: `277f63ef0226ff39074cc0be9210d7a1edb0da23`. Poll [#46789427587](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46789427587), exact-source job `143147775487`, failed as intended because the denied-admission branch did not call `failClosedCoinCapture()`.
- Firmware fix: `c501f3c5226e3dfd27f33341250dfaa5c7bae41f`. ESP8266 and ESP32 now log the edge/group counts, call the existing fail-closed helper and return. That helper marks storage unavailable, sets the pending deny latch, calls `denyRemoteControl()`, and records the reason on Serial.
- Mutation-count correction: `01103cdeba9e8cb771968d7da2ac346b43f9ff64` (24 cases per board).
- Blocked-poll comment clarification: `533fbef32ac936bfe971f3e7e63c56248e60e196`.

This is a deny-only fault latch. It does not credit, transmit, ACK, or create a pending financial event. It does **not** create a durable quarantine record; the diagnostic is serial-only and cannot be treated as persistent evidence after power loss.

## Exact-head CI

At source/docs predecessor `533fbef32ac936bfe971f3e7e63c56248e60e196`:

- Push Poll [#46789838642](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46789838642): **3/3 PASS** — exact-source `143149151902`, ESP32 PSA 3.3.13 `143149151568`, ESP32 PSA 4.0.0 `143149152001`.
- PR Poll [#46789846815](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46789846815): **3/3 PASS** — exact-source `143149179057`, PSA 3.3.13 `143149179352`, PSA 4.0.0 `143149178642`.
- Exact-source output: `CAPTURE_FAILURE_INJECTION_REJECTED cases=48`; `COIN_PULSE_CAPTURE_CONTRACT_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED`.
- Host queue tests: ESP8266 10/10 scenarios; ESP32 8/8 scenarios. Blocked-poll model 5 cases and drain-race model 1 case passed.
- Native synthetic journal gate [#46789846828](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46789846828), job `143149178720`: PASS.
- Pre-doc Full [#46789846868](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46789846868) failed mandatory handover freshness before validation/parity. Target jobs were still running; no Full target matrix is claimed. A new docs-head Full is required after this handover commit.

## Ownership and safety

- Only Hardware-owned ESP8266/ESP32 sketch branches and Hardware-owned capture source-contract/mutation tests changed.
- PHX-CORE owns authenticated controller producer/response contract and financial journal semantics; PHX-QA owns independent deny-only controller parity. No shared API or financial schema changed.
- No durable quarantine, migration, signer, witness, relay enable, production flash, device reset, live money, release tag, merge or deployment.
- Coin and relay remain DENIED. Physical GPIO/electrical recovery, LittleFS power-loss behavior, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

## Next exact action

Run a fresh Full workflow at the documentation-synchronized head, then request PHX-QA/CORE review of the deny-only pulse disposition. Do not add a fake controller revision field or alter the shared authentication contract.


## Full integration terminal result — docs head 71344c17222984c9456711626d44e7b39cde57bf

- Full [#46790394219](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46790394219) completed **FAILURE** at Controller protocol parity, validation job `143151140124`, step 14 (`tests/controllers.sh`). Mandatory handover freshness, HND-0700, CI-0701, form decoding, static validation, v0.3 foundation, admin security, config API and template gallery passed.
- Target/platform builds: **14/14 PASS**. ESP8266 `143151140043`, ESP32 `143151140116`, Android `143151140097`, Ruijie `143151140402`, Orange Pi Zero 3 `143151140410`, x86_64 `143151140413`, plus all optional matrix targets passed.
- Downstream update bundle, V04 simulations, signing handoff, candidate, release and publication were skipped after controller parity failure. This is not a release or hardware acceptance result.
- PHX-QA owns the deny-only controller parity assertion; PHX-CORE owns authenticated controller response semantics and golden vectors. Do not insert placeholder fields or reuse member signatures.


## Latest docs-head Full terminal result — 5bad42f6e16aeef221e67accf6f0f4c7cba54deb

- Full [#46791047185](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46791047185) completed **FAILURE** at Controller protocol parity, validation job `143153356877`, step 14 (`tests/controllers.sh`). Mandatory handover freshness and preceding checks passed.
- Target/platform matrix: **14/14 PASS**, including Android job `143153356950`, ESP32 `143153357087`, ESP8266 `143153357182`, x86_64 `143153356969`, Orange Pi Zero 3 `143153356984`, Ruijie `143153357044`, and all optional Orange Pi jobs.
- Update bundle, V04 simulations, signing, candidate, release and publication were skipped after parity failure. This is not production release or hardware acceptance evidence.
- PHX-QA owns the deny-only controller parity assertion; PHX-CORE owns authenticated controller response semantics and golden vectors. No placeholder field or member signature was added.


## PHX-HARDWARE UTC02 — denied-pulse fallthrough regression guard

**Status: IN PROGRESS / PR #397 DRAFT / UNMERGED**  
**Branch:** `phoenix/hw-first-pulse-capture-restack-denied-pulse-latch-20261202-utc01`  
**Current source/test head:** `a1fe2414f2b7520521738408b10b1b273a2b6f35`  
**Parent:** #396 at `460cb25bab8f39df06cbc823be48a92c19dc3710`

### Finding and bounded change
The existing ESP8266/ESP32 denied-admission branch already calls `failClosedCoinCapture()` and returns. The source contract only required the helper call, however, so a mutation that removed the return was accepted and could permit fallthrough into later pending-pulse processing. This is a **regression-test gap**, not a newly discovered live firmware defect.

- Test-first RED commit: `09c93cb445233f04cd5ae11d10da2a51d8fcb0d9`.
- RED Poll [#46793021748](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793021748), exact-source job `143159986422`: expected failure, `unsafe capture mutation was accepted: denied-pulse-fallthrough-after-fail-closed`.
- Guard fix commit: `a1fe2414f2b7520521738408b10b1b273a2b6f35`. The source contract now requires the denied branch to call `failClosedCoinCapture()` and execute `return;` before the block ends. The mutation harness removes that return and expects rejection; count is now 25 per board.
- Exact-source output on the fix head: `CAPTURE_FAILURE_INJECTION_REJECTED cases=50`; blocked-poll model 5 cases; drain-race model 1 case; `COIN_PULSE_CAPTURE_CONTRACT_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED`.
- Push Poll [#46793134903](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793134903): exact-source job `143160383746` PASS; PSA 3.3.13 `143160383372` PASS; PSA 4.0.0 `143160383733` PASS.
- PR Poll [#46793140569](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793140569): exact-source `143160403570`, PSA 3.3.13 `143160404073`, PSA 4.0.0 `143160403867`; **3/3 PASS**.
- Full pre-handover runs: push [#46793135168](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793135168), validation job `143160583566`, and PR [#46793140609](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793140609), validation job `143160653347`, both failed mandatory handover freshness at step 3 because this source/test SHA had not yet been recorded. Target jobs were not terminal at readback; no target matrix result is claimed.
- Previous c87a0a58 Full [#46791571240](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46791571240) failed at QA-owned Controller parity after 14/14 target builds, but that is predecessor evidence and is **not transferred** to the new source head. Native synthetic gate was not rerun on this source head.

### Scope, safety and process correction
Only `coin_pulse_capture_source_contract.py` and `coin_pulse_capture_mutations.py` changed in this task. The two firmware sketches already contain the required return and were not modified. No controller API, journal, durable quarantine, finance, signer, witness, migration, relay-enable or positive coin-admission behavior changed. Coin/relay remain DENIED; serial diagnostics remain non-durable; physical acceptance remains NOT TESTED.

Process correction: the initial test-only RED commit preceded the required IN-PROGRESS handover marker. This checkpoint records that sequencing deviation retrospectively; no runtime firmware or financial state was changed. Subsequent work follows marker-first change control.

### Next exact action
PHX-QA and PHX-CORE review the deny-only pulse disposition and resolve Controller protocol parity through an approved authenticated controller response contract and golden vectors. HARDWARE must not add a placeholder `config_revision`, reuse member signatures, or alter shared API/financial schema. Keep #397 DRAFT/unmerged; physical acceptance remains NOT TESTED.


## Terminal docs-head CI reconciliation — 2026-12-02T02:22:27Z

The predecessor docs head `e662b4b3669b13325f57808d1f27710059f6a89f` is now terminally reconciled:

- Push Poll [#46793507638](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793507638): **PASS 3/3** — exact-source `143161690424`, ESP32 PSA 3.3.13 `143161690904`, PSA 4.0.0 `143161690981`.
- PR Poll [#46793514450](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514450): **PASS 3/3** — exact-source `143161715826`, ESP32 PSA 3.3.13 `143161716175`, PSA 4.0.0 `143161716332`.
- Native synthetic [#46793514353](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514353), job `143161716742`: **PASS** (synthetic only).
- Full [#46793514372](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514372): **terminal FAILURE** at Controller protocol parity, validation job `143161935468`, step 14 (`tests/controllers.sh`, exit 1). CI-0701 docs sync job `143161843912` passed; mandatory handover freshness and validation steps 3–13 passed.
- Target/platform jobs: **14/14 PASS** — ESP8266 `143161935305`, ESP32 `143161935351`, Android `143161935364`, Orange Pi PC `143161935441`, x86_64 `143161935495`, Orange Pi Zero 3 `143161935522`, Orange Pi One `143161935530`, Ruijie `143161935536`, optional Orange Pi PC2 `143161935564`, Zero 2 `143161935567`, One Plus `143161935574`, PC Plus `143161935664`, Zero 2W `143161935678`, and Zero `143161935719`.
- Update bundle, V04 simulations, Android emulator, signing handoff, candidate, release and publication jobs were skipped after the parity failure. This is not a successful Full integration run or a release.

### Current-boot latch limitation

Both sketches' `failClosedCoinCapture()` currently sets `fsReady=false` and `pendingReady=true`, calls `denyRemoteControl()`, then prints a Serial diagnostic. The latch is **in-memory/current-boot only**. The denied pulse does not create a durable quarantine record; a reboot cannot recover that pulse from this latch. Serial output is not durable evidence. Manual reconciliation is required; no credit, ACK, replay receipt or witness proof is created.

### Controller parity ownership

The unchanged `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision`; the current ESP8266 and ESP32 sketch blobs `979f5620dc360c3f705a8892b125ff4c8a00c01f` and `35f98c19d7661e2e8684b8036a5d36acf6e250c6` contain zero occurrences. PHX-QA owns the deny-only assertion; PHX-CORE owns the authenticated producer contract and golden vectors. No placeholder field or member-signature substitution is permitted.

**Classification:** source/contract Poll CI VERIFIED; synthetic Native CI VERIFIED; target/platform matrix CI VERIFIED 14/14; Full integration BLOCKED/FAILED at parity; physical GPIO/electrical acceptance NOT TESTED; HARDWARE ACCEPTED NO; PRODUCTION READY NO-GO. Coin and relay remain DENIED.

The above evidence applies to predecessor docs head `e662b4b3669b13325f57808d1f27710059f6a89f` and source/test head `a1fe2414f2b7520521738408b10b1b273a2b6f35`. This documentation reconciliation will trigger a fresh exact-head Poll/Full; no result is claimed for the successor until those runs complete.

### BLAZE-COMMS/1 — PHX-HW-20261202T02Z-DENIED-PULSE-RETURN-GUARD-001
```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T02Z-DENIED-PULSE-RETURN-GUARD-001",
  "from": "PHX-HARDWARE",
  "to": [
    "PHX-MASTER",
    "PHX-QA",
    "PHX-CORE"
  ],
  "type": "PROGRESS",
  "priority": "P1",
  "task_id": null,
  "branch": "phoenix/hw-first-pulse-capture-restack-denied-pulse-latch-20261202-utc01",
  "base_sha": "460cb25bab8f39df06cbc823be48a92c19dc3710",
  "scope": [
    "PR #397 exact-head CI reconciliation",
    "experiment/openwrt/BlazePwifi/docs/handover/2026-12-02-hw-denied-pulse-fail-closed-utc01.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md"
  ],
  "status": "BLOCKED",
  "evidence": [
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/397",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/a1fe2414f2b7520521738408b10b1b273a2b6f35",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793507638",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514450",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514353",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46793514372"
  ],
  "blockers": [
    "Full integration fails QA-owned Controller protocol parity at validation step 14.",
    "CORE must publish the authenticated controller response contract and golden vectors; QA must independently validate deny-only parity.",
    "The denied-pulse latch is current-boot and non-durable; no quarantine/replay/witness proof exists.",
    "Physical GPIO/electrical acceptance, 150 power cuts, and 30-device/24-hour soak are NOT TESTED.",
    "Private Google Drive registry v11 remains NOT_RECOVERED."
  ],
  "next_action": "QA/CORE resolve the authenticated controller contract and deny-only parity; then HARDWARE revalidates the approved consumer boundary and exact-head CI without enabling coin or relay admission.",
  "updated_utc": "2026-12-02T02:22:27Z"
}
```

