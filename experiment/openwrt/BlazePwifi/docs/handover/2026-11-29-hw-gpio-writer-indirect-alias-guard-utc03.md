# PHX-HARDWARE UTC03 — indirect GPIO writer alias guard

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-381-GPIO-WRITER-INDIRECT-ALIAS-GUARD-20261129T03Z`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Pre-change docs HEAD:** `5c45173790e7ce71d01ed893d6f1d1aea8be1fd0`  
**IN_PROGRESS marker:** `fd4e6d54c0c68378a404ab883056003be6584412`  
**Final source/test SHA:** `fa5a6cd2e2f90f8869f78cbfe94b54346d05d1ab`

## Defect addressed

The previous source contract rejected direct calls to alternate GPIO output APIs and direct output-register assignments, but it did not reject an object-like macro alias such as `#define GPIO_WRITE digitalWrite` or a function-pointer reference such as `auto writer = &digitalWrite`. Those references can bypass the single `writeLogical()` authority without containing a direct `digitalWrite(...)` call outside the approved function.

## Hardware-owned test-contract correction

- Alternate Arduino/ESP-IDF GPIO writer API identifiers are rejected anywhere in executable source, not only when followed by a call parenthesis.
- The source contract requires exactly one `digitalWrite` symbol reference and exactly one call, both inside `writeLogical()`.
- Added four failure-injection mutations per board: macro alias and function-pointer alias for `digitalWrite`, plus macro alias and function-pointer alias for `analogWrite`.
- Comment/string decoys for the same alias syntax remain ignored.
- Added the GPIO writer lab and contract paths to the focused workflow's `pull_request.paths` list.

Changed files:
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab_contract.py`
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab.py`
- `.github/workflows/phx-hw-active-v06-poll-intake-deny.yml`

No production sketch, executable firmware token, runtime GPIO behavior, pending journal, controller schema, finance, signer, witness, QA-owned test or COE destination file changed.

## Exact CI evidence

- Poll [#46219237410](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219237410), job `141210057630`: **PASS**; all nine steps passed; 62/62 mutations rejected (31 per board); eight new indirect-alias mutations rejected. Log confirms `PHYSICAL_GPIO_RELAY_ACCEPTANCE=0` and `PHYSICAL_POWER_CUT_ACCEPTANCE=0`.
- Native [#46219237426](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219237426), job `141210057871`: **FAIL** at QA-owned `tests/v060_vendo_sequence_contract.py:20`, which requires `clearPending(true/false)` callsites. Active deny-only firmware intentionally has no such pending-clear callsite pending the approved receipt lifecycle. No unsafe calls were added.
- Mbed [#46219237417](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219237417): **PENDING**, no jobs allocated at last read. Prior #381 exact-head run #46218354087 passed 3/3 at SHA `5c451737`, before this source/test change.
- Full [#46219237413](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219237413): mandatory handover-freshness job `141210171317` failed before the docs sync; target jobs were still running. Re-run after this handover commit. No Full PASS claimed.

## Test-authoring history

- Initial source/test commit `072f7b5fdc3ed5842250bb533da0b13bf406e14b`: Poll #46219101738/job `141209656017` failed because the new symbol-count check ran before the existing direct-write diagnostic, changing the expected failure reason.
- Fixture correction commit `c8b72d4f70c9d6c09693cf374d02955380278b39` fixed macro newlines; final source/test commit `fa5a6cd2e2f90f8869f78cbfe94b54346d05d1ab` reordered checks so existing direct-write diagnostics remain stable. Final Poll passed.

## Safety and release status

- Active v0.6 poll-before-first-sample P0 remains unresolved; deny-only intake inhibition is not physical pulse acceptance.
- Physical coin pulse, GPIO voltage, relay contact/polarity, electrical recovery, LittleFS torn-write/power-loss, 150 controlled power cuts and 30-device/24-hour soak are **NOT TESTED**.
- HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.
- No Codex, merge, force-push, flash, reset, live-money operation, migration, signing, release or deployment.

## Next exact action

Re-run Full and Mbed at the post-sync docs head; ask PHX-MASTER to refresh the #381 matrix pin; keep CORE/QA contract decisions owner-scoped. Hardware remains deny-only.
