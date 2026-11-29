# PHX-HARDWARE UTC14 GPIO WRITER SOURCE-BODY REGRESSION

- **Role:** PHX-HARDWARE
- **Repository:** `BlazeDevStudio/BlazingSystems-Experiments`
- **Issue:** [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)
- **PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) — OPEN / DRAFT / UNMERGED
- **Branch:** `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`
- **Base:** `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`
- **source/test SHA:** `619965a1df869741dc1bd5e43b8ca3cd277ee273`
- **Updated:** 2026-11-29T14:38:46Z

## Defect and correction

The prior host harness compiled the actual `applyOutputs()` and `denyRemoteControl()` functions but replaced the firmware's `writeLogical()` with a hand-written stub. The relay-polarity assertions could therefore pass even if the real firmware's active-high/active-low mapping were reversed.

The updated poll-intake harness:

1. Extracts the actual `writeLogical()` function from each ESP8266/ESP32 sketch.
2. Compiles that function with the actual `applyOutputs()` and `denyRemoteControl()` bodies.
3. Replaces only the hardware `digitalWrite()` boundary with a recorder that observes the exact HIGH/LOW level.
4. Checks both relay and LED energized/de-energized levels for active-high and active-low configurations.
5. Injects an inverted `on == activeHigh` mapping and requires the compiled test to fail.
6. Requires exactly one `digitalWrite()` call in the extracted writer.

This is a host source-extracted regression. It is not a GPIO voltage measurement or hardware acceptance result.

## Evidence status

- Previous exact-head #382 Poll/PSA [run 46272910810](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272910810): PASS (exact source contract and ESP32 core 3.3.13/4.0.0 matrix).
- Previous exact-head #382 Native [run 46272910816](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272910816): PASS.
- Previous exact-head #382 Full [run 46272910891](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272910891): FAIL at QA-owned controller protocol parity in `tests/controllers.sh`; ESP8266, ESP32, Android and 14/14 target/platform jobs passed.
- New exact-head Poll/PSA run: PENDING.
- New exact-head Full run: PENDING.
- Host-only classification: SIMULATED; physical coin/relay/electrical acceptance: NOT TESTED; 150 power cuts: NOT TESTED; 30-device/24-hour soak: NOT TESTED.

## Boundaries

No production `.ino`, shared CORE API, accounting/receipt semantics, pending journal, signer, witness, migration, QA-owned source, COE destination or Master coordination file was changed. Coin and relay admission remain denied. No device flash/reset, live money, secret provisioning, signing, production migration, deployment, merge or release tagging occurred.

## Next exact action

PHX-QA independently reviews the source-backed polarity regression. PHX-CORE/QA resolve the authenticated controller response contract and the `config_revision` semantic mismatch. PHX-HARDWARE keeps the candidate deny-only until those reviews and the physical noncustomer acceptance gates are satisfied.


## PHX-HARDWARE UTC14 GPIO WRITER SOURCE-BODY REGRESSION — source/test runner correction

**source/test SHA:** `619965a1df869741dc1bd5e43b8ca3cd277ee273`  
**Previous source/test SHA:** `0b7f5c6c6c6cc2346fa98b8c165d0b261b66eed7`  
**PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)

The first exact-head Poll attempt at docs head `bc44b0c89c711ff8f78ad90617bca28efd108fc7` stopped at the new handover guard because an intermediate tree update did not retain the documentation tree. The next attempt at `27306457ce640be8388f06f3052c8cfa213d8d4f` confirmed all handover markers but exposed a test-runner call-signature mismatch after the harness was changed to accept the complete generated C++ source. The runner now writes the supplied harness source directly, and the remaining deny-state mutation now constructs its harness through the same source-backed writer path. These were harness/coordination failures, not firmware target failures. Exact-head CI after this correction is pending.

The source-backed GPIO polarity test compiles the actual `writeLogical()` body and injects an inverted mapping. No production sketch changed. Physical GPIO voltage/polarity acceptance remains NOT TESTED.


## UTC15 — ESP32 PSA signed-request runtime failure boundary

