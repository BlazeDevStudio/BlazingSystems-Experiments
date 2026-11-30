# PHX-HARDWARE — bounded process-output capture (UTC22)

**Role:** PHX-HARDWARE  
**Task ID:** null — MASTER has not assigned a task ID  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-active-v06-output-guard-offsets-20261129-utc21  
**Parent:** #383@47dd4c91a68a5184b9ba0daccb391a34965cd4dd  
**Source/test HEAD:** 43a8b562a9a6f98c456e71afeaef6091f987dc4c

## Defect

The shared helper firmware_lab_process.py used subprocess.run(capture_output=True). Truncating the returned diagnostic string did not bound memory used while capturing noisy compiler/harness output.

## Change

- [Helper implementation c8da420](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/c8da42039ed53c1042ff9a17f6e70c0ddbc6282c): Popen, binary pipes, concurrent stdout/stderr drain threads, incremental UTF-8 decoding, final 4,000-character tail per stream.
- Existing compile/harness timeouts remain 30s/5s.
- Structural-contract commits: [d270b82](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/d270b820e49f5e2792dbc01a2b3862078e937974), [7c11d9](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/7c11d9b878792158e07210e9d1d098116d1335f3), [43a8b56](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/43a8b562a9a6f98c456e71afeaef6091f987dc4c). The final correction checks the injected Popen factory's default correctly and forbids unbounded run/communicate/capture_output.

## Verification

- Poll #46320017023 and #46320468847 both executed and passed the runtime timeout/output tests, 256 KiB stdout/stderr tail cap, real timeout partial tails, nonpositive timeout rejection, and existing two-board deny/poll tests.
- Both Poll runs then failed at the structural contract due to its own AST matching defects; these were corrected at 43a8b56. The next exact-head Poll/Mbed result is pending.
- Full build run #46319516713 failed at HND-0700 before source tests; no CI RED is claimed.
- Local behavioral reproduction using the implementation from c8da420 passed timeout/output tests and C++ compile/run smoke.

## Scope and safety

Host-lab process execution only. No production .ino, GPIO runtime, coin/relay admission, controller API, pending journal, finance, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed.

P0 #177 poll-before-first-sample remains unresolved. Keep coin/relay admission denied until CORE publishes the authenticated/versioned event/receipt contract and QA reviews it.

Physical coin/GPIO/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak: NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO.

**Next exact action:** verify corrected exact-head Poll/Mbed, then synchronized Full; preserve the draft stack and default-deny behavior.
