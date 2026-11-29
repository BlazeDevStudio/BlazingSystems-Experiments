## PHX-HARDWARE UTC05 — preprocessor override of poll deny guard

**Task:** PHX-HW-177-DENY-GUARD-PREPROCESSOR-OVERRIDE-20261129T05Z  
**PR:** #381 OPEN / DRAFT / UNMERGED; cleanup-only child of #354@fc842342596786e072630179acfbbc4feeb2ba02  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Source/test SHA:** `c35aa26a1c36e3bd26c8cfa9bf4a2a03a175946e`

### Defect and fix
A C/C++ function-like macro defined after the `denyRemoteControl()` definition but before `loop()` can rewrite both lexically visible guard callsites to a no-op. The previous source extractor accepted that mutation even though preprocessing removes the fail-closed behavior.

Added a Hardware-owned source contract check that rejects `#define`/`#undef denyRemoteControl` directives, including backslash-continued directives, after masking comments/literals. Added a test-first macro override mutation and a compiled host-harness mutation proving the neutralized guard leaves admission/relay state unsafe during the blocking wait. No production sketch executable code or shared API changed.

### Exact evidence
- Valid RED [Poll #46228178254](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228178254), job `141237817704`: failed because the macro override was accepted by the prior contract.
- GREEN [Poll #46228229408](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228229408), job `141237975417`: PASS. Macro override rejected on ESP8266 and ESP32; compiled macro-neutralized guard mutation rejected at expected exit 19 on both boards; 3,500 ms poll wait model, 80 pulse ticks, zero samples/accepted ticks during wait; four polarity combinations; GPIO writer mutations 66/66.
- Native [#46228229402](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228229402), job `141237975484`: FAIL at QA-owned PAY-0745 assertion requiring active `clearPending(true/false)` callsites absent from the deny-only candidate. Hardware did not add unsafe disposition callsites or edit QA tests.
- Mbed [#46228229417](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228229417): source-contract PASS; ESP32 core 3.3.13/4.0.0 target builds pending at this checkpoint.
- Full [#46228229455](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228229455): CI-0701 PASS; validation job `141238081806` failed the expected handover-freshness gate because this source/test commit post-dated the canonical handover. This is not a controller-parity result. Target builds were still running; a docs-head rerun is required.

### Safety and status
The active v0.6 baseline remains poll-before-first-sample (ESP8266 line 354→357; ESP32 314→318). Parent #354 remains deny-only and does not prove pulse capture or physical relay-off behavior. Poll/GPIO host behavior is **SIMULATED**; source-contract CI is **CI VERIFIED**; physical coin, GPIO, relay, electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak are **NOT TESTED**. Protected signer/witness, v1→v2 migration, durable accounting/replay and independent QA/release signoff remain **NOT ACCEPTED**.

No firmware runtime, CORE API, QA-owned tests, finance, witness, COE destination, secrets, devices, live money, flash, reset, migration, merge, release tag or deployment was changed/performed.



### UTC05 docs-head CI revalidation — 2026-11-29T05:20Z

- Docs-head: `89023a86c1dea876254188d9df8415e931f383d5`; source/test remains `c35aa26a1c36e3bd26c8cfa9bf4a2a03a175946e`.
- Poll [#46228619346](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228619346), job `141239171035`: PASS at the docs head; source/test mutation evidence remains at #46228229408.
- Native [#46228619312](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228619312), job `141239171265`: FAIL at QA-owned PAY-0745 `clearPending(true/false)` expectation; no Hardware disposition callsite was added.
- Mbed [#46228619303](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228619303): source-contract job `141239171448` PASS; Arduino core 3.3.13 and 4.0.0 builds still IN_PROGRESS at this read.
- Full [#46228619414](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228619414): CI-0701 job `141239171825` PASS; handover freshness tests PASS; QA-owned controller validation job `141239229978` FAIL at `tests/controllers.sh:21` requiring `config_revision` in both deny-only sketches. At this read 11/14 target/platform jobs had passed and ESP32, Android and optional Orange Pi PC+ were still in progress. Update bundle and browser simulation skipped.
- The earlier source-head Full run #46228229455 failed only because the handover predated source/test SHA `c35aa26a`; the docs-head rerun above resolved that freshness failure and exposed the separate controller-parity blocker.

QA owns the legacy positive `config_revision` assertion and PAY-0745 active-clear assertion. CORE owns the authenticated controller response/disposition contract. Hardware did not add unsigned configuration consumption, positive admission, or pending-clear behavior. All physical acceptance remains NOT TESTED.



### UTC05 terminal exact-head results — 2026-11-29T05:25Z

**Current tested docs HEAD:** `d9e2093719f80b9f1d8c7e53a6618c245c0a6bda`  
**Source/test HEAD:** `c35aa26a1c36e3bd26c8cfa9bf4a2a03a175946e`

- Poll [#46228840555](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228840555), job `141239870320`: PASS. Macro override rejected on both ESP8266/ESP32; compiled macro-neutralized guard mutation rejected at expected exit 19; 3,500 ms wait, 80 pulse ticks, zero samples/accepted ticks during wait; four relay/LED polarity combinations. This is SIMULATED host evidence.
- Mbed [#46228840545](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228840545): 3/3 PASS — source contract `141239870348`; ESP32 core 3.3.13 `141239870602`; ESP32 core 4.0.0 `141239870543`. Both clean A/B builds were byte-identical within each core. Staged source tree SHA256 `af224e5ad5e1b19436298277c33b0a32b6ec6f242f134269b93f9eae162a4ad5`; core 3.3.13 image SHA256 `6c884d72650d96399678ad90e176af171261501ddc870665a265c5fd5b34c93b`; core 4.0.0 image SHA256 `442870b9577f59c5e259e80ad2cb8ca1efae37ee32b9933c57e6e475ace2a967`. Artifacts: `15296722453` and `15296912117`.
- Native [#46228840542](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228840542), job `141239870471`: FAIL at QA-owned PAY-0745 active `clearPending(true/false)` assertion. Hardware did not add those unsafe callsites.
- Full [#46228840552](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46228840552): CI-0701 `141239874051` PASS; handover freshness PASS; all 14/14 firmware/platform + Android target jobs PASS. Validation `141239920045` FAIL at QA-owned `tests/controllers.sh:21`, which requires `config_revision` in both deny-only sketches. Update bundle, browser simulation, signing and publication were skipped.
- The earlier source-head Full #46228229455 failed only because the canonical handover predated source/test SHA `c35aa26a`; the docs-head Full above passed freshness and reached the independent controller-parity assertion.

### Test-authoring transparency
An initial fixture commit `e81469c8` used an over-escaped newline and was not counted as valid macro evidence. The fixture was corrected in `a9524a8f`, producing the valid RED at #46228178254; the implementation at `c35aa26a` then passed the corrected macro test. The invalid fixture attempt is retained in Git history and is not acceptance evidence.

**Final classification:** source-contract and Mbed compatibility are CI VERIFIED; blocking-poll and macro-neutralized relay behavior are SIMULATED; physical coin/GPIO/relay/electrical recovery, LittleFS power loss, 150 power cuts and 30-device/24-hour soak are NOT TESTED. HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO. The active v0.6 baseline still samples the coin input after the synchronous poll; #354 remains a deny-only candidate, not a pulse-capture fix.
