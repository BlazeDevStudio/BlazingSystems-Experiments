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


## Terminal exact-docs-head CI result — 2026-11-28T23:52Z

The exact docs head `2bee032e6d2952ab25196ac3a4602424d9c643cd` has terminal workflow evidence; source/test SHA remains `8ed7b58e90393416190960ba5966f9ce47d0c508`.

- Poll [#46203106726](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203106726), job `141159557024`: PASS; both boards; negative exits 19/12/11; SIMULATED_ONLY=1.
- Mbed [#46203106723](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203106723): 3/3 PASS — source contract `141159557323`, core 3.3.13 `141159557488`, core 4.0.0 `141159557179`.
- Full [#46203106765](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203106765): CI-0701 `141159557569` PASS; validation `141159606605` FAIL at QA-owned `tests/controllers.sh:21` literal `config_revision`; all 14/14 target/platform jobs PASS; update/simulation/signing/publication skipped.

No firmware/test implementation changed after source/test SHA 8ed7b. The Full failure is not a build failure. QA must replace the literal assertion with reviewed source-linked deny-only vectors; CORE must publish the approved authenticated controller contract. Hardware remains deny-only and DRAFT. Physical acceptance NOT TESTED; HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.


## Final exact-docs-head CI readback — 2026-11-28T23:58Z

- Docs head tested: `479970a5af1a85259e81f9099399269fa8615b65`; source/test SHA unchanged: `8ed7b58e90393416190960ba5966f9ce47d0c508`.
- Poll [#46203451387](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203451387), job `141160639822`: PASS; both boards, expected mutation guards, 3500 ms wait simulation; SIMULATED_ONLY=1.
- Mbed [#46203451370](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203451370): 3/3 PASS — source contract `141160640232`, core 3.3.13 `141160640370`, core 4.0.0 `141160640378`.
- Full [#46203451388](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203451388): CI-0701 `141160640381` PASS; validation `141160692656` FAIL at QA-owned `tests/controllers.sh:21` literal `config_revision`; all 14/14 target/platform jobs PASS; downstream update/simulation/signing/publication skipped.

The Full result is terminal failure due to the QA-owned contract assertion, not a firmware build failure. No source/test implementation changed after 8ed7b. Physical acceptance NOT TESTED; HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.



## PHX-HARDWARE UTC00 — Master-directed PR #381 handover freshness reconciliation (2026-11-29T00:42:10Z)

**Role:** PHX-HARDWARE · **Repository:** `BlazeDevStudio/BlazingSystems-Experiments` · **PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381)  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22` · **Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Pre-sync docs HEAD:** `913316bdc1aaeb76b670f0ad613340dd870e1026` · **Source/test SHA:** `8ed7b58e90393416190960ba5966f9ce47d0c508`  
**Scope:** Hardware-owned handover/evidence records only. No firmware, host-test, controller API, QA, finance, COE, or release source changed.

### Master decision revalidated

Master PR [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) is OPEN / DRAFT / UNMERGED at `ea2e9b2038d16626470afd60037810336bf38889`. Its current role assignment and integration matrix specify:

- #381 is a cleanup-only child of active-v0.6 deny-only PR #354.
- #380 remains a separate combined DRAFT candidate; #381 does not replace it.
- #340 remains an unselected reference because it is based on #283 and uses legacy `PendingRecord`, not active-v0.6 `BpPendingSequence`.
- Do not port #340 or alter the active-v0.6 shared contract until CORE/QA review.

### Exact-head CI at pre-sync docs HEAD `913316bdc1aaeb76b670f0ad613340dd870e1026`

- Poll Intake Deny [run #46203760378](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203760378), job `141161592380`: **PASS**. ESP8266/ESP32; 8/8 independent board/polarity scenarios; 14/14 injected regressions rejected; `POLL_INTAKE_GUARD_SIMULATED_ONLY=1`. Physical GPIO/relay behavior NOT TESTED.
- Mbed TLS [run #46203760401](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203760401): **3/3 PASS** — source contract `141161592822`, ESP32 core 3.3.13 `141161592800`, core 4.0.0 `141161592618`. Clean A/B binary hashes matched within each core: 3.3.13 `32497461ae70ec0f79036fae03f93bed13ad77d88ee9484713092cb5434ae84a`; 4.0.0 `7cefff2c2f82c311337d97387bc58f7bd0614d0267884eb09921013e7cd7905c`.
- Full BlazePwifi [run #46203760418](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203760418): **terminal FAIL**. CI-0701 `141161592644` PASS; QA-owned controller validation `141161642298` FAIL at the inherited `config_revision` parity assertion. All 14/14 target/platform jobs completed successfully. Update bundle, simulations, signing and publication were skipped. This is not a Full PASS.

### Current acceptance boundary

Source/test SHA `8ed7b58e90393416190960ba5966f9ce47d0c508` is unchanged. This handover sync records evidence only. #354 remains deny-only; #177 poll-before-first-sample P0 is unresolved. Physical coin/relay/electrical acceptance, LittleFS power-loss, 150 power cuts, 30-device/24-hour soak, protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT TESTED / NOT ACCEPTED. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.
