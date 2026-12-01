# PHX-MASTER UTC09 — HARDWARE #392 timestamped capture, workflow/handover gate, and COE #26 revalidation

**Audit time:** 2026-12-01T09:42Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrices only  
**Starting head:** `phoenix/master-coordination@52f827e94c84321d05d35b4e5df64c18a98be837`  
**Disposition:** PR #288 remains draft; HARDWARE #392 remains owner-controlled; COE #26 FROZEN / NO STAGING; PRODUCTION NO-GO. Strict NO CODEX.

## 1. Live refs

| Ref | Exact value |
|---|---|
| Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Development | `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Master branch | `phoenix/master-coordination@52f827e94c84321d05d35b4e5df64c18a98be837` |
| PR #288 base | `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b` (one commit behind main) |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `integration/ecosystem-nonproprietary-candidate-20261111@b382d233ff06c8791b1028bed3c617cc7b670d12` |
| Ownership manifest | `OWNERSHIP_ROUTES.json@e4db324315a1b3543fec17a148fbf960170fcb29` |

Manifest remains 11 routes / DRAFT_REVIEW_ONLY / Master target null. No owner or route changed.

## 2. HARDWARE #392

[PR #392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392) is OPEN / DRAFT / UNMERGED at `3570af3dd3735dc188a94c1469f6b81a6fb1ea15`, based directly on current #389 head `32547c0ca8d5d64894df95423edcbd19878528f6`. It is the clean restack; #391 remains historical and was not rewritten.

Source blobs: ESP32 `2e07bfa161f6ad7eef86d9cfe767fdde14ad1de1`; ESP8266 `dbb146f805aec8a017d329d49ccf95d84015a24e`; shared capture header `cee1fc23d429759247ada6e1b517d5e0da4c31c0`; contract `2c40dcf382a96c3ea44d91a4c9ab08af567d08f7`; workflow `924081685b79c426898ef25f3d8f96c1a99ee41d`.

Static inspection confirms fixed 20-entry timestamped events, per-edge copy-out, wrap-safe debounce, board-specific queue critical sections, latched overflow, deny-before-attach startup, timestamp-based grouping, fail-closed multi-group handling and discard while admission is denied. Twelve source-level assertions passed. Both sketches still have zero `config_revision` occurrences. The contract is MODEL_ONLY; it is not physical acceptance or durable financial proof.

### Exact-head CI

- [Poll #46617142176](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46617142176): FAIL, zero jobs. Workflow lines 77–80 contain a step with only a name and a following step with two `run:` keys. The capture contract did not execute.
- [Native #46617153268](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46617153268): PASS; synthetic journal only.
- [Full #46617153355](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46617153355): FAIL at mandatory handover freshness because source/workflow changes post-date `PROJECT_HANDOVER.md`; all 14/14 target/platform builds passed, but validation and downstream release jobs were skipped.

Hardware must repair the Poll workflow step structure and update its own PROJECT_HANDOVER, append-only CHANGE_LEDGER and CURRENT_STATE before rerunning exact-head Poll/Native/Full. CORE owns authenticated `config_revision` producer semantics; HARDWARE owns consumers; QA owns independent parity. No owner source or handover was edited by Master.

## 3. COE #26 exact migration revalidation

COE #26 remains OPEN / DRAFT / UNMERGED at `b382d233ff06c8791b1028bed3c617cc7b670d12`; main is `a6513ab4412b4c014eee2863e45cbe32d06cb243`. Five exact-head workflows remain CANCELLED.

- Manifest source_ref `f4e8a891...` vs intake source pin `6d4c9b48...`: DIVERGED, 1,854 ahead / 22 behind. Current main is one commit ahead of manifest source_ref.
- 205 candidate paths: 102 under explicit non-broad routes, 103 uncovered (Pisowifi 55, Shared 19, docs 9, Rental 7, tools 6, .github 4, Hardware 2, .gitignore 1). Broad Rental route is copy_permitted=false.
- Exact source/destination tree snapshots are non-truncated: 2,391 vs 286 entries. Runtime rows: 61/61 source blobs, 61/61 destination blobs and 61/61 modes match. Row statuses are 46 identical + 15 derived, but intake summary says 47 + 14.
- Source tests tree has 149 file blobs; four original tests are explicitly mapped, leaving 145 without per-file disposition. Fifteen derived test blobs match the destination; map has only 14 rows, omits voucher_txn_journal.sh, and carries stale run_focus.sh and member_txn_journal.sh hashes.
- Three scoped license files are absent from destination: tests/vendor/jsqr-1.4.0/LICENSE, ui/vendor/qrcode/LICENSE and ui/vendor/tabler/LICENSE.
- Intake source_admission_complete, release_authorized, hardware_tested and full_ci_tested are false while the migration plan claims G1/G2 resolved and 95% readiness. The actual PR branch differs from the intake destination branch.

No destination files were copied, moved, overwritten, cherry-picked or staged.

## 4. Other exact-head CI

CORE #252 Build PASS; RENTAL #289 Build/native-auth PASS; RENTAL #328 Full FAIL with focused API21/23/native-auth/APK checks PASS; PISONET #255 Windows Release PASS; HARDWARE #254 focused lab checks PASS; #390 Native PASS/Poll FAIL/Full FAIL; #391 Native PASS/Poll FAIL/Full FAIL; #389 Poll 3/3 and Native PASS/Full terminal controller-parity FAIL; QA #290 synthetic PASS; QA #292 and RELEASE #291 have no exact-head runs. CORE remains reserved and untouched.

## 5. Governance and next actions

Cleanup #266 remains OPEN / 0-of-7; Master duplicate/dead-code inventory is incomplete. Private Drive registry v11 and newer corrections remain NOT_RECOVERED; no Google Drive connector was exposed and no older registry was substituted. Master Python suite NOT RUN; this activation performed source inspection only.

Next: HARDWARE fixes workflow and handover; CORE/QA resolve config_revision; COE owner reconciles runtime counts, test map, licenses, route gaps and branch pins, then reruns all five workflows; registry custodian supplies authorized v11; repository administrator establishes protected branches/required checks.

**Disposition:** SOURCE PRESENT / CI BLOCKED / HARDWARE NOT TESTED / COE FROZEN / PRODUCTION NO-GO.
