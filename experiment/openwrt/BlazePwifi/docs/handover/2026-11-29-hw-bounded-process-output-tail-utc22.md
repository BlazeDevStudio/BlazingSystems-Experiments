# PHX-HARDWARE — bounded process-output capture (UTC22)

**Role:** PHX-HARDWARE
**Task ID:** null — MASTER has not assigned a task ID
**Repository:** BlazeDevStudio/BlazingSystems-Experiments
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED
**Branch:** phoenix/hw-active-v06-output-guard-offsets-20261129-utc21
**Parent:** #383@47dd4c91a68a5184b9ba0daccb391a34965cd4dd
**Source/test HEAD:** d270b820e49f5e2792dbc01a2b3862078e937974

## Defect

The shared helper firmware_lab_process.py previously used subprocess.run(capture_output=True). It truncated diagnostic strings after completion or timeout, but Python still buffered the entire stdout and stderr streams in memory. A noisy compiler or generated harness could therefore exhaust runner memory despite the nominal 4,000-character diagnostic limit.

## Change

- [Helper implementation](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/c8da42039ed53c1042ff9a17f6e70c0ddbc6282c): use subprocess.Popen with binary pipes and concurrent stdout/stderr drain threads; incremental UTF-8 decoding retains only the last 4,000 characters per stream.
- Keep the existing 30-second compile timeout and 5-second harness timeout.
- Preserve CompletedProcess-compatible return values for existing host labs.
- Keep deterministic popen_factory injection for compile/harness timeout paths.
- [Structural contract](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/d270b820e49f5e2792dbc01a2b3862078e937974) rejects subprocess.run, communicate and capture_output, and requires Popen plus concurrent readers.

## Test-first and verification

- [Test-first commit](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/3e6a04f80d7ffee3c0619e18b7a1ba1e1c5b4ab8) added a successful-process output-tail regression.
- [Full build run #46319516713](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46319516713) failed at the mandatory handover freshness gate before source tests. This is not a RED test result.
- Local behavioral reproduction using the implementation from helper commit c8da420 passed compile-timeout and harness-timeout injections, 256 KiB stdout and stderr tail cap, real timeout partial-tail cap, nonpositive-timeout rejection, and C++ compile/run smoke test.
- Exact-head GitHub Poll/Mbed result: PENDING. The Poll workflow is being configured to run on pushes to this isolated Hardware branch.

## Scope and safety

Host-lab process execution only. No production .ino, GPIO runtime, coin/relay admission, controller API, pending journal, finance, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed.

P0 #177 poll-before-first-sample remains unresolved. Keep coin/relay admission denied until CORE publishes the authenticated/versioned event/receipt contract and QA reviews it.

Physical coin/GPIO/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak: NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO.

**Next exact action:** obtain exact-head Poll/Mbed evidence, then inspect synchronized Full CI; preserve the draft stack and default-deny behavior.
