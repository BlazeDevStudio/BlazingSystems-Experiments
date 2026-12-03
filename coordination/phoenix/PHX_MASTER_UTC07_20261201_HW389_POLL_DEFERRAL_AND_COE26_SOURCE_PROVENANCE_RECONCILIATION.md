# PHX-MASTER UTC07 — HARDWARE #389 poll-deferral and COE #26 source-provenance reconciliation

**Audit time:** 2026-12-01T07:42:20Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, integration provenance only  
**Starting branch/head:** `phoenix/master-coordination@7e7afac451e7f14fad51ac857a0c4046278d1e94`  
**Disposition:** audit verified; HARDWARE remains owner-blocked; COE #26 remains frozen/no-staging; production remains NO-GO.

## 1. Live repository and ownership pins

| Ref | Exact head / state |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development | `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 audit foundation | `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| PHX-MASTER branch before this commit | `7e7afac451e7f14fad51ac857a0c4046278d1e94` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |
| Routing manifest | `OWNERSHIP_ROUTES.json@e4db324315a1b3543fec17a148fbf960170fcb29` |

No literal branch named `development` was returned; the named legacy development branch above is the active legacy reference. The routing manifest remains `DRAFT_REVIEW_ONLY`, 11 routes, and PHX-MASTER destination `null`. No route or owner assignment was changed.

PR #288 remains the existing OPEN/DRAFT/UNMERGED coordination PR, based on `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`. Live main is one commit ahead of that base; GitHub compare reports only root file `promp CallerID` added (943 lines), outside every ownership route. No rebase or retarget was performed.

## 2. HARDWARE #389 — poll deferral is a partial mitigation, not first-pulse closure

Current owner branch: `phoenix/hw-poll-window-deferral-20261201-utc16`  
Current PR head: `68234f857bdbfa9ed1b65ee36cbb1e964612298a`  
Parent/base: `490c71e67c75a9c33b430759459d87689c7c244e`  
Latest source/test fix: `2d44a2484225477bc7653b4fb417a3541dc659ae`

### Source facts at the exact PR head

Both candidate sketches retain a synchronous `post("poll")` inside `loop()`. The call is guarded by `!insertMode && pendingPulses==0 && !pendingReady`; `denyRemoteControl()` is called before and after the blocking request. The first subsequent coin sample is `digitalRead(runCoinPin)` after that request. Neither sketch contains an `attachInterrupt` registration or volatile ISR-capture state.

The source-linked lab is explicit:
- `P0_FIRST_PULSE_GAP_SOURCE_CONFIRMED boards=2 sample_after_poll=1 interrupt_capture=absent`
- `POLL_WINDOW_IDLE_POLL_BLOCK_MODEL_PASS polls=1 samples=0`
- `POLL_WINDOW_DEFERRAL_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED`

Therefore the new guard prevents the synchronous poll from starting while an insert window or durable pending evidence exists, and keeps the poll path deny-only. It does **not** establish first-pulse capture during an idle blocking poll, ISR capture, or physical coin-acceptor behavior. Keep the P0 first-pulse gap OPEN/SIMULATED; do not mark it FIXED or HARDWARE ACCEPTED.

### Exact-head CI

| Run | Result | Evidence |
|---|---|---|
| Poll #46599592419 | PASS 3/3 | exact-source + PSA 3.3.13 + PSA 4.0.0 jobs passed |
| Native #46599592417 | PASS | synthetic native journal job passed |
| Full #46599592554 | FAIL | validation job 142477275950, step 14 Controller protocol parity |
| Full target builds | PASS | ESP32, ESP8266, Android and all 14/14 target/platform jobs passed |
| Downstream | SKIPPED | update bundle, V04 simulations, signing, release and publication |

The Full log shows `tests/controllers.sh` fails at `grep -q 'config_revision'`. The exact QA fixture requires that field, but neither candidate sketch contains it; the sketches' `applyRemoteConfig` implementation remains deny-only. Do not add a placeholder or weaken QA. CORE owns authenticated/versioned producer semantics and golden vectors; HARDWARE owns the consumer/scheduling; QA owns independent assertions. The latest #389 PR body and P0 #177 body still describe the docs-head Full as IN PROGRESS; HARDWARE owns refreshing its records after the terminal failure.

## 3. COE #26 — exact PisoWiFi intake audit

