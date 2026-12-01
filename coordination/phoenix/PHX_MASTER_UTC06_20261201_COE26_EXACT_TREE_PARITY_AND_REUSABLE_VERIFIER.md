# PHX-MASTER UTC06 — COE #26 exact tree parity and reusable offline verifier

Observed: 2026-12-01T06:39:24Z  
Role: PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrix  
Starting Master branch: phoenix/master-coordination at d837c1757602f6c6df2bbb0f65f402f4ec0debe5  
Scope: coordination/phoenix/ only. Strict NO CODEX.

## Executive result

The 61 runtime rows in the COE PisoWiFi intake were checked against the exact pinned source and candidate destination Git trees. All 61 source blob IDs, all 61 destination blob IDs and all 61 file modes match the intake rows. This proves the recorded runtime rows match those two supplied trees; it does not prove that the intake source pin is the approved current canonical source, that tests/licenses are complete, that behavior is equivalent, or that migration is accepted.

The same audit found material internal intake/map contradictions. COE PR #26 remains FROZEN / NO STAGING. No destination file was copied, moved, overwritten, cherry-picked or edited.

## Live refs re-read

| Object | Exact ref |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Legacy development | blazepwifi-v0.5.3-development at aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 audit foundation | blazepwifi-v0.6.0-audit-foundation at 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master starting HEAD | d837c1757602f6c6df2bbb0f65f402f4ec0debe5 |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 candidate | b382d233ff06c8791b1028bed3c617cc7b670d12 |
| Master PR #288 base pin | f4e8a891aed8af86d5fd315d28750a0ac3a7372b |

The live Experiments main is one commit ahead of PR #288's base pin. The only commit in that comparison adds the root file promp CallerID (943 lines); it does not change the coordination routes. The PR still points to main as its base branch, but the stored base SHA is stale. No rebase or retarget was performed.

The ownership routing manifest is blob e4db324315a1b3543fec17a148fbf960170fcb29, source_ref f4e8a891aed8af86d5fd315d28750a0ac3a7372b, status DRAFT_REVIEW_ONLY, 11 routes. PHX-MASTER has target null and coordination-only scope. The intake pins source commit 6d4c9b487af4d768c4d7627654d119417fcc6e00 instead. The 61/61 result validates that historical pinned snapshot against the candidate; it does not reconcile those different source authorities.

## Exact tree audit

GitHub recursive tree requests were made at:
- Source Experiments commit 6d4c9b487af4d768c4d7627654d119417fcc6e00: 2,391 entries, truncated=false.
- Destination COE candidate commit b382d233ff06c8791b1028bed3c617cc7b670d12: 286 entries, truncated=false.

| Check | Result |
|---|---:|
| Runtime rows in SOURCE_INTAKE.json | 61 |
| Source path/blob matches | 61 / 61 |
| Destination path/blob matches | 61 / 61 |
| Source/destination Git mode matches recorded mode | 61 / 61 |
| Rootfs rows in MIGRATION_MAP.md | 61 |
| Map rootfs paths absent from intake | 0 |
| Intake rootfs paths absent from map | 0 |

This is a source/tree inspection, not a build, runtime, router or migration test.

## Intake and migration-map contradictions

The actual runtime rows and MIGRATION_MAP classifications compute 46 byte-identical and 15 derived. SOURCE_INTAKE.json summary still says 47 byte-identical and 14 derived. The total remains 61, but the classification split is wrong by one in each direction.

The derived-test inventory contains 15 manifest rows but only 14 map rows:
- Missing map row: tests/voucher_txn_journal.sh
- Stale map blob for tests/run_focus.sh: manifest 2b7b861ec63cf811d18d0e63b11a65efd1bec0e9; map fa1f4f2c6393504499d50659d8bf980caf7ff85b
- Stale map blob for tests/member_txn_journal.sh: manifest d04df3c6f3ada60b9fda8c8c04230dd31e37019a; map 01dc9c65ae9d74eaafb403d47aebcd20edd14390

The existing verify_migration_map.py is intended to detect these internal count and derived-test mapping contradictions, but the full repository test suite was not run in this environment.

## Legal-path inventory — path presence only

At the pinned source commit, nine LICENSE/NOTICE/COPYING/COPYRIGHT or license.html paths exist under experiment/openwrt/BlazePwifi. Four corresponding paths are present in the COE candidate. The route-aware gaps are:

| Source path | Intended destination from current route | Candidate |
|---|---|---|
| android/BlazeRentalLauncher/LICENSE | Rental/android/BlazeRentalLauncher/LICENSE | Missing |
| android/BlazeRentalLauncher/assets/license.html | Rental/android/BlazeRentalLauncher/assets/license.html | Missing |
| tests/vendor/jsqr-1.4.0/LICENSE | Pisowifi/tests/vendor/jsqr-1.4.0/LICENSE | Missing |
| ui/vendor/qrcode/LICENSE | No explicit route in OWNERSHIP_ROUTES.json | Unmapped |
| ui/vendor/tabler/LICENSE | No explicit route in OWNERSHIP_ROUTES.json | Unmapped |

