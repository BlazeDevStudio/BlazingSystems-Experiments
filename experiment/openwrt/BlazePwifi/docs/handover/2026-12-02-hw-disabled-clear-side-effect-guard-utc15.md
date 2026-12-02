# PHX-HARDWARE UTC15 — disabled pending-clear side-effect guard regression

**Status:** source-contract correction committed; exact-head Poll/Native/Full pending. PR #400 remains OPEN / DRAFT / UNMERGED. Production NO-GO.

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

## Proven gap

The prior contract required `clearPending()` to return false while controller receipt disposition was disabled, and checked that the sequence commit/abandon functions remained after the guard. It did not reject a side-effect call inserted inside the guard before that false return.

## Test-first evidence

Poll [#46916318910](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46916318910), exact-source job `143585178041`, failed as intended:
`unsafe mutation was accepted: clear-helper-side-effect-before-deny-return`.

This is a source-contract false-negative. It is not evidence of an observed runtime financial mutation. PSA legs were still running at the last read.

## Correction

`controller_deny_source_contract.py` now requires the normalized disabled guard body to equal `returnfalse;`. It adds:
- `clear-helper-side-effect-before-deny-return`
- `clear-helper-deny-return-weakened`

The source contract now expects 13 rejected mutations per board, 26 total. The regex was checked and corrected to normalize whitespace rather than literal backslash characters.

No runtime firmware, transport, controller API, coin admission, relay, financial ledger, replay, signer, witness, migration or release behavior changed.

## Validation pending

The final source/test SHA is `95e7a5fb8232aed57809bbfc3879442ee8c58cd7`; canonical handover synchronization follows this source commit. Exact-head Poll/Native/Full results must be recorded after they finish. Full controller parity remains an independent blocker pending CORE's approved producer contract and QA review.

## Safety and next action

- Coin admission: DENIED
- Relay: DENIED
- Physical GPIO/electrical recovery: NOT TESTED
- 150 power cuts / 30-device 24-hour soak: NOT TESTED
- HARDWARE ACCEPTED: NO
- PRODUCTION READY: NO-GO

**NEXT EXACT ACTION:** verify exact-head Poll on the synchronized commit, then inspect Native (SIMULATED / LAB ONLY) and Full terminal result. Keep PR #400 DRAFT/unmerged and preserve the controller parity assertion.
