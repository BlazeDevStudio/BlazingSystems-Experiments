# PHX-HARDWARE UTC03 — indirect GPIO writer alias guard

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-381-GPIO-WRITER-INDIRECT-ALIAS-GUARD-20261129T03Z`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Evidence docs head:** `bfe474bb0c5b8511df3f870f98e31ec84a8abace`  
**Source/test SHA:** `fa5a6cd2e2f90f8869f78cbfe94b54346d05d1ab`

## Defect addressed

The previous source contract rejected direct calls to alternate GPIO output APIs and direct output-register assignments, but did not reject an object-like macro alias such as `#define GPIO_WRITE digitalWrite` or a function-pointer reference such as `auto writer = &digitalWrite`. Such references can bypass the single `writeLogical()` authority without a direct call outside the approved function.

## Changes

- Reject any executable reference to alternate Arduino/ESP-IDF GPIO writer API identifiers.
- Require the only `digitalWrite` symbol and call to remain inside `writeLogical()`.
- Add four indirect-alias failure injections per board: macro and function-pointer aliases for `digitalWrite` and `analogWrite`.
- Preserve comment/string decoy handling.
- Add both GPIO writer lab files to the focused workflow's `pull_request.paths`.

Changed files:
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab_contract.py`
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab.py`
- `.github/workflows/phx-hw-active-v06-poll-intake-deny.yml`

No production sketch, runtime GPIO behavior, pending journal, controller schema, finance, signer, witness, QA-owned test or COE destination file changed.

## Exact CI at current evidence docs head bfe474

