# PHX-HARDWARE UTC18 — deny-only poll assumption bound to source

**Role:** PHX-HARDWARE  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Parent:** #388@`490c71e67c75a9c33b430759459d87689c7c244e`  
**Source/test commit:** `66c16bc59841c62bc640fcf7ea04fe3714a2629c`  
**Master task ID:** null — self-directed, Hardware-owned host-lab correctness work.

## Why this follow-up exists

The prior schedule model showed zero raw loop samples for a synthetic pulse placed inside the 3.5-second synchronous poll. That result alone could be misread as a currently credited coin loss. The current #389 candidate is deny-only: its source must force logical relay OFF before and after the poll, and no positive poll response is applied. The schedule model must be bound to that source contract while preserving the separate future positive-admission risk.

## Changes

`poll_window_deferral_lab.py` now:
- checks the pre- and post-poll `denyRemoteControl()` callsites;
- verifies controller, coin, relay and insert flags are denied;
- verifies the deny path applies outputs;
- verifies the relay-disabled branch writes logical OFF;
- injects four fail-open mutations per board: missing pre-poll deny, relay enabled by deny, skipped output application, and logical relay-ON branch;
- labels the 40 ms / 3500 ms result as a raw-sample gap with coin admission denied, not a credited coin-loss reproduction.

## Test status

- Source/test commit: `ace9525facbad880ca04fee2b077ddda335c776d`.
- Expected failure injections: 4 per board, 8 total.
- Exact-source Poll #46481244185 / job 142068831151 PASS; Native #46481244171 / job 142068838774 PASS. ESP32 PSA jobs 142068831457/142068831664 and Full target/validation jobs were still running at handover correction; final docs-head rerun remains required.
- The pre-existing active/pending-window deferral model remains SIMULATED.
- Physical GPIO polarity, relay contact state, coin pulse capture, electrical recovery and power-loss behavior remain NOT TESTED.

## Boundaries

No firmware runtime change, shared controller API, positive coin admission, relay enable, credit, journal/NVS schema, finance, migration, signer, witness, physical flashing, device reset, customer data, live money, or COE destination change.

**Next exact action:** verify the exact-head Poll and target builds, synchronize the terminal run IDs into this handover and PR #389, then request CORE/QA review of the nonblocking-poll versus interrupt-capture design. Keep admission denied.



## PHX-HARDWARE UTC18 — exact-source correction and deny-only model result

- Initial mutation-helper attempt at `ace9525facbad880ca04fee2b077ddda335c776d` failed in the host test because the new mutation helper called the existing poll-guard rejection helper with the wrong signature. This was a test-harness defect, not a firmware compile failure.
- Corrected source/test commit: `66c16bc59841c62bc640fcf7ea04fe3714a2629c`.
- Exact-source Poll run [#46481244185](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481244185), job `142068831151`: PASS. The host lab reports both boards' deny-only logical relay-off source checks, 8/8 deny-preflight mutations rejected, 14/14 poll-window mutations rejected, and the raw-sample gap remains MODEL_ONLY with COIN_ADMISSION=DENIED.
- Native Synthetic Journal [#46481244171](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481244171), job `142068838774`: PASS.
- ESP32 PSA compatibility jobs `142068831457` (4.0.0) and `142068831664` (3.3.13) were still in progress at this checkpoint; do not claim their final result here.
- Full Build [#46481244393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481244393): CI-0701 job `142068868114` PASS; target matrix and QA validation still in progress. This run is on the source commit with pre-correction handover pins and is not the final docs-head acceptance run.
- Logical relay OFF is source/host evidence only; physical GPIO polarity, relay contact state and electrical recovery remain NOT TESTED. The raw 40 ms pulse model is not proof of a credited coin loss in the current deny-only candidate.
- No production sketch, controller contract, coin credit, financial state, journal schema, signer, witness, migration or COE destination changed.
