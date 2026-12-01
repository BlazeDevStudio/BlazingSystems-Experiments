# PHX-HARDWARE UTC10 — append-only change-ledger addendum

**Observed at:** 2026-11-30T10:34:00Z  
**Role:** PHX-HARDWARE  
**PR:** #386 (OPEN / DRAFT / UNMERGED)  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical`  
**Source/test SHA:** `e0136ff9248dfeb550bf2a35d0370a40c15619ae`  
**Handover sync:** `7418ea1bb4ca877041925d6f053cc6d4d29c4b70`  
**Base:** #384@`b0a4be5b68e4ed2c612e4435a550c70b2b088536`  
**Master task ID:** null

## Entries

### in_progress — preflight

- Updated PROJECT_HANDOVER/CURRENT_STATE with the bounded host-lab intent before source edits.
- Canonical ledger read attempt returned 0 bytes for blob `8fab1f209c09874972bfcfa282796dfc007d1ebb`; canonical file was not modified.
- Source-only task; no production sketch or shared contract changes.

### committed_untested — regression authoring

- `c8c9564d792f5970214c748e44c7e39129fd92d0`: added missing-field/comment-decoy mutation, but newline anchors were over-escaped.
- `acde959be36c084ba447eb4ba5440c046dd6eddb`: corrected the mutation anchor. Local reproduction using actual validator and ESP32 source showed baseline PASS and old-validator false-negative (comment decoy accepted).

### committed_untested — validator correction

- `d332e7bcdaff22ef2874175e7569990b4adf65c3`: first fix draft had over-escaped regex patterns.
- `e0136ff9248dfeb550bf2a35d0370a40c15619ae`: corrected regexes; executable `web.arg` calls are now located in masked code and checked against original source spans; exactly one `db` and `pg` read is required before parser use; immediate `.toInt()` is rejected; candidate assignment checks use masked code.
- Only `esp32_timing_bounds_lab.py` changed. No production sketch changed.

### validated — focused CI

- Poll #46401271307: exact-source job `141788071601` PASS; PSA 3.3.13 job `141788072177` PASS; PSA 4.0.0 job `141788072040` PASS.
- Native #46401271494: job `141788091058` PASS.
- Exact-source log: comment-decoy mutation rejected; 12 timing boundary/overflow cases; 13 NVS write-failure injection points; 3 boot fail-closed mutations.
- Local corrected-validator targeted cases: baseline, comment-decoy and `.toInt()` all pass/reject as expected (3/3).

### failed — source-head Full freshness gate

- Full #46401271411 validation job `141788205965` failed because source/test `e0136ff` postdated PROJECT_HANDOVER checkpoint `b0319d9f9b542c9b9c47ab7f55106c0d62d303b9`.
- This is a required handover freshness failure; no product or controller-parity assertion was reached in that job.
- Handover synchronized after the source commit in `7418ea1bb4ca877041925d6f053cc6d4d29c4b70`; docs-head Full rerun is pending.

## Ledger-access limitation

The connected GitHub file reader returned an empty content body (0 bytes) for the existing canonical `docs/handover/CHANGE_LEDGER.md` blob `8fab1f209c09874972bfcfa282796dfc007d1ebb`, including range and base64 attempts. The canonical ledger was left untouched rather than overwritten or reconstructed. This addendum is supplemental and does **not** replace or claim to modify the canonical ledger.


### committed_untested — ESP32 NVS partial-commit reboot model (UTC12)

