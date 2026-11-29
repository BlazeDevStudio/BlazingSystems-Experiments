# PHX-HARDWARE UTC03 — indirect GPIO writer alias guard

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-381-GPIO-WRITER-INDIRECT-ALIAS-GUARD-20261129T03Z`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Evidence docs head:** `3d6f2a2e4273d342d0511dd372336f221706f2a7`  
**Final source/test SHA:** `fa5a6cd2e2f90f8869f78cbfe94b54346d05d1ab`

## Defect addressed

The previous source contract rejected direct calls to alternate GPIO output APIs and direct output-register assignments, but did not reject an object-like macro alias such as `#define GPIO_WRITE digitalWrite` or a function-pointer reference such as `auto writer = &digitalWrite`. Such references can bypass the single `writeLogical()` authority without a direct call outside the approved function.

## Changes

- Reject any executable reference to the listed alternate Arduino/ESP-IDF GPIO writer APIs.
- Require the only `digitalWrite` symbol and call to remain inside `writeLogical()`.
- Add four indirect-alias failure injections per board: macro and function-pointer aliases for `digitalWrite` and `analogWrite`.
- Preserve comment/string decoy handling.
- Add both GPIO writer lab files to the focused workflow's `pull_request.paths`.

Changed files:
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab_contract.py`
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab.py`
- `.github/workflows/phx-hw-active-v06-poll-intake-deny.yml`

No production sketch, executable firmware token, runtime GPIO behavior, pending journal, controller schema, finance, signer, witness, QA-owned test or COE destination file changed.

## Exact CI

- Poll source-head [#46219237410](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219237410), job `141210057630`: **PASS**, 62/62 mutations rejected.
- Poll docs-head [#46219525101](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219525101), job `141210924902`: **PASS**, 62/62 mutations rejected.
- Mbed source-head [#46219237417](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219237417): **3/3 PASS** (source contract, core 3.3.13, core 4.0.0).
- Native docs-head [#46219525075](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219525075), job `141210925125`: **FAIL** at QA-owned PAY-0745 / `tests/v060_vendo_sequence_contract.py:20`, requiring `clearPending(true/false)` callsites absent from active deny-only source.
- Full docs-head [#46219525122](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219525122): CI-0701 and handover freshness PASS; validate job `141210965027` FAIL at Controller protocol parity. Candidate ESP8266/ESP32 each have 0 `config_revision`; main each has 1. 13/14 target/platform jobs passed; Android was still in progress at last read. No Full PASS.
- Mbed docs-head #46219525117 was queued with no jobs allocated; source-head Mbed is terminal 3/3 PASS.

## Limits and production state

- Active v0.6 poll-before-first-sample P0 remains open; deny-only intake inhibition is not physical pulse acceptance.
- Physical coin pulse, GPIO voltage, relay contact/polarity, electrical recovery, LittleFS torn-write/power-loss, 150 controlled power cuts and 30-device/24-hour soak are **NOT TESTED**.
- HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.
- No Codex, merge, force-push, flash, reset, live-money operation, migration, signing, release or deployment.

## Next exact action

PHX-MASTER refreshes the #381 pin in its own role/matrix files; CORE publishes the authenticated register/poll/receipt/disposition contract; QA reconciles controller parity and PAY-0745 semantics without decoy fields or unsafe pending clears. Hardware remains deny-only.
