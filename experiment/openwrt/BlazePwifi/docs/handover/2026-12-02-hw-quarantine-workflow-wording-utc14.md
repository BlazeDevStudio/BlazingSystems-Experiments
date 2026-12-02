# PHX-HARDWARE UTC14 — truthful quarantine workflow terminology

- Role: PHX-HARDWARE; task ID null.
- Repository: BlazeDevStudio/BlazingSystems-Experiments
- PR #400 OPEN / DRAFT / UNMERGED; branch phoenix/hw-deny-only-controller-restack-20261202-utc05; base #398@cbe8e2f91178982865333366b93dbff1088003fb.
- Source/test commit: 674d35e7fb6bb9d396e9ebf5436144b5da0d2683.
- Workflow correction: feff9b92b8b67509be8f0cbe632fac8d9aea3e24.
- Handover sync: 3fec947118855c35119f8ac959307076ec28670d.
- Terminal ledger append: 780b4b0e1718648cb0857e0a4ed3c2e8da17964a.

## Actual change

The Poll workflow step falsely called bounded local diagnostic append/readback “durable denied-pulse quarantine”. The contract now reads the workflow, requires truthful wording, and rejects restoration of the old durable label. Quarantine contract output is boards=2/mutations=9. Workflow step wording is corrected. No runtime firmware/control-flow change.

## Exact evidence

- Expected RED Poll #46898884091, exact-source 143522673516: expected failure on the new wording assertion.
- Exact-head Poll #46900092332: 3/3 PASS; exact-source 143526976643; PSA3.3.13 143526976521; PSA4.0.0 143526976039. Logs: 104 capture mutations rejected; quarantine contract 2 boards/9 mutations; host 20/18.
- Native #46900092347 job 143526979006: PASS / SIMULATED LAB ONLY.
- Full #46900092575: terminal FAILURE; CI-0701 143527171846 PASS; handover freshness PASS; validation 143527375101 failed Controller protocol parity step 14; target/platform matrix 14/14 PASS. Downstream simulations/update bundle/signing/release skipped.

## Controller contract

Main tests/controllers.sh blob 53a7af25 requires config_revision; main sketches contain one each and candidate sketches zero by deny-only design. Main CGI register/poll does not emit an approved response_sig. CORE owns the producer contract/golden vectors; QA owns independent parity; Hardware consumes only after approval. Do not invent fields or weaken assertions.

## Safety and readiness

No runtime .ino/.h or actuation/accounting behavior changed. Coin admission and relay remain DENIED. Physical GPIO/electrical, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. HARDWARE ACCEPTED NO; PRODUCTION READY NO-GO.

Process note: the mandatory pre-change IN_PROGRESS marker was not written before the first test-only commit; this sequencing deviation was discovered on reading HANDOVER_POLICY.md. No runtime or production state was changed. Future activations must write IN_PROGRESS before source edits.

## Next exact action

CORE publishes the authenticated register/poll contract and golden vectors; QA independently reconciles parity; Hardware consumes only the approved contract. Keep PR #400 DRAFT/unmerged.