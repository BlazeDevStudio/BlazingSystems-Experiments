# PHX-HARDWARE UTC12 ACTIVE V0.6 POLL INTAKE INHIBIT

**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-177-ACTIVE-V06-POLL-INTAKE-INHIBIT-20261129T12Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Issue:** [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)  
**Draft PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
**Branch:** `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`  
**Base:** `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`  
**Source/test SHA:** `885e5a5d7af79aab6c02594bad5bb12184a9aca6`

## Decision and scope

The active v0.6 ESP8266 and ESP32 sketches poll synchronously for up to 3.5 seconds before sampling the coin input (the source-level P0 recorded on #177). A pulse during that blocking window can be missed while the acceptor remains energized. The current register/poll response is not an approved authenticated configuration envelope, so the safe interim behavior is **deny-only**, not re-enable based on a positive unauthenticated response.

Implemented on both boards:

1. Configure runtime pins, then call `denyRemoteControl()` before starting the setup portal or station connection.
2. Discard register response and retain deny state.
3. Deny immediately before each synchronous poll, discard the poll response, deny again after the request, then continue to coin sampling.
4. Keep `applyRemoteConfig` as a compatibility sentinel that discards its argument and denies; no register/poll field can enable outputs.
5. Do not clear or rewrite pending journal state. `denyRemoteControl()` only disables controller/coin/relay/LED flags, insert mode and active target, then reapplies outputs.

This stops coin/relay admission rather than restoring normal service. Positive admission remains blocked until CORE's authenticated contract and QA acceptance exist.

## Exact source/test changes

- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/BlazePwifiVendo.ino`
- `experiment/openwrt/BlazePwifi/esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino`
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/firmware_source_extract.py`
- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_preflight_inhibit_lab.py`
- `.github/workflows/phx-hw-poll-preflight-inhibit.yml`

The source-extracted C++ harness compiles the actual `applyOutputs()` and `denyRemoteControl()` functions. It covers both relay polarities, 80 simulated samples during the 3.5-second wait, startup ordering, register/poll response discard, remote-config denial and pending-journal preservation. Negative mutations include missing/conditional/late startup deny, missing pre/post poll deny, unguarded second poll, consumed register/poll response, remote-config enable and pending journal mutation.

## CI evidence and failures

- Focused Poll [run 46264103422](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46264103422), job `141350079002`: **PASS** at `885e5a5d7af79aab6c02594bad5bb12184a9aca6`. Both boards, both relay polarities, 80 simulated wait ticks, 0 simulated accepted pulses; startup and configuration mutation suite 5/5 per board; pre/post-poll and response-consumption mutations rejected. `SIMULATED_ONLY=1`; physical markers 0.
- Native Synthetic Journal [run 46264103431](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46264103431), job `141350079019`: **PASS**, 19 steps.
- Initial Full [run 46264103471](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46264103471): CI-0701 PASS; HND-0700 failed because source/workflow changes were newer than PROJECT_HANDOVER. This was not bypassed. Target matrix was still running at the initial checkpoint. This synchronization commit updates PROJECT_HANDOVER, CURRENT_STATE and CHANGE_LEDGER after the source commit; a new exact-head Full run is required.
- **Process correction:** source commit preceded the handover update; the first Full HND-0700 check correctly caught it. The failure remains recorded and the new handover freshness test requires all three canonical records to contain this exact SHA and PR.

## Ownership and safety boundaries

- This is a direct child of the active v0.6 foundation. It does not cherry-pick PR #340, whose ancestry is #283, and does not retarget or modify PR #239, #254, #283, #354, #381 or Master-owned PR #288.
- No shared CORE API, financial/accounting or receipt contract, pending journal implementation, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed.
- No secrets, live money, physical flashing, device resets, production migration, signing, deployment, merge or release tag.
- No physical coin/relay/electrical acceptance, 150 power cuts, 30-device/24-hour soak or recovery test was performed. Hardware accepted=NO; production ready=NO-GO.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not found in the accessible Library search; no Google Drive connector/action was exposed, and no older registry was substituted.

## Next exact action

Run Poll and Full again on the handover-synchronized PR head. Inspect the terminal exact-SHA job inventory. Then obtain MASTER approval of the separate active-v0.6 child, CORE review of the authenticated controller boundary, and QA independent review before any integration. Keep coin/relay admission denied.

## Resume instruction

Continue as PHX-HARDWARE in this repository. Re-read #172/#177/#266/#34/#31/#32/#43, Master assignment/matrix, PRs #239/#254/#283/#340/#381/#382, current branch HEAD and exact workflow runs. Do not assume a signal comment wakes work. Revalidate all refs before modifying source.
