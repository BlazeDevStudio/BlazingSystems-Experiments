# PHX-HARDWARE — process-group permission-denied fail-closed regression

**Updated:** 2026-11-30T00:22Z  
**Role:** PHX-HARDWARE  
**Task ID:** null — MASTER has not assigned a task ID  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) — OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-active-v06-output-guard-offsets-20261129-utc21  
**PR base:** #383 @ `47dd4c91a68a5184b9ba0daccb391a34965cd4dd`  
**Source/test SHA:** `01e89e332cb32775a23829c77f4f7abe7d0fad95`

## Actual source change

Updated only the Hardware-owned shared host-lab helper:

`experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/firmware_lab_process.py`

- Added a POSIX failure-injection regression for the existing `PermissionError` branch in `_process_group_has_members()`.
- The test patches `os.killpg` to raise `PermissionError`; because process-group emptiness cannot be proven, an otherwise successful child must still be rejected.
- The test asserts the process-group probe and cleanup paths are both attempted (exactly two calls).
- Added a short code comment clarifying why an uninspectable process group is treated as non-empty.

This is **host-lab regression coverage and source clarity**, not a new firmware behavior fix. No production `.ino`, controller schema, GPIO, coin/relay actuation, pending journal, finance, signer, witness, migration or CoinOperatedEcosystem file changed.

## Exact-head Poll evidence

[Poll #46328173706](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46328173706) completed SUCCESS on exact source/test SHA `01e89e332cb32775a23829c77f4f7abe7d0fad95`:

| Job | Exact job ID | Result |
|---|---:|---|
| Exact source | `141551662315` | PASS |
| ESP32 PSA compatibility 3.3.13 | `141551662543` | PASS |
| ESP32 PSA compatibility 4.0.0 | `141551662597` | PASS |

Exact-source log includes:
- `FIRMWARE_LAB_PROCESS_GROUP_PERMISSION_FAILURE_INJECTION_REJECTED`
- compile/harness timeout failure injections
- bounded output-tail and real timeout partial-tail checks
- inherited-pipe and closed-pipe descendant failure injections
- handover and GPIO writer synchronization
- both-board deny checks
- output sequence and PSA SHA-256 failure injections

## Exact-head Full evidence

[Full #46328173715](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46328173715) completed with overall **FAILURE** on the same SHA `01e89e332cb32775a23829c77f4f7abe7d0fad95`.

- CI-0701 job `141551662537`: PASS.
- Mandatory handover freshness gate: PASS.
- HND-0700 path-selection guard: PASS.
- Validate job `141551720681`: FAIL at **Controller protocol parity** (step 14).
- **14/14 target/platform jobs PASS**, including ESP8266, ESP32, Android and 11 firmware targets.
- Update bundle, v0.4 simulations, Android emulator, signing handoff, candidate gate and release/publication stages: SKIPPED after validation failure.

### Exact controller mismatch

QA-owned `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision` at line 21.

| Source | Blob | Occurrences |
|---|---|---:|
| Candidate ESP8266 | `a5751ab8c870027101af2626bfce539f5c5d99b2` | 0 |
| Candidate ESP32 | `97bc0678e0a67dc00ecc53589cef4c42eeec7f6a` | 0 |
| Current main ESP8266 | `bfb94920eb0a189ca01d52e5443954fa133f5423` | 1 |
| Current main ESP32 | `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` | 1 |

The candidate is deliberately deny-only and discards unauthenticated configuration. Do not insert a decoy field or weaken QA's assertion. CORE owns the authenticated producer contract; QA owns semantic parity. Hardware did not alter either role's files.

## P0 hardware and protected-stack revalidation

- Active v0.6 baseline still polls synchronously before the first coin sample: ESP8266 lines 354→357; ESP32 lines 314→318.
- The #382/#384 candidate applies local deny before and after the blocking poll, but this is not proof of physical coin-acceptor polarity or pulse capture. Coin/relay admission remains denied.
- #239 remains OPEN/DRAFT at `d83b715b116185107737fef721c2eece8feebf39` (Phase A deny).
- #254 remains OPEN/DRAFT at `84c442a46ee2ee48dcbe68b71ff0f54edbc09ba9` (ControllerAuthV1Lab).
- #283 remains OPEN/DRAFT at `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`. The historical unconditional-clear-after-failed-append pattern is absent in its current source, but `quarantinePending()` is definition-only with no active callsite; current main register/poll still has no approved `response_sig`. These are audit/contract blockers, not accepted lifecycle behavior.

## Coordination and release status

- Master PR #288 remains OPEN/DRAFT at `62458e068a5c5a2188ceb23d213d3a3374fdc595`; its role/matrix pins for #384 remain stale and require MASTER-owned refresh.
- Cleanup-first #266 remains OPEN, 0/7 roles accepted.
- #177, #34, #31, #32 and #43 remain open P0 gates.
- CoinOperatedEcosystem main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; frozen PR #26 remains `b382d233ff06c8791b1028bed3c617cc7b670d12`. No COE source promotion occurred.
- Canonical repository is `BlazeDevStudio/BlazingSystems-Experiments`; old `BlazingSystems/BlazingSystems-Experiments` resolves to the renamed owner.
- Main branch metadata reports `protected=false`; rulesets endpoint returns 0; branch-protection endpoint returns 403. Effective branch protection is NOT VERIFIED.
- Private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` is not exposed through the available Google Drive connector surface; exact-name Library search did not return v11. No older snapshot was substituted.

## Production classification

- Process-group permission-denied regression: **CI VERIFIED** (host-lab only).
- Candidate poll/deny and output sequencing: **SIMULATED**.
- Physical coin/GPIO/relay/electrical acceptance: **NOT TESTED**.
- 150 controlled power cuts: **NOT TESTED**.
- 30-device / 24-hour soak: **NOT TESTED**.
- Protected anti-rollback signer/witness: **NOT ACCEPTED**.
- v1-to-v2 migration and durable accounting/replay: **NOT ACCEPTED**.
- Independent QA/release signoff: **NOT ACCEPTED**.

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.**

## Next exact action

PHX-MASTER refreshes the #384 ROLE_ASSIGNMENTS / INTEGRATION_MATRIX pins to source/test SHA `01e89e332cb32775a23829c77f4f7abe7d0fad95` and the current docs head. CORE and QA retain ownership of the authenticated controller contract and parity assertion. Hardware remains deny-only until those reviewed interfaces are available.
