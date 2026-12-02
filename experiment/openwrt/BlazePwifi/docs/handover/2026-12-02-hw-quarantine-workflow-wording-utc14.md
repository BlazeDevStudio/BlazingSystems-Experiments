# PHX-HARDWARE UTC14 — truthful quarantine workflow terminology

- **Role:** PHX-HARDWARE
- **Task ID:** null — no numeric Master assignment.
- **Repository:** BlazeDevStudio/BlazingSystems-Experiments
- **PR:** #400 OPEN / DRAFT / UNMERGED.
- **Branch:** phoenix/hw-deny-only-controller-restack-20261202-utc05
- **Base:** #398 @ cbe8e2f91178982865333366b93dbff1088003fb
- **Test-first source/test commit:** 674d35e7fb6bb9d396e9ebf5436144b5da0d2683
- **Workflow correction commit:** feff9b92b8b67509be8f0cbe632fac8d9aea3e24

## Proven inconsistency

The Poll workflow step name claimed “durable denied-pulse quarantine” although the actual helper and sketch explicitly limit this to a bounded local diagnostic append/readback. This is not a financial ledger, controller receipt, replay authority, fsync guarantee, or power-loss proof.

## Actual change

- The quarantine source contract reads the Poll workflow and requires the truthful bounded-local-diagnostic label.
- A new failure injection restores the old durable label and must be rejected.
- Quarantine contract count increases from 8 to 9.
- The workflow step label was corrected. No runtime firmware or control-flow change.

## Exact evidence

- Expected RED Poll [#46898884091](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46898884091), exact-source job 143522673516: expected failure at the new workflow-wording assertion.
- Corrected-head Poll [#46899040713](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46899040713), Native [#46899040612](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46899040612), and Full [#46899040587](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46899040587) were queued/in progress at handover preparation; results pending.
- Full on test-only head #46898884136 failed freshness before this canonical handover update.

## Safety

No .ino/.h runtime source, queue ordering, acknowledgement, pending-sequence, controller API, coin admission, relay, finance, replay, signer, witness, migration, or release behavior changed. Coin and relay remain DENIED. Physical GPIO, electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. PRODUCTION READY: NO-GO.

## Next exact action

Verify corrected-head Poll/Native/Full, update this handover with terminal run/job evidence, and preserve the CORE/QA controller parity blocker.