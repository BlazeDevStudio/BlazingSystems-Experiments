# PHX-MASTER UTC11 — first-edge P0 reconciliation, current role CI and COE #26 gate

**As-of:** 2026-12-02 11:46 UTC  
**Role:** PHX-MASTER  
**Scope:** coordination/phoenix/, architecture/interface contracts, cross-repository provenance and integration matrix only.  
**Safety:** Strict NO CODEX. No subsystem source, COE destination, hardware, financial state, signing, release or payment path changed.

## 1. Execution disposition

This run completed a source-grounded reconciliation requested by HARDWARE in PR #400 comment 7343919273. It distinguishes the older #389 idle-poll gap from the current #400 ISR-capture candidate and records why neither host tests nor green target builds close P0 #177.

The Master branch and PR #288 were both at 4441907bb184b6732d8da1770a59762e7e83a1df at audit start. The UTC10 ROLE_ASSIGNMENTS.md and REPOSITORY_ROUTING.md text still embedded 1237a726 as current; that value did not match the live Git ref or PR metadata. The UTC11 update corrects this stale coordination pin.

## 2. Exact live repository refs

| Repository / branch | Exact ref |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Legacy development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 comparison | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master at audit start | 4441907bb184b6732d8da1770a59762e7e83a1df |
| Master PR #288 base | f4e8a891aed8af86d5fd315d28750a0ac3a7372b |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 candidate | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 is OPEN / DRAFT / UNMERGED. Its starting changed-file list contains 362 paths, all under coordination/phoenix/. No rebase, retarget or merge was performed.

## 3. P0 #177 — exact distinction between #389 and #400

Issue #177 remains OPEN. Its title, “coin pulse missed during 3.5s synchronous ESP Vendo poll,” describes the older idle-poll sampling gap. The current source must be described by branch, not by a generic “fixed” label.

### #389 — old poll-deferral stack

- PR #389: OPEN / DRAFT / UNMERGED.
- HEAD: 32547c0ca8d5d64894df95423edcbd19878528f6.
- Base #388: 490c71e67c75a9c33b430759d87689c7c244e.
- ESP8266 sketch blob: b21e903e701f31f73b65caa132117273694cd992.
- ESP32 sketch blob: 4b80f2b9695f7170d3eebb8707fa2109f30d2f31.
- Poll-lab blob: ac7c85854d377b15acbb31ff9d2fcbb0ea1af0d9.

The deferral guard avoids the blocking poll while insertMode/pending conditions are active. In the idle case, the synchronous post("poll") still precedes the first digitalRead(runCoinPin). The branch has no coin-pin ISR. Its poll_window_deferral_lab.py explicitly characterizes this remaining first-sample gap; that is a gap characterization, not acceptance.

### #400 — separate ISR-capture candidate

- PR #400: OPEN / DRAFT / UNMERGED.
- Current docs/head: 312a2f87fde6f6ffbe0d9c6db0e58812c18ded33.
- Source/test commit reported by Hardware: 7a19d7b45de10cff497677104397584fd3cf80e7.
- Base #398: cbe8e2f91178982865333366b93dbff1088003fb.
- It is a separate restack based on #398, not a child/rebase of #389.

Exact source blobs at #400 HEAD:
- ESP8266 sketch f53e10982269c926c71898738531ecd6083bf208.
- ESP32 sketch 667d8b54421e3fc1133ce15445c4967bf872c948.
- ESP8266 CoinPulseCapture.h beef7c3efc798f89444fb5708b863aa7f7b186c2.
- ESP32 CoinPulseCapture.h 31b07e336f1b3ba1f3caa96c97490d7610ea0128.
- Host regression file 37be06fb551f0828e2a738c2aeb80d7aae401a3e.

The candidate validates runtime pins, denies outputs, then attaches the coin ISR before network setup. The fixed queue holds up to 20 timestamped events in volatile RAM. The loop drains before/after web handling and again after the synchronous poll.

### Critical limitation: captured is not durably quarantined

The host test's simulateSynchronousPollInterrupts() marks a loopTaskBlocked model flag and directly invokes the registered callback for supplied edge timestamps. It demonstrates that the queue preserves events under that host schedule. It does not execute the actual HTTP request, physical interrupt controller, electrical GPIO, real firmware scheduler or power-loss path.

When processCapturedCoinPulses() handles an edge while insertMode is false, fsReady is false or activeTarget is empty, it logs the event and calls failClosedCoinCapture(). That helper sets fsReady=false, pendingReady=true, denies outputs and prints a serial message. It does not append a durable quarantine record. The ISR queue is RAM-only; a reset or power loss before drain loses the queued edge evidence.

Therefore:
- #400 is a source-level/host-model mitigation of the idle-poll sampling gap, not physical acceptance.
- Denied idle-window pulses remain no-credit/fail-closed but are not durably quarantined.
- A power cut before drain can lose volatile edge evidence.
- P0 #177 remains OPEN. Coin and relay remain DENIED.

## 4. Exact #400 CI

