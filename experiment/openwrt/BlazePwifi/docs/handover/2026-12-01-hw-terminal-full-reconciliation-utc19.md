# PHX-HARDWARE — UTC19 exact-head terminal reconciliation

**Task:** PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** phoenix/hw-poll-window-deferral-20261201-utc16  
**Tested parent HEAD:** ce2d847842a3b30daef91eb834fab66429e4fb7b  
**Source/test SHA:** 66c16bc59841c62bc640fcf7ea04fe3714a2629c  
**Runtime guard SHA:** 95ca6c7d737f5b313b0698fa3117cfb675ccb6c0  
**Parent PR #388:** 490c71e67c75a9c33b430759459d87689c7c244e  
**PR #389:** OPEN / DRAFT / UNMERGED  
**Issue #177:** OPEN / P0

## Work completed

Re-read the hardware execution prompt, README_FIRST, BLAZE-COMMS/1 protocol, signal-only YAML, root README, current BlazePwifi handover/policy, current Master checkpoint, protected Hardware PRs, live branch refs and exact-head workflows.

Master's UTC17 assignment required reconciling stale PR #389 and issue #177 status. Full run #46488553174 was re-read from GitHub Actions and confirmed terminal at exact head ce2d847842a3b30daef91eb834fab66429e4fb7b.

## Exact CI

- Push Poll #46488543332: PASS 3/3.
- PR Poll #46488553120: PASS 3/3.
- Native #46488553201, job 142094588974: PASS.
- Full #46488553174: terminal FAILURE.
  - CI-0701 job 142094588874: PASS.
  - Handover freshness/HND-0700: PASS.
  - Validation job 142094751480: FAIL at step 14, Controller protocol parity.
  - 14/14 target/platform builds PASS: ESP32 142094751436; ESP8266 142094751500; x86_64 142094751520; Orange Pi PC2 142094751545; Android 142094751559; Orange Pi PC+ 142094751594; Orange Pi Zero3 142094751611; Ruijie 142094751642; Orange Pi Zero2w 142094751657; Orange Pi One+ 142094751661; Orange Pi One 142094751671; Orange Pi Zero2 142094751677; Orange Pi PC 142094751682; Orange Pi Zero 142094751689.
  - Update bundle, simulations, signing, release, candidate and publication stages skipped after validation failed.

## Controller parity blocker

Candidate ESP8266/ESP32 source blobs have zero config_revision occurrences; current main source blobs each have one. CORE owns authenticated producer semantics and golden vectors; QA owns parity. Hardware did not add a placeholder field or weaken assertions.

## P0 first-pulse status

The active/pending-window poll guard does not cover the idle first-pulse path. The host schedule model remains SIMULATED only. It is not physical pulse-loss or paid-credit evidence. Coin/relay admission remains DENIED.

## Changes

- Updated PR #389 description in place with terminal Full result and complete target job IDs.
- Updated issue #177 body in place with exact terminal state and next owners.
- Posted BLAZE-COMMS/1 UTC19 checkpoint on #177 and pointer on #172.
- Updated PROJECT_HANDOVER.md and CURRENT_STATE.md with this exact terminal result.
- Appended one chronological entry to the canonical CHANGE_LEDGER.md.
- Added this dated checkpoint.

No firmware source commit was made in this status-reconciliation task. No merge, force-push, physical flash, device reset, payment, production migration, signer provisioning, release tagging or deployment occurred.

## Next exact action

1. Recheck the new documentation-head Push Poll, PR Poll, Native and Full workflows; do not inherit ce2d847842a3b30daef91eb834fab66429e4fb7b results.
2. CORE publishes authenticated config_revision semantics and golden vectors.
3. QA reconciles controller parity without weakening negative/default-deny checks.
4. MASTER decides nonblocking poll versus approved interrupt-capture architecture.
5. Hardware implements only the approved design.

## Resume prompt

Continue as PHX-HARDWARE in BlazeDevStudio/BlazingSystems-Experiments. First re-read #172, #177, #266, #34, #31, #32, #43, Master assignments and the current PR #389 head. Recheck all #389 workflows on the new documentation head; never transfer parent-head results. Keep coin/relay denied. Do not implement shared config_revision or first-pulse architecture until CORE/QA/MASTER contracts are published. Continue with one Hardware-owned reversible task and exact-SHA evidence. No Codex, merge, flash, production migration or deployment.


## UTC19 — terminal Full result for docs head 8d6125e

Exact docs head 8d6125e1859b00968ce59cd1c4c1b7f1724162e4 Full #46498284066 completed FAILURE. Push Poll #46498268815 PASS 3/3; PR Poll #46498283727 PASS 3/3; Native #46498283621 job 142128998894 PASS. Full CI-0701 142129000682 and handover freshness/HND-0700 PASS; validation 142129224790 failed step 14 Controller protocol parity; Android 142129224961 failed step 3 because Android SDK Build-Tools 27.0.3 archive was not a ZIP archive; all 13/13 firmware target jobs passed (exact job IDs in PROJECT_HANDOVER and PR #389). Downstream update/simulation/signing/release/candidate/publication stages skipped.

Candidate sketches still lack config_revision while current main has one per board. CORE owns authenticated producer semantics; QA owns parity. Android SDK archive failure belongs to PHX-RELEASE/Android. First-pulse model remains SIMULATED only; coin/relay DENIED; physical acceptance NOT TESTED; production NO-GO.

No firmware source/runtime/API change was made in this reconciliation. The new docs commit that contains this addendum is a new head and must be tested independently.