| Ref | Exact value |
|---|---|
| Source intake pin | Experiments `6d4c9b487af4d768c4d7627654d119417fcc6e00` |
| Routing manifest source_ref | `f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| Live Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Destination candidate | COE `b382d233ff06c8791b1028bed3c617cc7b670d12` |
| Actual PR branch | `integration/ecosystem-nonproprietary-candidate-20261111` |
| Intake destination branch | `feature/pisowifi-cleanup-stabilization` |

The source pin is not a simple stale main ancestor: GitHub compare reports `f4e8...6d4c9b` as diverged (1,854 ahead / 22 behind) and `6d4c9b...6be5` as diverged (23 ahead / 1,854 behind). The source intake pin, route-manifest source_ref, and current main must be reconciled by the COE integration owner before any provenance promotion.

### Runtime blobs and modes

The pinned source tree (2,391 entries, not truncated) and destination tree (286 entries, not truncated) were compared against all 61 runtime rows:
- Source blobs: 61/61 match.
- Destination blobs: 61/61 match.
- Recorded Git modes: 61/61 match.

The 61 row statuses compute 46 byte-identical / 15 derived, but SOURCE_INTAKE.summary still declares 47 / 14. This classification contradiction is separate from blob identity parity. This proves those 61 declared runtime identities at those exact refs only. It does not establish source authority, complete import, functional parity, licensing approval, CI, hardware acceptance, or release readiness.

### Test identities and import completeness

- The four original test records in SOURCE_INTAKE match both source and destination blobs: 4/4.
- All 15 declared derived-test blobs match the exact destination tree: 15/15.
- MIGRATION_MAP lists only 14 derived-test rows; `tests/voucher_txn_journal.sh` is present in the destination and intake but missing from the map.
- Two map hashes are stale relative to both the intake and actual destination: `tests/run_focus.sh` (map `fa1f4f2c...`, actual/intake `2b7b861e...`) and `tests/member_txn_journal.sh` (map `01dc9c65...`, actual/intake `d04df3c6...`).
- The pinned source `tests/` tree has 149 blobs; 144 are test/support source files after excluding README, .gitattributes, LICENSE, PROVENANCE.json and jsQR.js. Only four original source tests are declared in the intake, and `excluded_or_not_yet_recovered` is empty. The remaining 140 source test/support files have no explicit migration disposition. The COE owner must map or explicitly exclude them with reasons; do not infer that they are unnecessary.

### Legal-path scope

The first-party PisoWiFi LICENSE blob matches exactly at source and destination. All three vendor LICENSE/NOTICE blobs under the mapped OpenWrt rootfs match exactly (3/3). Repository-level Experiments NOTICE and other non-rootfs legal files are outside the 61-row rootfs intake; they are not silently treated as imported or legally approved. If broader Android/UI/profile/test-vendor material is intended for COE, it needs its own route and license disposition.

### Admission and CI contradiction

SOURCE_INTAKE still sets `source_admission_complete=false`, `release_authorized=false`, `hardware_tested=false`, and `full_ci_tested=false`. MIGRATION_PLAN nevertheless calls G1/G2 RESOLVED/REMOVED and claims 95% software release readiness. All five exact-head PR #26 workflows are terminal CANCELLED; combined status is empty. The intake destination branch also differs from the actual PR branch.

**Disposition: COE #26 FROZEN / NO STAGING.** No destination file was copied, moved, overwritten, cherry-picked, or modified.

## 4. Other exact-head role/CI snapshot

| Role / PR | Exact head | Current evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS; CORE remains reserved/untouched |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Full #45622918468 FAIL; API21/23, native-auth/recovery and APK identity runs PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS; physical COM/adapter acceptance NOT TESTED |
| HARDWARE #254 | `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94` | Focused header, SHA256 compatibility, Native and Build runs PASS; separate lab-only legacy-base stack |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic #43633486963 PASS; native COM not invoked |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow |

No owner branch, source path, handover, firmware, test, or release record was modified by PHX-MASTER.

## 5. Governance, tools and next actions

- Control plane #172 OPEN; current UTC06 Master checkpoint exists; no UTC07 Master checkpoint existed at audit start.
- Cleanup #266 OPEN; all seven tracks remain unchecked (0/7).
- Routing manifest remains DRAFT_REVIEW_ONLY; PHX-MASTER target null.
- Repository rulesets endpoint returns an empty list; inspected branch refs report `protected=false`.
- Private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections NOT RECOVERED. No Google Drive file-read connector is exposed in this run; the Library only surfaced older v3–v7 registry snapshots. No older snapshot was substituted and no private data was published.
- Ordinary `git ls-remote` remains BLOCKED by DNS resolution failure for github.com. Master local test suite NOT RUN. The Master commit has no Actions runs and no combined statuses. GitHub tree/blob assertions above are static provenance checks, not project test-suite passes.
- Automation inventory did not return an entry with the exact title “Blaze Production Continuation”; the visible companion project automation is explicitly PHX-HARDWARE. CORE was kept reserved and untouched regardless.

### Exact next owner actions

1. COE integration owner: reconcile the source pin/manifest ancestry and actual destination branch; correct the 46/15 runtime summary, test-map row and two hashes; disposition the 140 unaccounted source test/support files and all out-of-scope legal paths; correct G1/G2/95% claims; then rerun all five workflows at the exact new PR head.
2. CORE/HARDWARE/QA: agree the authenticated `config_revision` producer/consumer contract and golden vectors; rerun Full on the resulting exact HARDWARE head. Keep first-pulse gap OPEN until independent physical pulse/coin-acceptor acceptance.
3. HARDWARE: refresh PR #389 and P0 #177 terminal Full result in its own records.
4. Registry custodian: provide authorized v11 and newer corrections through an accessible private Drive connector.
5. Repository administrator: establish protected branch/ruleset requirements and required checks.
6. Human runner: restore DNS/Git access, checkout the exact Master head, and run the complete `coordination/phoenix/test_*.py` suite.

No merge, release, flash, secret provisioning, physical test, real payment operation, financial migration or customer cutover occurred.

**PRODUCTION NO-GO** remains mandatory until independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak, and owner-authorized release gates have independently verified evidence.
