## PHX-HARDWARE UTC07 — preserve queued edge timestamps on invalid drain output

- **Role:** PHX-HARDWARE
- **Task ID:** null (no new Master task ID assigned)
- **Repository:** BlazeDevStudio/BlazingSystems-Experiments
- **PR:** #400 OPEN / DRAFT / UNMERGED
- **Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- **Base:** PR #398 @ `cbe8e2f91178982865333366b93dbff1088003fb`
- **Test-first RED:** `c7eaeda1f65d2dde2ea9d17baec8e1eb15a38475`
- **Source fix:** `dc2302d01045988016925b7b9fea3bd8ea128b4d`
- **Mutation-harness correction:** `5fae6cec8c59cc4c3b16e12833b9d23ba25073a7`

### Defect and scoped fix

Both ESP8266 and ESP32 `CoinPulseCapture::drain()` previously cleared the queue even when the caller supplied a too-small output capacity or a null event buffer. That meant timestamps the caller could not receive were silently consumed.

The new behavior:
- When `available > capacity`, or the queue is non-empty and `events == nullptr`, return `count=0`, `overflow=true`, and preserve `_count` plus `_overflow`.
- The caller can retry with a sufficient buffer and recover the same timestamps.
- A successful full copy still clears the queue and overflow latch.
- Existing firmware callsites pass `CoinPulseCapture::kMaxPulses`; their normal valid-buffer path is unchanged.

The source contract now requires the invalid-output guard and forbids queue reset in that branch. Two failure-injection mutations reject removal of the guard and queue consumption on invalid output. The host harness adds undersized-buffer and null-buffer retry scenarios.

### Exact evidence

