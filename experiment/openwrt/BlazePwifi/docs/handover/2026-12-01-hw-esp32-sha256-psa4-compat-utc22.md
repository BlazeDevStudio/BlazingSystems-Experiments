# PHX-HARDWARE UTC22 — ESP32 sketch SHA-256 Mbed TLS 4 compatibility proposal

**Work item:** `PHX-HW-20261201T22Z-ESP32-SHA256-PSA4-COMPAT`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#254](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/254) — OPEN / DRAFT / UNMERGED, stacked on [#239](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/239)  
**Branch:** `phoenix/hardware-core252-deny-consumer-20261030`  
**Preflight commit:** `f555ad16347846bdb81d7fd081a7ebd423968497`  
**Source/test commit:** `20d28b5b039ff9ad6486e0bb6c120831c23f3d72`  
**Base:** `d83b715b116185107737fef721c2eece8feebf39` (#239 Phase A branch)  
**Observed:** 2026-11-30T22:14Z

## Proven defect and RED baseline

The prior exact-head Full [#44683629491](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/44683629491) at `84c442a46ee2ee48dcbe68b71ff0f54edbc09ba9` failed ESP32 compilation at `BlazePwifiVendo32.ino:6`: Arduino ESP32 core 4.0.0 no longer provides `mbedtls/sha256.h`. Its validation job also failed the handover gate because `CHANGE_LEDGER.md` had no `## 2026-` dated heading.

## Bounded implementation

- Added `esp32/BlazePwifiVendo32/Sha256Compat.h` to isolate the existing SHA-256-to-lowercase-hex operation.
- Mbed TLS 2.x/3.x uses `mbedtls_sha256_*_ret`; Mbed TLS 4 uses `psa_crypto_init()` and `psa_hash_compute(PSA_ALG_SHA_256,...)`.
- The sketch's existing `hexDigest()` delegates to the adapter and returns an empty string on failure. Digest bytes/format are unchanged on success.
- Added native known-vector tests and a PSA-4 test double that injects init failure, hash failure and incorrect output length.
- This is **not** an HMAC adapter and does not change `ControllerAuthV1Lab.h`'s explicit Mbed TLS 4 rejection. It does not define CORE's producer contract or add `config_revision`.

No coin/relay/GPIO, pending journal, request schema, controller response, financial, witness, migration or release behavior was changed. `kCoinAdmissionEnabled=false`; ControllerAuthV1Lab admission helpers remain false.

## Exact-source evidence

- Focused SHA256 compatibility [#46524452596](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46524452596), job `142221618411`: **PASS**. Actual host Mbed TLS 2/3 SHA-256 vectors and invalid-span denial passed under ASan/UBSan; PSA-4 init/hash/output-length failure injections and known vector passed; deny-only boundary checks passed.
- Native Synthetic Journal [#46524452533](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46524452533), job `142221618761`: **PASS**.
- Existing ControllerAuth focused [#46524452298](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46524452298), job `142221618260`: **PASS**.
- Full Build push [#46524437815](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46524437815), exact source SHA `20d28b5`: terminal **FAIL** at validation job `142221675824`, mandatory handover freshness (`CHANGE_LEDGER has no dated entries`). All 14/14 target/platform jobs passed, including ESP32 job `142221676123`, ESP8266 and Android. Update/simulation/signing/release stages were skipped after validation failed.
- Duplicate PR-triggered Full [#46524452668](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46524452668) also failed the same handover gate; ESP32/ESP8266 install jobs hit environment/download failures. The push run is the source-build evidence; no compile failure was observed there.

This checkpoint adds the required dated ledger entry and canonical handover synchronization. A new Full run at the resulting documentation head is still required; no Full PASS is claimed yet.

## Governance blocker

Master's latest Hardware matrix lists #386/#388/#389 as active and does not select #254. The existing #254 conversation records it as a separate DRAFT pending explicit stack selection. This compatibility proposal is therefore **BLOCKED_PENDING_MASTER_STACK_SELECTION**: do not retarget, rebase, merge or promote it until Master explicitly selects the stack. QA review of the focused tests is requested. #239 remains deny-only; #283 remains untouched.

## Status and next action

- SHA256 adapter / focused tests: **CI VERIFIED**.
- Target builds on source SHA `20d28b5`: **14/14 CI VERIFIED**.
- Full integration: **FAIL** (handover gate on the source-only commit; final docs-head Full pending).
- Hardware acceptance: **NOT TESTED**.
- Production readiness: **NO-GO**.

**Next exact action:** Master explicitly selects whether this SHA-only compatibility fix belongs in the #254 child stack or should be moved to #239. After that decision, rerun Full at the final docs head and obtain QA review. No merge, flash, reset, signer operation, real payment or deployment.

