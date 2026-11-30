# PHX-HARDWARE UTC22 — ESP32 SHA-256 PSA4 docs-head Full progress

**PR:** [#254](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/254) OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hardware-core252-deny-consumer-20261030`  
**Docs HEAD:** `f7ca7214911842af0222726168a0c8e5eb214698`  
**Source/test SHA:** `20d28b5b039ff9ad6486e0bb6c120831c23f3d72`

## Exact current run

Full [#46525316031](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46525316031) is **IN PROGRESS**, not terminal.

- CI-0701: PASS.
- Mandatory handover freshness: PASS.
- Fail-closed handover regression: PASS.
- Full validation job `142224787623`: PASS; all 128 validation steps completed.
- Android build `142224787381`: PASS.
- Update bundle `142226485337`: PASS.
- 13/14 target/platform jobs: PASS.
- ESP32 job `142224787491`: failed **before compilation** while downloading `esp32:mkspiffs@0.2.3`; server returned HTTP 618.
- v0.4 x86 simulation and Android emulator remain in progress. ESP32 simulation skipped; release/signing/publication skipped.

The single-job retry for ESP32 was attempted and GitHub returned HTTP 403 because run #46525316031 is still running. Retry only after the parent run reaches terminal state.

## Source/test evidence

- Source/test commit `20d28b5b039ff9ad6486e0bb6c120831c23f3d72`: [Full #46524437815](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46524437815) had 14/14 target/platform jobs PASS, including ESP32 compile job `142221676123`.
- SHA256 focused #46525325513 job `142224681344`: PASS.
- ControllerAuth focused #46525325734 job `142224679969`: PASS.
- Native synthetic journal #46525325702 job `142224680358`: PASS.

## Governance and safety

PR #254 remains a child of deny-only #239. Master role matrix at `41a511e80f7e271f44e54e581d9bb63aad89c81d` does not select #254; existing comment #7054460979 records explicit stack selection as pending. No retarget/rebase/merge is authorized. SHA-256 compatibility only; no HMAC, response-authentication, shared CORE contract, coin, relay, GPIO, finance, witness or migration changes. Coin admission remains DENIED. Physical hardware NOT TESTED; PRODUCTION NO-GO.

**Next:** after Full run terminal, retry ESP32 job 142224787491 only, record terminal result, and await Master stack-selection decision.
