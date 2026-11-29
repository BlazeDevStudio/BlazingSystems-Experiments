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


## Terminal exact-source evidence — 2026-11-29 UTC01

Source/test SHA `6adbbf4fca7a700e5838428bcbf53389fab6377c`:

- Poll [#46213124425](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46213124425), job `141191060751`: PASS; 8/8 board/polarity scenarios, 14/14 injected regressions rejected, including both positive-state/applyOutputs gap mutations. SIMULATED_ONLY=1; physical markers 0.
- Mbed [#46213124432](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46213124432): 3/3 PASS. Source-contract `141191085095`; core 3.3.13 `141191085083` binary `ce7c2a3f05341797375505eab7b9ee5016a9a7aaa1900a80fbf27a656a8f0cac`; core 4.0.0 `141191084959` binary `157fbccdf808f90bbe3501d1a778675eba189c964cb330c66dbb6591bda255ca`; clean A/B builds byte-identical within each core.
- Full [#46213120164](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46213120164): terminal FAIL at QA-owned `tests/controllers.sh:21` requiring `config_revision`; 14/14 target/platform jobs PASS; downstream update/simulation/signing/publication skipped. Candidate sketches have zero occurrences; main sketches one each. No decoy field.
- Native Synthetic Journal NOT RUN by path filter. A duplicate Full run #46213124451 on the same SHA remained in progress at last read; not counted as terminal evidence.
- Earlier Poll attempts #46212897909 and #46213031556 failed on intermediate test-authoring defects and were corrected in final source/test SHA `6adbbf4`.

No production sketches, CORE contract, QA tests, financial/COE/signer/witness/migration/release source changed. Physical acceptance NOT TESTED; HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.
