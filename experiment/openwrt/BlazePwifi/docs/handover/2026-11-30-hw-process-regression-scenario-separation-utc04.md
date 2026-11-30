# PHX-HARDWARE UTC04 — Process-runner regression scenario separation

**Updated:** 2026-11-30T04:54:52.387Z  
**Role:** PHX-HARDWARE  
**Task ID:** null — MASTER has not assigned a task ID  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261129-utc21`  
**Parent:** #383@`47dd4c91a68a5184b9ba0daccb391a34965cd4dd`  
**Source/test HEAD:** `f543b3c980b3852d09a3cf0ad3d80258dd874860`

## Why this cleanup was selected

`firmware_lab_process_regressions.py` was 301 lines with all process-boundary failure injections inside one 275-line function. The shared subprocess runner had already been extracted into its own module, but the regression suite still mixed independent timeout, output, descendant, permission and platform cases in one large body. This made failures harder to isolate and future maintenance harder for humans.

## Changes

- Moved the injected timeout process and Popen fakes to module scope as `_InjectedTimeoutProcess` and `_InjectedTimeoutPopen`.
- Added shared `PROCESS_FIXTURE_PAYLOAD_SIZE = 256 * 1024` for the successful-output and timeout-tail fixtures.
- Split the suite into eight named scenario helpers: `_verify_injected_phase_timeouts`, `_verify_bounded_output_tail`, `_verify_real_timeout_partial_tail`, `_verify_descendant_held_pipe_timeout`, `_verify_descendant_closed_pipe_containment`, `_verify_process_group_permission_fail_closed`, `_verify_non_posix_rejection`, and `_verify_nonpositive_timeout_rejection`.
- Kept `verify_subprocess_timeout_regressions()` as the stable public entry point; it calls every scenario exactly once.
- Extended `.github/scripts/phx-hw-output-enable-module-contract.py` to require all eight helpers and verify the orchestrator invokes each exactly once.

No firmware behavior, controller contract, GPIO mapping, coin/relay admission, pending journal or financial code was changed.

## Test-first and correction history

- **RED:** commit [`abd4f07d`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/abd4f07d5095bfa3e654c864c49715b4ad349085). Push Poll [#46355445885](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46355445885), exact-source job `141638341392`, failed as expected with all eight scenario helpers missing. PR Poll [#46355450294](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46355450294), job `141638355375`, reproduced the expected failure.
- First refactor commit [`2b775d6b`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/2b775d6b5a803eabe5ebeb7dc7fbf905e66845f5) failed exact-source job `141638838888` because `payload_size` had been local to the bounded-output helper but was also used by the real-timeout helper.
- **Correction:** commit [`f543b3c9`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/f543b3c980b3852d09a3cf0ad3d80258dd874860) moved the common 256-KiB size to `PROCESS_FIXTURE_PAYLOAD_SIZE`.

## Exact-SHA CI evidence

| Workflow | Exact-source | ESP32 PSA 3.3.13 | ESP32 PSA 4.0.0 | Result |
|---|---:|---:|---:|---|
| [Push Poll #46355716499](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46355716499) | `141639216845` PASS | `141639217213` PASS | `141639217082` PASS | **3/3 PASS** |
| [PR Poll #46355721541](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46355721541) | `141639233879` PASS | `141639233893` PASS | `141639233619` PASS | **3/3 PASS** |

The exact-source log contains the eight process-regression markers, both-board comment-decoy offset rejection, preprocessor deny mutations, pending-send guard mutations, GPIO polarity checks and `OUTPUT_PROCESS_BOUNDARY_PASS`.

Source-head Full [#46355716627](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46355716627) failed the mandatory handover-freshness gate because this documentation update had not yet been committed. It is not used as integration acceptance; the synchronized docs-head Full is triggered by this commit.

## Previous UTC04 source-offset correction

The same PR also contains the earlier source-offset fix: RED [#46352188798](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46352188798), exact-source job `141628011779`, reproduced a comment containing a byte-for-byte `loop()` copy that shadowed the real function offset. Commit [`464eefec`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/464eefec0a24b975c6a79c1bffa69fd6749d5647) now finds the extracted function inside the masked source. Push and PR docs-head Polls [#46352525259](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46352525259) and [#46352531564](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46352531564) both passed 3/3.

## Coordination and blockers

- Master PR [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) is OPEN / DRAFT / UNMERGED at `e7d993e451976ba79dbad0451b72753373452727`. Its current `ROLE_ASSIGNMENTS.md` still pins Hardware #384 at the older `2f727246...` and does not register #385.
- Hardware timing PR #385 is OPEN / DRAFT / UNMERGED at `30b4684c003b2329539af6731a0bc9a3154f7a0b`, based on stale #384@`f47d95e...`. Older duplicate timing PR #299 is also OPEN / DRAFT / UNMERGED at `7e57ffdb...`. MASTER must select the canonical stack and refresh exact pins; this run did not edit either PR.
- Protected Hardware PRs remain OPEN / DRAFT / UNMERGED and untouched: #239@`d83b715b116185107737fef721c2eece8feebf39`, #254@`84c442a46ee2ee48dcbe68b71ff0f54edbc09ba9`, #283@`4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`.
- Cleanup-first #266 remains 0/7 accepted. This narrow host-lab cleanup does not mark the broader cleanup track complete.
- CORE/QA controller parity remains blocked on the authenticated `config_revision` producer/consumer contract. Hardware did not add a placeholder field or weaken QA assertions.
- The private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not found in Library search, and no Google Drive connector action is exposed in this runtime. Older snapshots were not substituted.

## Safety and acceptance state

- Host-lab structural/process regression: **CI VERIFIED**.
- Physical coin pulse capture, GPIO/relay electrical behavior and pulse recovery: **NOT TESTED**.
- 150 controlled power cuts and 30-device/24-hour soak: **NOT TESTED**.
- Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**.
- No production `.ino`, API, finance, signer, witness, migration, QA source or CoinOperatedEcosystem destination changed. No physical flash, device reset, real money, production migration, merge, release tag or deployment occurred.

**Next exact action:** MASTER refreshes #384's role/matrix pin and selects the canonical #299/#385 timing stack; CORE publishes the authenticated controller revision contract; QA reconciles its independent assertion. HARDWARE keeps coin and relay admission denied pending those gates.
