# PHX-HARDWARE UTC10 — Full gate ledger-freshness blocker

Recorded: 2026-12-01T10:57Z



## PHX-HARDWARE UTC10 — Full gate ledger-freshness blocker (2026-12-01T10:57Z)

**Current source/docs PR head at this observation:** `26ead63a55c162307cf254c073a48b5740717e5d` on `phoenix/hw-first-pulse-capture-restack-20261201-utc09`; PR #392 remains OPEN / DRAFT / UNMERGED, stacked on PR #389 base `32547c0ca8d5d64894df95423edcbd19878528f6`.

### Exact-head CI after the prior handover synchronization

- Poll [#46631513399](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46631513399): exact-source job `142586972134` PASS; ESP32 PSA 4.0.0 job `142586971982` PASS. PSA 3.3.13 job `142586971609` failed with upstream `openocd-esp32` download HTTP 618; targeted retry was accepted and job `142589146355` is IN PROGRESS. Do not report 3/3 until it terminates.
- Native [#46631513351](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46631513351), job `142586972088`: PASS.
- Full [#46631513414](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46631513414): all 14/14 firmware/platform target jobs PASS. Mandatory validation job `142587275847` fails at step 3 because `docs/handover/CHANGE_LEDGER.md` is older than the source/workflow changes; the last ledger checkpoint is `d51fbb2270ce189f289ee7d12332215e488d8ea8`. Project handover freshness now passes, but the canonical ledger gate remains blocked. Controller parity and all later validation steps were skipped; no parity result is claimed.

### Preservation/tooling disposition

- Canonical ledger blob SHA remains `011a47f9c4000aee53fc32e3020b6102bec15b0e`. The GitHub contents connector returns an empty body for this >1 MB blob even with line-range and base64 requests. It was not replaced, truncated, reconstructed or force-updated.
- The Full workflow artifact contains a copy of the ledger, but the available GitHub connector has no append-only large-blob operation and the downloaded artifact is not a writable GitHub file input. No temporary privileged auto-commit workflow was introduced.
- Exact-source ledger-prefix verification still passes, proving the existing prefix was not altered; it does not satisfy the freshness requirement for a new ledger checkpoint.
- Required next dependency: an owner/registry-custodian-approved way to append to the canonical >1 MB ledger (or a supported large-file read/write connector). After that append, rerun Full so the controller parity gate can execute.

**Classification:** timestamped bounded capture and 26 failure-injection mutations CI VERIFIED; two-burst and queue models SIMULATED; Native PASS; Poll exact-source and PSA 4.0 PASS with PSA 3.3 retry pending; Full target builds 14/14 CI VERIFIED but Full validation BLOCKED at ledger freshness; HARDWARE ACCEPTED NO; PRODUCTION READY NO.

Coin and relay remain DENIED. Physical GPIO/electrical testing, 150 power cuts, 30-device/24-hour soak, protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT TESTED or NOT ACCEPTED.

