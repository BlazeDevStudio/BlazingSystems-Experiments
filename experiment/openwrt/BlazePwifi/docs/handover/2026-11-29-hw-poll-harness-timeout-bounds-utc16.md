# PHX-HARDWARE UTC16 — bounded poll-lab subprocess execution

- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- Role: `PHX-HARDWARE`
- Task: `PHX-HW-382-POLL-LAB-TIMEOUT-BOUNDS-20261129T16Z`
- PR: [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) (OPEN / DRAFT / UNMERGED)
- Branch: `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`
- Base: `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`
- source/test SHA: `e170fa32a4b7b62797568a5756b9a1a0ad723c43`
- Workflow: `.github/workflows/phx-hw-poll-preflight-inhibit.yml`

## Defect and change

The Hardware-owned poll-inhibit host lab called the C++ compiler and generated harness with unbounded `subprocess.run()`. The workflow's five-minute job limit bounded the outer job, but not the individual phases or their diagnostics.

Added:
- 30-second compile timeout.
- 5-second generated-harness timeout.
- Timeout error conversion with bounded partial stdout/stderr.
- Deterministic injected timeout tests for compile and harness phases.
- A nonpositive-timeout guard proving no subprocess starts with an invalid bound.

The actual source-extracted `writeLogical()`, `applyOutputs()` and `denyRemoteControl()` harness remains unchanged. The firmware stays deny-only.

## Tests

The new failure-injection checks run automatically at the beginning of the Poll workflow:
- `POLL_LAB_COMPILE_TIMEOUT_FAILURE_INJECTION_REJECTED`
- `POLL_LAB_HARNESS_TIMEOUT_FAILURE_INJECTION_REJECTED`
- `POLL_LAB_NONPOSITIVE_TIMEOUT_REJECTED`

Exact-head CI is pending until the PR update completes. No result from an earlier SHA is transferred.

## Safety and readiness

No production `.ino`, GPIO/relay actuation, coin admission, pending journal, controller API, financial state, signer, witness, migration, QA-owned source or COE destination changed. No flashing, device reset, live money, secret provisioning, migration, deployment, merge or release tag.

Host-lab behavior is SIMULATED pending CI. Physical coin/GPIO/relay/electrical acceptance, 150 power cuts, 30-device/24-hour soak, v1-to-v2 migration, durable accounting/replay, protected anti-rollback signer/witness and independent QA/release signoff remain NOT TESTED / NOT ACCEPTED. Production NO-GO.

**Next exact action:** review exact-head Poll/Mbed/Native/Full jobs, retain DRAFT status, and keep coin/relay admission denied.


## PHX-HARDWARE UTC16 — timeout diagnostic newline correction

**source/test SHA:** `e170fa32a4b7b62797568a5756b9a1a0ad723c43` · **PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)

A source review caught that the new timeout diagnostics contained escaped backslash-n text instead of line breaks. The helper now emits actual line-separated partial stdout/stderr and timeout context. The 30-second compiler bound, 5-second harness bound, and three deterministic timeout failure injections are unchanged.

Exact-head CI must be evaluated only at the final docs/ledger head after this correction. The candidate remains deny-only; no firmware actuation, controller API, pending journal, financial state, signer, witness or QA-owned source changed. Physical acceptance and all production release gates remain NOT TESTED / NOT ACCEPTED.
