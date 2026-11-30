# PHX-HARDWARE — process-tree and inherited-pipe timeout containment (UTC23)

**Role:** PHX-HARDWARE  
**Task ID:** null — MASTER has not assigned a task ID for PR #384  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261129-utc21`  
**Parent:** PR #383 at `47dd4c91a68a5184b9ba0daccb391a34965cd4dd`  
**Tested source/test SHA:** `6d83c7a69be4f08e53d47d2409094dcd51cac6e5`

## Defect reproduced

The shared `firmware_lab_process.py` helper bounded `process.wait()`, but then joined stdout/stderr reader threads without a timeout. A process could fork a descendant that inherited either pipe, print a final line, and exit successfully. The parent returned code 0 while the descendant kept the pipe open, so the helper waited beyond its advertised hard timeout and falsely returned success.

## Test-first evidence

- RED test-only commit: [`3143e618`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/3143e6186d6eb9ecb912c61af245d9ed28868480).
- Poll [#46322069485](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46322069485), exact-source job `141532227009`: expected FAIL. Log reached `AssertionError: process returned success while a descendant still held stdout/stderr open`. Existing compile timeout, harness timeout, bounded-output and real-timeout partial-tail tests passed before this new assertion.
- The fixture is POSIX-only and uses a forked child holding inherited pipes; the Ubuntu runner reproduces the defect without touching firmware or devices.

## Fix

[Fix commit `6d83c7a`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/6d83c7a69be4f08e53d47d2409094dcd51cac6e5):

- POSIX Popen launches the host process in a new session/process group.
- The same monotonic deadline covers parent completion and both output-reader joins.
- If the process or pipe drain exceeds the deadline, terminate the isolated process group with `os.killpg(..., SIGKILL)`, then use bounded wait/join cleanup.
- Non-POSIX and injected test doubles retain a direct-child kill fallback.
- The structural AST guard now requires session isolation, process-group termination, monotonic deadline accounting and bounded reader joins.
- The existing 30-second compile timeout, 5-second harness timeout, 4,000-character per-stream tail and no-`subprocess.run/communicate/capture_output` rule remain.

## Exact-head verification

Poll [#46322280676](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46322280676) at source/test SHA `6d83c7a69be4f08e53d47d2409094dcd51cac6e5`:
- Exact-source job `141532914924`: PASS.
- ESP32 PSA compatibility 3.3.13 job `141532915156`: PASS.
- ESP32 PSA compatibility 4.0.0 job `141532915175`: PASS.
- Logs include `FIRMWARE_LAB_DESCENDANT_PIPE_TIMEOUT_FAILURE_INJECTION_REJECTED`, `OUTPUT_PROCESS_BOUNDARY_PASS ... process-tree-timeout`, existing timeout/output-tail regressions, both-board poll/deny checks, lexical extractor regression, 4/4 output-sequence checks and PSA failure-injection checks.
- PR Poll [#46322287099](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46322287099): completed SUCCESS at the same exact SHA.
- Synchronized Full [#46322763936](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46322763936) at docs head `3a788419d5c4c73841f3e0444f4920122d4c319e`: CI-0701 job `141534503086` PASS and the handover freshness gate passed. Validation job `141534575550` FAILED at QA-owned `tests/controllers.sh:21`, which requires `config_revision`; candidate ESP8266/ESP32 sketch blobs `a5751ab8c870027101af2626bfce539f5c5d99b2` / `97bc0678e0a67dc00ecc53589cef4c42eeec7f6a` contain zero occurrences, while current main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` / `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` contain one each. The Full target matrix completed 14/14 PASS: ESP8266, ESP32, Android, Orange Pi PC/One/Zero3, optional Orange Pi PC Plus/One Plus/PC2/Zero/Zero2/Zero2W, x86_64 and Ruijie. Update bundle, simulations, signing and release jobs were skipped. This is the existing controller producer/consumer parity blocker, not a process-helper regression; do not add a dummy field or weaken the assertion.

## Ownership, scope and release status

Only the Hardware-owned host process helper, its structural test, handovers and workflow path filter changed. No production ESP8266/ESP32 sketch, GPIO runtime, coin/relay admission, controller/shared API, pending journal, financial state, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination changed. The existing active-v0.6 coin/relay path remains deny-only.

PR #384 is not registered in the latest Master-owned role/matrix files at PR #288 HEAD `d90686fd2aaee977d3aa65f4622e5905b0d94ddf`; no task ID is invented and no Master-owned file is edited. A pin/registration refresh is requested separately.

Repository rename verified: canonical owner is `BlazeDevStudio`; the old `BlazingSystems` owner path redirects. Root README still contains legacy owner links and remains a Repo-Admin task.

Private Google Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not available through the connected tool surface. Older Library snapshots were not substituted.

**Status:** process-tree timeout regression and fix CI VERIFIED; output/relay sequence remains SIMULATED; physical GPIO/coin/electrical acceptance NOT TESTED; 150 power cuts and 30-device/24-hour soak NOT TESTED; protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff NOT ACCEPTED. **HARDWARE ACCEPTED: NO. PRODUCTION READY: NO.**

No physical flashing, device reset, live money, production migration, signer provisioning, release tagging, merge or deployment occurred.

**Next exact action:** CORE to publish the authenticated controller response/configuration contract; QA to reconcile the source-exact parity assertion; Master to register #384 and refresh pins. Hardware will re-audit only after the contract is approved.

## Follow-up — residual process-group members after output-pipe closure

The previous fix correctly rejected descendants that kept inherited stdout/stderr pipes open. A second failure injection found a different escape: a descendant could redirect both output descriptors to /dev/null, close the inherited pipes, and continue running after its parent exited. The reader threads then completed and run_with_timeout() returned success.

- Test-only RED commit [3c0fe9a](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/3c0fe9a06ed8380deab6e4bda8011b0645a6918c); Poll [#46325476044](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46325476044), exact-source job 141543133240: expected failure, "process returned success while a descendant survived after closing inherited pipes".
- Fix commit [5a469e5](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/5a469e50121ef820eee0fbafced60109a9195468) probes the isolated POSIX process group after parent exit and pipe drain, kills residual members, and fails closed. The structural AST contract requires the probe and its call from run_with_timeout().
- Exact-head Poll [#46325559072](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46325559072): exact-source job 141543398487, Mbed 3.3.13 job 141543398432, Mbed 4.0.0 job 141543398282 all PASS. Logs include the closed-pipe descendant failure injection, prior inherited-pipe timeout injection, bounded output-tail regression, compile/harness timeouts, poll-deny checks and PSA failure injections.
- Full pre-sync run [#46325559075](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46325559075) validate job 141543545842 failed at HND-0700 because the handover was behind source SHA 5a469e5. Target jobs were still running at readback; no terminal Full result is claimed. A synchronized docs-head Full rerun is triggered by this update.

This remains POSIX host-lab containment only. No production sketch/runtime, GPIO, coin/relay admission, shared controller API, finance, signer, witness, migration, QA-owned source or COE destination changed. P0 #177 remains unresolved; keep coin and relay denied. Physical acceptance, power cuts, soak, signer/witness, migration, durable accounting/replay and independent QA/release acceptance remain NOT TESTED / NOT ACCEPTED.

## Terminal docs-head Full result — 2026-11-29 UTC23 activation

Full [#46326003510](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46326003510) at docs HEAD f159b3fc7fbe766472bf5353a217996b713bf862 completed with overall FAILURE:
- CI-0701 docs-only sync job 141544823114 PASS; HND-0700 PASS.
- QA-owned validate job 141544864090 FAIL at tests/controllers.sh:21, requiring config_revision.
- 14/14 target/platform jobs PASS, including ESP8266, ESP32, Android and all 11 firmware targets.
- Update bundle, browser/Orange Pi/Ruijie/x86/ESP/Android simulations, candidate gate, signer handoff and publication stages SKIPPED.

The controller parity defect remains outside the Hardware-owned host-lab change: candidate ESP8266/ESP32 sketches contain zero config_revision occurrences while current main contains one each. CORE owns the producer contract; QA owns the assertion. No decoy field or weakened assertion was added.

