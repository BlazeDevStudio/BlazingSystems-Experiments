# PHX-HARDWARE UTC02 — GPIO writer authority regression guard

**Repository:** \`BlazeDevStudio/BlazingSystems-Experiments\`  
**Role:** PHX-HARDWARE  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) — OPEN / DRAFT / UNMERGED  
**Branch:** \`phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22\`  
**Source/test commit:** \`fbca257171c731c3774965f359e9f270e8c08be8\`  
**Parent:** #354 at \`fc842342596786e072630179acfbbc4feeb2ba02\`

## Change

Added a standalone GPIO writer-authority source contract and mutation runner. The contract requires the sole \`digitalWrite()\` call to live inside \`writeLogical()\`, rejects alternate Arduino/ESP-IDF output APIs and direct ESP8266/ESP32 GPIO register assignments, limits \`configureRuntimePins()\` to six logical-OFF writes, and pins the four output-gated calls in \`applyOutputs()\`.

Files:
- \`experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab_contract.py\`
- \`experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/gpio_write_authority_lab.py\`
- \`.github/workflows/phx-hw-active-v06-poll-intake-deny.yml\` — path filters and exact-source test step.

Both production sketch files received only two explanatory comments above `writeLogical()`; no executable token, shared API, controller contract, pending journal, coin admission, or relay polarity changed.

## Exact CI

[Workflow #46217425586](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46217425586)  
Job \`141204573669\`: **SUCCESS**, exact checkout \`fbca257171c731c3774965f359e9f270e8c08be8\`.

- Nine workflow steps PASS.
- 54/54 GPIO writer mutations rejected (27 per board).
- Direct \`digitalWrite\`, 11 alternative APIs, 12 direct-register forms, direct logical writes, startup active writes and ungated outputs rejected.
- Comment/string decoys ignored for both boards.
- Existing poll, pending-evidence, request-auth and output-enable tests passed in the same focused job.

## Limits

This is static source-contract CI. Poll/pulse and polarity harnesses are simulated. Physical GPIO voltage, relay contact transient, real coin acceptor, electrical recovery, LittleFS power loss, 150 power cuts and 30-device/24-hour soak remain **NOT TESTED**. HARDWARE ACCEPTED = NO. PRODUCTION READY = NO-GO.

## Cross-role blockers

- PHX-MASTER: refresh role/integration matrix and select canonical #354/#355/#381/#380 ancestry.
- PHX-QA: reconcile deny-only controller/native assertions without adding decoy fields or unsafe pending-clear expectations.
- PHX-CORE: publish authenticated register/poll and receipt/disposition contract before positive response consumption or journal clearing.
- PHX-RELEASE: no signing/publication/production gate until independent acceptance.

No merge, force-push, flash, reset, live-money operation, migration, signing, release tag or deployment occurred.


## Post-source handover-gate correction

- Comment-only sketch commit: \`9a9b5df15cbc645daf5267eb848bd01ede045d02\`.
- The Full run [#46217762768](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46217762768) correctly failed its first validation step because the preceding handover commit \`377c9c1\` predates the two sketch comment changes. No QA parity conclusion is drawn from that run.
- This documentation commit is deliberately after the source commit. The next Full run must re-check the handover gate, then continue into independent QA validation; do not bypass or weaken the gate.


## Final exact-head reconciliation — docs HEAD cf7b457 (2026-11-29 UTC02)

- Focused Poll #46217762750 / job 141205602779: PASS at source commit 9a9b5df; 54/54 GPIO writer bypass mutations rejected.
- Mbed #46217762738: 3/3 PASS at 9a9b5df (source contract, ESP32 core 3.3.13 and 4.0.0).
- Native #46217762723 / job 141205602922: FAIL at QA-owned tests/v060_vendo_sequence_contract.py:20 because it expects clearPending(true/false) callsites absent from the active deny-only branch.
- Full #46217992739 at docs HEAD cf7b457: CI-0701 and handover freshness PASS; QA controller validation FAIL at tests/controllers.sh / config_revision. Twelve of fourteen target/platform jobs passed; Android and Orange Pi PC remained in progress at last read. No Full PASS claimed.
- The only firmware sketch edits are two explanatory comments above writeLogical(); no executable token changed. No production behavior, API or journal semantics changed.
- The earlier Full #46217762768 freshness failure is preserved as history; the later Full run passed the freshness gate.
- Master matrix still needs #381 pin refresh and a decision on sibling #355 versus #381/#380. CORE/QA blockers remain owner-specific.
- Process deviation: no pre-change IN_PROGRESS marker was created before this test-only source addition; require it before the next source-changing activation.