- PR #388 is OPEN / DRAFT / UNMERGED, stacked on #386@a778e12f82371e8fe064f7fb3bb6fc419e7e1517.
- Added `esp32_nvs_partial_commit_lab.py` and wired it into `phx-hw-poll-preflight-inhibit.yml`; no production firmware or storage schema changed.
- Source/test fix commit: `86bc29635de407860e207661d8669a88eda92296`; workflow commit: `c74de8c438c39cf01a5efa39111c1ffbe22ab921`.
- PR Poll #46421729424: exact source job 141858325336 PASS; ESP32 PSA 3.3.13 job 141858324737 PASS; PSA 4.0.0 job 141858325120 PASS.
- Push Poll #46421719952: exact source job 141858292578 PASS; PSA 3.3.13 job 141858292998 PASS; PSA 4.0.0 job 141858293042 PASS.
- Model output: 13 source-verified key writes, 13 interruption points, 12 mixed old/new reboot states; comment decoy ignored; missing-write mutation rejected.
- Intermediate commit cc87884563cb673b151aa7d1026d1cff92125e87 failed exact-source due over-escaped mutation regex; corrected in 86bc29635de407860e207661d8669a88eda92296.
- Full #46421728888 CI-0701 docs-only classifier PASS; validation job 141858525669 failed stale handover freshness because source/test 86bc postdated the prior checkpoint. Docs sync is now committed; docs-head Full rerun required.
- This is a source-linked host model only; it does not emulate ESP-IDF NVS internals or prove hardware power-cut recovery. No firmware migration is authorized. Coin/relay remain denied; production NO-GO.

## Canonical ledger access limitation

The connected GitHub reader returns a 0-byte body for the canonical large `CHANGE_LEDGER.md` blob. It remains untouched; this supplemental addendum is not a replacement.

## PHX-HARDWARE UTC15 — NVS read-key validator hardening and module boundary

