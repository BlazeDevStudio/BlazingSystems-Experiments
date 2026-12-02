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
