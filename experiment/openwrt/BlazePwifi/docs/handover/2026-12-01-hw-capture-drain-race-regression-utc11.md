# PHX-HARDWARE UTC11 — capture drain-race regression

## PHX-HARDWARE UTC11 — capture drain-race and pulse-boundary regression

Recorded: 2026-12-01T11:07Z

- **Role/task:** PHX-HARDWARE / PHX-HW-FIRST-PULSE-RESTACK-20261201T09Z-001.
- **PR:** [#392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392), OPEN / DRAFT / UNMERGED; branch `phoenix/hw-first-pulse-capture-restack-20261201-utc09`, stacked on #389 at `32547c0ca8d5d64894df95423edcbd19878528f6`.
- **Source/test commit:** `0e350822b6311b6d451cf606d0c64ba509503bb6` (test contract blob `a100d278519463df280a2663170e04cbf8301d0f`).
- Extended `coin_pulse_capture_contract.py` to require the board-specific drain critical section to cover timestamp copy and queue reset before unlock; added negative mutations for unlock-before-copy and unlock-before-reset.
- Added an edge-during-drain deferred-delivery model, plus explicit single-edge-during-blocked-poll and valid three-edge-group cases. Existing two-burst model still requires two distinct groups of 2/2, with zero credit under deny-only admission.
- Failure-injection coverage is now 15 mutations per board (30 total). The tests are host/source-contract evidence only; the models remain SIMULATED.
- No firmware runtime, controller API, pending-journal schema, coin credit, relay, finance, signer, witness, migration or COE source changed.

### Prior exact-head baseline (before this test extension)

- Poll [#46632289939](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46632289939): 3/3 PASS.
- Native [#46632290401](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46632290401): PASS.
- Full [#46632290031](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46632290031): terminal failure at mandatory handover freshness because the canonical ledger checkpoint was still `d51fbb2270ce189f289ee7d12332215e488d8ea8`; 14/14 target/platform jobs PASS; controller parity did not execute.
- This append updates the canonical ledger after source/test commit `0e350822`; exact-head Poll/Native/Full for the new documentation head are requested. No result is pre-claimed.

### Safety and release state

Coin admission DENIED; relay admission DENIED. Physical GPIO/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. HARDWARE ACCEPTED NO; PRODUCTION READY NO.

**Next exact action:** run exact-head Poll, Native and Full on the updated PR #392 head; verify the new drain-race contract executes and allow Full to reach the independent controller-parity gate. Keep coin and relay denied.

