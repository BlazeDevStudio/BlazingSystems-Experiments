# PHX-HARDWARE UTC03 — positive ISR mutation guard and exact-head CI reconciliation

Observed: 2026-12-01T03:34:47Z

## Identity

- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- Branch: `phoenix/hw-poll-window-deferral-20261201-utc16`
- Source/test HEAD: `bd716955ea3b0a55948d65a611b13daa0a95cea2`
- Parent #388: `490c71e67c75a9c33b430759459d87689c7c244e`
- PR: [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389), OPEN / DRAFT / UNMERGED
- Task: `PHX-HARDWARE-20261201T03Z-POSITIVE-ISR-MUTATION-GUARD-001`

## Engineering change

Two Hardware-owned commits refine the host-side first-pulse source detector:

- [fd0fd2ed](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/fd0fd2ed4fd61e519494f3d291d4c72e5b9dd152) — ignore reset-only ISR state writes.
- [bd716955](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/bd716955ea3b0a55948d65a611b13daa0a95cea2) — require a positive ISR state mutation.

The detector no longer treats a zero/reset write as proof of coin capture. It requires a positive mutation of a top-level volatile scalar that the main loop reads. This is limited to the source-analysis lab. It does not install an ISR, alter either firmware sketch, or close the physical first-pulse gap. Indirect helper/atomic callbacks remain outside the detector's proven scope.

## Exact-head test evidence

### PR Poll — [#46562596550](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46562596550)

- Exact-source job `142353566322`: PASS.
- ESP32 PSA 3.3.13 job `142353566164`: PASS.
- ESP32 PSA 4.0.0 job `142353565934`: FAIL during external package fetch, `esp32:mkspiffs@0.2.3`, HTTP 618. A targeted retry of this job was accepted; result pending.

Exact-source output:

- Inert coin ISR decoys: 14/14 ignored across ESP8266 and ESP32.
- Valid coin interrupt marker formats: 6/6 recognized.
- Non-coin interrupt decoys: 6/6 ignored.
- Deny-only mutations: 8/8 rejected.
- Poll-window mutations: 14/14 rejected.
- Six-case idle-poll boundary model passed, explicitly `MODEL_ONLY=1` and `COIN_ADMISSION=DENIED`.

### Native — [#46562596398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46562596398)

- Synthetic-native job `142353566832`: PASS.

### Full — [#46562596705](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46562596705)

- CI-0701 job `142355691470`: PASS.
- Validation job `142355765252`: FAIL at step 3, mandatory handover freshness. The source commit was newer than the canonical handover; controller parity did not execute on this head.
- Android job `142355765219`: PASS.
- Firmware/platform targets: 14/14 PASS, including ESP8266, ESP32, Ruijie, x86_64 and Orange Pi variants.
- Update bundle, V04 simulations, signing, release and publication: SKIPPED after mandatory validation failed.

The Full result is not a controller-parity result. No failure/pass from a different SHA is transferred.

## Coordination and ownership

- CORE: authenticated/versioned `config_revision` producer contract and golden vectors.
- QA: independent controller parity assertions and review.
- MASTER: first-pulse architecture and canonical #239/#254 stack selection.
- HARDWARE: firmware consumers, scheduling and Hardware-owned test lab only.

The current Master `ROLE_ASSIGNMENTS.md` still pins #389 to an older `97ebad64` head, while live PR #389 is at `bd716955ea3b0a55948d65a611b13daa0a95cea2`. MASTER should refresh its coordination-only index. HARDWARE will not edit Master-owned paths.

Protected stack revalidation:

- #239: OPEN / DRAFT / Phase-A deny at `d83b715b116185107737fef721c2eece8feebf39`.
- #254: OPEN / DRAFT at `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94`; prior Full PASS is lab-only.
- #283: OPEN / DRAFT at `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`; prior ESP32 Full failure on missing `mbedtls/sha256.h` remains an audit lead, not fixed here.

## Release classification

- Source guard: CI VERIFIED.
- Idle first-pulse boundary: SIMULATED only.
- Physical GPIO/pulse, relay polarity and electrical recovery: NOT TESTED.
- 150 controlled power cuts: NOT TESTED.
- 30-device / 24-hour soak: NOT TESTED.
- Protected signer/witness: NOT ACCEPTED.
- v1-to-v2 migration and durable accounting/replay: NOT ACCEPTED.
- Independent QA/release signoff: NOT ACCEPTED.
- Coin/relay: DENIED.
- HARDWARE ACCEPTED: NO.
- PRODUCTION READY: NO.

No firmware runtime, controller API, NVS, financial code, signer, witness, migration, COE destination, production state, release tag, physical device or customer system was changed.

## Next exact action

Verify the targeted PSA 4.0.0 retry for `142353565934`, then inspect exact-head Full after this handover synchronization. If controller parity is reached and fails, request CORE's authenticated producer contract and QA's independent parity review; do not insert a placeholder field or weaken the assertion. Keep coin and relay admission denied.
