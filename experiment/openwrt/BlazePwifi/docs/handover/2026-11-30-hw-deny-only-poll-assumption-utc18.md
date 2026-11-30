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


## 2026-11-30 — PHX-HARDWARE UTC18 terminal Full and target matrix

- PR #389 was OPEN / DRAFT / UNMERGED at docs head `543baef1a3fcc7f334dfc40a9a34b12a577b08c3`, source/test `66c16bc59841c62bc640fcf7ea04fe3714a2629c`, parent #388@`490c71e67c75a9c33b430759459d87689c7c244e`.
- Exact docs-head Poll [#46482115712](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46482115712): exact-source job `142071944562`, ESP32 PSA 3.3.13 `142071944048`, PSA 4.0.0 `142071944192` — **3/3 PASS**.
- Native Synthetic Journal [#46482119121](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46482119121), job `142072036295` — PASS.
- Full [#46482115957](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46482115957): CI-0701 job `142072128103`, mandatory handover freshness and HND-0700 checks PASS. Validation job `142072268631` FAIL at QA-owned `tests/controllers.sh` controller protocol parity.
- Exact cause: `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision`; candidate ESP8266 blob `b21e903e701f31f73b65caa132117273694cd992` and ESP32 blob `4b80f2b9695f7170d3eebb8707fa2109f30d2f31` each have 0 occurrences; current main ESP8266 `bfb94920eb0a189ca01d52e5443954fa133f5423` and ESP32 `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each have 1. CORE owns producer semantics and QA owns independent parity assertions. No dummy field or weakened test was added.
- All **14/14 target/platform jobs PASS**: Android `142072268569`; ESP32 `142072268667`; ESP8266 `142072268730`; Ruijie `142072269037`; x86_64 `142072269078`; Orange Pi PC `142072269149`; Orange Pi Zero 3 `142072269193`; Orange Pi One `142072269200`; optional Orange Pi PC+ `142072268947`, One+ `142072269087`, Zero2w `142072269111`, Zero2 `142072269169`, Zero `142072269062`, PC2 `142072269458`.
- Update bundle, V04 simulations, signing, release, candidate and publication stages were skipped after mandatory validation failed.
- Host model output confirms 8/8 deny-only preflight mutations rejected and 14/14 poll-window mutations rejected. The 40 ms / 3500 ms raw-sample gap remains SIMULATED only with `COIN_ADMISSION=DENIED`; it is not physical pulse-loss evidence.
- No firmware runtime, controller API, credit path, journal/NVS schema, finance, signer, witness, migration, physical flash, device reset or COE destination changed. Physical GPIO/relay/pulse/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

**Classification:** source/host and target builds CI VERIFIED; schedule model SIMULATED; HARDWARE ACCEPTED NO; PRODUCTION READY NO. Keep coin/relay denied.
