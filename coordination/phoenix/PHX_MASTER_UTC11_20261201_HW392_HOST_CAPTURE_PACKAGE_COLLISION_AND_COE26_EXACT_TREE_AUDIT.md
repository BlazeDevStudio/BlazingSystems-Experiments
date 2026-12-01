# PHX-MASTER UTC11 — HARDWARE #392 host capture, packaging collision, and COE #26 exact-tree revalidation

**Audit time:** 2026-12-01T11:54:37.365Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, cross-repo provenance and integration matrices only  
**Starting Master HEAD:** 6dc84d825812fac5d3cf0f847ae155e423811a13 on phoenix/master-coordination  
**Disposition:** PR #288 OPEN / DRAFT / UNMERGED; COE #26 FROZEN / NO STAGING; cleanup #266 OPEN / 0-of-7; PRODUCTION NO-GO. Strict NO CODEX.

## 1. Live repository and coordination refs

| Reference | Exact live value |
|---|---|
| Experiments default | main@6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Legacy development | blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 candidate | blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master branch / PR #288 head | phoenix/master-coordination@6dc84d825812fac5d3cf0f847ae155e423811a13 |
| PR #288 base | main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b |
| COE default | main@a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | integration/ecosystem-nonproprietary-candidate-20261111@b382d233ff06c8791b1028bed3c617cc7b670d12 |
| Routing manifest | OWNERSHIP_ROUTES.json@e4db324315a1b3543fec17a148fbf960170fcb29 — 11 routes, DRAFT_REVIEW_ONLY, PHX-MASTER target null |

PR #288 has 330 changed paths at the starting head; all 330 are under coordination/phoenix/. Main is one commit ahead of the PR base. No rebase or retarget was performed.

## 2. HARDWARE #392 — latest exact head and CI

