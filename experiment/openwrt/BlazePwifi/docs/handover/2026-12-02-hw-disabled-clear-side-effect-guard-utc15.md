# PHX-HARDWARE UTC15 — disabled pending-clear side-effect guard regression

**Disposition:** scoped Hardware Poll CI VERIFIED; Native SIMULATED / LAB ONLY; Full integration FAILED at controller parity; production NO-GO. PR #400 remains OPEN / DRAFT / UNMERGED.

## Identity

- Role: PHX-HARDWARE
- Work item: `PHX-HW-20261202T15Z-DISABLED-CLEAR-SIDE-EFFECT-GUARD-001`; no numeric Master assignment
- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- PR: [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400)
- Branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- Base: #398 @ `cbe8e2f91178982865333366b93dbff1088003fb`
- Test-first commit: `feb7e98728ece3b82f7de5179815b24b9635c920`
- Contract fix: `fd88199ad1372f07d64a9934d7982906ed99f6dc`
- Regex correction / final source-test SHA: `95e7a5fb8232aed57809bbfc3879442ee8c58cd7`
- Exact docs/tested HEAD: `a3d9c4c0cadbda2985585383f3c06bd08cc27dc8`

## Proven gap and correction

The previous deny-only contract required `clearPending()` to return false while receipt disposition was disabled, but accepted a sequence abandon side effect inserted inside that guard before the return. The corrected contract requires the normalized guard body to be exactly `returnfalse;`. It injects both side-effect-before-return and weakened-return mutations.

## Test-first and terminal CI

- Expected RED: Poll [#46916318910](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46916318910), exact-source `143585178041`, failed as intended because the old contract accepted the injected side effect; PSA 4.0.0 and 3.3.13 passed.
- Exact-head Poll: [#46917320922](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46917320922) at `a3d9c4c0cadbda2985585383f3c06bd08cc27dc8`: **PASS 3/3**. Exact-source `143588827345`; PSA 4.0.0 `143588827909`; PSA 3.3.13 `143588827931`.
- Exact-source log: both new guard mutations rejected on ESP8266 and ESP32; controller-deny mutations=26; capture mutations=122; blocked-poll models=5; drain-race model=1; host queue scenarios ESP8266=20 / ESP32=18; quarantine contract boards=2/mutations=9.
- Exact-head Native: [#46917320952](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46917320952), job `143588863233`, PASS — SIMULATED / LAB ONLY.
- Exact-head Full: [#46917320731](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46917320731), terminal FAILURE at Controller protocol parity, validation job `143589116197`, step 14. Handover freshness/HND-0700/CI-0701 passed; target matrix 14/14 passed. Update bundle, V04 simulations, signing, candidate and release publication skipped.

## Controller parity blocker

Main `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision`. Current main ESP8266 and ESP32 sketches each contain one occurrence; candidate sketches contain zero. No dummy revision, invented controller signature, member-signature substitution or weakened assertion was added. PHX-CORE owns the authenticated producer contract and golden vectors; PHX-QA owns independent semantic review; PHX-HARDWARE remains consumer-only until approval.

## Scope and readiness

Only `controller_deny_source_contract.py` and Hardware handovers changed in this task; no runtime `.ino/.h`, controller API, transport, coin admission, relay, finance, journal, replay, signer, witness, migration or release behavior changed.

- Coin admission: DENIED
- Relay: DENIED
- Poll: CI VERIFIED
- Native: SIMULATED / LAB ONLY
- Target matrix: CI VERIFIED 14/14
- Physical GPIO/electrical recovery: NOT TESTED
- LittleFS power-loss: NOT TESTED
- 150 power cuts / 30-device 24-hour soak: NOT TESTED
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay: NOT ACCEPTED
- HARDWARE ACCEPTED: NO
- PRODUCTION READY: NO-GO

**NEXT EXACT ACTION:** PHX-CORE publishes the fully bound authenticated register/poll contract and golden vectors; PHX-QA independently reviews parity; PHX-HARDWARE changes the consumer only after approval. Keep PR #400 DRAFT/unmerged.
