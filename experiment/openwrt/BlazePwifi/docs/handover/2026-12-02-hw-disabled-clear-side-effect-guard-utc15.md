# PHX-HARDWARE UTC15 — disabled pending-clear side-effect guard regression

**Disposition:** scoped Hardware Poll CI VERIFIED; Native and Full terminal evidence pending. PR #400 remains OPEN / DRAFT / UNMERGED. Production NO-GO.

## Identity

- Role: PHX-HARDWARE
- Work item: `PHX-HW-20261202T15Z-DISABLED-CLEAR-SIDE-EFFECT-GUARD-001`; no numeric Master assignment
- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- PR: [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400)
- Branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- Base: #398 @ `cbe8e2f91178982865333366b93dbff1088003fb`
- Test-first commit: `feb7e98728ece3b82f7de5179815b24b9635c920`
- Contract fix: `fd88199ad1372f07d64a9934d7982906ed99f6dc`
- Regex correction: `95e7a5fb8232aed57809bbfc3879442ee8c58cd7`

## Proven gap and correction

The old contract required `clearPending()` to return false while controller receipt disposition was disabled, but accepted a pending-sequence mutation inserted inside that guard before the return. The corrected contract requires the normalized disabled guard body to be exactly `returnfalse;`. It adds the side-effect-before-return and weakened-return failure injections.

## Test-first and exact-head evidence

- Expected RED: Poll [#46916318910](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46916318910), exact-source job `143585178041`, failed as intended with `unsafe mutation was accepted: clear-helper-side-effect-before-deny-return`. PSA 4.0.0 job `143585178773` and PSA 3.3.13 job `143585178870` passed.
- Exact-head Poll: [#46916729270](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46916729270), tested PR head `eb14965239f2c29c66586a5d0616da0ced01d335`: **3/3 PASS**. Exact-source `143586662059`; PSA 4.0.0 `143586662561`; PSA 3.3.13 `143586662739`.
- Exact-source log: both new mutations rejected on ESP8266 and ESP32; `CONTROLLER_DENY_MUTATIONS_REJECTED cases=26`; `CONTROLLER_DENY_SOURCE_PASS boards=2 receipt_disposition=DISABLED transport=register,poll-only pending_clear=GUARDED`.

## Scope and readiness

No runtime `.ino/.h`, controller API, transport, coin admission, relay, finance, journal, replay, signer, witness, migration or release behavior changed. This is deny-only source-contract hardening.

- Coin admission: DENIED
- Relay: DENIED
- Native synthetic: SIMULATED / LAB ONLY (terminal evidence pending)
- Full integration: pending; controller parity remains a separate blocker
- Physical GPIO/electrical recovery: NOT TESTED
- 150 power cuts / 30-device 24-hour soak: NOT TESTED
- HARDWARE ACCEPTED: NO
- PRODUCTION READY: NO-GO

**NEXT EXACT ACTION:** inspect Native and Full terminal runs on the next docs-synchronized PR head. Do not weaken controller parity or promote this lab evidence to hardware acceptance.
