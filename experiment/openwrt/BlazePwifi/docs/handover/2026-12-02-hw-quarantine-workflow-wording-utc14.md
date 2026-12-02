# PHX-HARDWARE UTC14 — truthful quarantine workflow terminology

- Role: PHX-HARDWARE; task ID null.
- Repository: BlazeDevStudio/BlazingSystems-Experiments
- PR #400 OPEN / DRAFT / UNMERGED; branch phoenix/hw-deny-only-controller-restack-20261202-utc05; base #398@cbe8e2f91178982865333366b93dbff1088003fb.
- Source/test commit: 674d35e7fb6bb9d396e9ebf5436144b5da0d2683.
- Workflow correction: feff9b92b8b67509be8f0cbe632fac8d9aea3e24.
- Canonical handover sync: b39f05306f32cac573c5acee5ff91483c4366ac0.
- CHANGE_LEDGER append-only freshness repair: a6fcceacbbabef2b20db03a3a483594d743eadf2.

## Actual change

The Poll workflow step falsely called the bounded local diagnostic append/readback “durable denied-pulse quarantine”. The contract now reads the workflow, requires truthful wording, and rejects restoration of the old label. Quarantine contract count is 9. Workflow step wording is corrected. No runtime firmware or control-flow change.

## Exact evidence

- Expected RED Poll #46898884091, exact-source 143522673516: expected failure on the new workflow wording assertion.
- Poll #46899040713 on feff: 3/3 PASS; exact-source 143523229930, PSA3.3.13 143523229650, PSA4.0.0 143523229063. Native #46899040612 job 143523229537 PASS / LAB ONLY.
- Poll #46899408324 on b39: exact-source 143524557245 PASS; PSA3.3.13 143524556665 PASS; PSA4.0.0 143524556817 failed external install with HTTP 403. Native #46899408512 job 143524556257 PASS / LAB ONLY.
- Full #46899408556 validation 143524915136 failed handover freshness because CHANGE_LEDGER.md was not yet appended; append-only repair a6fcceac committed. New Full required.

## Safety

No .ino/.h runtime source, queue ordering, acknowledgement, pending-sequence, controller API, coin admission, relay, finance, replay, signer, witness, migration, or release behavior changed. Coin and relay remain DENIED. Physical GPIO/electrical, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. PRODUCTION READY: NO-GO.

## Next

Verify post-ledger exact-head Poll/Native/Full; preserve controller parity blocker and retry PSA4 only for an upstream 403.