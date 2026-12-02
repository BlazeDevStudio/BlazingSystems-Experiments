<!-- PHX-HW-20261202T17Z-POLL-PUSH-BRANCH-TRIGGER-001:START -->
# PHX-HARDWARE UTC17 — Poll workflow push-branch trigger repair

Role: PHX-HARDWARE
Task ID: PHX-HW-20261202T17Z-POLL-PUSH-BRANCH-TRIGGER-001 (self-selected, no numeric Master assignment)
Repository: BlazeDevStudio/BlazingSystems-Experiments
PR: #400 — OPEN / DRAFT / UNMERGED
Branch: phoenix/hw-deny-only-controller-restack-20261202-utc05
Base: #398@cbe8e2f91178982865333366b93dbff1088003fb
Start-of-run head: abcde86f0768f128151d7185916489db8278d541
Workflow source commit: 358de16815dd5c2830b1b734469b68ea134757c8

## Why this task was selected

The current branch did not match any existing Poll workflow push branch pattern. The base #398 pull-request path filter also did not include the UTC16 controller-deny contract source path. As a result, the latest test-contract change had no exact-head workflow run or combined status.

## Change

Added the branch family phoenix/hw-deny-only-controller-restack-* to .github/workflows/phx-hw-poll-preflight-inhibit.yml under push.branches. No job steps, permissions, target matrix, firmware runtime or controller API were changed.

## Test-first / verification

- Pre-fix structural check: current branch matched none of the four configured push globs — expected RED.
- Post-fix structural check: branch matches the new Hardware deny-only branch glob — PASS.
- Immediate post-push read at 358de16815dd5c2830b1b734469b68ea134757c8: no push or pull_request workflow run and no combined status returned. Poll/Native/Full exact-head CI: NOT TESTED pending actual Actions records.
- The connector has no workflow-dispatch operation; no manual dispatch is claimed.

## Current blockers

- CORE owns the approved authenticated register/poll producer contract and golden vectors.
- QA owns independent controller parity semantics and review.
- Exact-head Poll/Native/Full evidence remains pending.
- Private Google Drive registry v11 remains unavailable through exposed connectors; no Library v7 or older registry was substituted.

## Safety / acceptance

No runtime .ino/.h, controller API, coin admission, relay, finance, persistence, replay, signer, witness, migration or release behavior changed. Coin admission and relay remain DENIED. Physical GPIO/electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.

HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

Next exact action: recheck Actions for the new branch push; if absent, request an authorized manual Poll run on the latest exact head, then run Native and Full. Keep #400 DRAFT/unmerged.
<!-- PHX-HW-20261202T17Z-POLL-PUSH-BRANCH-TRIGGER-001:END -->


## Parent workflow path-filter correction — UTC17 follow-up

The first branch-only push-glob correction did not start a run: the workflow file is not present on Experiments main, and the live branch run inventory still showed no Poll/Native/Full run for the UTC17 commits. The actual pull_request workflow is loaded from the base branch. Parent Hardware PR #398 therefore received commit 482b48deaeaabcda6b798ea63a2e0ee2e9d2faff, which adds the controller_deny_source_contract.py path plus the UTC16/UTC17 narrow handovers to pull_request.paths and carries the same branch glob in push.branches.

Readback verified the parent branch now serves workflow blob 76acbbfc53caf5560d74d4fcf0ef648b2002190b with all three paths present. PR #400 metadata still reported the previous base_sha cbe8e2f91178982865333366b93dbff1088003fb at this read, so this is explicitly a branch-file readback, not a claim that GitHub refreshed every PR metadata field. This follow-up commit synchronizes the child branch to produce a new PR event against the corrected base workflow.

No runtime firmware, API, coin, relay, finance, persistence, replay, signer, witness, migration or release behavior changed. Exact-head Poll/Native/Full remain NOT TESTED until actual Actions runs are returned.


## Final UTC17 base-ref refresh — PR synchronize trigger

GitHub PR #400 metadata has now refreshed to base #398 head 482b48deaeaabcda6b798ea63a2e0ee2e9d2faff while keeping the same base branch name. This supersedes the earlier note that the PR base metadata was stale. Parent #398 remains OPEN / DRAFT / UNMERGED. The current child branch head before this documentation sync is 80f0e87cdcb67b8357ad8e892217404a035cc1a5.

The parent workflow readback includes the controller deny source path and UTC16/UTC17 handover paths in pull_request.paths. This final docs-only commit advances the child PR head after the base refresh so the synchronize event can evaluate the corrected base workflow. Exact-head Poll/Native/Full are still NOT TESTED until run records for the new head appear. Do not infer CI from this PR metadata refresh.


## Post-checkpoint Full-build evidence correction — source/test SHA 595daf75

A later run-inventory read found Full build [#46927913400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46927913400) on push SHA 595daf75cb5d7f34627e068752586886c1f2bfab (the UTC16 source/test fix commit, not the current child head). It is a terminal FAILURE at validation job 143628257265, step 3 “Mandatory handover freshness gate”. The exact log says source/workflow changes were newer than PROJECT_HANDOVER.md and identifies the last checkpoint commit as 4c62ad2d0b71c06edbb8a929b5dbecb130823425. CI-0701 docs-only sync job 143628121980 passed. All 14 target jobs passed (ESP8266 143628257255; Android 143628257263; ESP32 143628257301; 11 OpenWrt/platform jobs 143628257307 through 143628257438). Controller protocol parity was SKIPPED because validation stopped at handover freshness; downstream simulations, bundle, signing and release jobs were skipped.

This run predates the UTC16/UTC17 handover synchronization commits 2d6cc376, 80f0e87c and 2aa7f574. It is evidence of the stale-handover gate working fail-closed, not a pass for current HEAD and not a controller-parity result. Current child HEAD remains NOT TESTED by Poll/Native/Full. No exact-head CI pass is claimed.
