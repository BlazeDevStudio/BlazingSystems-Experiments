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
