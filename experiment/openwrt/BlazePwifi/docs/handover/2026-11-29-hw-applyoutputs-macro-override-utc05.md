# PHX-HARDWARE UTC05 — reject applyOutputs preprocessor neutralization

**Role:** PHX-HARDWARE  
**Task:** Issue #177 — P0 coin pulse missed during synchronous ESP Vendo poll  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354 at `fc842342596786e072630179acfbbc4feeb2ba02`  
**Source/test commit:** [94fbfdbd2a499dc914689824092d0bbd3352c5c0](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/94fbfdbd2a499dc914689824092d0bbd3352c5c0)  
**Test-first RED commit:** [d31dd56c4990ea3650f0763f14046824c984576e](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/d31dd56c4990ea3650f0763f14046824c984576e)

## Proven gap

The fail-closed `denyRemoteControl()` function clears admission flags and calls `applyOutputs()` to drive relay/LED outputs OFF. A function-like preprocessor macro inserted after the real `applyOutputs()` definition but before `denyRemoteControl()` can rewrite that call to a no-op. The prior poll contract rejected macro replacement of `denyRemoteControl`, but did not reject replacement of `applyOutputs`. The lexical pre-poll and post-poll deny calls could therefore remain present while the physical output refresh inside the deny function was neutralized.

## Actual source/test changes

- `poll_preflight_inhibit_lab_contract.py`: reject `#define` and `#undef` directives for both `denyRemoteControl` and `applyOutputs`, including continued preprocessor lines.
- `poll_preflight_inhibit_lab_cases.py`: inject the `applyOutputs() ((void)0)` function-like macro on both ESP8266 and ESP32.
- Compile the actual extracted `applyOutputs()` and `denyRemoteControl()` bodies with the macro active only while the deny function is defined, then `#undef` before `main()`. The unsafe relay/admission state is rejected at expected exit code 19.

No production `.ino` source, CORE API, QA-owned assertion, pending disposition, coin admission, relay admission, or financial behavior changed.

## Exact-SHA CI evidence

### RED — valid test-first failure

- Poll [#46230872191](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46230872191), job `141246139272`: **FAIL as intended** at ESP8266 because the old contract accepted the injected `applyOutputs` macro override. This demonstrates the gap before the fix; it is not a passing result.

### GREEN — source/test SHA 94fbfdb

- Poll [#46231118444](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46231118444), job `141246905948`: **PASS**. Both boards reject the source mutation; compiled macro-neutralized deny mutation rejected at expected exit 19; 3,500 ms simulated wait, 80 pulse ticks, zero samples/accepted ticks during wait, four relay/LED polarity combinations. GPIO writer suite still reports 66/66 injected mutations rejected.
- Mbed [#46231118440](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46231118440): **3/3 PASS** — source contract job `141246906572`; ESP32 core 3.3.13 job `141246906362`; core 4.0.0 job `141246906553`.
  - Staged source tree SHA256: `af224e5ad5e1b19436298277c33b0a32b6ec6f242f134269b93f9eae162a4ad5`.
  - Core 3.3.13 clean A/B application image SHA256: `134ed208ed7930d4d622fdff4ed7f135fe4aec78de14bff39879ddceefb3b16a`.
  - Core 4.0.0 clean A/B application image SHA256: `318c68ab49aaa253162d713a880379124344f1e4b43bb2f8b6a5a76b716e44b3`.
  - Both core builds emitted `BYTE_IDENTICAL_CLEAN_BUILDS=1`; workflow explicitly records `SIMULATED_ONLY=1`, `PHYSICAL_ACCEPTANCE=0`, `COIN_ADMISSION_ENABLED=0`.
- Native [#46231118511](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46231118511), job `141246906571`: **FAIL** at QA-owned PAY-0745 assertion requiring active `clearPending(true/false)` callsites. Hardware did not add those callsites because the authenticated disposition contract is not approved.
- Full [#46231118479](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46231118479): CI-0701 job `141246967823` PASS; validation job `141247003505` FAIL at the inherited controller parity check. At last read, the workflow remained IN_PROGRESS while target builds continued; no terminal Full result is claimed here.

## Evidence boundaries and blockers

- Poll and Mbed are CI VERIFIED for this source/test SHA.
- Blocking-poll GPIO behavior is SIMULATED, not physical acceptance.
- The active v0.6 baseline remains at `2fbd2475e9f54878c316fa7cea2f228386b0e859`; #354 is a deny-only candidate, not proof of pulse capture.
- #381 remains a cleanup-only child of #354. Do not promote it as the production firmware fix.
- QA owns PAY-0745 pending-disposition semantics and controller parity. CORE owns the authenticated register/poll/receipt/disposition contract. Master owns the integration matrix.
- The private Google Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` is not available through the current connector surface; no older registry was substituted.
- `CHANGE_LEDGER.md` was not modified: the GitHub file-read tool returned an empty body for its oversized blob, and the raw-file endpoint rejected it as too large. Its current blob SHA remains `d0856109264419fb459831844f73b8d578b0475b`; no replacement or truncation was attempted.
- Physical GPIO/coin/relay/electrical recovery, LittleFS power loss, 150 power cuts, 30-device/24-hour soak, protected signer/witness, v1-to-v2 migration, durable accounting/replay, independent QA and release signoff remain NOT TESTED / NOT ACCEPTED.

## Next exact action

Master refreshes its #381 pin after reviewing this source/test commit and the new docs head. CORE/QA resolve authenticated poll/receipt/disposition and PAY-0745 semantics. Hardware preserves deny-only behavior until those contracts are approved; no positive coin or relay admission is introduced.
