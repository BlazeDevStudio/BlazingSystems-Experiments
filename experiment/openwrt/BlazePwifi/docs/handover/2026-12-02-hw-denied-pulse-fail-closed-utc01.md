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
