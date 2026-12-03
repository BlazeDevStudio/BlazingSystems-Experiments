# PHX-MASTER UTC13 — exact-head controller parity, role CI and registry access

Observed: 2026-12-03T13:33Z
Role: PHX-MASTER; coordination/phoenix/ only
Starting branch HEAD: 0ac99f79296889f83a870b4144b37edacda16371

## Governing documents and control plane

Read the uploaded 00_MASTER_PROJECT_PHOENIX(1).txt, README_FIRST(20261114-191926).md, COMMUNICATION_PROTOCOL(20261114-191907).md, repository AGENTS.md, issue #172, cleanup issue #266, PR #288, COE PR #26 and the live routing manifest.

- AGENTS.md blob d8777e3b58efc41caa5aa3c969c932aee9103d5f requires GitHub source control, restricted Drive registry/manifest/ledger read before mirror work, and explicit BLOCKED/NOT_RECOVERED when access is missing.
- CONTROL PLANE #172 is open. Its body begins with a Dec 2 UTC22 snapshot; the latest Dec 3 comment checkpoint is UTC12. This UTC13 report is a current correction, not a rewrite of history.
- Cleanup #266 is open. MASTER's checkbox remains intentionally unchecked; canonical/duplicate/dead-code inventory and owner-overlap review remain incomplete.
- PR #288 is OPEN / DRAFT / UNMERGED, starting head 0ac99f79296889f83a870b4144b37edacda16371, base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b, 386 changed paths.
- COE PR #26 is OPEN / DRAFT / UNMERGED at b382d233ff06c8791b1028bed3c617cc7b670d12, based on COE main a6513ab4412b4c014eee2863e45cbe32d06cb243.

## Exact live branch identities

| Ref | SHA |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| blazepwifi-v0.5.3-development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| blazepwifi-v0.6.0-audit-foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| phoenix/master-coordination | 0ac99f79296889f83a870b4144b37edacda16371 |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 base-to-main comparison is exactly one commit ahead: only root file promp CallerID was added (+943 lines); no existing path/blob/mode changed. No rebase or retarget. The development branch is named blazepwifi-v0.5.3-development; there is no literal development branch.

## Role PR exact-head CI

Each workflow query used the current live PR head SHA and pull_request event.

| PR / role | Exact head | Exact-head result |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS |
| HARDWARE #254 | aeade756a10894e1d653be2584190bbf9a4388f2 | Four workflows [#46876319967](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319967), [#46876319693](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319693), [#46876319729](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876319729), [#46876320015](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46876320015) PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS |
| HARDWARE #283 | 4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30 | Build [#45057637196](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637196) FAIL; focused quarantine [#45057637178](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637178) PASS |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) and native-auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head pull_request run returned |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head pull_request run returned |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API smoke [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), auth [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS |
| HARDWARE #383 | 47dd4c91a68a5184b9ba0daccb391a34965cd4dd | Build [#46312937554](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937554) FAIL; synthetic journal [#46312937482](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937482) and Poll [#46312937511](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937511) PASS |
| HARDWARE #395 | e9d6497cda49f7d7c49cda391a3d4dfc8737acd2 | Build [#46773226282](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226282) FAIL; Poll [#46773226289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226289) PASS |
| HARDWARE #398 | 482b48deaeaabcda6b798ea63a2e0ee2e9d2faff | Build [#46936193581](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46936193581) FAIL; Poll [#46936193479](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46936193479) PASS |
| HARDWARE #400 | 169f4981b9435ccaca5be25c1e68254103ead1fd | Full [#46990152379](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379) FAIL; Poll [#46990152310](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152310) PASS; Native [#46990152443](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152443) PASS / synthetic LAB only |

Focused pass does not override a failed full build. Synthetic Native is not physical acceptance. Master exact-head Actions returned zero runs; combined status is empty.

## HARDWARE #400 — exact source-grounded Full failure

