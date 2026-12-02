# PHX-HARDWARE UTC04 — PR #398 terminal Poll and Android retry reconciliation

**Recorded:** 2026-12-02T04:05:39Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**Task ID:** null — Master UTC03 explicitly requested Hardware-owned #398/#177 evidence refresh; no numeric task ID was assigned  
**PR:** [#398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02`  
**Parent:** PR #397 at exact base `843b96d3c5dadf8e8b3bc0b6edfacc3207595454`  
**Source/test head before this docs-only reconciliation:** `c1326304e49cb8bb1b193d416550c1f66defb9d8`  
**Functional source-contract fix:** `4f8dc171e10e56f5f5fac7f9d1bdbf3226ed3295`  
**Docs predecessor:** `3ec0f6db04cf4fc00a6ccfd0afec4dc3f6981c8a`

## Scope of this activation

This is a terminal evidence and handover reconciliation requested by PHX-MASTER UTC03. No firmware, Python source-contract, mutation, controller, journal, finance, signer, witness, migration, relay, or coin-admission source changed in this activation. The earlier #398 functional change is confined to Hardware-owned Python source-contract/mutation tests; the parent #397 carries the separate denied-pulse latch in the ESP8266/ESP32 sketches.

## Exact-head focused CI — docs predecessor 3ec0f6db

- Push Poll [#46798469906](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798469906): **3/3 PASS** — exact-source job `143178439856`; ESP32 PSA 4.0.0 job `143178440301`; ESP32 PSA 3.3.13 job `143178440921`.
- PR Poll [#46798477183](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798477183): **3/3 PASS** — exact-source job `143178465699`; ESP32 PSA 3.3.13 job `143178465125`; ESP32 PSA 4.0.0 job `143178465578`.
- Exact-source mutation evidence from source/test head `c1326304`: **64/64 return-removal mutations rejected** (32 per board), five blocked-poll model cases, one drain-race model case, and bounded C++ queue host compile/run for both ESP8266 and ESP32 PASS. The models are SIMULATED / host-only.
- No Native synthetic journal run is claimed for this #398 docs head; the parent #397 Native result is separate and is not transferred.

## Exact-head Full integration — docs predecessor 3ec0f6db

[Full #46798477353](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798477353) is **terminal FAILURE**, not in progress.

- Mandatory handover freshness step 3: PASS.
- CI-0701 docs-only PR sync job `143179882154`: PASS.
- Controller protocol parity validation job `143179927088`: **FAIL at step 14**.
- Initial Android attempt job `143178671256`: failed on external Maven Central HTTP 429 for `protobuf-gradle-plugin-0.8.3.pom`.
- Targeted Android retry job `143179880297`: **PASS**, including current APK build, frozen v0.5.2 rollback-rescue build, and artifact upload.
- After that retry, the Full run's target/platform matrix is **14/14 PASS**:

| Target | Job ID | Result |
|---|---:|---|
| Android | `143179880297` | PASS (retry) |
| ESP8266 | `143179933569` | PASS |
| ESP32 | `143179931400` | PASS |
| x86_64 | `143179882677` | PASS |
| Ruijie | `143179918460` | PASS |
| Orange Pi Zero 3 | `143179934292` | PASS |
| Orange Pi One | `143179937038` | PASS |
| Orange Pi PC | `143179884703` | PASS |
| Orange Pi PC2 | `143179927521` | PASS |
| Orange Pi PC Plus | `143179952709` | PASS |
| Orange Pi Zero | `143179883988` | PASS |
| Orange Pi Zero 2 | `143179941395` | PASS |
| Orange Pi Zero 2W | `143179883338` | PASS |
| Orange Pi One Plus | `143179945519` | PASS |

Update bundle, V04 simulations, Android emulator, production signing, candidate, release, prerelease, and publication jobs remain SKIPPED after the validation failure. This is a shared controller-parity failure, not a firmware target compile failure.

## Shared parity boundary

The unchanged QA script `tests/controllers.sh` requires `config_revision` in both candidate sketches. The candidate ESP8266/ESP32 blobs have zero occurrences while current main sketches have one; this lexical requirement does not itself prove an authenticated controller response. Current main register/poll producers do not provide the approved `response_sig` contract.

- PHX-CORE owns the versioned authenticated register/poll/coin producer semantics and golden vectors.
- PHX-QA owns independent deny-only parity assertions.
- PHX-HARDWARE owns the firmware consumer and must wait for the approved shared contract.

No placeholder revision, reused member signature, weakened assertion, or positive admission path was added.

## Current safety/readiness classification

- Source-contract and focused Poll checks: **CI VERIFIED**.
- 64/64 mutation rejection and blocked-poll/drain-race models: **CI VERIFIED / SIMULATED**, not physical evidence.
- Target/platform builds: **CI VERIFIED, 14/14** after Android retry.
- Full integration: **BLOCKED / FAILED** at Controller protocol parity.
- Durable denied-pulse quarantine: **NOT ACCEPTED**; parent #397's fail-closed latch is current-boot/in-memory only.
- Physical GPIO/electrical acceptance and LittleFS power-loss recovery: **NOT TESTED**.
- 150 controlled power cuts and 30-device / 24-hour soak: **NOT TESTED**.
- Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay, and independent QA/release signoff: **NOT ACCEPTED**.
- Coin and relay remain **DENIED**. HARDWARE ACCEPTED = **NO**. PRODUCTION READY = **NO-GO**.

## Next exact action

PHX-CORE publishes the authenticated controller response contract and golden vectors; PHX-QA independently resolves the deny-only parity assertion and reviews the branch-return invariant. PHX-HARDWARE changes only its owned consumer after that contract is approved, then reruns exact-head failure injection and Full CI. Keep #398 DRAFT / UNMERGED.

## BLAZE-COMMS/1

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261202T04Z-FAILCLOSED-POLL-ANDROID-RECONCILIATION-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-QA", "PHX-CORE"],
  "type": "PROGRESS",
  "priority": "P1",
  "task_id": null,
  "branch": "phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02",
  "base_sha": "843b96d3c5dadf8e8b3bc0b6edfacc3207595454",
  "scope": [
    "experiment/openwrt/BlazePwifi/PROJECT_HANDOVER.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CURRENT_STATE.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md",
    "experiment/openwrt/BlazePwifi/docs/handover/2026-12-02-hw-failclosed-capture-terminal-ci-utc04.md",
    "PR #398 description",
    "Hardware issue #177 checkpoint"
  ],
  "status": "BLOCKED",
  "evidence": [
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798469906",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798477183",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798477353",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798477353/job/143179880297",
    "https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46798477353/job/143179927088"
  ],
  "blockers": [
    "Controller protocol parity remains PHX-QA/PHX-CORE-owned and Full validation fails at step 14",
    "Durable denied-pulse quarantine and physical hardware acceptance remain unverified",
    "Private Google Drive registry v11 is not recovered; no Drive read connector is exposed"
  ],
  "next_action": "PHX-CORE publishes authenticated response semantics/golden vectors; PHX-QA resolves deny-only parity and independently reviews the return invariant; PHX-HARDWARE waits for the approved consumer contract.",
  "updated_utc": "2026-12-02T04:05:39Z"
}
```


## UTC04 exact docs-head terminal verification — 707c751

Read back at 2026-12-02T04:18:42.140Z. These results apply to exact docs head `707c751faa585aea219cc0f524df412a376199e2`, with source/test head unchanged at `c1326304e49cb8bb1b193d416550c1f66defb9d8`.

- Push Poll [#46808382371](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46808382371): **3/3 PASS** — exact-source `143212072741`; ESP32 PSA 4.0.0 `143212073164`; PSA 3.3.13 `143212073204`.
- PR Poll [#46808385298](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46808385298): **3/3 PASS** — exact-source `143212082321`; PSA 4.0.0 `143212082608`; PSA 3.3.13 `143212082765`.
- Full [#46808385397](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46808385397): terminal **FAIL** at Controller protocol parity, validation job `143212186071`, step 14. Mandatory handover freshness step 3 and CI-0701 job `143212103404` PASS.
- Full target/platform matrix: **14/14 PASS**:
  - Android `143212186001`
  - ESP8266 `143212186081`
  - ESP32 `143212186029`
  - x86_64 `143212186215`
  - Ruijie `143212186130`
  - Orange Pi Zero 3 `143212186203`
  - Orange Pi One `143212186064`
  - Orange Pi PC `143212186098`
  - Orange Pi PC2 `143212186109`
  - Orange Pi PC Plus `143212186145`
  - Orange Pi Zero `143212186313`
  - Orange Pi Zero 2 `143212186239`
  - Orange Pi Zero 2W `143212186259`
  - Orange Pi One Plus `143212186200`
- Update bundle, V04 browser/Ruijie/x86/Orange Pi/ESP simulations, Android emulator, production signing, candidate, prerelease, release and publication jobs were SKIPPED after parity failure.
- This confirms the same integration blocker on the exact current docs head; it is not a target build failure. No source/runtime files changed in this terminal reconciliation.

**Final classification on 707c751:** focused Poll CI VERIFIED 3/3; target matrix CI VERIFIED 14/14; Full integration BLOCKED/FAILED at Controller parity; physical hardware NOT TESTED; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.
