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