- Expected RED: [Poll #46830627981](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46830627981), exact-source job `143286512570`, failed at `testInsufficientDrainCapacityPreservesQueue` assertion `count == 0`. This reproduced the old destructive drain behavior.
- The first source-fix Poll [#46831172480](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46831172480) reached the new mutation tests but exposed an outdated test-mutation indentation anchor (`drain-reset mutation setup failed`). The runtime fix was retained; the mutation harness was corrected in `5fae6cec`.
- Final source/test Poll: [#46831433956](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46831433956) **3/3 PASS**:
  - exact-source job `143289206338`
  - ESP32 PSA 3.3.13 job `143289206172`
  - ESP32 PSA 4.0.0 job `143289205898`
- Exact-source log: module boundary PASS; **68/68** capture failure mutations rejected; host queue tests **ESP8266 13 scenarios** and **ESP32 11 scenarios** PASS.
- Native synthetic [#46831433932](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46831433932), job `143289206402`: PASS / LAB ONLY.
- Pre-handover Full [#46831433980](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46831433980) failed at mandatory handover freshness step 3 because this source fix had not yet been recorded in the handovers. Controller parity was not reached on that run; no Full acceptance is claimed.

### Safety boundary and limitations

No `.ino` runtime sketch, credit authority, finance/journal schema, controller response API, relay policy, signer, witness, migration or release behavior changed. This is in-memory queue preservation for invalid output arguments only; it does not provide power-loss durability, durable quarantine, or physical acceptance. Coin and relay remain DENIED.

- Source/host behavior: **CI VERIFIED**.
- Native synthetic: **SIMULATED / LAB ONLY**.
- Physical GPIO/electrical, LittleFS power-loss, 150 power cuts, 30-device/24-hour soak: **NOT TESTED**.
- HARDWARE ACCEPTED: **NO**; PRODUCTION READY: **NO-GO**.

**Next exact action:** rerun Poll/Native/Full on the post-handover documentation head. Keep controller parity blocked until PHX-CORE publishes the authenticated register/poll response contract and PHX-QA approves independent parity/golden-vector checks.


## UTC07 extension — null status-output pointer coverage (IN PROGRESS)



<!-- PHX-HW-20261202T07Z-CAPTURE-STATUS-POINTER-GUARD:START -->
## PHX-HARDWARE UTC07 — drain status-pointer null safety (IN PROGRESS)

- **Role:** PHX-HARDWARE; **Task ID:** null (self-selected, reversible test-contract coverage; no Master task ID assigned).
- **PR/branch:** [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), `phoenix/hw-deny-only-controller-restack-20261202-utc05`; current parent `657d8049e0e873b6543f3953add547793f511b5b`; base #398@`cbe8e2f91178982865333366b93dbff1088003fb`.
- **Scope:** ESP8266/ESP32 `CoinPulseCapture::drain()` null status-output arguments; Hardware-owned source contract, failure-injection mutations, native host tests and this role's handovers only.
- **Observed implementation:** both headers currently return before acquiring the queue lock when `count == nullptr || overflow == nullptr`. The source contract and host harness do not yet prove that either null pointer leaves queued timestamps intact. This is a test-coverage gap, not a confirmed runtime defect.
- **Planned RED:** add separate host cases for null `count` and null `overflow` output pointers, then add a mutation that removes/weakens the early guard. Expected RED is acceptance of the unsafe mutation by the current source contract; no production firmware behavior is changed by the test-only step.
- **Fix plan:** require the exact OR guard before queue locking/consumption and keep the host retry assertions. If the tests expose a real source defect, fix only the Hardware-owned header(s), preserving DENY-only admission and relay-off behavior.
- **Validation plan:** exact-head Hardware Poll, Native synthetic and Full; report controller parity separately and do not alter CORE/QA-owned producer or assertions.
- **Safety:** no API, finance, journal, migration, signer, witness, relay, positive coin-admission, release, flash or device-reset change. Physical GPIO, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

**Status:** IN_PROGRESS — marker committed before the new test/contract edits. No new test result is claimed yet.
<!-- PHX-HW-20261202T07Z-CAPTURE-STATUS-POINTER-GUARD:END -->


<!-- PHX-HW-20261202T07Z-CAPTURE-STATUS-POINTER-GUARD-COMPLETE:START -->
## PHX-HARDWARE UTC07 — null drain status-output guard regression coverage (CI VERIFIED)

**PR:** [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED.  
**Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`; **current source/test head:** `32ab0441e565d95dfb624cd756664f0e607a5fbd`; **base:** #398@`cbe8e2f91178982865333366b93dbff1088003fb`.  
**Test-first RED:** `d167f5a83029be4ae0b7717d5b5ddc7e8e11a76d`; **source-contract fix:** `32ab0441e565d95dfb624cd756664f0e607a5fbd`.

### Change and finding

The ESP8266/ESP32 `CoinPulseCapture::drain()` headers already returned before acquiring the queue lock when either status output pointer (`count` or `overflow`) was null. That behavior was not enforced by the source contract and had no host retry coverage. This was a **test-contract gap, not a confirmed runtime defect**.

Hardware-owned changes:
- `coin_pulse_capture_source_contract.py`: requires the exact `count == nullptr || overflow == nullptr` early return and requires it to precede the board queue lock.
- `coin_pulse_capture_mutations.py`: removes and weakens the guard in two independent failure injections; both mutations must be rejected.
- `coin_pulse_capture_host_test.cpp`: adds separate null-count and null-overflow tests. Each verifies output sentinels remain untouched and the queued timestamps are recovered by a subsequent valid drain.
- Host scenarios now report ESP8266 **15** and ESP32 **13**. No runtime `.ino` or `.h` file changed in this extension.

### Test-first and exact-head evidence

- Expected RED: Poll [#46834602234](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46834602234), exact-source job `143299820959`, failed because the existing source contract accepted `drain-null-status-pointer-guard-removed`. Both ESP32 PSA legs passed. This is the intended regression signal.
- Final Poll: [#46834765342](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46834765342) **3/3 PASS** — exact-source `143300373455`; PSA 3.3.13 `143300373406`; PSA 4.0.0 `143300372936`.
- Exact-source log: **76/76** capture mutations rejected (38 ESP8266 + 38 ESP32); blocked-poll model 5 cases; drain-race model 1 case; host queue tests ESP8266 15 / ESP32 13 PASS.
- Native synthetic [#46834765197](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46834765197), job `143300373399`: PASS / LAB ONLY.
- Full [#46834765058](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46834765058) validate job `143300595190` failed at mandatory handover freshness step 3 because this source-contract commit had not yet been documented. Controller parity was **not reached**. Target jobs were still running at the last readback; no Full matrix result is claimed. A post-handover Full rerun is required.

### Safety and acceptance boundary

No controller API, config revision, response signature, financial state, journal, migration, signer, witness, relay policy or positive coin-admission behavior changed. Coin/relay remain DENIED. Source/host regression coverage is CI VERIFIED; Native is SIMULATED / LAB ONLY. Physical GPIO/electrical recovery, LittleFS power-loss, 150 controlled power cuts and 30-device/24-hour soak remain NOT TESTED. HARDWARE ACCEPTED: **NO**; PRODUCTION READY: **NO-GO**.

**Next exact action:** run exact-head Poll/Native/Full on the post-handover documentation head; keep controller parity blocked pending the CORE authenticated register/poll contract and independent QA approval.
<!-- PHX-HW-20261202T07Z-CAPTURE-STATUS-POINTER-GUARD-COMPLETE:END -->


## UTC08 — exact Poll mutation-count correction

Master's UTC08 audit downloaded and counted the actual exact-source job logs rather than relying on the earlier summary text. Both relevant Poll logs contain **76** `CAPTURE_MUTATION_REJECTED` lines, split **38 ESP8266 + 38 ESP32**:

- Source/test-head Poll [#46834765342](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46834765342), exact-source job `143300373455`: 76 lines.
- Current docs-head Poll [#46835255365](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46835255365), exact-source job `143301987871`: 76 lines.

This supersedes the prior **72/72** summary, which undercounted both logs. The host queue scenarios remain ESP8266 15 / ESP32 13; blocked-poll model 5 cases; drain-race model 1 case. The exact-head Poll jobs remain 3/3 PASS; Full remains failed at controller protocol parity after 14/14 target/platform jobs passed. This is an evidence/documentation correction only: no source, runtime firmware, controller API, coin admission, relay, finance, journal, migration, signer or witness behavior changed in UTC08.
