# PHX-HARDWARE UTC22 — ESP32 SHA-256 PSA4 compatibility Full terminal report

**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**PR:** [#254](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/254) OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hardware-core252-deny-consumer-20261030`  
**Base:** #239@`d83b715b116185107737fef721c2eece8feebf39`  
**Source/test SHA:** `20d28b5b039ff9ad6486e0bb6c120831c23f3d72`  
**Docs head before this record:** `4584b248af4ee1ec09f231eb2b15ab9df161fd4b`  
**Full-tested docs head:** `f7ca7214911842af0222726168a0c8e5eb214698`

## Implementation

- Added `Sha256Compat.h` as a small ESP32 sketch module.
- Mbed TLS 2/3 path uses `mbedtls_sha256_*_ret`; Mbed TLS 4 path uses PSA Crypto `psa_crypto_init()` and `psa_hash_compute(PSA_ALG_SHA_256,...)`.
- Existing `hexDigest()` delegates to the module; success bytes and lowercase hex are unchanged, failure returns an empty digest.
- Added native Mbed TLS vectors, PSA4 stub/failure injection (init, hash, output-length, invalid span) and a focused GitHub Actions workflow.
- The adapter is not HMAC, response authentication, or ControllerAuthV1Lab. The latter remains Mbed TLS 2/3-only pending its own reviewed PSA HMAC adapter.

## Exact CI evidence

- SHA256 focused [#46525325513](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46525325513), job `142224681344`: PASS.
- ControllerAuth focused [#46525325734](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46525325734), job `142224679969`: PASS.
- Native synthetic journal [#46525325702](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46525325702), job `142224680358`: PASS.
- Full [#46525316031](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46525316031), terminal SUCCESS:
  - CI-0701 `142224647357`: PASS.
  - Handover freshness and Full validation `142224787623`: PASS.
  - Android build `142228674675`: PASS.
  - Update bundle `142228596999`: PASS.
  - 13 firmware targets plus Android: 14/14 PASS.
  - Browser, ESP8266, ESP32, Orange Pi, Ruijie, x86 and Android emulator simulations: PASS.
  - Production import, signing handoff, candidate gate, release and prerelease publication: SKIPPED.
- ESP32 first install attempt `142224787491` failed before compile due HTTP 618. Single-job retry `142228592108` PASS; actual ESP32 core install and compile succeeded. Artifact ID `15429892273`; 1,007,957 bytes flash (76%), 50,552 bytes RAM (15%).

The Full run tested docs head `f7ca7214`; current branch docs head `4584b248` is a progress-only successor. Source/test SHA is unchanged.

## Governance and safety

Master role matrix `41a511e80f7e271f44e54e581d9bb63aad89c81d` does not select #254; prior comment #7054460979 records explicit stack selection pending. Do not retarget/rebase/merge until Master selects whether the SHA-only fix belongs in #254 or should move to #239. #239 remains Phase A deny-only; #283 remains parallel and untouched.

No HMAC/response-auth, shared API, finance, coin, relay, GPIO, witness, migration, physical flash, reset, real payment, release or deployment changed. **CI VERIFIED only. HARDWARE ACCEPTED NO. PRODUCTION READY NO.**

**Next:** Master stack selection and QA review; then continue with approved hardware acceptance gates.