**Source/test SHA:** \`4ca7ed0c5a0f7dcbdb464019814f39d21b5f43fa\`  
**PR:** [#388](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/388) OPEN / DRAFT / UNMERGED  
**Branch:** \`phoenix/hw-esp32-nvs-partial-commit-model-20261130-utc12\`

- Reproduced a false-positive: a dynamic Preferences read key could be hidden by a later default string. RED Poll #46451143529, exact-source job 141961710130, failed because the mutation was accepted.
- Fixed the parser to capture the first argument's original source span and require a non-empty literal key.
- Split the source contract/reboot model from the runner and added an AST module-boundary guard with three mutation checks.
- Exact Poll #46451753353: exact-source 141963858091 PASS; ESP32 PSA 3.3.13 141963857401 PASS; ESP32 PSA 4.0.0 141963857960 PASS.
- Host-only model: 13 sequential writes, 13 interruption points, 12 mixed old/new modeled reboot states. This is not ESP-IDF NVS emulation or physical power-cut acceptance.
- No production sketch, schema, migration, controller API, financial code, coin/relay admission, signer, witness, or COE destination changed. Canonical CHANGE_LEDGER.md was not reconstructed or overwritten; this addendum is supplemental.
- Full source-head #46451752742 validation job 141964248735 failed the expected stale-handover freshness gate; docs-head Full rerun is required.

## UTC15 canonical CHANGE_LEDGER reconciliation

The canonical append-only `docs/handover/CHANGE_LEDGER.md` now contains `PHX-HW-20261130T15Z-NVS-READKEY-MODULE-001` with source/test SHA `4ca7ed0c5a0f7dcbdb464019814f39d21b5f43fa`, RED/GREEN Poll evidence, the HND freshness failure and process-order reconciliation. The new docs checkpoint co-commits PROJECT_HANDOVER, CURRENT_STATE, the ledger and this supplemental addendum. A new docs-head Full run is required; no Full pass is claimed.

## UTC15 terminal docs-head Full result

Full #46453407619 completed FAILURE after handover freshness passed; validation job 141969891604 failed at QA-owned `tests/controllers.sh` because candidate ESP8266/ESP32 sketches lack `config_revision`. All 14/14 target/platform jobs passed; all downstream update/simulation/signing/release jobs skipped. Docs-head Push Poll #46453393536 and PR Poll #46453407313 both passed 3/3. No production firmware or schema change.


## UTC16 — active coin/pending poll-window deferral

PR #389 (child of #388@490c71e) changes both ESP8266 and ESP32 loops so the synchronous poll is deferred while insertMode is active, pendingPulses is nonzero, or pendingReady is true. The new source-linked host lab checks both board loops, rejects 8 guard mutations/comment decoys, and models a nominal 2 ms loop sampling a 40 ms pulse. Source/test SHA: 95ca6c7d737f5b313b0698fa3117cfb675ccb6c0. PR Poll #46466743238 exact-source and both ESP32 PSA builds PASS; Native #46466743316 PASS. Full integration was still running when this addendum was written. Physical acceptance remains NOT TESTED; coin/relay remain DENIED; production NO-GO.


## UTC16 terminal Full result — poll-window deferral PR #389

Full #46467239008 on docs head cda5f8199e55020af5228afca2d13706800a8fc8 completed FAILURE after CI-0701 and mandatory handover freshness passed. QA validation job 142019486260 failed at tests/controllers.sh because candidate ESP8266/ESP32 sketches have zero config_revision occurrences while main has one each. All 14/14 target/platform builds passed (including Android); update bundle, V04 simulations, signing, release, candidate and publication jobs were skipped. Focused Poll #46467239034 passed 3/3 and Native #46467239066 passed. No dummy field or QA assertion change. Physical acceptance remains NOT TESTED; production NO-GO.


## 2026-11-30 — PHX-HARDWARE UTC17 first-pulse idle-poll gap characterization

- PR #389 remains OPEN / DRAFT / UNMERGED, stacked on #388@490c71e67c75a9c33b430759459d87689c7c244e.
- Source/test commit: `85f25ceb3e0b946ba0cb7fd0a4bc85fcde2ef33a`; branch `phoenix/hw-poll-window-deferral-20261201-utc16`.
- Added a source-linked gap check to `poll_window_deferral_lab.py`: both sketches place synchronous `post("poll")` before the first `digitalRead(runCoinPin)` and have no coin GPIO ISR/interrupt capture path.
- Synthetic idle schedule: poll due at 1502 ms, nominal 3500 ms blocking call, 40 ms pulse at 2000 ms => 0 samples / 1 poll. Nonblocking reference => 20/20 samples. Active-window deferral model remains 20/20 samples. MODEL ONLY; not physical pulse evidence.
- Test-first RED: #46476212160 / exact-source job 142050961547 failed due over-escaped test regex; corrected with literal masked-source markers in 85f25ceb.
- Push Poll #46476359782: exact-source 142051478248, ESP32 PSA 4.0.0 142051478762, PSA 3.3.13 142051478772 PASS 3/3.
- PR Poll #46476370216: exact-source 142051514898, ESP32 PSA 4.0.0 142051514115, PSA 3.3.13 142051514474 PASS 3/3. Native #46476370160 job 142051673148 PASS.
- Source-head Full #46476370152 validation job 142051888346 failed mandatory handover freshness because the docs had not yet been synchronized to source/test 85f25ceb; no controller-parity result claimed from that run.
- No firmware runtime, controller API, coin/relay state, financial code, signer, witness or COE destination changed. Current candidate remains deny-only.
- CORE/QA/MASTER must review nonblocking poll vs interrupt-capture design before positive coin admission. Physical pulse/electrical acceptance, 150 power cuts, 30-device/24-hour soak remain NOT TESTED; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.


## 2026-11-30 — PHX-HARDWARE UTC17 terminal docs-head Full result

- PR #389 docs HEAD at run: 33195eb5215d958e849400857689a059d497820c; source/test: 85f25ceb3e0b946ba0cb7fd0a4bc85fcde2ef33a; parent #388@490c71e67c75a9c33b430759459d87689c7c244e.
- Full #46477143896 completed FAILURE. CI-0701 job 142054294822 PASS; mandatory handover freshness gate PASS; validation job 142054412820 FAIL at Controller protocol parity.
- All 14/14 target/platform jobs PASS, including ESP32, ESP8266, Android and all required firmware target jobs. Android job 142054412835 PASS.
- Downstream update bundle, V04 simulations, signing, release, candidate and publication stages skipped after mandatory validation failed.
- The candidate sketches remain missing the authenticated config_revision producer value required by QA. CORE owns producer semantics; QA owns independent parity assertions. No dummy field or weakened test.
- This terminal result does not resolve the first-pulse idle-poll gap: the 40 ms/3500 ms scenario is SIMULATED only. No physical GPIO/coin capture, electrical recovery, power-cut, soak or production acceptance occurred.
- Coin/relay admission remains DENIED; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.


## PHX-HARDWARE UTC18 — deny-only poll assumption bound to source (2026-11-30)

- PR #389 remains OPEN / DRAFT / UNMERGED, stacked on #388.
- Source/test commit: `ace9525facbad880ca04fee2b077ddda335c776d`.
- The poll-window host lab now checks that `denyRemoteControl()` immediately brackets the synchronous poll, clears controller/coin/relay/insert admission, applies outputs, and that the relay-disabled `applyOutputs()` branch writes logical OFF.
- Four failure-injection mutations per board reject removal of the pre-poll deny, relay re-enable, skipped output application, and logical relay-ON substitution (8 expected rejections across ESP8266/ESP32).
- The idle 40 ms / 3500 ms schedule still models zero raw loop samples during the blocking poll. It is now explicitly labelled raw-sample-only with `COIN_ADMISSION=DENIED`; it is not evidence of a credited coin loss.
- Logical relay-OFF is source/host evidence only. Physical polarity/contact state and pulse capture remain NOT TESTED.
- No production sketch, controller API, credit path, journal schema, finance, signer, witness, migration or COE destination changed.
- Focused CI for this new source/test commit: PENDING at handover preparation. Full integration remains subject to CORE/QA controller parity.

**Disposition:** coin/relay admission DENIED; SIMULATED / CI pending; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.


## PHX-HARDWARE UTC18 — exact-source correction and deny-only model result

- Initial mutation-helper attempt at `ace9525facbad880ca04fee2b077ddda335c776d` failed in the host test because the new mutation helper called the existing poll-guard rejection helper with the wrong signature. This was a test-harness defect, not a firmware compile failure.
- Corrected source/test commit: `66c16bc59841c62bc640fcf7ea04fe3714a2629c`.
- Exact-source Poll run [#46481244185](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481244185), job `142068831151`: PASS. The host lab reports both boards' deny-only logical relay-off source checks, 8/8 deny-preflight mutations rejected, 14/14 poll-window mutations rejected, and the raw-sample gap remains MODEL_ONLY with COIN_ADMISSION=DENIED.
- Native Synthetic Journal [#46481244171](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481244171), job `142068838774`: PASS.
- ESP32 PSA compatibility jobs `142068831457` (4.0.0) and `142068831664` (3.3.13) were still in progress at this checkpoint; do not claim their final result here.
- Full Build [#46481244393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46481244393): CI-0701 job `142068868114` PASS; target matrix and QA validation still in progress. This run is on the source commit with pre-correction handover pins and is not the final docs-head acceptance run.
- Logical relay OFF is source/host evidence only; physical GPIO polarity, relay contact state and electrical recovery remain NOT TESTED. The raw 40 ms pulse model is not proof of a credited coin loss in the current deny-only candidate.
- No production sketch, controller contract, coin credit, financial state, journal schema, signer, witness, migration or COE destination changed.


## 2026-11-30 — PHX-HARDWARE UTC18 terminal Full and target matrix

- PR #389 was OPEN / DRAFT / UNMERGED at docs head `543baef1a3fcc7f334dfc40a9a34b12a577b08c3`, source/test `66c16bc59841c62bc640fcf7ea04fe3714a2629c`, parent #388@`490c71e67c75a9c33b430759459d87689c7c244e`.
- Exact docs-head Poll [#46482115712](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46482115712): exact-source job `142071944562`, ESP32 PSA 3.3.13 `142071944048`, PSA 4.0.0 `142071944192` — **3/3 PASS**.
- Native Synthetic Journal [#46482119121](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46482119121), job `142072036295` — PASS.
- Full [#46482115957](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46482115957): CI-0701 job `142072128103`, mandatory handover freshness and HND-0700 checks PASS. Validation job `142072268631` FAIL at QA-owned `tests/controllers.sh` controller protocol parity.
- Exact cause: `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision`; candidate ESP8266 blob `b21e903e701f31f73b65caa132117273694cd992` and ESP32 blob `4b80f2b9695f7170d3eebb8707fa2109f30d2f31` each have 0 occurrences; current main ESP8266 `bfb94920eb0a189ca01d52e5443954fa133f5423` and ESP32 `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each have 1. CORE owns producer semantics and QA owns independent parity assertions. No dummy field or weakened test was added.
- All **14/14 target/platform jobs PASS**: Android `142072268569`; ESP32 `142072268667`; ESP8266 `142072268730`; Ruijie `142072269037`; x86_64 `142072269078`; Orange Pi PC `142072269149`; Orange Pi Zero 3 `142072269193`; Orange Pi One `142072269200`; optional Orange Pi PC+ `142072268947`, One+ `142072269087`, Zero2w `142072269111`, Zero2 `142072269169`, Zero `142072269062`, PC2 `142072269458`.
- Update bundle, V04 simulations, signing, release, candidate and publication stages were skipped after mandatory validation failed.
- Host model output confirms 8/8 deny-only preflight mutations rejected and 14/14 poll-window mutations rejected. The 40 ms / 3500 ms raw-sample gap remains SIMULATED only with `COIN_ADMISSION=DENIED`; it is not physical pulse-loss evidence.
- No firmware runtime, controller API, credit path, journal/NVS schema, finance, signer, witness, migration, physical flash, device reset or COE destination changed. Physical GPIO/relay/pulse/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

