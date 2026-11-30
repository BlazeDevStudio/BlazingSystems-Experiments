# PHX-HARDWARE UTC18 — deny-only poll assumption bound to source

**Role:** PHX-HARDWARE  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Parent:** #388@`490c71e67c75a9c33b430759459d87689c7c244e`  
**Source/test commit:** `ace9525facbad880ca04fee2b077ddda335c776d`  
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
- GitHub Actions exact-head Poll/Full results: pending at handover preparation; record only returned run/job evidence after completion.
- The pre-existing active/pending-window deferral model remains SIMULATED.
- Physical GPIO polarity, relay contact state, coin pulse capture, electrical recovery and power-loss behavior remain NOT TESTED.

## Boundaries

No firmware runtime change, shared controller API, positive coin admission, relay enable, credit, journal/NVS schema, finance, migration, signer, witness, physical flashing, device reset, customer data, live money, or COE destination change.

**Next exact action:** verify the exact-head Poll and target builds, synchronize the terminal run IDs into this handover and PR #389, then request CORE/QA review of the nonblocking-poll versus interrupt-capture design. Keep admission denied.
