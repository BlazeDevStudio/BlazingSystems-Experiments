# PHX-HARDWARE UTC22 — terminal evidence reconciliation

**Role:** PHX-HARDWARE  
**Task ID:** null (no new task ID assigned by MASTER)  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#395](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/395), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`  
**Parent:** PR #393 at `da107d04c9606e420624e1b5e9bce22b8ad7389d`  
**Docs predecessor:** `77916b8bf9dee9036e4f7f7b4106a4b8c2cb3ab8`  
**Source/test head carried forward:** `a2e9133dc238922fab7348f39bcc90fb716be8d6`

## Purpose and scope

This is the Master-assigned, reversible reconciliation of PR #395's stale description and handover evidence. It records terminal results for the exact docs predecessor above and preserves the existing source/test commit. No firmware runtime source, controller API, journal, accounting, signer, witness, migration, relay or coin-admission behavior changed in this reconciliation.

The existing Hardware host-lab AST guard rejects `posix` and `_posixsubprocess` import roots; the three associated mutation snippets are parsed as AST and never execute a process. This is host-lab CI evidence only, not physical hardware acceptance.

## Exact-head CI — docs predecessor 77916b8bf9dee9036e4f7f7b4106a4b8c2cb3ab8

### Poll

[Poll #46753697597](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46753697597) — **COMPLETED SUCCESS, attempt 3, 3/3 jobs PASS**.

- Exact-source job `143025489976`: PASS.
- ESP32 PSA 3.3.13 job `143025489482`: PASS.
- ESP32 PSA 4.0.0 job `143025487247`: PASS.

The exact-source log also records the runtime GPIO failure-injection suite passing for ESP8266 and ESP32. This does not constitute physical GPIO acceptance.

### Full

[Full #46753697706](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46753697706) — **COMPLETED FAILURE, attempt 1**.

- CI-0701 docs-only PR sync job `143023377226`: PASS.
- Mandatory handover freshness: PASS.
- Validation job `143023547274`: FAIL at **Controller protocol parity**.
- All **14/14 target/platform build jobs PASS**:
  - ESP32 `143023547107`
  - Orange Pi PC `143023547168`
  - x86_64 `143023547229`
  - Ruijie `143023547254`
  - Orange Pi PC Plus `143023547317`
  - Android `143023547385`
  - Orange Pi PC2 `143023547465`
  - Orange Pi One `143023547512`
  - ESP8266 `143023547535`
  - Orange Pi Zero `143023547572`
  - Orange Pi Zero2W `143023547604`
  - Orange Pi One Plus `143023547632`
  - Orange Pi Zero2 `143023547711`
  - Orange Pi Zero3 `143023547712`

The update bundle, V04 browser/Orange Pi/x86/Ruijie/ESP simulations, production signing handoff, prerelease, release, Android emulator, candidate gate and lab-preview publication were skipped after validation failed. No release evidence is implied.

## Ownership and blockers

- QA owns the deny-only Controller parity assertion. The candidate sketches intentionally do not provide an unauthenticated `config_revision` token merely to satisfy a lexical check.
- CORE owns the versioned authenticated controller register/poll/coin response contract and golden vectors. Member `response_sig` is not a substitute.
- PR #394 remains a separate lineage blocker: its metadata base SHA is `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`; current #393 base head is `da107d04c9606e420624e1b5e9bce22b8ad7389d`. Exact compare of #394 head `e7392f47040bf16bfee1668c7eafd081afad7cdf` against current #393 is **4 ahead / 19 behind**, merge base `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`. No retarget, rebase or force-push was performed. MASTER must decide whether a clean replacement child is authorized.
- Cleanup #266 remains OPEN / 0-of-7 accepted. Issues #31, #32, #34 and #43 remain open P0 blockers.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` remains NOT RECOVERED; no Google Drive read connector was exposed. No older registry was substituted.

## Readiness classification

- Host-lab AST / focused Poll: **CI VERIFIED**.
- Target/platform builds on the exact docs predecessor: **CI VERIFIED, 14/14**.
- Controller integration: **FAILED / BLOCKED**.
- Native synthetic journal: **NOT RUN**.
- Physical GPIO/electrical acceptance, LittleFS power-loss recovery, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**.
- Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**.
- HARDWARE ACCEPTED: **NO**. PRODUCTION READY: **NO-GO**. Coin and relay remain DENIED.

## Next exact action

QA resolves the deny-only parity assertion; CORE publishes the authenticated controller response contract and golden vectors; MASTER decides the safe #394 lineage disposition. PHX-HARDWARE then resumes only the approved Hardware-owned task. No merge, flash, deployment, migration, signing, release or cutover is authorized by this note.

Updated UTC: 2026-12-01T22:36:34Z
