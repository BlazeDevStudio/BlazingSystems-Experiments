<!-- PHX-MASTER-20261203T13Z-EXACT-HEAD-CONTROLLER-PARITY-ROLE-CI-001:MATRIX:START -->
## UTC13 — exact-head controller parity and role CI correction

The current #400 Full failure is explained by the exact source/test blobs, not a firmware authentication acceptance: controllers.sh requires config_revision, while both deny-only sketches contain zero occurrences. The candidate applyRemoteConfig compatibility function calls denyRemoteControl; it does not apply response fields. See the [UTC13 source-grounded report](PHX_MASTER_UTC13_20261203_EXACT_HEAD_CONTROLLER_PARITY_ROLE_CI_AND_REGISTRY_ACCESS_AUDIT.md).

Exact-head role results: #252 Build PASS; #254 four workflows PASS; #255 Windows PASS; #283 Build FAIL / focused quarantine PASS; #289 Build + native-auth PASS; #290 Windows PASS; #291/#292 no exact-head runs; #328 Build FAIL / three focused checks PASS; #383 Build FAIL / synthetic journal + Poll PASS; #395 Build FAIL / Poll PASS; #398 Build FAIL / Poll PASS; #400 Full FAIL / Poll PASS / Native synthetic LAB PASS. Focused checks do not override failed builds. Master Actions/status empty.

CORE owns authenticated producer contract and vectors; QA owns semantic parity tests; HARDWARE owns firmware and Full rerun. No subsystem changes by Master. COE #26 remains FROZEN / NO STAGING; registry v11 NOT_RECOVERED; cleanup #266 incomplete; PRODUCTION NO-GO.
<!-- PHX-MASTER-20261203T13Z-EXACT-HEAD-CONTROLLER-PARITY-ROLE-CI-001:MATRIX:END -->

<!-- PHX-MASTER-20261203T06Z-CLEANUP-BRANCH-TREE-AND-HANDOVER-BLOB-AUDIT-001:MATRIX:START -->
## UTC06 — current source branch identities, role CI and handover collision evidence

Source trees (non-truncated): main `6be5d19b743e` = 1,765 blobs; legacy development `aad3aade72c1` = 1,573; active v0.6 `2fbd2475e9f5` = 1,846. Exact path/blob/mode comparisons: main vs legacy 1,573 shared / 1,542 identical / 31 different / 192 main-only; main vs v0.6 1,629 shared / 1,542 identical / 87 different / 136 main-only / 217 v0.6-only; legacy vs v0.6 1,573 shared / 1,495 identical / 78 different / 273 v0.6-only. Do not substitute branches.

Role exact-head CI was reconciled in the [UTC06 report](PHX_MASTER_UTC06_20261203_CLEANUP_BRANCH_TREE_AND_ROLE_HANDOVER_BLOB_AUDIT.md). #400 docs head `169f4981b943`, source/test `ccb9a2665d55`: Poll #46990152310 PASS; synthetic Native #46990152443 PASS / LAB only; Full #46990152379 FAIL at controller parity step 14. CORE #252 Build PASS; RENTAL #289 Build/native-auth PASS; RENTAL #328 Build FAIL with focused API21/23/auth/APK identity PASS; PISONET #255 Windows Release PASS; HARDWARE #254 focused checks PASS; #283/#383/#395/#398 builds FAIL with their named focused checks PASS; QA #290 Windows Release PASS (not native COM lab); QA #292 and RELEASE #291 have no exact-head runs. No Master Actions run returned.

