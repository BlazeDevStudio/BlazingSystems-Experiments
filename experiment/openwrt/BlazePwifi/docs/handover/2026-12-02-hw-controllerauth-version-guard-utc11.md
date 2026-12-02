# PHX-HARDWARE UTC11 — ControllerAuthV1Lab Mbed TLS version-boundary regression

- **Task:** PHX-HW-20261202T11Z-CONTROLLERAUTH-VERSION-GUARD-001.
- **Role:** PHX-HARDWARE. **PR:** [#254](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/254), OPEN / DRAFT / UNMERGED.
- **Branch:** `phoenix/hardware-core252-deny-consumer-20261030`; base #239 at `d83b715b116185107737fef721c2eece8feebf39`.
- **Starting head:** `1df6a0e169a98a879e3783297255722fb2f4b8b5`; this handover is co-committed with the allowlist test refinement so the canonical freshness gate sees both together.
- **Actual test change:** `tests/v060_controller_auth_version_guard.sh` now checks both supported majors (Mbed TLS 2.x and 3.x) preprocess successfully and unsupported/unversioned majors (unset, 1.x, 4.x) are rejected by the exact explicit diagnostic in `ControllerAuthV1Lab.h`. The focused workflow watches the script and executes it.
- **Why:** `Sha256Compat.h` supports SHA-256 on Mbed TLS 4 via PSA Crypto; that does not make `ControllerAuthV1Lab.h` HMAC support Mbed TLS 4. The guard must remain explicit and testable to prevent accidental API/crypto capability conflation.
- **No runtime firmware, HMAC adapter, controller schema, CORE producer, GPIO, relay, coin, finance, witness, migration, signer or deployment behavior changed.** The lab remains non-actuating and Mbed TLS 2/3 only; coin admission and relay remain DENIED.
- **Prior exact-head focused evidence:** run [#46874896091](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896091), job `143438393708`, PASS. The native header test passed 5/5; the initial version guard rejected unversioned, 1.x and 4.x (3/3). SHA compatibility [#46874896175](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896175), job `143438395101`, PASS with Mbed TLS 2/3 vector and PSA4 init/hash/length failure-injection checks.
- **Initial Full:** [#46874896215](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896215) validation failed at Mandatory handover freshness because the new test/workflow change had not yet been recorded in canonical handovers. This was the intended fail-closed behavior of the existing gate, not a controller/firmware test failure. The current commit updates all canonical records; a fresh exact-head Full is required.
- **Native synthetic journal:** [#46874896208](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46874896208) was still in progress at the time of this entry; do not infer its terminal result.
- **Status:** focused initial version guard CI VERIFIED (3 negative cases); updated allowlist 5-case run pending. Full target integration NOT VERIFIED on the updated head. Hardware acceptance NOT TESTED; production NO-GO.



## UTC11 follow-up — exact push-triggered focused verification

The focused workflow now runs on pushes to phoenix/hardware-core252-deny-consumer-* as well as pull requests. The GitHub branch update emitted a push run but did not produce a PR-synchronize run for the first guard commit, so the push trigger ensures the five-case allowlist/rejection test is executed at the exact branch HEAD. This changes CI triggering only; no firmware/runtime/API behavior changes.

At this record, Full run #46875566540 on 31dcb4e2ff3cc913ce2614535bbe551514f0ae06 had passed mandatory handover freshness and Controller protocol parity; 13/14 target jobs were complete and Android remained in progress. Terminal Full status is not inferred here.