The root PisoWiFi LICENSE and three rootfs vendor license/notice paths are present. This inventory is not a legal review or license approval. The three missing routed paths and two unmapped UI paths need owner/legal review before any destination staging.

## Admission and CI contradictions

The COE candidate intake explicitly records:
- source_admission_complete=false
- release_authorized=false
- hardware_tested=false
- full_ci_tested=false

MIGRATION_PLAN.md nevertheless says G1/G2 are resolved/removed and claims 95% software release readiness. That narrative cannot override the intake's false admission flags.

All five exact-head PR #26 workflows are CANCELLED and the combined commit status has no statuses:
- Rental #43096752563
- Hardware/Shared #43096752800
- PisoWiFi #43096752557
- Case-collision #43096752609
- Pisonet #43096752632

PR #26 remains OPEN / DRAFT / UNMERGED. No staging proposal is authorized.

## Reusable Master tool added

New read-only files:
- coordination/phoenix/verify_source_intake_tree.py
- coordination/phoenix/test_verify_source_intake_tree.py

The verifier consumes SOURCE_INTAKE.json plus two wrapped, full, non-truncated recursive GitHub tree snapshots. Each snapshot carries commit_sha, requested_ref, truncated=false and tree[]. It checks source pin, destination candidate pin, runtime paths, blob IDs and Git modes. It performs no network calls or writes.

The snapshot commit labels are caller-supplied provenance; the operator must preserve and verify the GitHub request URL used to fetch each tree. The tool deliberately does not claim license, test identity, functionality, CI, hardware, financial or release acceptance.

Recommended command from a repository checkout:
~~~sh
python3 -m unittest discover -s coordination/phoenix -p 'test_verify_source_intake_tree.py' -v
python3 coordination/phoenix/verify_source_intake_tree.py Pisowifi/SOURCE_INTAKE.json source-tree-snapshot.json destination-tree-snapshot.json --destination-commit b382d233ff06c8791b1028bed3c617cc7b670d12
~~~

Local scratch execution completed:
- py_compile: PASS for both new files.
- unittest: 11/11 synthetic tests PASS.
- The live 61-row tree audit above was separately executed through GitHub API tree results; it was not run through the new CLI because the full tree snapshots were not materialized into this runtime.

## Current role CI reconciliation

| Role / PR | Exact head | Current exact-head result |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE remains owner-reserved and untouched |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Full Build #45622918468 FAIL at handover freshness; ESP32 #139235967636 fails because mbedtls/sha256.h is absent under ESP32 core 4.0.0; API21/23, native-auth/recovery and APK identity focused checks PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM/adapter acceptance NOT TESTED |
| HARDWARE #389 | docs head 65af8f4592ba58477f39088e96421a51c3563ab4; source/test c9433a2fff9344bb5106960f2b9e6c6b117387c1 | Poll #46582535650 PASS; Native #46582535626 PASS; Full #46582535676 FAIL at Controller protocol parity step 14; 14/14 target/platform builds PASS. PR body still contains stale older Full-run text; HARDWARE owns its refresh |
| HARDWARE #254 | 4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94 | Focused header, SHA256 compatibility, Native and Full runs PASS; separate legacy-base lab-only stack, not a production selection |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic #43633486963 PASS; native COM suite not invoked |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow run |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow run |

HARDWARE #389's P0 issue #177 body is stale at its older head; its latest UTC05 owner comment #7301680170 carries the current 65af8f/c9433a2 pointer. MASTER did not edit HARDWARE-owned records or source.

## Governance and limitations

- Cleanup issue #266 remains OPEN with 0/7 tracks checked.
- Experiments and COE repository rulesets both return zero; default main and legacy development branch metadata report protected=false.
- Private Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were not recovered. The exposed Library search only surfaced older registry snapshots; no Google Drive connector was available. No substitute snapshot was treated as authoritative and no private registry data was published.
- Ordinary git ls-remote still fails because this runtime cannot resolve github.com. The full existing Master suite was NOT RUN. The 11 new tests ran in an isolated local scratch directory.
- CORE remains reserved to its separate owner automation; no CORE source branch, issue or automation was modified.

## Next owner actions

1. COE integration owner corrects the 46/15 intake summary, adds the missing voucher test mapping and refreshes both stale test hashes from the exact candidate tree.
2. COE integration owner and RENTAL/QA/UI owners reconcile the three missing routed legal paths and two unmapped UI licenses; legal reviewer confirms applicable notices and licenses.
3. COE integration owner reconciles the 6d4c9b intake source pin, f4e8 route-manifest source_ref and live 6be5d main; update MIGRATION_PLAN gate claims to match actual admission evidence.
4. COE integration owner reruns all five exact-head PR #26 workflows after corrections; no staging until successful checks and independent review.
5. Registry custodian supplies authorized v11 and newer corrections through the restricted Drive path.
6. Repository administrator establishes protected branches and required checks.
7. MASTER reruns the new tree verifier with preserved exact-commit snapshots and executes the full coordination suite when ordinary Git network access is restored.

## Production disposition

PRODUCTION NO-GO. Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

No merge, release, signing, secret provisioning, firmware flash, physical test, real payment operation, financial migration or customer cutover occurred.
