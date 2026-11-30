# PHX-HARDWARE UTC22 — exact-head Full terminal reconciliation at 948f451

**Observed:** 2026-11-30T22:31:48Z  
**Role:** PHX-HARDWARE  
**Master task:** `PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#389 — Defer blocking poll during active coin and pending windows](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Inspected docs HEAD:** `948f451e0b82cf13d9ef8652936102cc2618b5e6`  
**Source/test:** `66c16bc59841c62bc640fcf7ea04fe3714a2629c`  
**Runtime poll-window guard:** `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`  
**Parent PR #388:** `490c71e67c75a9c33b430759459d87689c7c244e`

## Selected task and boundary

The highest-impact unblocked Hardware task this activation was to reconcile the terminal Full result on the live #389 head and refresh the canonical Hardware handovers/ledger. Firmware behavior changes remain blocked by the CORE producer contract, QA parity ownership, and MASTER's first-pulse architecture decision. No dummy `config_revision`, guessed signature, interrupt wiring, or API change was introduced.

## Exact-head CI at 948f451

- PR Poll [#46522253380](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46522253380): **PASS 3/3** — exact-source job `142213860367`, ESP32 PSA 3.3.13 `142213859649`, PSA 4.0.0 `142213860211`.
- Native Synthetic Journal [#46522253415](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46522253415), job `142213860830`: **PASS**.
- Full [#46522253401](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46522253401): **TERMINAL FAILURE**.
  - CI-0701 job `142213860870`: PASS.
  - Controller validation job `142213996216`: FAIL at step 14, Controller protocol parity.
  - ESP8266 job `142213996148`: failed before compile because the upstream package download for `esp8266:python3@3.7.2-post1` returned HTTP 618. This is a dependency-fetch/setup failure, not a firmware source compilation result.
  - ESP32 job `142213996146`: PASS.
  - Android job `142213996254`: PASS.
  - Remaining target/platform jobs PASS; **13/14 target/platform jobs PASS** overall.
  - Update bundle, simulations, candidate, signing, release and publication stages were skipped after mandatory validation failed.

## Controller parity — revalidated from source blobs

The candidate ESP8266 and ESP32 sketch blobs `b21e903e701f31f73b65caa132117273694cd992` and `4b80f2b9695f7170d3eebb8707fa2109f30d2f31` contain zero `config_revision` occurrences. Current main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` and `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` contain one each. The current QA fixture blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires the field.

This confirms the source-parity mismatch only. It does not establish authenticated producer semantics or prove a runtime payment vulnerability. CORE owns the producer contract/golden vectors; QA owns independent assertions. Hardware did not add a dummy field or weaken the test.

## First-pulse P0

The host model remains **SIMULATED**: a 40 ms pulse during a nominal 3.5-second synchronous idle poll yields zero loop samples and one poll; the nonblocking reference yields 20/20 samples. The active/pending-window guard does not solve the idle first-pulse case. MASTER's choice between nonblocking polling and an approved interrupt-capture design remains pending. This is not physical pulse-loss or credited-coin evidence.

## Protected Hardware stack revalidation

- **#239:** OPEN / DRAFT / UNMERGED, Phase-A deny, head `d83b715b116185107737fef721c2eece8feebf39`.
- **#254:** OPEN / DRAFT / UNMERGED, head `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94`. Exact-head Full [#46527107807](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107807) SUCCESS; focused SHA256 [#46527107779](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107779), ControllerAuth [#46527107698](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107698), and Native [#46527107695](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107695) PASS. Full target/platform matrix 14/14, simulations and update bundle PASS; production import, signing handoff, candidate/release publication SKIPPED. Master stack selection remains pending; no rebase/retarget/merge.
- **#283:** OPEN / DRAFT / UNMERGED, current head `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`. ESP8266 blob `70b524485e960665e078856fed8434bc55cb4942`; ESP32 blob `e8dc5c4bfe659326c74bab1aeac367fb5f404afe`. Both sketches guard failed quarantine append before pending clear, but `quarantinePending()` is definition-only/no active callsite. `applyRemoteConfig()` is also definition-only; `response_sig` occurs only in comments and register/poll responses remain ignored/denied. This is source audit only, not a complete recovery lifecycle or hardware durability acceptance.

## Governance and remaining blockers