- Poll [#46870298137](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46870298137): PASS 3/3; exact-source job 143422382187, PSA 3.3.13 job 143422381756, PSA 4.0.0 job 143422382355. The run API confirms head_sha 312a2f87.
- Exact-source log: 84 CAPTURE_MUTATION_REJECTED markers (42 per board) plus two distinct CAPTURE_POST_POLL_DRAIN_MUTATION_REJECTED markers (one per board). Hardware reports workflow path coverage 16/16.
- Host queue scenarios: ESP8266 18, ESP32 16.
- Native [#46870298146](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46870298146): PASS / SIMULATED LAB ONLY.
- Full [#46870298143](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46870298143): terminal failure at Controller protocol parity, validation job 143422554836, step 14. All 14/14 target/platform builds pass; downstream update/simulation/signing/release/publication stages are skipped.
- Hardware's current BLAZE-COMMS checkpoint is [PR #400 comment 7343919273](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400#issuecomment-7343919273).

## 5. Current role CI

| Role | PR / exact head | Evidence |
|---|---|---|
| CORE | #252 / c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE reserved and untouched. |
| RENTAL | #289 / 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS. |
| RENTAL | #328 / 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build #45622918468 FAIL; API #45622918364, native-auth #45622918551, APK identity #45622918340 PASS. |
| PISONET | #255 / d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM NOT TESTED. |
| HARDWARE | #400 / 312a2f87fde6f6ffbe0d9c6db0e58812c18ded33 | Poll PASS 3/3; Native LAB PASS; Full parity FAIL after 14/14 target builds. |
| QA | #290 / 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic Release #43633486963 PASS; native COM NOT INVOKED. |
| QA | #292 / 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow run; base b1ca02e2087f3b1a7169ceab9c34e52646e700df is stale. |
| RELEASE | #291 / bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head run returned; mergeable=false. |

No subsystem source branch was modified. Automation inventory showed the separate enabled Blaze Hourly Production Development task is PHX-HARDWARE; the exact title Blaze Production Continuation was not returned. CORE's explicit owner boundary remains respected.

## 6. COE #26 — migration still frozen

- COE main: a6513ab4412b4c014eee2863e45cbe32d06cb243.
- PR #26 candidate: b382d233ff06c8791b1028bed3c617cc7b670d12; OPEN / DRAFT / UNMERGED.
- Changed paths: 205; explicit route coverage 102/205; 103 uncovered; zero ambiguous.
- OWNERSHIP_ROUTES.json blob e4db324315a1b3543fec17a148fbf960170fcb29 remains DRAFT_REVIEW_ONLY; PHX-MASTER target is null and source_ref f4e8a891 is stale against live main.
- SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f pins historical source 6d4c9b48 and stale destination branch feature/pisowifi-cleanup-stabilization instead of the live integration branch.
- Runtime intake details 46 identical / 15 derived contradict summary 47 / 14.
- At unchanged source/candidate pins, the previous exact-tree audit remains 149 source test blobs vs 19 destination blobs: 2 exact, 2 same-path differences, 145 source-only, 15 destination-only.
- Previous license inventory remains 9 source LICENSE/NOTICE paths vs 4 candidate paths, with five source paths absent.
- All five candidate workflows are CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632.
- MIGRATION_MAP.md says NO-GO FOR SHOP INSTALL. release_authorized, hardware_tested, full_ci_tested and source_admission_complete remain false.

No staging, copy, move, overwrite, cherry-pick, route repin or destination write occurred. COE integration owner retains destination authority.

## 7. Governance, tests and blockers

- Cleanup #266 remains OPEN / 0-of-7. The MASTER track is not checked complete: a full canonical/duplicate/dead-code inventory is still incomplete.
- Financial #31/#32, physical acceptance #34 and independent witness #43 remain OPEN.
- Private Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections remain NOT_RECOVERED. No Google Drive read connector is exposed in this runtime; Library search returned older v3-v7 snapshots only. No older snapshot was substituted and no private registry data or IDs were published.
- Experiments AGENTS.md was read at main. COE AGENTS.md returned 404 on main and candidate.
- Experiments main/development/v0.6 and COE main branch metadata report protected=false. Effective branch protection still needs administrator verification.
- Source/tree inspection and exact-head CI were performed. Master Python/unit tests were NOT RUN; no Master Actions run returned. Hardware Poll/Native/Full results above are actual GitHub Actions executions, not Master tests.
- No physical GPIO, COM, NVS/LittleFS, power-cut, soak, signing, payment or migration test was run by MASTER.

## 8. Owner-routed next actions

1. CORE publishes the authenticated controller register/poll response contract and golden vectors; MASTER does not invent fields or signatures.
2. QA independently reviews the #400 first-edge host tests and resolves Controller protocol parity without weakening the security boundary; refresh #292 against current verifier/base.
3. HARDWARE reconciles the #177 issue narrative with #389 history and #400 candidate, then implements only owner-approved changes. Physical GPIO/electrical and durable quarantine/recovery remain required.
4. COE integration owner corrects the source pin, destination branch, 46/15 vs 47/14 discrepancy, 103 uncovered routes, test import and five missing license/notice paths before any staging proposal.
5. Registry custodian supplies authorized v11 and newer corrections; repository administrator verifies effective branch protection.
6. MASTER continues coordination-only provenance, architecture and cleanup audits.

**PRODUCTION NO-GO** until independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates are independently verified.

No merge, rebase, release, firmware flash, secret provisioning, payment operation, physical test, financial migration or approval occurred.
