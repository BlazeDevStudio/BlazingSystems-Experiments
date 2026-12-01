# PHX-HARDWARE UTC00 — idle-poll pulse boundary matrix (terminal exact-head report)

**Observed terminal Full:** 2026-12-01T00:52:26Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**Master task:** `PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001`

## Pins

- PR [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389): OPEN / DRAFT / UNMERGED.
- Branch: `phoenix/hw-poll-window-deferral-20261201-utc16`
- Tested docs HEAD: `8e31330ae6b2d269e168adc7e63a6b4016bf3d53`
- Test-only source commit: `f7c19c677bbbae9ae8a332deb72e86f5a06cffa1`
- Parent documentation HEAD: `136516ee349b43a471c1c1471ac3b4b8aba4936d`
- Base #388: `490c71e67c75a9c33b430759459d87689c7c244e`
- Poll-window runtime guard: `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`
- New lab blob: `537d19ee8a257eeae384682c768e2a4accf12276`

## One scoped engineering change

Extended `poll_window_deferral_lab.py` with a separate six-case idle-poll pulse boundary matrix. It models a 40 ms pulse against a 2 ms loop and 3.5 s synchronous poll:

| Pulse start (ms) | Modeled loop samples during/after the blocking poll |
|---:|---:|
| 1499 | 1 |
| 1502 | 0 |
| 2000 | 0 |
| 4500 | 0 |
| 5000 | 19 |
| 5002 | 20 |

Each case also checks a nonblocking reference captures 20/20 modeled samples. This makes the partial-sampling boundary explicit rather than reporting only the existing 2000 ms example.

**Boundary:** deterministic host schedule model only. It does not establish electrical pulse capture, accepted coin credit, relay polarity, or hardware behavior. Firmware sketches, controller API, NVS schema, finance, signer, witness and COE destination were not changed. Coin/relay remain DENIED.

## Exact-head CI — tested docs HEAD `8e31330ae6b2d269e168adc7e63a6b4016bf3d53`

| Workflow | Result | Exact jobs |
|---|---|---|
| Push Poll [#46548306496](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46548306496) | **PASS 3/3** | exact-source `142304774167`; PSA 3.3.13 `142304774540`; PSA 4.0.0 `142304774652` |
| PR Poll [#46548312607](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46548312607) | **PASS 3/3** | exact-source `142304796028`; PSA 3.3.13 `142304795504`; PSA 4.0.0 `142304795794` |
| Native [#46548312626](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46548312626) | **PASS** | synthetic-native `142304795611` |
| Full [#46548312633](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46548312633) | **TERMINAL FAILURE** | CI-0701 `142304918634` PASS; validation `142305019533` FAIL at step 14, Controller protocol parity |

The exact-source Poll job emitted:

`P0_IDLE_POLL_PULSE_BOUNDARY_MATRIX_PASS cases=6 samples=1,0,0,0,19,20 nonblocking_reference=20_each MODEL_ONLY=1 COIN_ADMISSION=DENIED`

The same run emitted `POLL_WINDOW_DEFERRAL_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED`. Existing source/failure-injection checks also passed: 8/8 deny-only preflight mutations rejected and 14/14 poll-window mutations rejected. The PR Poll job passed the append-only ledger self-test and exact-base prefix verification.

### Full target matrix

All **14/14** firmware/platform targets passed:

| Target | Job |
|---|---:|
| Android | `142305019466` |
| x86_64 | `142305019468` |
| Orange Pi Zero2 | `142305019483` |
| Orange Pi Zero | `142305019523` |
| Orange Pi Zero2w | `142305019525` |
| Orange Pi PC | `142305019528` |
| ESP32 | `142305019541` |
| Ruijie | `142305019581` |
| Orange Pi PC+ | `142305019583` |
| Orange Pi PC2 | `142305019586` |
| Orange Pi One+ | `142305019598` |
| Orange Pi Zero3 | `142305019608` |
| ESP8266 | `142305019622` |
| Orange Pi One | `142305019638` |

The Full validation gate passed handover freshness, HND-0700, CI-0701, static validation, v0.3 foundation, admin security, config API and template gallery. It then failed the QA-owned Controller protocol parity check. Update bundle, V04 simulations/emulator, signing handoff, candidate gate, release and publication stages were skipped.

## Proven parity blocker

Exact candidate source readback at `8e31330ae6b2d269e168adc7e63a6b4016bf3d53`:

- ESP8266 blob `b21e903e701f31f73b65caa132117273694cd992`: zero `config_revision` occurrences.
- ESP32 blob `4b80f2b9695f7170d3eebb8707fa2109f30d2f31`: zero occurrences.
- Current main ESP8266 blob `bfb94920eb0a189ca01d52e5443954fa133f5423`: one occurrence.
- Current main ESP32 blob `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0`: one occurrence.
- QA fixture `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires the field at line 21.

This is a verified source/fixture parity mismatch, not the authenticated producer contract. CORE owns producer semantics and golden vectors; QA owns independent parity assertions; HARDWARE owns firmware consumers and poll scheduling. No dummy field or weakened assertion was added.

## Protected stack and coordination

- #239: `d83b715b116185107737fef721c2eece8feebf39`, OPEN / DRAFT / Phase-A deny.
- #254: `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94`, OPEN / DRAFT; Full #46527107807 PASS, lab-only.
- #283: `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`, OPEN / DRAFT; quarantine readback PASS; Full #45057637196 FAIL at ESP32 compile, missing `mbedtls/sha256.h`.
- Master PR #288: current observed head `111546b12eb4f1b74f91ba12168210ecc03741c0`; no canonical #239/#254/#283 stack selection or first-pulse runtime design approval.
- Cleanup #266 remains OPEN / 0-of-7. COE #26 remains FROZEN / NO STAGING; no destination writes.

The private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not found in the first 700 Library entries through 2026-10-26, and exact-title/content search did not surface it. No Google Drive connector is exposed. No older registry was substituted.

## Safety / release classification

- Poll/Native and 14/14 target builds: **CI VERIFIED**
- Full integration: **FAIL**
- Idle-poll pulse boundary matrix: **SIMULATED**
- Physical GPIO/pulse, relay polarity/contact, electrical recovery: **NOT TESTED**
- 150 power cuts; 30-device / 24-hour soak: **NOT TESTED**
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay, independent QA/release signoff: **NOT ACCEPTED**
- **HARDWARE ACCEPTED: NO**
- **PRODUCTION READY: NO**
- Coin/relay admission: **DENIED**

## Work performed

One test-only host-model change was committed at `f7c19c677bbbae9ae8a332deb72e86f5a06cffa1`. The six-case matrix passed in both push and PR Poll exact-source jobs; the PR Poll also verified the append-only ledger prefix. The Full workflow on the exact tested docs HEAD `8e31330ae6b2d269e168adc7e63a6b4016bf3d53` completed with 14/14 target jobs passing but failed the existing controller parity gate. The canonical project handover, current-state pointer, append-only ledger and this report are synchronized in the following documentation commit.

No firmware runtime, coin admission, relay, API, finance, NVS, signer, witness, migration or COE destination changed. No merge, force-push, flash, reset, real payment, release tag, deployment or cutover occurred.

## Next exact action

CORE publishes authenticated `config_revision` producer semantics and golden vectors; QA independently reconciles parity; MASTER coordinates and records the first-pulse architecture and canonical #239/#254 stack. HARDWARE implements only the reviewed design, then reruns exact-head Poll/Full CI and failure injection.
