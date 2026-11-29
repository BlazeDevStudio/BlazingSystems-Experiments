# PHX-HARDWARE — poll deny adjacency failure-injection guard

**Task:** `PHX-HW-177-POLL-GUARD-ADJACENCY-20261129T01Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354@fc842342596786e072630179acfbbc4feeb2ba02  
**Pre-change HEAD:** `3a8b47a79cdf55462ba8fcc1d4e42ff394cbb53f`  
**Updated UTC:** 2026-11-29T01:43:05Z

## Defect addressed

The existing poll contract required unconditional deny calls around the blocking request, discarded the response, and rejected control transfers. It did not require the deny calls to be adjacent to the poll statement. A future state assignment plus `applyOutputs()` could therefore be inserted between the pre-deny and request, or between response and post-deny, without a dedicated negative vector.

## Changes

- `poll_preflight_inhibit_lab_contract.py`: require no executable statement between pre-poll deny and `(void)post("poll")`; require the post-poll deny to be the next executable statement after the standalone poll call.
- `poll_preflight_inhibit_lab_cases.py`: add per-board failure injection that sets controller/coin/relay/insert flags true and calls `applyOutputs()` in each guarded gap; each mutation must fail at its intended adjacency assertion.
- `PROJECT_HANDOVER.md`, `CURRENT_STATE.md`, `CHANGE_LEDGER.md`: append the same narrow task record without replacing prior history.

## Test status

- Local execution: NOT RUN (no authenticated local checkout/compiler runner in this activation).
- Exact-head GitHub Actions: pending after commit; record run IDs, jobs and terminal outcomes in this file and canonical handovers.
- Physical GPIO/relay/coin behavior: NOT TESTED. This host/source contract is SIMULATED evidence only.

## Ownership and safety

No `.ino`, CORE contract, QA-owned test, financial source, signer/witness, migration, COE destination, or release file changed. No branch rebase, force-push, merge, flash, device reset, real coin/payment, secret provisioning, production migration, signing, tag or deployment occurred.

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.**

## PHX-HARDWARE UTC01 — poll adjacency harness correction

The first implementation commit `45697982e3818902de5615e4d682c7387195dcaf` was re-read before treating CI as evidence. Two source-authoring issues were found: the adjacency span began at `post` rather than the required `(void)post` statement, and the newly added mutation regexes were over-escaped. The contract now anchors adjacency at the discarded cast expression, and the cases use single-escape raw Python regexes. The initial exact-head Mbed workflow #46212897883 was in progress during this correction; its result will be reported separately from the corrected-head runs. No production sketch or shared interface changed.


## PHX-HARDWARE UTC01 — preserve specific control-transfer diagnostics

Exact-head Poll run [#46213031556](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46213031556), job `141190767158`, failed in the new source-extracted poll lab after module-boundary and earlier GPIO/poll simulations passed. The injected early-return case was correctly rejected, but the new adjacency assertion ran before the existing control-transfer assertion, so the test's expected diagnostic did not match. This is a test-order/oracle issue, not a firmware failure. The contract now checks control-transfer bypasses first, then checks executable-statement adjacency; this preserves the existing precise early-return diagnostic while still rejecting state-reenable/applyOutputs injections. The corrected exact-head Poll run is required before this task is considered CI VERIFIED.
