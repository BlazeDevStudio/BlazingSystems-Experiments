# PHX-MASTER UTC11 late refresh — HARDWARE host-test relocation and current exact-head CI

**Audit time:** 2026-12-01T11:59:46.590Z  
**Role:** PHX-MASTER — coordination and integration only  
**Starting Master HEAD:** 6d8c64fbe62b96344016da073317e8a7f4d8df1c  
**Disposition:** PR #288 OPEN / DRAFT / UNMERGED; COE #26 FROZEN / NO STAGING; cleanup #266 OPEN / 0-of-7; PRODUCTION NO-GO. Strict NO CODEX.

## 1. New live HARDWARE #392 state

[HARDWARE PR #392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392) is now at exact docs/head commit **1627ead697190051ea0ec262c92d336a2726d0fb**, branch phoenix/hw-first-pulse-capture-restack-20261201-utc09, stacked on #389@32547c0ca8d5d64894df95423edcbd19878528f6.

The owner corrected the previous host-test packaging collision:

- Host harness/workflow source head: **5bd2cc53341a46fee148e524ee24fc648799a56f**.
- Latest handover/docs head before terminal-evidence reconciliation: **541e4cbb170474fb093017d9a534411d3a498e97**.
- Current PR/docs head: **1627ead697190051ea0ec262c92d336a2726d0fb**.
- Host test now lives at **experiment/openwrt/BlazePwifi/tests/host/coin_pulse_capture_host_test.cpp**, blob **5450f808454d2b29692f361912d39a5058e383f9** — outside both Arduino sketch input directories.
- Poll workflow blob: **3a9037a517c6638dad74cbcf0547cf8ec361b8d5**; it includes the new host path and no longer includes the sketch-local host-test path.

The previous packaging failure is source-corrected. At prior exact docs head 541e4c, Full ESP8266 compile job 142616566108 passed and all 14/14 target/platform jobs passed, proving the relocated host test no longer contaminates the Arduino package at that head. That Full run still failed controller protocol parity; do not transfer it to newer head 1627.

## 2. Exact-head CI at 1627ead6

| Workflow | Run | Current result |
|---|---:|---|
| Poll / intake inhibit | [#46641132814](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46641132814) | **PASS 3/3** |
| Native synthetic journal | [#46641132903](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46641132903) | **PASS** |
| Full BlazePwifi build | [#46641132806](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46641132806) | **PENDING — no jobs exposed at readback** |

No Full outcome is claimed for 1627 until its own run is terminal.

The previous exact docs head 541e4c had:
- Poll #46639896713 PASS 3/3, including host queue C++ test 5/5 scenarios on each MCU.
- Native #46639896567 PASS.
- Full #46639896675 FAIL at Controller protocol parity after mandatory handover freshness passed; 14/14 target/platform jobs passed. The ESP8266 compile job passed, confirming the packaging fix at that earlier head.

The C++ harness compiles the actual bounded queue implementation with narrow host interrupt stubs. It covers timestamped two-burst drain, edge deferred across drain critical section, wrap-safe debounce, queue capacity/overflow and insufficient drain capacity. It is host CI evidence, not target scheduler timing, electrical/GPIO acceptance or physical hardware testing.

## 3. Remaining controller and first-pulse blockers

The latest owner P0 #177 handover says the candidate ESP8266/ESP32 sketches still contain zero config_revision occurrences while current main has one each. QA's controllers.sh requires the field. CORE owns authenticated producer semantics/golden vectors; QA owns independent parity; HARDWARE owns consumers. No placeholder or weakened assertion is allowed.

The idle synchronous poll still runs only when !insertMode and no pending pulse/journal. It denies outputs before/after post("poll"), then the consumer discards captured events while !insertMode. The original idle first-pulse gap remains unresolved; coin and relay remain DENIED.

PR #392's description remains stale: it still says current head d235340f... and describes the earlier 13-mutation/26-case state. The latest P0 #177 comment has been updated with the relocated host harness, terminal Poll/Native and pending Full, but the PR body needs HARDWARE owner refresh. MASTER did not edit Hardware files.

## 4. COE #26 exact migration state — unchanged

COE main remains a6513ab4412b4c014eee2863e45cbe32d06cb243; PR #26 remains b382d233ff06c8791b1028bed3c617cc7b670d12, OPEN / DRAFT / UNMERGED. The immediately preceding exact-tree audit remains current because neither pin changed:

- Source tree 2,391 entries / 1,845 blobs; destination 286 / 207; neither recursive tree truncated.
- Runtime intake rows 61/61 match exact source/destination blob IDs and Git modes; row status is 46 byte-identical + 15 derived while intake summary says 47 + 14.
- Source tests 149; destination tests 19; four original tests mapped; 145 source tests lack per-file disposition; 15 derived listed vs 14 map rows; destination-only voucher test is unmapped; run_focus and member_txn_journal map hashes are stale.
- jsqr and Tabler license blobs are missing; QRCode and TailAdmin license blobs are present under destination runtime vendor paths.
- Route coverage 102/205, with 103 outside explicit route targets. Broad Rental remains copy_permitted=false; Shared has no route.
- Intake source pin 6d4c9b48... is 1,854 commits ahead / 22 behind manifest source_ref and 1,854 ahead / 23 behind current Experiments main. The intake destination branch label differs from actual PR #26 branch.
- Five COE exact-head workflows remain CANCELLED; intake source-admission, release, hardware and full-CI flags remain false.

COE #26 remains FROZEN / NO STAGING. No destination files were staged, copied, moved, overwritten or cherry-picked.

## 5. Owner actions

1. HARDWARE: refresh PR #392 body to head 1627ead6, preserve the corrected host-test path, and wait for exact-head Full #46641132806 terminal result. Do not transfer earlier-head Full evidence.
2. CORE: publish authenticated config_revision producer semantics and golden vectors.
3. QA: independently verify controller parity and first-pulse admission; do not weaken the assertion.
4. MASTER/HARDWARE/CORE/QA: retain deny-only behavior until an authenticated first-pulse design and durable admission contract are independently reviewed.
5. COE owner: reconcile intake 46/15 vs 47/14, 15 vs 14 derived test rows, voucher test, two stale hashes, 145 source tests, two missing licenses, 103 uncovered paths, source pin and branch label before staging.
6. Registry custodian: provide authorized v11 and newer corrections through an accessible Drive connector.
7. Repository administrator: protected branches/required checks and cleanup #266.

**Disposition:** HOST QUEUE TEST CI VERIFIED; CURRENT POLL 3/3 PASS; CURRENT NATIVE PASS; CURRENT FULL PENDING; PACKAGE COLLISION SOURCE-CORRECTED (prior exact Full verified); CONTROLLER PARITY OPEN; IDLE FIRST-PULSE NOT ADMITTED; HARDWARE ACCEPTED NO; COE #26 FROZEN; PRODUCTION NO-GO.