Current PR #400 docs HEAD is 169f4981b9435ccaca5be25c1e68254103ead1fd; its handover pins source/test SHA ccb9a2665d55836c151c043ddba38c512fe0720d.

At that source/test SHA:
- tests/controllers.sh blob 53a7af25fdee9a650e10e870c4204e0fb43239c6
- ESP32 sketch blob 6e2b8a95d1c9cffe385ced7fde6a7fa9f1cb4658
- ESP8266 sketch blob bb3198137dc85156c5b6cf9a2292b54419fee900

The test loops over both sketches and requires literal applyRemoteConfig and config_revision strings (lines 20–21). Both sketches contain applyRemoteConfig but zero config_revision occurrences. The next literal grep therefore exits nonzero. Exact Full validation job 143854794569 shows step 14, “Controller protocol parity”, failed; its log records the controllers.sh command exiting code 1. The preceding handover, HND-0700, CI-0701, static, v0.3, admin, config and template checks passed. All 14 target/platform jobs passed; downstream update/simulation/signing/candidate/release jobs were skipped.

This is a test-contract mismatch, not evidence that authenticated register/poll configuration exists. Both candidate sketches keep applyRemoteConfig as a no-op that calls denyRemoteControl; the deny path disables controller/coin/relay/LED admission and clears active target while leaving pending journal fields untouched. Master contract CONTROLLER_REGISTER_POLL_AUTH_CONTRACT.md blob e1a36847449754cf0c040152d6c6293f7aa07c74 records the required boundary.

Ownership:
- CORE: publish canonical authenticated response bytes, algorithm/key identity boundary, nonce/device/action binding, monotonic revision semantics, error semantics and golden vectors. Do not invent a response signature or enable positive admission.
- QA: replace stale consumer-side config_revision literal requirement with source-linked negative assertions for runtime config immutability, output-off denial, pending-journal preservation and malformed/missing/stale/replayed/wrongly-bound envelope rejection. Independently test CORE vectors.
- HARDWARE: retain deny-only consumer; consume approved contract only after CORE/QA gates and rerun Full on its own source branch.
- MASTER: preserve cross-role contract and exact-SHA integration record. No subsystem source edits.

## COE route and migration provenance

OWNERSHIP_ROUTES.json blob 503c7290844820d0fe9153c02d69999b438553b5 declares 11 routes, DRAFT_REVIEW_ONLY, Master destination null, source ref 6be5d19b..., candidate PR #26 at b382d233.... Broad Rental mapping is manual-file-mapping-only with copy_permitted=false. COE #26's five exact-candidate workflows are CANCELLED: [#43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563), [#43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800), [#43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557), [#43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609), [#43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632). FROZEN / NO STAGING. No destination write, route repin or source move.

## Private registry, automation and execution limits

- Actual private Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were not available through connected tools. Library search returned older v3–v7 snapshots and a private checkpoint referencing v11, not canonical v11 bytes. No substitute was used; no private registry content or IDs are reproduced. Google Drive read connector is not exposed. NOT_RECOVERED / BLOCKED.
- Automation inventory shows Phoenix Master Hourly Development active; Blaze Hourly Production Development paused; no enabled automation titled exactly Blaze Production Continuation was returned. CORE remains reserved to its owner regardless; no CORE work or competing worker was initiated.
- GitHub source/tree/metadata inspections and exact-head Actions reads above were executed. Master test suite NOT RUN. No Master Actions/statuses. No physical hardware, power-cut or soak tests.
- No merge, rebase, release, flash, secret provisioning, payment operation, destination staging or financial migration occurred.

## Release gate

PRODUCTION NO-GO. Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native hardware acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified.

## Resume point

Re-read live refs before the next edit. Continue the path/blob/mode/ancestry inventory for cleanup #266; keep MASTER's checkbox open until canonical/duplicate/dead-code evidence and owner-overlap review are complete. CORE/QA/HARDWARE own the controller parity dependencies above.
