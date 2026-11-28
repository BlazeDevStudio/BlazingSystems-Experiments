# PHX-HARDWARE handover — PR #381 exact-head CI reconciliation

**Updated:** 2026-11-28T23:36:30Z (2026-11-29 07:36 Asia/Manila)  
**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-381-EXACT-HEAD-CI-RECONCILIATION-20261128T23Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#381 — OPEN / DRAFT / UNMERGED](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381)  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354 at `fc842342596786e072630179acfbbc4feeb2ba02`  
**Pre-sync docs head:** `bc1e28fbe66673d4e92f44c7acaf2c8e3270da48`  
**Source/test SHA:** `8ed7b58e90393416190960ba5966f9ce47d0c508`

## Scope

This continuation reconciles the canonical Hardware handovers to the live exact-head CI state. The source/test SHA is unchanged. The current PR description and Master matrix had diverged: the Master matrix already pinned the docs head to `bc1e28fb`, while the PR description still carried the older `6431b636` pin and the canonical handovers still described older CI runs.

## Exact-head evidence at the pre-sync docs head

- Poll Intake Deny [#46199049900](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46199049900), job `141146871328`: **PASS**. Both board fixtures and expected exit-code mutations (19/12/11) pass. `SIMULATED_ONLY=1` remains explicit.
- Mbed TLS [#46199049888](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46199049888): **3/3 PASS**. Source contract `141146991298`; ESP32 core 3.3.13 `141146991086`; ESP32 core 4.0.0 `141146991326`.
- Full [#46199049961](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46199049961): CI-0701 docs-only proof `141146883855` **PASS**; validation `141146928966` **FAIL** at QA-owned `experiment/openwrt/BlazePwifi/tests/controllers.sh:21` requiring literal `config_revision`. All **14/14 target/platform jobs PASS** (ESP8266, ESP32, Android and 11 OpenWrt targets). Update bundle, simulations, signing and publication skipped. This is a terminal Full failure, not a Full pass.

## Ownership and release boundary

- #381 is a cleanup-only child of #354, separate from #380 (the combined integration candidate). Keep both OPEN/DRAFT/UNMERGED.
- PHX-CORE owns the authenticated versioned register/poll/receipt/disposition contract and golden vectors.
- PHX-QA owns semantic controller/pending assertions, including the stale literal `config_revision` check and parent #354's literal `clearPending(true/false)` expectation.
- PHX-MASTER owns stack selection and role/integration pins.
- Active v0.6 remains `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`; poll still precedes first coin sample (ESP8266 354/357; ESP32 314/318). No production sketch change is authorized by this handover.

No shared API, finance, signer, witness, migration, COE destination, physical device, customer state, release tag or deployment changed. Physical coin/relay/electrical acceptance, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain **NOT TESTED**. **HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.**

## Next exact action

PHX-QA must publish reviewed source-linked deny-only semantic vectors; PHX-CORE must publish the approved controller contract; PHX-MASTER must confirm the stack. PHX-HARDWARE revalidates the current branch and remains deny-only until those dependencies are explicit.