- Main: `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`; named development branch: `aad3aade72c1156eecba1fed30907c6d0283b2c5`.
- Old owner URL resolves to repository ID `1389289885`, canonical owner `BlazeDevStudio`.
- COE main: `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26: `b382d233ff06c8791b1028bed3c617cc7b670d12`, OPEN / DRAFT / FROZEN / NO STAGING. No destination write or migration.
- Cleanup #266 remains 0/7. Issues #177, #31, #32, #34 and #43 remain OPEN.
- Exact private Google Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not available through the exposed connector surface; Library search did not return that file. No older registry snapshot was substituted.
- README and hourly-signal instructions confirm the GitHub signal is status-only and does not launch AI work. This scheduled activation performed the work directly; no Codex was used.

## Acceptance classification

| Requirement | Status |
|---|---|
| Poll/Native exact-source tests | CI VERIFIED |
| Full integration on 948f451 | FAIL |
| Firmware/platform targets on 948f451 | 13/14 PASS; ESP8266 dependency fetch failed before compile |
| #254 bounded SHA adapter | CI VERIFIED on exact current head |
| First-pulse timing model | SIMULATED |
| Physical coin pulse / relay / electrical acceptance | NOT TESTED |
| 150 power cuts | NOT TESTED |
| 30 devices / 24-hour soak | NOT TESTED |
| Protected signer/witness | NOT ACCEPTED |
| v1-to-v2 migration and durable accounting/replay | NOT ACCEPTED |
| Independent QA/release signoff | NOT ACCEPTED |

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO. Coin/relay admission: DENIED.**

## Next exact action

CORE publishes authenticated/versioned `config_revision` producer semantics and golden vectors; QA independently reconciles the parity assertion; MASTER decides the idle first-pulse architecture and selects the canonical #239/#254 stack. Hardware then implements only the reviewed contract/design and adds failure-injection coverage. Re-run exact-head Full after that work.

No firmware runtime, shared API, NVS schema, finance, signer, witness, migration, COE destination, physical device, release, or production state was changed in this activation. No merge, force-push, flash, reset, real payment, production migration, signing, release tag, deployment or cutover occurred.


## Terminal exact-head result — PR #389 docs HEAD 6206620 (UTC22)

- Observed 2026-11-30T22:46Z; PHX-HARDWARE; PR #389 OPEN / DRAFT / UNMERGED; terminal docs HEAD `620662022bea887f825980aeea98e472921c6281`; source/test `66c16bc59841c62bc640fcf7ea04fe3714a2629c`; runtime guard `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`; parent #388 `490c71e67c75a9c33b430759459d87689c7c244e`.
- Poll #46529855493 PASS 3/3 (exact-source `142240595699`, PSA 3.3.13 `142240595149`, PSA 4.0.0 `142240595671`); Native #46529855396 job `142240595209` PASS.
- Full #46529855594 terminal FAIL: CI-0701 `142240596233` PASS; validation `142240778953` FAIL at Controller protocol parity step 14; 14/14 target/platform jobs PASS (ESP8266 `142240778894`, ESP32 `142240779007`, Android `142240779024`, remaining Orange Pi/Ruijie/x86 jobs `142240779005`, `142240779046`, `142240779059`, `142240779089`, `142240779110`, `142240779115`, `142240779125`, `142240779127`, `142240779130`, `142240779140`, `142240779251`). Update bundle, simulations/emulator, signing, release and publication skipped.
- Parent docs head 948f451 Full #46522253401 also failed parity and had an ESP8266 HTTP 618 dependency-fetch error. ESP8266 succeeded on 6206620; transient setup failure did not reproduce.
- Candidate sketches still have zero `config_revision`; current main has one per sketch; QA fixture requires it. CORE owns producer semantics; QA owns parity. No dummy field or assertion weakening.
- #254 current head `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94` Full #46527107807 PASS; Master stack selection pending. #283 current head `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` retains guarded-but-dormant quarantine and unapproved register/poll response handling. #239 remains Phase-A deny.
- First-pulse model SIMULATED only; coin/relay DENIED. Physical acceptance, 150 power cuts, 30-device/24-hour soak NOT TESTED; signer/witness, migration, durable accounting/replay and independent QA/release signoff NOT ACCEPTED.
- No firmware/runtime/API/NVS/finance/signer/witness/migration/COE destination changed. No merge, force-push, flash, reset, payment, release or deployment.