- Poll [#46219849304](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219849304), job `141211890979`: **PASS**, 62/62 mutations rejected.
- Mbed [#46219849266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219849266): **3/3 PASS** (source contract `141212141201`, core 3.3.13 `141212141357`, core 4.0.0 `141212141369`).
- Native [#46219849309](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219849309), job `141211891316`: **FAIL** at QA-owned PAY-0745.
- Full [#46219849263](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219849263): CI-0701 and handover freshness PASS; validate `141211932150` FAIL at Controller protocol parity; **14/14 target/platform jobs PASS**; downstream simulation/update/signing/publication skipped.
- Source/test SHA fa5a6cd2 also has Poll #46219237410 PASS and Mbed #46219237417 3/3 PASS.

## Other protected PR audits

- #239 current head `d83b715b116185107737fef721c2eece8feebf39`, OPEN/DRAFT; Native and Full runs #40815737375/#40815737447 PASS.
- #254 current head `84c442a46ee2ee48dcbe68b71ff0f54edbc09ba9`, OPEN/DRAFT; focused #44683629378 PASS; Full #44683629491 FAIL at ESP32 compile and handover freshness. Historical cleanup commit `3692ddf889470da8a002e9a16bf0ac2f37f1a9d0` is not current head; Full #43632185933 is terminal FAIL at handover freshness.
- #283 current head `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`, OPEN/DRAFT; quarantine readback #45057637178 PASS; Full #45057637196 has ESP32 compile failure. At current #283 head, `quarantinePending()` contains an explicit append-failure return before `clearPending()`, but the helper is definition-only (no active callsite). Current main controller `register|ping` and `poll` blocks contain no `response_sig`; existing signatures are in member endpoints. The #283 audit remains unresolved as an approved shared contract, not claimed fixed.
- Master PR #288 remains at `6cabc0b9c98f43fde95b4d5baa511f7f6b05e8d8`; Master-owned matrices still pin #381 at `25aca8f1`; refresh requested.
- COE main `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 `b382d233ff06c8791b1028bed3c617cc7b670d12` OPEN/DRAFT/FROZEN; no migration or destination write.
- Private registry v11 not found; accessible Library contains only v3–v7 snapshots; no direct Google Drive connector exposed.

## Release state

Poll/GPIO alias guard and Mbed builds are **CI VERIFIED**. Native and Full QA gates **FAILED**. Physical coin pulse, GPIO voltage, relay contact/polarity, electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak are **NOT TESTED**. Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff are **NOT ACCEPTED**.

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.** No Codex, merge, force-push, flash, reset, live-money operation, migration, release tag or deployment.

## Next exact action

PHX-MASTER refreshes its own #381 pin; CORE publishes the authenticated register/poll/receipt/disposition contract; QA resolves controller parity and PAY-0745 semantics. Hardware remains deny-only and continues only within the approved #354 lineage.


---

## UTC03 same-hour follow-up — writeLogical symbol aliases

## PHX-HARDWARE UTC03 — logical-writer alias reference guard (source/test head fc9f1f5ab487)

**Role:** PHX-HARDWARE · **Task:** PHX-HW-381-WRITELOGICAL-ALIAS-GUARD-20261129T03Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22` · **Parent:** #354@fc842342596786e072630179acfbbc4feeb2ba02  
**Source/test commit:** [fc9f1f5ab4873c22939745f40ad0385bb6cb98b9](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/fc9f1f5ab4873c22939745f40ad0385bb6cb98b9)

### Actual change
- `gpio_write_authority_lab_contract.py` now counts every executable `writeLogical` symbol reference, not only direct calls. It permits only the function definition and the approved direct callsites in `configureRuntimePins()` and `applyOutputs()`.
- `gpio_write_authority_lab.py` adds macro and function-pointer alias failure injections for `writeLogical` on both ESP8266 and ESP32; total negative mutations increase from 62 to 66.
- No production sketch, GPIO runtime behavior, shared API, pending-sequence journal, CORE/QA file, finance, signer, witness or COE destination changed.

### Exact source-head CI
- Poll [#46221858374](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46221858374), job `141218110996`: **PASS**. `GPIO_WRITE_AUTHORITY_MUTATIONS_REJECTED=66`; both new alias mutations rejected on both boards; comment/string decoys ignored; physical GPIO and power-cut acceptance markers remain zero.
- Mbed [#46221858327](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46221858327): **3/3 PASS** — source contract `141218111147`, ESP32 core 3.3.13 `141218111324`, core 4.0.0 `141218111322`.
- Native [#46221858368](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46221858368), job `141218111260`: **FAIL** at QA-owned `tests/v060_vendo_sequence_contract.py:20`, which requires `clearPending(true/false)` callsites absent from the active deny-only branch. No unsafe callsite was added.
- Full source-head runs [#46221855185](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46221855185) and [#46221858394](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46221858394): validation failed at the expected handover-freshness gate because this record had not yet been committed after the source change. These are not controller-parity conclusions. Full docs-head rerun is required after this sync.
- Prior docs-head Full [#46220342168](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46220342168) at 642ddc passed CI-0701, failed QA controller parity at `config_revision`, and passed 14/14 target/platform jobs. This is prior-head evidence, not a new exact-head result.

### Status and boundaries
Static GPIO writer contract and Mbed matrix: **CI VERIFIED**. Native QA: **FAILED**. Full at this source head: **NOT YET VALIDATED** after handover freshness. Poll/pulse model remains **SIMULATED**. Physical coin, GPIO voltage, relay contact/polarity, electrical recovery, LittleFS power loss, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

CORE owns the authenticated register/poll/receipt/disposition contract. QA owns PAY-0745 and controller parity. Master owns the #381 integration-matrix pin. Hardware remains deny-only; no positive admission is introduced.

Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` remains unavailable in accessible Library; no Google Drive connector is exposed in this runtime.


---

## PHX-HARDWARE UTC03 — terminal docs-head CI at d5af8af9f54f

**Role:** PHX-HARDWARE · **Task:** PHX-HW-381-WRITELOGICAL-ALIAS-GUARD-20261129T03Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22` · **Parent:** #354@fc842342596786e072630179acfbbc4feeb2ba02  
**Source/test:** [fc9f1f5ab4873c22939745f40ad0385bb6cb98b9](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/fc9f1f5ab4873c22939745f40ad0385bb6cb98b9)  
**Tested docs head:** [d5af8af9f54f142b1b2e62915b8018f570951541](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/d5af8af9f54f142b1b2e62915b8018f570951541)

### Actual change
The Hardware-owned GPIO source contract now counts all executable `writeLogical` references, not just direct calls, and rejects function-pointer/macro aliases outside the approved definition and callsites. Two new alias mutations per board raised the total to 66. No production sketch or runtime behavior changed.

### Terminal exact-head CI at docs head d5af8af
- Poll [#46222106866](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222106866), job `141218916259`: **PASS**, 66/66 GPIO-writer mutations rejected; comment/string decoys ignored; physical GPIO and power-cut markers remain 0.
- Mbed [#46222106860](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222106860): **3/3 PASS** — source contract `141218916778`, ESP32 core 3.3.13 `141218917018`, core 4.0.0 `141218917051`.
- Native [#46222106954](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222106954), job `141218916788`: **FAIL** at QA-owned `tests/v060_vendo_sequence_contract.py:20`, which requires `clearPending(true/false)` callsites absent from the active deny-only firmware. Hardware did not add unsafe callsites.
- Full [#46222106865](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222106865): **terminal FAIL**. CI-0701 job `141218974994` PASS; mandatory handover freshness PASS; QA controller validation job `141219014778` FAIL at `tests/controllers.sh`; **14/14 target/platform jobs PASS**, including Android `141219014720`, ESP32 `141219014728`, ESP8266 `141219014774`, and all Ruijie/Orange Pi/x86 targets. Update bundle, v0.4 simulations, signing handoff, candidate gate and publication skipped because validation failed.
- Current candidate ESP8266/ESP32 sketch blobs `4eac4226690d5c79dda14c3f6e4061bea4623467` / `0c69807887a021c668c763d9c710ff97ff38222b` contain zero `config_revision`; current main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` / `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each contain one. Controller parity remains a QA-owned failure.

### Status
GPIO source contract and ESP32 Mbed TLS matrix: **CI VERIFIED**. Native PAY-0745: **FAILED**. Full controller parity: **FAILED** despite 14/14 target/platform builds passing. Poll wait model: **SIMULATED**. Physical coin/GPIO/relay/electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak: **NOT TESTED**. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

CORE owns the authenticated register/poll/receipt/disposition contract. QA owns PAY-0745 and controller parity. Master owns the #381 role/matrix pin. Hardware remains deny-only.

Master PR #288 remains at `6cabc0b9c98f43fde95b4d5baa511f7f6b05e8d8`; its role/matrix pin still references the older #381 docs head `3a8b47a7`. Refresh requested. Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` remains unavailable in accessible Library; no direct Google Drive connector is exposed.


---

## PHX-HARDWARE UTC03 — terminal exact-head rerun at docs head 2327db7896dc

**Role:** PHX-HARDWARE · **Task:** PHX-HW-381-WRITELOGICAL-ALIAS-GUARD-20261129T03Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments` · **PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22` · **Parent:** #354@fc842342596786e072630179acfbbc4feeb2ba02  
**Source/test SHA:** `fc9f1f5ab4873c22939745f40ad0385bb6cb98b9`  
**Tested docs head:** `2327db7896dc2e55597a8f78f1e96348fc148214`

### Final exact-head CI at docs head 2327db7
- Poll [#46222441402](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222441402), job `141219964454`: **PASS**, 66/66 GPIO writer mutations rejected; comment/string decoys ignored; physical GPIO/power-cut markers remain 0.
- Mbed [#46222441351](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222441351): **3/3 PASS** — source contract `141219964895`, ESP32 core 3.3.13 `141219964681`, core 4.0.0 `141219964894`.
- Native [#46222441357](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222441357), job `141219964542`: **FAIL** at QA-owned `tests/v060_vendo_sequence_contract.py:20`, requiring `clearPending(true/false)` callsites absent from the active deny-only firmware.
- Full [#46222441446](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46222441446): **terminal FAIL**. CI-0701 job `141219965190` PASS; mandatory handover freshness PASS; controller validation job `141220018933` FAIL at `tests/controllers.sh`; **14/14 target/platform jobs PASS** (Android, ESP32, ESP8266, Ruijie, Orange Pi variants and x86). Update bundle, simulations, signing handoff, candidate gate and publication skipped.
- Candidate ESP8266/ESP32 sketch blobs `4eac4226690d5c79dda14c3f6e4061bea4623467` / `0c69807887a021c668c763d9c710ff97ff38222b` contain zero `config_revision`; main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` / `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each contain one. The QA controller parity failure is source-proven and remains outside Hardware ownership.

### Actual source/test change
The GPIO authority contract now counts every executable `writeLogical` symbol reference, not only direct calls, and rejects macro/function-pointer aliases outside the approved definition and callsites. Two new negative mutations per board raised the suite from 62 to 66. Only Hardware-owned Python lab files changed at source/test SHA fc9f1f5; no production sketch/runtime behavior, shared API, pending journal, finance, signer, witness, QA-owned test or COE destination changed.

### Status
GPIO writer source contract: **CI VERIFIED**. ESP32 Mbed TLS 3.3.13/4.0.0: **CI VERIFIED**. Native PAY-0745: **FAILED**. Full controller parity: **FAILED** despite 14/14 target/platform builds passing. Poll wait model: **SIMULATED**. Physical coin/GPIO/relay/electrical recovery, LittleFS power loss, 150 controlled power cuts and 30-device/24-hour soak: **NOT TESTED**. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

CORE owns authenticated register/poll/receipt/disposition. QA owns PAY-0745 and controller parity. Master owns the #381 role/matrix pin. Hardware remains deny-only; no positive admission is introduced.

Master PR #288 is at `b883d1dcda07ac0a7a003040bc4373e10652aa86`; Master role/matrix blobs `dc14c6a4` / `8f6d3bc1` still pin #381 at `3a8b47a7`. Refresh requested. Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` is not in the accessible Library; no Google Drive connector is exposed.
