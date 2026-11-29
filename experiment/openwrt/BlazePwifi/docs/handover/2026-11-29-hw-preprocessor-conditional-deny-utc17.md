# PHX-HARDWARE — preprocessor-conditional deny-callsite regression

- Date: 2026-11-29T17:19:37.420Z
- Repository: `BlazeDevStudio/BlazingSystems-Experiments`
- PR: [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) — OPEN / DRAFT / UNMERGED
- Branch: `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`
- Base: `2fbd2475e9f54878c316fa7cea2f228386b0e859`
- Source/test commit: `405c7a14a2928f5bd147d3370e2508e43fb52921`
- Scope: `poll_preflight_inhibit_lab.py` only

## Defect

The source guard rejected macro redefinition/undefinition of `denyRemoteControl`, but a callsite wrapped in a preprocessor conditional could remain textually present while being removed from the compiled translation unit (for example, `#if 0`).

## Change

- Track nested `#if`, `#ifdef`, and `#ifndef` regions through matching `#endif` after masking comments and strings.
- Reject any `denyRemoteControl()` callsite inside a preprocessor-conditional region in `setup()` or `loop()`.
- Add three per-board source mutations: `#if 0`, undefined `#ifdef`, and continued `#if`.
- Add a decoy test proving `#if` text in comments/strings is ignored.
- Compile the extracted GPIO harness with its deny call removed by `#if 0`; require the unsafe energized state to be detected.
- No production sketch, controller API, pending journal, finance, signer, witness, migration, QA-owned source or COE destination changed.

## Source-head CI

- Poll [#46288737666](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46288737666), job `141427236646`: PASS.
- ESP32 Mbed TLS core 3.3.13 job `141427236300`: PASS.
- ESP32 Mbed TLS core 4.0.0 job `141427236628`: PASS.
- Native Synthetic Journal [#46288737651](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46288737651), job `141427236678`: PASS.
- Full [#46288737679](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46288737679), validate job `141427301763`: failed HND-0700 because the source commit preceded this synchronization. This was not bypassed; docs-head rerun required.

## Readiness

- Host regression: CI VERIFIED / SIMULATED.
- Physical coin/GPIO/relay/electrical acceptance: NOT TESTED.
- 150 power cuts: NOT TESTED.
- 30-device/24-hour soak: NOT TESTED.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED.
- Production: NO-GO.

**Next exact action:** inspect exact docs-head Poll/Mbed/Native/Full results and request MASTER/CORE/QA review; keep this candidate DRAFT and deny-only.


## Final exact-docs-head CI (2026-11-29T17:23Z)

- Docs/ledger HEAD: 42fa9cb789c8d87adaed15041e33adcd83c65ee4; source/test: 405c7a14a2928f5bd147d3370e2508e43fb52921.
- Poll #46288996791: exact-source, Mbed TLS 3.3.13 and 4.0.0 PASS.
- Native #46288996758: PASS.
- Full #46288996897: HND-0700 and CI-0701 PASS; controller validation fails at tests/controllers.sh; ESP8266, ESP32, Android and all 11 firmware target jobs PASS (14/14 target/platform). Update bundle, simulations, signing and publication skipped.
- Candidate sketches each have zero config_revision; active-v0.6 base sketches each have one. CORE/QA own the producer/consumer contract. No dummy field or weakened assertion added.
- Active v0.6 poll-before-first-sample P0 remains OPEN; candidate remains deny-only. Physical acceptance and all production release gates remain NOT TESTED / NOT ACCEPTED.
