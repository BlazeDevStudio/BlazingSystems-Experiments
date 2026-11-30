# PHX-HARDWARE — POSIX-only process-tree containment boundary

**Updated:** 2026-11-30T01:17:12.141Z
**Role:** PHX-HARDWARE
**Task ID:** null — MASTER has not assigned a task ID
**Repository:** BlazeDevStudio/BlazingSystems-Experiments
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED
**Branch:** phoenix/hw-active-v06-output-guard-offsets-20261129-utc21
**Parent:** #383@47dd4c91a68a5184b9ba0daccb391a34965cd4dd
**Source/test SHA:** ff4ed20b3267cc8a8f048741a82c30c25336bd70

## Defect and test-first reproduction

The shared host-lab runner used POSIX process sessions/process groups to contain descendants, but on non-POSIX hosts it omitted `start_new_session` and `_process_group_has_members()` returned false. That allowed the runner to treat a successful direct child as complete without proving that descendants had exited. The current Hardware Poll workflow uses Ubuntu 24.04, but the helper did not state or enforce that platform boundary for local callers.

Test-first commit [c10e996](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/c10e996051f6046c2bec7d7186168feb24dc405f) added a simulated non-POSIX regression with a Popen factory that must never be called. Exact-source Poll job `141568255831` in [#46333436680](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46333436680) failed as expected because the previous implementation reached that factory.

## Fix

Commit [ff4ed20](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/ff4ed20b3267cc8a8f048741a82c30c25336bd70) adds a fail-fast platform capability guard before process creation. It requires POSIX, `os.killpg`, and `signal.SIGKILL`. Non-POSIX execution now raises a descriptive RuntimeError before Popen. The helper and local README explicitly state that Windows Job Object containment is not implemented and must not be assumed.

No Windows process-tree implementation is claimed. This is a deliberate fail-closed boundary, not a Windows acceptance result.

## Exact-head CI evidence

### Push Poll [#46333521540](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46333521540)

| Job | Exact job ID | Result |
|---|---:|---|
| Exact source | 141568522151 | PASS |
| ESP32 PSA 3.3.13 | 141568522221 | PASS |
| ESP32 PSA 4.0.0 | 141568521989 | PASS |

### PR Poll [#46333528544](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46333528544)

| Job | Exact job ID | Result |
|---|---:|---|
| Exact source | 141568546086 | PASS |
| ESP32 PSA 3.3.13 | 141568546006 | PASS |
| ESP32 PSA 4.0.0 | 141568545619 | PASS |

Exact-source log includes `FIRMWARE_LAB_NON_POSIX_PROCESS_TREE_FAIL_CLOSED`, plus the existing compile/harness timeout, bounded-tail, real timeout partial-tail, inherited-pipe descendant, closed-pipe descendant, process-group PermissionError, both-board deny, output sequencing, and PSA SHA-256 failure-injection checks.

### Full workflow freshness

Full [#46333430851](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46333430851) at fix SHA `ff4ed20` failed the mandatory handover freshness gate because the source commit preceded this documentation update. Validate and downstream stages were cancelled. This record is committed after the source change; a new docs-head Full run is required. The prior Full at `01e89e3` remains blocked by QA-owned controller parity at `tests/controllers.sh:21`.

## Controller and hardware audit

- Candidate ESP8266 blob `a5751ab8c870027101af2626bfce539f5c5d99b2`: `config_revision` 0; `response_sig` 0.
- Candidate ESP32 blob `97bc0678e0a67dc00ecc53589cef4c42eeec7f6a`: `config_revision` 0; `response_sig` 0.
- Main ESP8266 blob `bfb94920eb0a189ca01d52e5443954fa133f5423`: `config_revision` 1; `response_sig` 0.
- Main ESP32 blob `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0`: `config_revision` 1; `response_sig` 0.
- Main CGI producer blob `2e3a1430d08cc6606429a042df3b5848f53c7267` contains response signatures for other endpoints, but not the register/poll/coin contract required by the current controller consumer.
- The candidate stays deny-only. The synchronous poll still occurs before the first coin sample. No ISR/event contract or physical coin-acceptor polarity is assumed.
- PR #283 at `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`: failed quarantine append returns before clear, but `quarantinePending()` is definition-only with no active callsite; physical LittleFS recovery is not accepted.

## Live stack and coordination

- #239 OPEN/DRAFT at `d83b715b116185107737fef721c2eece8feebf39` — Phase A deny.
- #254 OPEN/DRAFT at `84c442a46ee2ee48dcbe68b71ff0f54edbc09ba9`; historical cleanup commit `3692ddf889470da8a002e9a16bf0ac2f37f1a9d0` remains verified in history.
- #283 OPEN/DRAFT at `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` — parallel sketch audit.
- Master PR #288 OPEN/DRAFT at `9f25ab1cf5f1da6d023b59872123d6455f8b0d54`; Master audit currently pins #384 at the prior `f47d95e` docs / `01e89e3` source refs and must refresh after this checkpoint.
- Cleanup-first #266 remains OPEN / 0-of-7. P0 #177, #34, #31, #32 and #43 remain OPEN.
- CoinOperatedEcosystem main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; frozen PR #26 remains OPEN/DRAFT at `b382d233ff06c8791b1028bed3c617cc7b670d12`. No destination write or migration.
- Canonical repository owner is BlazeDevStudio; legacy BlazingSystems owner path redirects to it.
- Main branch metadata reports `protected=false`; rulesets empty; detailed branch-protection read 403. Effective enforcement NOT VERIFIED.
- Private Google Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` is not exposed through this runtime; exact-name Library search did not return v11. No older snapshot substituted.

## Acceptance status

| Gate | Classification |
|---|---|
| POSIX process-tree platform guard | CI VERIFIED (host-lab only) |
| ESP8266/ESP32 target compilation | Prior exact-head CI VERIFIED; current fix Poll compiles ESP32 PSA 3.3.13/4.0.0 |
| Poll deny/output sequence | SIMULATED |
| Physical coin/GPIO/relay/electrical behavior | NOT TESTED |
| 150 controlled power cuts | NOT TESTED |
| 30-device / 24-hour soak | NOT TESTED |
| Protected anti-rollback signer/witness | NOT ACCEPTED |
| v1-to-v2 migration and durable accounting/replay | NOT ACCEPTED |
| Independent QA/release signoff | NOT ACCEPTED |

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.**

No production sketch, GPIO runtime, coin/relay admission, financial state, signer, witness, migration, COE destination, hardware device or release artifact changed. No Codex, merge, rebase, force-push, flash, live payment, migration or deployment occurred.

## Next exact action

1. Verify docs-head Full after this handover commit; expect controller parity to remain blocked until CORE/QA contract work is completed.
2. Ask MASTER to refresh #384 exact source/docs pins.
3. Keep coin and relay admission denied; do not implement ISR capture or a positive response contract until CORE publishes the versioned authenticated event/receipt API and QA approves vectors.
4. Continue only with Hardware-owned, reversible work while physical and financial release gates remain outstanding.