[PR #392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392) is OPEN / DRAFT / UNMERGED on branch phoenix/hw-first-pulse-capture-restack-20261201-utc09, stacked on #389 at 32547c0ca8d5d64894df95423edcbd19878528f6.

- Current PR head: 1eae219c73e0e3ef003577060f30b91f46b5be3f — append-only host-regression handover.
- Host-test source commit: 707b12d4af97894fed3196276826755d3667807d.
- Earlier drain-race source/test commit: 0e350822b6311b6d451cf606d0c64ba509503bb6.
- Host test blob: coin_pulse_capture_host_test.cpp@5450f808454d2b29692f361912d39a5058e383f9.
- Capture header blob: CoinPulseCapture.h@cee1fc23d429759247ada6e1b517d5e0da4c31c0.
- Poll workflow blob: phx-hw-poll-preflight-inhibit.yml@cb1ab21d041abaeeaff873b24e25ef022ebedd82.

### Exact-head CI at 1eae219c

| Workflow | Run | Result |
|---|---:|---|
| Poll / intake inhibit | [#46639346151](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46639346151) | PASS 3/3 |
| Native synthetic journal | [#46639346125](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46639346125) | CANCELLED |
| Full BlazePwifi build | [#46639346474](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46639346474) | CANCELLED with failed jobs |

Poll exact-source job 142614121814 passed. Its new required host step compiled the actual queue header using g++ C++11 with warnings-as-errors for both MCU variants and executed five scenarios each:

- COIN_PULSE_CAPTURE_HOST_PASS board=ESP8266 scenarios=5
- COIN_PULSE_CAPTURE_HOST_PASS board=ESP32 scenarios=5

The host harness covers timestamped two-burst drain, an edge deferred across the drain critical-section boundary, wrap-safe debounce, 20-entry capacity / 21st-edge overflow, and insufficient drain capacity. PSA 3.3.13 job 142614122242 and PSA 4.0.0 job 142614122440 also passed. This is CI-verified host execution of the real queue class with narrow interrupt stubs; it is not MCU scheduler, electrical, GPIO or physical acceptance.

### New Full-build packaging collision

Full run #46639346474 has two concrete failures:

1. ESP8266 job 142614445483 fails after package-vendo-source.py copies the host-only coin_pulse_capture_host_test.cpp into dist/esp8266/source/BlazePwifiVendo/. Arduino then attempts to compile that host test as part of the firmware sketch and reports:

   coin_pulse_capture_host_test.cpp:5:10: fatal error: CoinPulseCapture.h: No such file or directory

   The host test currently sits inside the sketch source directory, where the firmware packager collects it. This is a source-packaging collision, not a physical-board result. HARDWARE should relocate the host harness outside the packaged sketch tree and update its workflow path/filter; if changing the packager is proposed, obtain that tool owner's review.

2. Validation job 142614445637 passes mandatory handover freshness but fails step 14, Controller protocol parity. Other target jobs were cancelled; do not claim 14/14 target builds for this head. The Full workflow's overall conclusion is CANCELLED.

The Native run was cancelled and returned no jobs. No Native PASS is claimed for 1eae219c.

### Controller parity and first-pulse disposition

At this exact candidate, the ESP8266 sketch blob dbb146f805aec8a017d329d49ccf95d84015a24e and ESP32 sketch blob 2e07bfa161f6ad7eef86d9cfe767fdde14ad1de1 each contain zero config_revision occurrences. Current main sketches bfb94920eb0a189ca01d52e5443954fa133f5423 and 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0 each contain one. QA fixture tests/controllers.sh@53a7af25fdee9a650e10e870c4204e0fb43239c6 requires the field at line 21. CORE owns authenticated producer semantics and golden vectors; QA owns independent assertions; HARDWARE owns consumers. No placeholder field or weakened QA assertion is authorized.

The idle poll remains deny-only. Both sketches enter synchronous post("poll") only while !insertMode && pendingPulses==0 && !pendingReady, deny outputs before/after, then drain captured events. The processor returns when !insertMode, so an edge captured during that idle poll is discarded. Poll logs still report:

- P0_FIRST_PULSE_IDLE_RAW_SAMPLE_GAP_REPRODUCED pulse_start_ms=2000 pulse_width_ms=40 poll_block_ms=3500 samples=0 polls=1 MODEL_ONLY=1 COIN_ADMISSION=DENIED
- SINGLE_BLOCKED_POLL_EDGE_MODEL_PASS credited=0 MODEL_ONLY=1
- TWO_BURST_BLOCKED_POLL_MODEL_PASS edges=4 groups=2 group_sizes=2,2 credited=0 MODEL_ONLY=1

Timestamp capture, drain-race host tests and queue failure injection are not an idle first-pulse admission fix. Coin/relay remain DENIED.

Owner handover is stale: PR #392's body still names d235340f... as current head; latest P0 #177 comment [#7309714555](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177#issuecomment-7309714555) still records 78325ecb... and CI_RUNNING. HARDWARE must update its own PR description, P0 #177 and handover to exact head 1eae219c... and terminal Poll/Native/Full evidence.

## 3. COE #26 — fresh exact source/destination tree and intake audit

[COE PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / UNMERGED at b382d233ff06c8791b1028bed3c617cc7b670d12, based on COE main a6513ab4412b4c014eee2863e45cbe32d06cb243.

The source tree at intake pin 6d4c9b487af4d768c4d7627654d119417fcc6e00 contains 2,391 entries / 1,845 blobs; the destination tree at #26 contains 286 entries / 207 blobs. Neither recursive tree response was truncated.

### Runtime blob/mode provenance

All 61 runtime intake rows were compared against actual source and destination Git trees at those exact pins. 61/61 source blobs, destination blobs and recorded Git modes match. This proves the listed rows only; it does not prove complete source admission, legal clearance, functionality or production acceptance.

The row statuses are 46 byte-identical + 15 derived, while SOURCE_INTAKE.json@1b9018ff944f7f673934d0fc2a97e0a0090d3f5f summary still says 47 + 14.

### Source/test completeness

- Source tests tree: 149 file blobs.
- Destination tests tree: 19 file blobs.
- Four original tests are explicitly mapped; 145 source test files lack per-file disposition.
- Intake lists 15 derived tests; Pisowifi/MIGRATION_MAP.md@b54fc15d83bc2269de03db8aadd0e76259fd13d9 contains 14 derived rows.
- Destination-only Pisowifi/tests/voucher_txn_journal.sh@4277a56af800b930135745bb942d62b6d580cb99 has no source counterpart at the intake pin and no map row.
- Map hash for run_focus.sh is fa1f4f2c6393504499d50659d8bf980caf7ff85b; actual destination blob is 2b7b861ec63cf811d18d0e63b11a65efd1bec0e9.
- Map hash for member_txn_journal.sh is 01dc9c65ae9d74eaafb403d47aebcd20edd14390; actual destination blob is d04df3c6f3ada60b9fda8c8c04230dd31e37019a.

### License identity

Content/blob comparison narrows the PisoWiFi-scoped missing license blobs to:

- jsqr test vendor license: 8f71f43fee3f78649d238238cbde51e6d7055c82 — absent.
- Tabler UI license: 22ee8122400915cbff18e5f69368fa9eea6145eb — absent.

The exact QRCode license blob 150770c0fc2994865ccdbef6662735cc083e780d and TailAdmin license blob cb92d4176b21b0594e5a6caf94d79340505e3d33 are present in the destination runtime vendor paths. Separate Android Rental license files are not classified as PisoWiFi license omissions.

### Route, source pin and plan contradictions

- PR #26 changed-file list: 205 paths; 102 under explicit route targets (including one reimplementation-review target); 103 outside those targets.
- The broad Rental/ route remains copy_permitted=false; Shared/ has no route. Reimplementation-review is not copy permission.
- Intake source pin 6d4c9b48... compared with manifest source_ref f4e8a891...: 1,854 commits ahead / 22 behind.
- Intake source pin compared with current Experiments main 6be5d19b...: 1,854 ahead / 23 behind. This is the correct GitHub compare direction (base=manifest/main, head=intake); earlier notes that reversed the direction are superseded.
- Intake destination label says feature/pisowifi-cleanup-stabilization; actual PR #26 branch is integration/ecosystem-nonproprietary-candidate-20261111.
- Intake flags source_admission_complete, release_authorized, hardware_tested, and full_ci_tested are all false, while docs/migration/MIGRATION_PLAN.md@21330665c0700eaaacbbad96ee64c883229c0058 claims G1/G2 resolved and 95% software release readiness.
- Five exact-head COE workflows remain CANCELLED: Rental, Hardware & Shared Contracts, PisoWiFi overlay/shell suite, case-collision guard, and Pisonet Windows synthetic CI.

COE #26 remains FROZEN / NO STAGING. No destination files were copied, moved, overwritten, cherry-picked or staged.

## 4. Other role heads and exact-head CI

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE branch untouched |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 PASS; native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551, APK identity #45622918340 PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM/adapter acceptance NOT TESTED |
| HARDWARE #389 | 32547c0ca8d5d64894df95423edcbd19878528f6 | Poll #46611649964 PASS; Native #46611649801 PASS; Full #46611650243 FAIL |
| HARDWARE #390 | ede0ae2bdfc44197f193a14d875d7beac179cfa3 | Native #46587190311 PASS; Poll #46587190341 FAIL; Full #46587190287 FAIL |
| HARDWARE #392 | 1eae219c73e0e3ef003577060f30b91f46b5be3f | Poll #46639346151 PASS 3/3 incl. host queue test; Native #46639346125 CANCELLED; Full #46639346474 CANCELLED with ESP8266 packaging + controller-parity failures |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic #43633486963 PASS |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow; base remains old Master b1ca02e2... |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow |

CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE source branches were not modified by PHX-MASTER.

## 5. Registry, policy, automation and safety

- Read current AGENTS.md@d8777e3b58efc41caa5aa3c969c932aee9103d5f, BLAZE_CLOUD_ARTIFACT_POLICY.md@5e503925750c4e511314e4b7624579d82f60aae2, and BLAZE_CLOUD_STORAGE_HANDOVER.md@a15f14cb3baf46424b820e1a921462794422f06b.
- Read uploaded 00_MASTER_PROJECT_PHOENIX(1).txt, latest surfaced README_FIRST(10).md, and COMMUNICATION_PROTOCOL(10).md.
- Library title search did not surface BLAZE_PROJECT_REGISTRY_v11_20261027.json or a newer correction. No Google Drive file-read connector is exposed. Older registry versions are not substituted; private data is not published.
- Automation inventory surfaced this Master task and a separate enabled PHX-HARDWARE task titled “Blaze Hourly Production Development”; the exact title “Blaze Production Continuation” was not surfaced. CORE remains untouched regardless; no parallel CORE work was started.
- Cleanup issue #266 remains OPEN / 0-of-7.
- Master local test suite NOT RUN. Exact GitHub Actions evidence is distinguished above from source/tree inspection and owner-reported local experiments.
- No subsystem source, COE destination, secrets, real payment systems, physical hardware or release state was changed.

## 6. Exact owner actions

1. HARDWARE: move coin_pulse_capture_host_test.cpp outside the packaged Arduino sketch directory (or obtain packager-owner review for a safe exclusion), update workflow path filters, refresh PR #392 and P0 #177, then rerun exact-head Poll, Native and Full.
2. CORE: publish authenticated config_revision producer semantics and golden vectors; no placeholder field.
3. QA: independently validate controller parity and the first-pulse admission contract; do not weaken tests/controllers.sh.
4. MASTER/HARDWARE/CORE/QA: retain deny-only behavior until an authenticated first-pulse design is reviewed and durable admission semantics are proven.
5. COE integration owner: reconcile 46/15 vs 47/14, add or disposition the voucher test, correct two stale hashes, disposition 145 source tests, resolve jsqr/Tabler licenses, map/exclude all 103 uncovered paths, correct source pin and destination branch label, and rerun all five workflows at exact candidate SHA.
6. Registry custodian: provide authorized v11 and newer corrections through an accessible Drive connection.
7. Repository administrator: establish protected branches/required checks and resolve cleanup #266.

**Final disposition:** HARDWARE #392 = HOST QUEUE TEST CI VERIFIED / POLL PASS / NATIVE CANCELLED / FULL CANCELLED WITH PACKAGING AND PARITY FAILURES / IDLE FIRST-PULSE STILL DENIED / PHYSICAL ACCEPTANCE NOT TESTED. COE #26 = FROZEN / NO STAGING. PRODUCTION = NO-GO.
