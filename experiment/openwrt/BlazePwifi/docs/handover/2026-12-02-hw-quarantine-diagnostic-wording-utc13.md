# PHX-HARDWARE UTC13 — truthful local diagnostic durability wording

- **Role:** PHX-HARDWARE
- **Task ID:** null — no numeric Master assignment.
- **Repository:** BlazeDevStudio/BlazingSystems-Experiments
- **PR:** #400 OPEN / DRAFT / UNMERGED.
- **Branch:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- **Base:** #398 @ `cbe8e2f91178982865333366b93dbff1088003fb`
- **Source/test HEAD:** `a10131db00bb66353b3bb86bb5a7321746840c53`
- **Docs sync parent:** `a10131db00bb66353b3bb86bb5a7321746840c53`

## Proven inconsistency

Both board sketches described the bounded local `/coin-pulse-quarantine-v1.log` append/readback path as “durably quarantined” / “durable quarantine recorded”. The actual helper comment says the record is uncredited and does not prove flash durability. The pending-journal failure log also claimed a durable commit despite no fsync or physical power-cut acceptance.

## Actual changes

- ESP8266 and ESP32 comments now say the denied/ambiguous pulse is appended to the bounded local diagnostic log and byte-checked before the RAM queue prefix is acknowledged; explicitly not a controller receipt or flash power-loss guarantee.
- Admission-denied log now says “local diagnostic record written; no credit”.
- Pending-journal failure log now says “pending journal write returned success” rather than “durable ... committed”.
- Denied-window comment now states the edge is not written to the local diagnostic log.
- `coin_pulse_quarantine_contract.py` requires the accurate phrases, rejects three false durability claims, and has two additional mutation injections; total quarantine contract mutations: 8.
- `coin_pulse_capture_admission_mutations.py` was updated to match the new fail-closed log strings after an exact-head test exposed stale anchors.
- `coin_pulse_capture_source_contract.py` changed only the wording of one assertion diagnostic.

No control flow, queue ordering, acknowledgement, pending-sequence, admission, relay, controller, financial, replay, signer, witness or migration behavior changed.

## Exact evidence

- Test-first RED Poll [#46894371463](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46894371463), exact-source job `143506672738`: expected failure on `false durability claim: durably quarantined`.
- First post-fix Poll [#46894615841](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46894615841): exact-source job `143507531854` failed step 10 on stale admission-mutation anchor; ESP32 PSA 3.3.13 job `143507531383` and PSA 4.0.0 job `143507531814` passed. The quarantine contract was not reached.
- Native synthetic [#46894616087](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46894616087), job `143507533199`: PASS — SIMULATED / LAB ONLY.
- Full PR [#46894616143](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46894616143), validation job `143507847916`: freshness step 3 failed because code was newer than the previous canonical handover.
- Full push [#46894860788](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46894860788), validation job `143508701544`: same freshness failure; target jobs were still running at inspection. No complete target matrix claimed.
- Final docs-head Poll [#46895470376](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46895470376): 3/3 PASS; exact-source 143510537496, PSA 3.3.13 143510537375, PSA 4.0.0 143510536918. Contract log: 2 boards / 8 quarantine mutations; 104 capture mutations; host 20/18.
- Native [#46895470568](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46895470568), job 143510538191: PASS — SIMULATED / LAB ONLY.
- Full [#46895470720](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46895470720): handover freshness and validation steps 1–13 PASS; controller parity step 14 FAILED in job 143510878777; all 14/14 target/platform jobs PASS. Full is terminal failure; downstream signing/simulation/candidate/release skipped.

## Safety and readiness

The local quarantine is not an accounting ledger, controller receipt, replay authority, fsync guarantee or power-loss proof. Native/host tests are SIMULATED. Physical GPIO/electrical recovery, LittleFS power-loss, 150 controlled power cuts, and 30-device/24-hour soak remain NOT TESTED. Coin admission and relay activation remain DENIED. No flash, reset, live money, production migration, merge, release or deployment.

## Next exact action

Verify the new exact-head Hardware Poll/Native/Full runs. Require Poll 3/3 PASS and Full freshness PASS; if Full then fails controller parity, preserve that shared CORE/QA blocker without weakening the gate.
