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
