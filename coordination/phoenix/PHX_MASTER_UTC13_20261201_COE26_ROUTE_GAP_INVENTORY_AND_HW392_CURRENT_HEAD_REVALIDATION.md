# PHX-MASTER UTC13 — COE route-gap inventory and HARDWARE #392 revalidation

Audit time 2026-12-01T13:40Z. Role PHX-MASTER only. Starting HEAD bd4fa1aa815694c81a54e4c2910c6c61342d4694. PR #288 OPEN/DRAFT/UNMERGED; COE #26 FROZEN/NO STAGING; cleanup #266 OPEN 0/7; PRODUCTION NO-GO. Strict NO CODEX.

## Live refs
Experiments main 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5; legacy development aad3aade72c1156eecba1fed30907c6d0283b2c5; active v0.6 development 2fbd2475e9f54878c316fa7cea2f228386b0e859; COE main a6513ab4412b4c014eee2863e45cbe32d06cb243; COE #26 b382d233ff06c8791b1028bed3c617cc7b670d12. Master PR #288 base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b; no rebase/retarget.

## Route audit
COE #26 has 205 changed paths; 102 explicit non-broad route matches; 103 uncovered. Exact list in COE26_UNROUTED_PATH_INVENTORY_UTC13_20261201.md. New read-only verifier/tests never authorize migration. Local tests 9/9 PASS, py_compile PASS, CLI help PASS.

## HARDWARE #392
Exact head c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e, base #389@32547c0ca8d5d64894df95423edcbd19878528f6.
- Poll #46649965241 PASS 3/3; exact-source job 142651191930, PSA 3.3.13 job 142651191242, PSA 4.0.0 job 142651191758.
- Native #46649965291 PASS, job 142651191960.
- Full #46649965459 terminal FAIL at Controller protocol parity, job 142651340522 step 14; freshness passed; 14/14 target jobs passed; downstream release jobs skipped.
- pendingReady failClosedCoinCapture branch is present on both boards. Candidate config_revision count 0; main 1 each; QA line 21 lexical grep. CORE owns producer semantics/golden vectors, HARDWARE consumers, QA parity.
- Idle synchronous poll remains deny-only and captured edges are discarded while insertMode=false. No paid admission or durable journal proof; coin/relay denied.

## COE exact tree, tests and licences
Source tree 6d4c9b487af4d768c4d7627654d119417fcc6e00: 2,391 entries, not truncated. Destination tree b382d233ff06c8791b1028bed3c617cc7b670d12: 286 entries, not truncated. Intake blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f; map blob b54fc15d83bc2269de03db8aadd0e76259fd13d9; plan blob 21330665c0700eaaacbbad96ee64c883229c0058.

All 61 runtime rows match exact source/destination blobs and modes. Actual statuses 46 identical + 15 derived vs summary 47 + 14. Tests: 149 source, 19 destination, 4 original map rows, 15 derived listed vs 14 map rows; voucher_txn_journal.sh exists but unmapped; run_focus.sh and member_txn_journal.sh hashes stale; 145 source tests lack per-file disposition.

Licences: first-party LICENSE, runtime QRCode, TailAdmin LICENSE/NOTICE exact. jsQR test and Tabler UI licences absent. UI QRCode licence content exists at runtime path only. Separate source Rental Android launcher licence has no Rental/android destination counterpart. No source-root NOTICE.md exists. Five COE workflows cancelled; intake admission/release/hardware/full-CI flags false while plan claims G1/G2 resolved and 95% readiness. COE #26 remains frozen; no destination changes.

## Roles and governance
CORE #252 Build PASS; RENTAL #289 Build/native-auth PASS; RENTAL #328 Full FAIL but focused checks PASS; PISONET #255 Windows Release PASS, physical COM NOT TESTED; HARDWARE #389 Poll/Native PASS Full FAIL; #390 Native PASS Poll/Full FAIL; #392 Poll/Native PASS Full parity FAIL; QA #290 synthetic PASS; QA #292 and RELEASE #291 no exact-head status. CORE untouched. Active separate automation surfaced is PHX-HARDWARE; no task titled exactly Blaze Production Continuation surfaced; no CORE automation invoked.

Private Drive v11/newer corrections NOT RECOVERED; Library surfaced older snapshots only and no Drive read connector. Cleanup #266 OPEN 0/7. AGENTS-referenced Cloud Artifact Policy and Storage Recovery Handover not readable through available GitHub connector. Full Master suite NOT RUN; only standalone verifier tests executed.

Next: COE owner maps/excludes all 103 paths with exact provenance/licences/import/tests/CI; RENTAL decides launcher licence scope; CORE publishes authenticated config_revision contract; QA validates semantics; HARDWARE keeps deny-only first-pulse; registry custodian provides v11/newer corrections; repository admin addresses cleanup/protection.

PRODUCTION NO-GO until independent protected signer/witness, anti-rollback, crash-atomic financial state, reversible migration, independent QA, native acceptance, 150 real power cuts, 30-device/24h soak and owner-authorized release. No merge, release, flash, secrets, physical tests, real payments or financial migration.
