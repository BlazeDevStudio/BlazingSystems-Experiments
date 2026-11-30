# Phoenix role assignments and exact-head evidence

**Last verified:** 2026-12-01, UTC17 in-hour correction.  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Master branch:** `phoenix/master-coordination` (starting head `fc57dc401a0ff8d685e21064ec8bfc52acda5c23`; this document is part of its next coordination-only commit).  
**Master PR:** [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288), OPEN / DRAFT / UNMERGED, base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`.

## Ownership authority

`OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29`: schema v1, 11 routes, `DRAFT_REVIEW_ONLY`. PHX-MASTER owns `coordination/phoenix/` only; target is `null`. CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE source branches remain role-owned. No route was promoted.

## Current role PRs and exact-head CI

| Role | PR / exact head | Exact-head evidence | Current disposition / next owner action |
|---|---|---|---|
| CORE | [#252](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/252) `c82705f2de865c89ab733b10efa84f26f56a5cc4` | [Build #42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS | OPEN / DRAFT. CORE retains authenticated controller producer semantics and its source branches. CORE continuation remains reserved; MASTER made no CORE change. |
| RENTAL | [#289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/289) `68928774d0d7cf65adb26bc6b54199a3159d066c` | [Build #43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) PASS; [native auth #43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS | OPEN / DRAFT. Role-owned Android/rental source remains untouched. |
| RENTAL | [#328](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/328) `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | [Build #45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; [API21/23 #45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), [auth/recovery #45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), [APK identity #45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS | OPEN / DRAFT / NO-GO. RENTAL owner resolves Build failure; focused passes do not replace the failed full workflow. |
| PISONET | [#255](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/255) `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | [Windows Release #42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS | OPEN / DRAFT. PISONET source and transport remain owner-controlled. |
| HARDWARE | [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) `f3b42483f751a966e49fbc354617080eb8ba12d8`; parent #388@ `490c71e67c75a9c33b430759459d87689c7c244e` | [Poll #46481500104](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481500104) PASS; [Native #46481499982](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481499982) PASS; [Full #46481500123](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481500123) still in progress, but mandatory handover-freshness job failed | OPEN / DRAFT / DENY-ONLY. Source/test remains `85f25ceb3e0b946ba0cb7fd0a4bc85fcde2ef33a`; runtime guard `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`. The docs-only head commit appended a ledger addendum but did not refresh canonical `CHANGE_LEDGER.md`; CI job 142070646987 failed step 3 because that canonical ledger still last checkpointed `065625d4`. HARDWARE must update its canonical handover, refresh PR #389 and P0 #177 pins/counts, then rerun Full. Idle first-pulse gap remains OPEN. |
| QA | [#290](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/290) `5c29d15994cee1279058f1eca12f2a3180704292` | [Windows synthetic #43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS | OPEN / DRAFT. QA retains independent parity assertions. |
| QA | [#292](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/292) `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned | OPEN / DRAFT / RED. QA owner must provide exact-head evidence. |
| RELEASE | [#291](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/291) `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned | OPEN / DRAFT. RELEASE owner must provide exact-head validation; no signing or publishing authority granted. |

## Master-path candidate boundary

[PR #387](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/387) remains OPEN / DRAFT / UNMERGED at `e4bee033e4018392f16547a0d0cdc70b027030be`, based on Master `abb998b13e210b0829bcb1e12c329abc90cc84c5`. Its seven changed paths overlap Master-owned coordination/phoenix; its description labels it a Codex review submission; no exact-head CI returned. It is unaccepted: no code copied, cherry-picked, rebased or adopted.

## Cross-repository integration

COE [PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) is OPEN / DRAFT / FROZEN at `b382d233ff06c8791b1028bed3c617cc7b670d12`, base `main@a6513ab4412b4c014eee2863e45cbe32d06cb243`. All five PR #26 workflows are CANCELLED. No staging or destination writes.

## Governance and execution limits

- Experiments main `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`; development `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5`; COE main `a6513ab4412b4c014eee2863e45cbe32d06cb243`.
- Experiments main/development and COE main report `protected=false`, required-status enforcement off. Master branch protection remains UNKNOWN.
- Cleanup issue #266 remains OPEN / 0-of-7.
- The owner-private Drive registry v11 and newer corrections are NOT RECOVERED; no Google Drive connector surfaced. No older Library snapshot was substituted.
- Master commit `fc57dc401a0ff8d685e21064ec8bfc52acda5c23` has no associated Actions run. `verify_coordination.py`, `test_architecture_contracts.py` and the full Master suite remain NOT RUN because no authenticated local checkout is available; prior ordinary Git DNS probe failed.
- The visible separate development automation is PHX-HARDWARE. The user-designated CORE continuation remains reserved; no CORE source or automation was changed.

**PRODUCTION NO-GO.** No merge, release, signing, secret provisioning, firmware flash, physical test, real payment operation, financial migration or customer cutover was performed.