Exact aggregate handover blobs: `PROJECT_HANDOVER.md` differs across eight sampled role PR heads (#252/#289/#255/#254/#383/#395/#400/#290). `CHANGE_LEDGER.md` and `CURRENT_STATE.md` each differ across four sampled heads (#252/#255/#395/#290). Treat as ancestry/owner reconciliation, not dead-code evidence. No subsystem handover edited.

COE #26 remains FROZEN / NO STAGING; current candidate remains `b382d233ff06` against COE main `a6513ab4412b`. Private registry v11 unavailable. Cleanup #266 remains IN PROGRESS. PRODUCTION NO-GO.

<!-- PHX-MASTER-20261203T06Z-CLEANUP-BRANCH-TREE-AND-HANDOVER-BLOB-AUDIT-001:MATRIX:END -->

<!-- PHX-MASTER-20261203T00Z-CONTROLLER-PARITY-TEST-FIDELITY-001:MATRIX:START -->
## UTC00 — exact-head controller parity and role CI

HARDWARE #400 docs HEAD `169f4981b9435ccaca5be25c1e68254103ead1fd`, source/test `ccb9a2665d55836c151c043ddba38c512fe0720d`: PR Poll #46990152310 PASS; Native Synthetic #46990152443 PASS / LAB only; Build #46990152379 FAIL at Controller parity (job 143854794569). All 14/14 target/platform builds pass. The parity test's `config_revision` consumer grep is incompatible with the intentionally deny-only candidate. See UTC00 report and [controller auth contract](CONTROLLER_REGISTER_POLL_AUTH_CONTRACT.md).

CORE #252 build PASS; RENTAL #289 build/native-auth PASS; #328 build FAIL with focused API21/23/native-auth/APK identity PASS; PISONET #255 Windows Release PASS (physical COM untested); HARDWARE #254 focused PASS; #283/#383/#395 build FAIL with recorded focused passes; QA #290 synthetic Windows Release PASS; QA #292 and RELEASE #291 no exact-head runs. Exact heads and run IDs in UTC00 report. COE #26 five workflows CANCELLED; FROZEN / NO STAGING.

<!-- PHX-MASTER-20261203T00Z-CONTROLLER-PARITY-TEST-FIDELITY-001:MATRIX:END -->

<!-- PHX-MASTER-20261202T23Z-ROUTE-SOURCE-PIN-REFRESH-001:MATRIX:START -->
## UTC23 — COE exact mapped route comparison and role CI

Source main tree `3c32720a899da535849ac9cebb99d47241b712e2` (1,765 blobs) vs COE #26 candidate tree `8a7d4cf81d7227118b876c1138dd2da12345fefa` (207 blobs), both recursive responses non-truncated.

Mapped route exact/different/source-only/destination-only:
- CORE library: 6 / 9 / 0 / 5 (15 source, 20 destination).
- CORE Vendo CGI: 0 / 1 / 0 / 0.
- RENTAL Android: 0 / 0 / 983 / 8.
- RENTAL server: 0 / 1 / 6 / 3.
- PISONET: 13 / 11 / 8 / 23.
- HARDWARE ESP32: 0 / 1 / 2 / 0.
- HARDWARE ESP8266: 0 / 1 / 2 / 0.
- QA tests route: 1 / 3 / 34 / 15.
- RELEASE workflow: 0 / 1 / 0 / 0.

Two Rental Android legal artifacts have no mapped destination counterpart: Launcher `LICENSE` and `assets/license.html`. Source tree has 10 legal-name files; destination has 4. Other source legal files are outside explicit routes and remain unresolved. No semantic equivalence or license satisfaction is inferred.

Current role CI and exact heads are recorded in [UTC23 audit](PHX_MASTER_UTC23_20261202_ROUTE_SOURCE_PIN_REFRESH_EXACT_TREE_AND_ROLE_CI_AUDIT.md). HARDWARE #400 exact-source/PR Poll and Native synthetic pass, but current Build validation fails Controller protocol parity; no physical acceptance. COE #26 FROZEN / NO STAGING.

<!-- PHX-MASTER-20261202T23Z-ROUTE-SOURCE-PIN-REFRESH-001:MATRIX:END -->

<!-- PHX-MASTER-20261202T22Z-HW400-FULL-PARITY-POSTCHECK-003:MATRIX:START -->
## UTC22 final exact-head correction — HARDWARE #400

Docs head `84326b445b64bf2ee281e10fd57504dad038cffb`; source/test `ccb9a2665d55836c151c043ddba38c512fe0720d`. Source Poll [#46988877464](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988877464) PASS 3/3; Native [#46988927354](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988927354) PASS / synthetic LAB only; Full [#46988927355](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988927355) terminal FAIL at Controller parity step 14, job 143850448648, `tests/controllers.sh`. Handover freshness/CI-0701 PASS; ESP8266/ESP32 builds PASS; remaining jobs cancelled after validation failure; downstream bundle/simulation/signing/candidate/release skipped. Latest docs-head Poll #46989431062 and Native #46989431147 IN_PROGRESS; Build #46989431233 QUEUED. No terminal docs-head Full result.

<!-- PHX-MASTER-20261202T22Z-HW400-FULL-PARITY-POSTCHECK-003:MATRIX:END -->



<!-- PHX-MASTER-20261203T01Z-LIVE-ROLE-CI-RECONCILIATION-001:MATRIX:START -->
## UTC01 — exact role-head CI and handover recheck

[Full UTC01 report](PHX_MASTER_UTC01_20261203_LIVE_ROLE_HEAD_CI_AND_HANDOVER_RECONCILIATION.md). Master branch/PR #288 head remains `29df51bbd3e6eb541054e3e5ffdbadfad8366c20`; main `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`; legacy development `aad3aade72c1156eecba1fed30907c6d0283b2c5`; active v0.6 `2fbd2475e9f54878c316fa7cea2f228386b0e859`. Main is one commit ahead of PR #288 base solely by new root file `promp CallerID` (+943 lines); no existing path/blob/mode changed. No rebase.

Exact-head workflow inventory: CORE #252 build PASS; RENTAL #289 build/native-auth PASS; RENTAL #328 build FAIL while API21/23, native-auth and APK identity pass; PISONET #255 Windows Release PASS (physical COM untested); HARDWARE #254 four focused/build workflows PASS; #283/#383/#395 build FAIL with their recorded focused checks passing; #400 Poll PASS, Native Synthetic PASS / LAB only, Full/build FAIL; QA #290 synthetic Windows Release PASS; QA #292 and RELEASE #291 have no exact-head pull_request runs. Exact SHAs and run URLs are in the linked report.

HARDWARE #400 remains at docs head `169f4981b9435ccaca5be25c1e68254103ead1fd`, source/test `ccb9a2665d55836c151c043ddba38c512fe0720d`; base #398@ `482b48deaeaabcda6b798ea63a2e0ee2e9d2faff`, which equals live PR #398 head. Full #46990152379 failed; Poll #46990152310 passed; Native #46990152443 passed as synthetic LAB only. CORE authenticated register/poll contract and independent QA parity remain prerequisites. No Hardware-owned source changed.

COE main `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 candidate `b382d233ff06c8791b1028bed3c617cc7b670d12`, OPEN/DRAFT. Manifest remains DRAFT_REVIEW_ONLY; no staging. Requested private Drive registry v11/newer corrections remain NOT_RECOVERED; only older Library snapshots surfaced, not substituted. Cleanup #266 OPEN / 0-of-7. Master tests and Actions NOT RUN / no runs returned. PRODUCTION NO-GO.

<!-- PHX-MASTER-20261203T01Z-LIVE-ROLE-CI-RECONCILIATION-001:MATRIX:END -->


<!-- PHX-MASTER-20261203T08Z-LIVE-ROLE-CI-BRANCH-IDENTITY-001:MATRIX:START -->
## UTC08 — exact current refs and role PR CI

Experiments: default main `6be5d19b743e`; legacy development `blazepwifi-v0.5.3-development@aad3aade72c1`; active v0.6 `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f5`; Master `phoenix/master-coordination@16a0c1ea162e`. No branch literally named `development` exists. COE main `a6513ab4412b`; PR #26 candidate `b382d233ff06`.

Exact-head CI: CORE #252 Build PASS; HARDWARE #254 four focused/build workflows PASS; PISONET #255 Windows Release PASS; HARDWARE #283 Build FAIL / synthetic journal PASS; RENTAL #289 Build + native-auth PASS; QA #290 Windows Release PASS; RELEASE #291 and QA #292 no exact-head runs; RENTAL #328 Build FAIL / API21-23, native-auth and APK identity PASS; HARDWARE #383 Build FAIL / synthetic journal + Poll PASS; #395 Poll PASS / Build FAIL; #398 Poll PASS / Build FAIL; #400 Poll PASS / synthetic Native LAB PASS / Build FAIL. Exact SHAs, run IDs and URLs are in [UTC08 report](PHX_MASTER_UTC08_20261203_LIVE_ROLE_CI_BRANCH_IDENTITY_AND_REGISTRY_RECONCILIATION.md).

The #400 Full failure is not waived by focused passes. CORE owns the authenticated response contract, QA independent semantic parity, and HARDWARE firmware/PR follow-up. No source ownership changed. No Master tests or Actions were run. COE #26 remains frozen; no destination staging.

<!-- PHX-MASTER-20261203T08Z-LIVE-ROLE-CI-BRANCH-IDENTITY-001:MATRIX:END -->


<!-- PHX-MASTER-20261203T09Z-EXACT-HEAD-CI-CONTROL-RECONCILIATION-001:MATRIX:START -->
## UTC09 — exact refs and current role CI

Experiments main `6be5d19b743e`; legacy development `aad3aade72c1`; active v0.6 `2fbd2475e9f5`; Master report commit `90771b25291d`, index update is on this branch. COE main `a6513ab4412b`; candidate #26 `b382d233ff06`. Branch comparison confirms development is 294 commits behind main; v0.6 and main are diverged (v0.6 +1,876 from merge base, main +23).

Exact-head role CI is recorded in [UTC09 report](PHX_MASTER_UTC09_20261203_EXACT_HEAD_CI_CONTROL_AND_INTEGRATION_GATE_RECONCILIATION.md). #400 docs/source head `169f4981`: Poll PASS, synthetic Native LAB PASS, Full FAIL at Controller protocol parity step 14; 14/14 target/platform jobs pass. Exact blobs show the lexical `config_revision` check in `tests/controllers.sh` is absent from both current sketches. This is not an authenticated protocol; CORE/QA/HARDWARE own resolution.

#291/#292 have no exact-head runs. #283/#328/#383/#395/#398 builds fail with selected focused passes. COE #26 remains OPEN/DRAFT but FROZEN/NO STAGING; five candidate workflows CANCELLED. Manifest stays DRAFT_REVIEW_ONLY, Master target null. No Master Actions/test suite ran. PRODUCTION NO-GO.

<!-- PHX-MASTER-20261203T09Z-EXACT-HEAD-CI-CONTROL-RECONCILIATION-001:MATRIX:END -->

<!-- PHX-MASTER-20261203T10Z-EXACT-HEAD-ROLE-CI-BASE-DRIFT-REGISTRY-AUDIT-001:MATRIX:START -->
## UTC10 — current role PR heads and exact-head CI

Exact PR heads and pull_request Actions were freshly queried; full run IDs and URLs are in [UTC10 audit](PHX_MASTER_UTC10_20261203_EXACT_HEAD_ROLE_CI_BASE_DRIFT_AND_REGISTRY_ACCESS_AUDIT.md).

- CORE #252 Build PASS; HARDWARE #254 four workflows PASS; PISONET #255 Windows Release PASS; RENTAL #289 Build/native-auth PASS; QA #290 Windows Release PASS.
- HARDWARE #283/#383/#395/#398 Build FAIL with selected focused journal/Poll checks PASS. RENTAL #328 Build FAIL while API21/23 smoke, native-auth/installer recovery and APK identity checks PASS.
- HARDWARE #400 Poll PASS, synthetic Native PASS / LAB ONLY, Full Build FAIL at Controller protocol parity step 14; 14/14 target/platform jobs pass and downstream update/simulation/signing/candidate/release stages skipped.
- QA #292 and RELEASE #291 returned no exact-head pull_request runs.
- COE #26 candidate `b382d233ff06`: all five candidate workflows CANCELLED; FROZEN / NO STAGING.
- Master #288 head `1ec48765` is one commit behind live main only because main adds unrelated root `promp CallerID`; no rebase.
- No Master Actions or local tests were run. No physical acceptance inferred.
<!-- PHX-MASTER-20261203T10Z-EXACT-HEAD-ROLE-CI-BASE-DRIFT-REGISTRY-AUDIT-001:MATRIX:END -->


<!-- PHX-MASTER-20261203T11Z-EXACT-HEAD-ROLE-CI-001:MATRIX:START -->
## UTC11 — exact current role PR heads and Actions

See [UTC11 full report](PHX_MASTER_UTC11_20261203_LIVE_ROLE_CI_CONTROL_PLANE_AND_MIGRATION_GATE_RECONCILIATION.md) for all exact PR SHAs and run URLs. CORE #252 Build PASS; HARDWARE #254 Full/focused workflows PASS (Native synthetic only); PISONET #255 Windows Release PASS; RENTAL #289 Build/native-auth PASS; QA #290 Windows Release PASS. HARDWARE #283/#383/#395/#398 and RENTAL #328 Build FAIL despite selected focused passes. QA #292 and RELEASE #291 have no exact-head runs. HARDWARE #400 Full #46990152379 FAIL at Controller parity step 14; Poll #46990152310 PASS; Native #46990152443 PASS / synthetic LAB only; 14/14 target/platform jobs pass, downstream stages skipped. No Master Actions run returned.

COE #26 candidate exact-head workflows all five CANCELLED; FROZEN / NO STAGING. No physical or production acceptance inferred.
<!-- PHX-MASTER-20261203T11Z-EXACT-HEAD-ROLE-CI-001:MATRIX:END -->

<!-- PHX-MASTER-20261203T12Z-ROUTE-VERIFIER-TARGET-GUARDS-001:MATRIX:START -->
## UTC12 — exact role CI and route-verifier test update

Master PR #288 final head and all 13 role PR exact-head results are recorded in [the UTC12 report](PHX_MASTER_UTC12_20261203_ROUTE_VERIFIER_TARGET_GUARDS_AND_LIVE_HEAD_RECONCILIATION.md). CORE #252 build PASS; HARDWARE #254 four workflows PASS; PISONET #255 Windows Release PASS; HARDWARE #283/#383/#395/#398 builds FAIL with their listed focused checks PASS; RENTAL #289 build/native-auth PASS; QA #290 Windows Release PASS; RELEASE #291 and QA #292 no exact-head runs; RENTAL #328 build FAIL with focused checks PASS; HARDWARE #400 Full FAIL, Poll PASS, synthetic Native PASS / LAB only. Master exact-head Actions/status empty.

Ownership manifest blob 503c7290844820d0fe9153c02d69999b438553b5 remains 11 routes, DRAFT_REVIEW_ONLY, source pin matches Experiments main, candidate pin matches COE #26. COE #26 five workflows CANCELLED; FROZEN / NO STAGING. The route verifier test suite now passes 23/23 in an isolated local Python run after correcting the overlap fixture and adding three target-path negatives. This is not CI and does not authorize migration.
<!-- PHX-MASTER-20261203T12Z-ROUTE-VERIFIER-TARGET-GUARDS-001:MATRIX:END -->