**Classification:** source/host and target builds CI VERIFIED; schedule model SIMULATED; HARDWARE ACCEPTED NO; PRODUCTION READY NO. Keep coin/relay denied.


## 2026-11-30 UTC21 — PR #389 exact-head terminal Full reconciliation at 99c4a6b

- Observed 2026-11-30T21:41:21Z; PHX-HARDWARE; PR #389 OPEN / DRAFT / UNMERGED; branch `phoenix/hw-poll-window-deferral-20261201-utc16`; exact tested docs HEAD `99c4a6b9500538cb3122deb0c57bac75a904ad56`; source/test `66c16bc59841c62bc640fcf7ea04fe3714a2629c`; runtime guard `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`; parent #388 `490c71e67c75a9c33b430759459d87689c7c244e`.
- Push Poll #46509856922 PASS 3/3; PR Poll #46509871313 PASS 3/3 after targeted retry of transient ESP32 PSA 3.3.13 HTTP 618; Native #46509871247 job 142169971951 PASS.
- Full #46509871309 terminal FAIL at exact head 99c4a6b: CI-0701 job 142169973799 PASS; validation job 142170157509 FAIL at step 14 Controller protocol parity; Android job 142170157496 PASS; 14/14 firmware/platform targets PASS; update/simulation/signing/release/candidate/publication skipped.
- Candidate `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision`; candidate ESP8266/ESP32 blobs `b21e903e701f31f73b65caa132117273694cd992` / `4b80f2b9695f7170d3eebb8707fa2109f30d2f31` each have zero occurrences; current main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` / `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each have one. CORE owns authenticated semantics/golden vectors; QA owns parity. No placeholder or assertion weakening.
- Idle first-pulse gap remains SIMULATED only; 0/1 sample/poll model versus 20/0 nonblocking reference. Coin/relay DENIED; physical acceptance NOT TESTED; 150 power cuts and 30-device/24-hour soak NOT TESTED; signer/witness, migration, durable accounting/replay and independent QA/release signoff NOT ACCEPTED.
- This record is documentation-only; no firmware/runtime/API/NVS/finance/signer/witness/migration/COE destination source changed. No merge, force-push, flash, reset, payment, release or deployment.
- Narrow handover: `docs/handover/2026-12-01-hw-full-terminal-reconciliation-utc21.md`.

