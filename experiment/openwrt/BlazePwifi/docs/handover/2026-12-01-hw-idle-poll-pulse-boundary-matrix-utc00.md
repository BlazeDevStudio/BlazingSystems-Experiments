# PHX-HARDWARE UTC00 — idle-poll pulse boundary matrix

**Observed:** 2026-12-01T00:46:54Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**Master task:** `PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001`

## Pins

- PR [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389): OPEN / DRAFT / UNMERGED.
- Branch: `phoenix/hw-poll-window-deferral-20261201-utc16`
- Test-only commit: `f7c19c677bbbae9ae8a332deb72e86f5a06cffa1`
- Parent documentation head: `136516ee349b43a471c1c1471ac3b4b8aba4936d`
- Base #388: `490c71e67c75a9c33b430759459d87689c7c244e`
- Poll-window runtime guard: `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`
- New lab blob: `537d19ee8a257eeae384682c768e2a4accf12276`

## One scoped engineering change

Extended `poll_window_deferral_lab.py` with a separate six-case idle-poll pulse boundary matrix. It models a 40 ms pulse against a 2 ms loop and 3.5 s synchronous poll at six offsets:

| Pulse start (ms) | Expected loop samples while idle poll blocks |
|---:|---:|
| 1499 | 1 |
| 1502 | 0 |
| 2000 | 0 |
| 4500 | 0 |
| 5000 | 19 |
| 5002 | 20 |

Each case also checks a nonblocking reference captures 20/20 modeled samples. This makes the partial-sampling boundary explicit rather than reporting only the existing 2000 ms example.

**Boundary:** this is a deterministic host schedule model only. It does not establish GPIO pulse capture, physical relay polarity, accepted coin credit, or hardware behavior. Firmware sketches, controller API, NVS schema, finance, signer, witness and COE destination were not changed. Coin/relay remain DENIED.

## CI state at this checkpoint

- Push Full [#46548014166](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46548014166): CI-0701 passed; mandatory handover freshness gate failed at step 3 because this test-first commit intentionally preceded documentation synchronization. The poll lab and downstream validation steps were skipped. This is an expected pre-sync gate result, not a lab pass/fail.
- PR Full [#46548022990](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46548022990): queued at last observation; no result claimed.
- No exact-head Poll-lab pass is claimed yet. Re-run after this handover/ledger synchronization and inspect the exact job output.

## Existing blockers unchanged

- CORE owns authenticated `config_revision` producer semantics and golden vectors.
- QA owns independent controller parity assertions.
- MASTER coordinates the first-pulse architecture and canonical #239/#254 stack selection.
- Full controller parity remains unresolved; do not add a placeholder field or weaken QA.
- #239 Phase-A deny, #254 lab-only, and #283 separate deny-only candidate remain OPEN / DRAFT / UNMERGED.
- Physical GPIO/pulse/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- Private Drive registry v11 remains unavailable through the exposed connector surface; no older snapshot substituted.

## Work performed

A test-only source change was committed at `f7c19c677bbbae9ae8a332deb72e86f5a06cffa1`. The canonical project handover, current-state pointer, append-only ledger and this narrow report are synchronized in the following documentation commit. No firmware runtime or production state changed.

## Next exact action

Recheck exact-head Poll and Full workflows after the documentation commit. Confirm the new boundary matrix executes in CI; preserve the separate Full controller-parity failure for CORE/QA; keep coin and relay admission denied.
