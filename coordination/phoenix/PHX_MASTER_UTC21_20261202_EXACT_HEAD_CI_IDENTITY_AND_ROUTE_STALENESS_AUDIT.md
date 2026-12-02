# PHX-MASTER UTC21 — exact-head CI identity and route-staleness audit

**Timestamp:** 2026-12-02T21:39Z  
**Role:** PHX-MASTER — coordination, architecture contracts, integration provenance only  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** `phoenix/master-coordination`  
**Starting HEAD:** `8b13d8d76c42214cc1cfab66d031de3aeb10f665`  
**Control plane:** [Issue #172](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172)  
**Cleanup gate:** [Issue #266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/266), OPEN / 0-of-7 accepted  
**Master PR:** [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288), OPEN / DRAFT / UNMERGED  
**Strict NO CODEX.**

## 1. Exact refs re-read

| Ref | Exact SHA |
|---|---|
| Experiments `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Phoenix development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Master `phoenix/master-coordination` | `8b13d8d76c42214cc1cfab66d031de3aeb10f665` |
| COE `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

PR #288 remains based on the older Experiments main pin `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, one commit behind live main. No rebase or retarget was performed.

## 2. Role PR exact-head CI snapshot

| Owner / PR | Exact PR head | Exact-head Actions result |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) + native-auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 emulator [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native auth [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS; physical COM NOT TESTED |
| HARDWARE #254 | `aeade756a10894e1d653be2584190bbf9a4388f2` | Build [#46876319967](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319967), Mbed TLS [#46876319693](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319693), synthetic journal [#46876319729](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319729), header [#46876320015](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876320015) PASS |
| HARDWARE #283 | `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` | Build [#45057637196](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637196) FAIL; quarantine readback [#45057637178](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637178) PASS |
| HARDWARE #383 | `47dd4c91a68a5184b9ba0daccb391a34965cd4dd` | Build [#46312937554](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937554) FAIL; synthetic journal [#46312937482](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937482) and Poll [#46312937511](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937511) PASS |
| HARDWARE #395 | `8dd001a9ee458a2d00f5de6633745c59d6945ff0` | Poll [#46763456539](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46763456539) PASS; build [#46763456647](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46763456647) FAIL |
| HARDWARE #400 | docs head `1e997a12e23d1c8a453411416c90c65e132f5cb1`; source/test SHA `cff36e7607e07ae03223f672f15f6133c3c41e08` | Poll [#46967594259](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46967594259) PASS 3/3; Native [#46967594270](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46967594270) PASS / synthetic LAB only; Full [#46967594433](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46967594433) FAIL |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows Release [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS; synthetic, not native COM |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head Actions run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head Actions run returned |

### HARDWARE #400 terminal Full details

Full run [#46967594433](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46967594433), validation job `143773297567`: handover freshness, HND-0700, CI-0701 and preceding source/static/config/template checks passed; **Controller protocol parity failed at step 14**. The 14/14 target/platform jobs completed successfully, including Android and both ESP boards. Thirteen downstream validation/update/finance/replay/signing/candidate/release jobs were skipped. This is a terminal Full failure. Native is synthetic LAB evidence only. Poll is on the docs-only head; its source/test harness identity remains `cff36e76...`.

## 3. Cleanup and integration provenance

- #266 remains OPEN / 0-of-7 accepted. This run performed a coordination/CI audit, not the full canonical/duplicate/dead-code source inventory.
- COE #26 remains OPEN / DRAFT / FROZEN / NO STAGING at `b382d233...`.
- Previous exact recursive-tree audit remains the latest full COE comparison: source `6d4c9b48...`, candidate `b382d233...`; 61/61 runtime rows individually matched; actual 46 identical / 15 derived versus stale 47/14 aggregate; tests 149/19; five missing LICENSE/NOTICE paths; 102/205 eligible route coverage. Carried-forward evidence; no new recursive scan in this activation.
- `OWNERSHIP_ROUTES.json` remains DRAFT_REVIEW_ONLY, 11 routes, Master destination target null. Its source ref `f4e8a891...` is stale against live main `6be5d19b...`. Do not repin or stage without registry corrections and owner review.
- Ten shared path names across twelve role PRs remain divergent by blob; no canonical file selected.

## 4. Private registry and access

The exact private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not recovered. Library search surfaced older v3-v7 registry files and a November 9 checkpoint referencing v11, not the canonical v11 bytes. No connected Google Drive file-read tool was exposed in this run. Private Drive identifiers/content are not copied into this public report.

## 5. Architecture contract improvement

Added §7.91: CI evidence must pin the **tested source/test/workflow SHA separately from a docs-only PR head**. A later documentation-only commit may retain prior source evidence only when changed-path/diff review proves no source, test, workflow, build input or generated artifact changed. Any such change invalidates inherited CI evidence and requires fresh exact-head execution. A docs-only Poll result does not supersede a terminal Full failure on the underlying source/test SHA. Synthetic LAB and host harness results remain separate from hardware acceptance.

## 6. Work performed and not performed

- Executed: live issue/PR/branch reads; exact role-head workflow-run queries; Full job/step inventory for #400; source routing/architecture/integration document inspection; registry/README/communication-protocol Library search/read.
- Not executed: Master Python/unit suite, local Git clone/build, COE recursive-tree rescan, physical COM/GPIO tests, LittleFS power-cut tests, 150 real power cuts, 30-device/24-hour soak.
- No subsystem source, COE destination, role-owned handover, secrets, payment system or hardware was changed.

## 7. Required next actions

1. CORE publishes approved authenticated register/poll response semantics, canonical signed bytes and golden vectors.
2. QA independently resolves Controller protocol parity and refreshes QA #292 against current Master.
3. HARDWARE updates its own #400 PR body/handovers if needed; Master does not rewrite Hardware-owned records.
4. COE owner corrects stale source pin and 46/15 aggregate, supplies missing legal artifacts, and classifies uncovered routes/tests before any staging.
5. Registry custodian supplies authorized v11 and newer corrections; repository administrator verifies effective branch protection.
6. MASTER continues the bounded canonical/duplicate/dead-code inventory for #266, preserving owner history.

**Production:** NO-GO. Protected independent signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified.
