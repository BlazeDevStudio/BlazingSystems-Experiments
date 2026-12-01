# PHX-HARDWARE UTC14 — ESP32 PSA SHA-256 compatibility

**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-177-PENDING-COIN-DISPATCH-DENY-20261129T13Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Issue:** [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)  
**Draft PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
**Branch:** `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`  
**Base:** `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`  
**Firmware source commit:** `3e19848071ce10874f18c25ace1106aac3e33e1c`  
**Current source/test HEAD:** `5c2790ddbe7f612778c5306b602f77a11942078d`

## Defect

Exact Full run [46270550203](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46270550203), ESP32 job `141370397037`, failed under Arduino ESP32 core 4.0.0 with:

`fatal error: mbedtls/sha256.h: No such file or directory`

The sketch called the removed legacy Mbed TLS SHA context API directly.

## Implementation

- Replaced the ESP32 include with the public `psa/crypto.h` API.
- Reimplemented `hexDigest()` with `psa_crypto_init()` and `psa_hash_compute(PSA_ALG_SHA_256,...)`.
- Enforced `PSA_SUCCESS` and exactly 32 output bytes; crypto failure returns an empty digest.
- `signedBody()` and `post()` fail closed and do not transmit when the digest is empty.
- Added `esp32_psa_sha256_contract_lab.py`: known SHA-256 vectors, a fixed-provider C++ harness, and five failure-injection mutations for init, operation status, output length, signed body and POST.
- Added an exact-checkout ESP32 build matrix for core 3.3.13 and 4.0.0 to the Hardware Poll workflow, including deterministic output checksums.

## CI evidence

- [ESP32 PSA matrix run 46272129371](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272129371): core 3.3.13 job `141375168272` PASS; core 4.0.0 job `141375168714` PASS. This run used head `7483768ee89c77e6062bfc85c2c2d29d92d87b0e`; firmware source blob unchanged from `3e19848`.
- Host contract on `3e19848` initially missed a negative status assertion; fixed at `bd7174a`.
- Host contract on `7483768` then caught the test stub's explicit constructor mismatch; fixed at `5c2790d`. Exact-head rerun is pending.
- Full [46272228715](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272228715) at `5c2790d` failed HND-0700 because canonical handovers had not yet recorded the new source/test SHA. This file and the canonical docs are now being synchronized; a new Full run is required.

## Boundaries

This is a firmware crypto-API compatibility fix, not a new authentication design. No controller API, credit/ledger authority, pending-journal semantics, signer, witness, migration, QA-owned source, COE destination or Master-owned coordination files changed. `config_revision`/response parity remains unresolved; no lexical decoys or weakened tests were added.

No secrets, live money, physical flashing, device resets, production migration, signing, deployment, merge or release tagging. Host tests are SIMULATED; target builds are CI VERIFIED. Physical acceptance remains NOT TESTED.

## Next exact action

Verify the exact-head Poll/PSA matrix and Full run after handover synchronization, then request CORE/QA review of the remaining controller contract. Keep coin/relay admission denied.
