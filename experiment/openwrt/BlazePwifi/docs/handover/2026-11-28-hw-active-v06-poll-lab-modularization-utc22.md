# PHX-HARDWARE UTC22 — Active v0.6 poll-lab modularization

**Status:** DRAFT / cleanup-only / no firmware behavior change.

## Provenance and branch boundary

- Parent PR: [#354](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/354), active v0.6 deny-only candidate.
- Parent exact base HEAD at child creation: `fc842342596786e072630179acfbbc4feeb2ba02`.
- Parent base branch: `blazepwifi-v0.6.0-audit-foundation` at `2fbd2475e9f54878c316fa7cea2f228386b0e859`.
- Child branch: `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`.
- This child changes Hardware-owned host-lab organization only. It does not modify either production sketch, shared controller schema, QA-owned assertions, finance, migration, signer, witness, or release behavior.

## Cleanup scope

The 776-line `poll_preflight_inhibit_lab.py` is split into three one-way modules:

1. `poll_preflight_inhibit_lab_contract.py` — pure source extraction and poll/deny control-flow assertions.
2. `poll_preflight_inhibit_lab_harness.py` — C++ fixture generation, compilation and execution only.
3. `poll_preflight_inhibit_lab_cases.py` — board cases, negative mutations and orchestration.
4. `poll_preflight_inhibit_lab.py` remains a stable thin CLI entry point.
5. `poll_preflight_inhibit_lab_module_contract.py` prevents circular imports, duplicated functions and responsibility drift.

The original host-lab assertions and expected output are preserved. The workflow is updated to watch every new module and run the module-boundary check before the existing source-extracted regression.

## Parent exact-head evidence revalidated before refactor

- Focused Poll Intake Deny: [#45864684458](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45864684458), job `140064347437` — PASS.
- ESP32 Mbed TLS/core matrix: [#45864684325](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45864684325) — 3/3 PASS.
- Native Synthetic Journal: [#45864684295](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45864684295), job `140064349112` — FAIL at QA-owned `tests/v060_vendo_sequence_contract.py:20`, which still requires active `clearPending(true/false)` callsites despite deny-only pending preservation.
- Full BlazePwifi: [#45864684497](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45864684497), validation job `140064596999` — FAIL at QA-owned controller parity; 14/14 target/platform builds PASS, downstream simulation/update/signing/publication skipped.

These parent results are not attributed to the child. Child exact-head CI is pending.

## Acceptance and boundaries

- No firmware/API semantics change; no new positive coin/relay admission.
- Parent #354 remains OPEN/DRAFT/UNMERGED. #239, #254, #283 and #340 remain separate OPEN/DRAFT candidates.
- CORE owns the authenticated register/poll/receipt/disposition contract; QA owns the two failing assertions; MASTER owns integration ordering and matrix pins.
- Physical relay polarity, coin pulse retention, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.**

## Next exact action

Obtain exact-head child CI, then ask PHX-QA to reconcile its two owned assertions and PHX-CORE to publish the canonical authenticated contract. PHX-MASTER decides whether this cleanup-only child is retained in the #354 stack and refreshes its own role/integration pins. No merge or deployment is requested.


## Exact-head refactor iteration

- Initial split head `bf7c811abfa1a58c12d1b78f45d3c7c4e049172a`: module-boundary check passed, then the source-extracted lab exposed a real missing import (`_poll_call_matches`) in the new case module. The focused job failed with `NameError`; this was recorded, not called PASS.
- Fix commit `b3673eecded5ba5f8145d34b625099895edc8b27` imports the missing contract helper. Follow-up `c407a45df697de21b2d561677cca78130d9caeda` strengthens the AST module contract to require all three poll-contract imports.
- Exact-head focused run on `c407a45df697de21b2d561677cca78130d9caeda`: [#46196013273](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196013273), job `141137256034` — PASS. Logs include `POLL_LAB_MODULE_BOUNDARIES_PASS`, both-board `POLL_INTAKE_GUARD_PASS`, 3500 ms blocking-wait simulation, 4/4 polarity combinations, and the existing negative mutation suite. The first split attempt's missing-import failure is retained in history. Full run [#46196013333](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196013333) was cancelled before terminal target evidence; push-triggered Full [#46196010791](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196010791) remained in progress at this readback.


## Final source/test and CI pin at this checkpoint

- Child exact tested source/test head: `fae8b11e5061f74794f590ed069634dc698280e2`.
- Focused exact-head run [#46196133339](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196133339), job `141137631795`: PASS. Module boundary, both board cases, 3500 ms poll-wait simulation and injected deny/control-flow mutations passed.
- Full run [#46196133295](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196133295), validation job `141137738626`: FAIL at the canonical handover freshness gate; this commit updates PROJECT_HANDOVER, CURRENT_STATE and CHANGE_LEDGER after the source/workflow changes. Re-run Full at the resulting docs head before interpreting integrated target results.
- The initial split head failure was a missing import, fixed at `b3673eecded5ba5f8145d34b625099895edc8b27`; it remains visible in commit history.


## Terminal exact-head CI and preservation audit

- Branch/docs head before this terminal ledger append: `9d5047624b746b27ca267876aaabf0476a6ec604`; implementation source/workflow head: `fae8b11e5061f74794f590ed069634dc698280e2`.
- Byte-for-byte audit: 14/14 top-level function bodies preserved from parent #354 original monolith.
- Poll [#46196347911](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196347911), job `141138285858`: PASS; module boundaries, both board guards, polarity 4/4, 3500 ms blocking wait, zero samples/acceptance during wait, injected control-flow/pending-clear mutations rejected.
- Mbed [#46196347920](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196347920): 3/3 PASS (source contract, ESP32 core 3.3.13 and 4.0.0).
- Full [#46196347965](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46196347965): handover freshness PASS; validation job `141138411768` FAIL at QA-owned `tests/controllers.sh:21` literal `config_revision` requirement; all 14/14 target/platform jobs PASS; downstream update/simulation/signing/publication skipped.
- Parent #354 Native failure remains QA-owned at `tests/v060_vendo_sequence_contract.py:20`. No QA test edited. Physical hardware acceptance remains NOT TESTED; production NO-GO.


## PHX-HARDWARE UTC22 — exact failure-code mutation contract (2026-11-28)

**Task:** harden the cleanup-only poll-lab split in DRAFT PR #381. No production firmware sketch or shared API changed.

- Branch: `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`; parent #354 at `fc842342596786e072630179acfbbc4feeb2ba02`.
- Source/test implementation head: `8ed7b58e90393416190960ba5966f9ce47d0c508`.
- Source commits: `82fa2ea3a923192d4b9154c567000ae6575ac1c9` (central expected-exit assertion helper), `c942d03d018b0365ced15a98045cc9bb9a3cc9c2` (mutation callsites pinned), `8ed7b58e90393416190960ba5966f9ce47d0c508` (AST contract requires pins).
- Changed Hardware-owned host-lab files: `poll_preflight_inhibit_lab_harness.py`, `poll_preflight_inhibit_lab_cases.py`, and `poll_preflight_inhibit_lab_module_contract.py`.

### Concrete change

Negative C++ mutation cases previously accepted any nonzero process exit. The shared harness now requires the specific intended failure code: 19 for blocking-poll safety/polarity mutations, 12 for independent output-polarity mutations, and 11 for deny-state mutation. The AST module contract rejects any future negative mutation callsite without an explicit positive `expected_exit_code`. A stale comment claiming the harness exercised only two polarity combinations was corrected; the fixtures actually exercise all four independent relay/LED polarity combinations.

### Exact source/test CI

- Poll Intake Deny [#46197920165](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46197920165), job `141143260659`: **PASS** at source/test head `8ed7b58e90393416190960ba5966f9ce47d0c508`. Logs show module-boundary PASS, both-board guard PASS, 3500 ms simulated poll wait, and each negative mutation rejected at its pinned exit code (19/12/11). `POLL_INTAKE_GUARD_SIMULATED_ONLY=1` remains explicit.
- Mbed TLS run [#46197920205](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46197920205): pending at this handover snapshot; do not claim a result yet.
- Full run [#46197920142](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46197920142), validation job `141143307100`: **FAIL at handover freshness**, because this source/test commit is newer than `PROJECT_HANDOVER.md`. This is a documentation gate, not a controller-parity result. The docs sync in the next commit must be followed by a new exact-head Full run. Target jobs were still running at this snapshot.

### Boundaries

No firmware sketch, CORE controller contract, QA assertion, finance, signer, witness, migration, COE destination, physical device, coin/relay admission or release path changed. This is host-lab test-quality hardening only. Physical relay/coin behavior, EEPROM/NVS and LittleFS power-loss, 150 power cuts, 30-device/24-hour soak and electrical pulse/recovery remain **NOT TESTED**. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

**Next exact action:** verify the post-handover exact-head Poll/Mbed/Full workflows; Full must pass handover freshness and will still be blocked if the QA-owned controller parity assertion remains unresolved.


## UTC22 follow-up — exact failure-code assertions and integrated gate revalidation

- Source/test head: 8ed7b58e90393416190960ba5966f9ce47d0c508; current docs head before this append: dda296775cecb9c8bb0b41f7629eb3618235dd8c; PR #381 remains OPEN/DRAFT/UNMERGED, child of #354@fc842342596786e072630179acfbbc4feeb2ba02.
- Poll [#46198284435](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46198284435), job 141144393760: PASS; expected mutation exits 19/12/11; both boards; 3500 ms simulated wait; SIMULATED_ONLY=1.
- Mbed [#46198098103](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46198098103): 3/3 PASS at 32d09be3ebaf59bb8194ace3b43583fabf7cb5d0 with the same source/test head; core 3.3.13 binary SHA256 f84d49a5f084cb4f644a271841f12e8840a8fa5f229fa7ca626aaed0ebde0ad6; core 4.0.0 binary SHA256 858e8147cd5867970ad30aab5fc6092721ca20f3f40af31d8cccbfb94384ce74.
- Full [#46198284446](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46198284446), validation job 141144489473: handover freshness PASS; QA-owned tests/controllers.sh:21 config_revision parity FAIL. At last readback 13/14 target/platform jobs passed; Android remained in progress. Update bundle and simulations skipped.
- Active v0.6 branch ref verified at 2fbd2475e9f54878c316fa7cea2f228386b0e859; issue #177 body’s 9df0a7e pin is stale. Poll-before-first-sample remains ESP8266 354/357 and ESP32 314/318. No production sketch changed.
- Registry v11 remains inaccessible; no Google Drive connector. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.


## UTC22 terminal Full result

- Full [#46198625106](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46198625106) at docs head f96da is terminal **FAIL**: handover freshness/CI-0701 PASS; validation job 141145519911 fails QA-owned tests/controllers.sh:21 config_revision; 14/14 target/platform jobs PASS; downstream update, simulations, signing and publication skipped.
- Poll #46198625092 job 141145463748 PASS at docs head f96da; expected exits 19/12/11; SIMULATED_ONLY=1.
- Mbed #46198284454 3/3 PASS at docs head dda296, same source/test head 8ed7b; exact A/B hashes recorded in PROJECT_HANDOVER and CHANGE_LEDGER.
- Master PR #288 at 9c53f6fe now registers #381 at prior docs head dda296; final PR docs head is f96da. Master should refresh the matrix pin.
- No firmware sketch changed; HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.