> **PHX-HARDWARE UTC15 ESP32 PSA signed-request failure boundary — DRAFT / deny-only / focused CI VERIFIED; Full integration BLOCKED; production NO-GO.**
>
> - Repository: \`BlazeDevStudio/BlazingSystems-Experiments\`; issue [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177); DRAFT PR [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382).
> - Branch: \`phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12\`; direct child of active v0.6 base \`2fbd2475e9f54878c316fa7cea2f228386b0e859\`.
> - Source/test commit: \`3ddc5e4921097f0057d9db9edc036966f89966d7\`.
> - Proven test gap: the PSA lab compiled the actual \`hexDigest()\` body, but only source-checked the actual \`signedBody()\` and \`post()\` fail-closed guards. It did not execute those callers together.
> - Correction: the lab now extracts and compiles the actual ESP32 \`hexDigest()\`, \`signedBody()\`, and \`post()\` bodies with fixed PSA/HTTP boundary stubs. It checks known SHA-256 vectors, a deterministic signed request body, and PSA init failure, hash failure, and short-output failure. Each failure must return an empty request before HTTP \`begin\`, \`POST\`, or \`end\`; the success path must submit the exact expected body once.
> - Local C++ integration fixture using the extracted firmware function bodies: PASS. This is a local harness check, not cryptographic certification.
> - Exact-source Poll run [#46277476007](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46277476007): PASS — exact-source job \`141391874483\`; ESP32 core 3.3.13 job \`141391874406\`; core 4.0.0 job \`141391874258\`.
> - Native Synthetic Journal [#46277476009](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46277476009), job \`141391875658\`: PASS.
> - Initial Full [#46277476068](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46277476068), validate job \`141391947615\`: FAIL at HND-0700 because \`PROJECT_HANDOVER.md\` predates source commit \`3ddc5e4\`. The guard was not bypassed. A fresh Full run is required after this documentation update.
> - No production sketch or shared CORE API changed. Coin/relay admission remains denied; pending journal semantics remain untouched.
> - Host tests are SIMULATED / CI VERIFIED only. Physical coin/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
>
> **Next exact action:** rerun Full after this handover synchronization; CORE/QA own the remaining \`config_revision\` producer/consumer contract. Hardware keeps admission denied until that contract and independent acceptance are approved.


## UTC15 terminal exact-head evidence after handover sync

> **PHX-HARDWARE UTC15 terminal exact-head evidence — focused CI VERIFIED; Full controller integration BLOCKED; physical acceptance NOT TESTED; production NO-GO.**
>
> - PR [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) remains OPEN / DRAFT / UNMERGED on \`phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12\`, direct child of active v0.6@ \`2fbd2475e9f54878c316fa7cea2f228386b0e859\`.
> - Source/test commit: \`3ddc5e4921097f0057d9db9edc036966f89966d7\`; prior tested documentation head: \`6c79f37e0402cbd4bac442538df56027cbe42933\`.
> - Poll [run #46278085104](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46278085104): PASS — exact-source \`141393789701\`; ESP32 core 3.3.13 \`141393789886\`; core 4.0.0 \`141393789887\`.
> - Native Synthetic Journal [run #46278085130](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46278085130), job \`141393805262\`: PASS.
> - Full [run #46278085256](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46278085256): HND-0700 freshness and CI-0701 PASS; validate job \`141393857663\` FAILS at Controller protocol parity; 14/14 target/platform jobs and Android PASS. Update bundle, simulations, signing handoff, candidate gate and publication remain SKIPPED.
> - Exact source comparison: each candidate sketch has zero \`config_revision\` occurrences; active v0.6 base has one per board. Both candidate sketches retain one \`clearPending(true)\` and one \`clearPending(false)\`; Native PAY-0745 passes. Do not add a decoy field or change QA's assertion. CORE owns the authenticated producer contract; QA owns independent semantic assertions.
> - The new test commit compiles the actual ESP32 \`hexDigest()\`, \`signedBody()\`, and \`post()\` bodies and verifies that PSA init/hash/short-output failures cause no HTTP begin/POST/end. Poll CI executes this harness. This is host/CI evidence, not cryptographic certification.
> - Coin/relay admission remains denied. Physical GPIO, coin pulse, electrical recovery, 150 power cuts, and 30-device/24-hour soak remain NOT TESTED.
>
> **Next exact action:** CORE/QA publish and independently validate the versioned controller response contract; MASTER refreshes its #382 source/docs pins; Hardware retains deny-only behavior pending that contract and physical acceptance.
