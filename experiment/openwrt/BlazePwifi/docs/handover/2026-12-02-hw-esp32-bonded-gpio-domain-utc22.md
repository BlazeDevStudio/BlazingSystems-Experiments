# PHX-HARDWARE UTC22 — standard ESP32 bonded GPIO validation

**Status:** Source/test change committed; exact-head Actions verification PENDING. Hardware acceptance NOT TESTED. Production NO-GO.

## Finding

The standard ESP32 GPIO domain is not a continuous 0..33 range. Espressif documents GPIO0–19, 21–23, 25–27 and 32–39; GPIO20 is package-specific to ESP32-PICO-V3. GPIO34–39 are input-only and do not provide software pull-ups, so they are not eligible for this INPUT_PULLUP coin input. The previous upper-bound-only checks admitted package holes 20, 24 and 28–31 as runtime roles.

References:
- Espressif ESP-IDF GPIO guide: https://docs.espressif.com/projects/esp-idf/en/v5.3/esp32/api-reference/peripherals/gpio.html
- ESP32 Technical Reference Manual, GPIO domain: https://www.espressif.com/sites/default/files/documentation/esp32_technical_reference_manual_en.pdf#page=114

## Bounded change

Repository: `BlazeDevStudio/BlazingSystems-Experiments`
Role branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
Parent PR: #398 at `482b48deaeaabcda6b798ea63a2e0ee2e9d2faff`
Child PR: #400 (OPEN / DRAFT / UNMERGED)

Commits:
- Test-first invalid-pin list: `9c2a35f361cabd8708d83a9fdd1198c00dd0beff`
- ESP32 coin-capture pin-domain guard: `b5094b9816fe8b70a1f4a052fe2bfa7e3f210cd9`
- ESP32 runtime GPIO role-domain guard: `2be1ee93a4155efa555bd712e484b3b23d9a9db9`
- Source-contract enforcement: `ee20ebb08c2ba48927b42e03d1d589f7b8d263ea`
- Exhaustive host pin-map test: `a887b65344c2466aad9eadfd4eafd54c6af79eec`

Changes:
1. `CoinPulseCapture::isSupportedCoinPin()` now checks the standard ESP32 bonded GPIO set and excludes input-only 34–39 for INPUT_PULLUP.
2. `validRuntimePins()` now requires coin, relay and LED pins to belong to the standard ESP32 output-capable bonded GPIO set before any GPIO write or pinMode.
3. The source contract verifies the explicit domain and all three role checks.
4. The existing C++ host harness now exhaustively checks every integer pin -1..40 against the expected ESP8266 and ESP32 coin-input allowlists, and the invalid-pin begin test includes 20, 24 and 28–31.

No ESP8266 runtime behavior changed. Existing default ESP32 pins (coin 27, LED 2, relay 26) are preserved. No controller API, coin admission, relay enable, financial state, journal, signer, witness, migration or release behavior was changed. The firmware remains deny-only.

## Verification

- Test-first RED: Poll push [#46986937839](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46986937839) and PR Poll [#46986946476](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46986946476) failed as intended at the C++ host pin test: `begin()` accepted newly listed ESP32 package-hole GPIO values. Exact-source jobs `143843123963` and `143843156501`; the failure is the regression reproduction, not a target build result.
- Final exact-head Poll/Native/Full: NOT RUN / NOT OBSERVED at handover creation.
- Host C++ compilation: NOT RUN in this runtime.
- Required next verification: exact-head Poll must compile and execute `coin_pulse_capture_host_test.cpp` for both ESP8266 and ESP32, then inspect source-contract and runtime-pin lab steps. Do not call this CI VERIFIED until run/job logs name the final source SHA.

## Safety and acceptance

This is a source-level board-domain correction, not proof of a specific ESP32 module's exposed header wiring. GPIO16/17 can be module-reserved on some PSRAM variants; those module-specific restrictions still require per-target qualification. No physical pin probing or flashing was performed. Physical GPIO, electrical pulse, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

**Next exact action:** verify exact final branch HEAD and obtain Poll/Native/Full Actions results; if Actions did not trigger, Master/maintainer must provide an authorized workflow run. Keep #400 DRAFT and coin/relay denied.

## Follow-up harness correction

The first source-contract rerun after the firmware change exposed a mutation-harness interaction: the negative-pin mutation removed the top-level lower-bound guard, but the new bonded-domain predicate duplicated `pin >= 0`, so the mutation remained rejected by the duplicate condition rather than by the guard under test. The bonded-domain expression now omits that duplicate lower bound; the top-level guard remains the single negative-pin authority. The runtime source-contract expectation was updated accordingly.

- Header correction: `811e0d834fe17b4914d79d990ab39dd06485397f`
- Contract correction: `e0dec71a1a4bbc96007bf61e04ee53e2d565baea`
- The intermediate Poll failures at `a887b65344c2466aad9eadfd4eafd54c6af79eec` are retained as harness feedback, not a pass.
- Final exact-head Poll on `e0dec71a1a4bbc96007bf61e04ee53e2d565baea` is NOT YET OBSERVED at this update.

## Final exact-head CI results — source/test SHA ccb9a266

- Push Poll #46988921704: 3/3 PASS (exact-source 143850213219; PSA4.0.0 143850213651; PSA3.3.13 143850213740).
- PR Poll #46988927284: 3/3 PASS (exact-source 143850233186; PSA3.3.13 143850233593; PSA4.0.0 143850233607).
- Native #46988927354: PASS / SIMULATED LAB ONLY.
- Exact-source logs: capture host ESP8266 21 / ESP32 19; quarantine append 15 scenarios per board; missing-flush/close mutations rejected; runtime GPIO policy PASS both boards; package-hole and input-only domain-widening mutations rejected; NVS/timing/output/PSA checks PASS.
- Build #46988927355: handover freshness/HND-0700/CI-0701 PASS; Controller protocol parity step 14 FAIL; ESP8266 target PASS; other target jobs pending at final inventory; downstream financial/replay/release stages skipped.
- Final source/test SHA is CI VERIFIED for Poll/Native lab, not HARDWARE ACCEPTED. Physical GPIO, electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

## Final matrix completion — Full/build #46989431233

- Controller protocol parity step 14 failed in validation job 143852275810 after handover freshness/HND-0700/CI-0701 passed.
- All 14 target jobs completed PASS: ESP32, ESP8266, Android, x86_64, Ruijie, Orange Pi PC, PC2, One, One Plus, PC Plus, Zero, Zero2, Zero2W, Zero3.
- Downstream accounting/replay, update bundle, signing, candidate and release jobs were skipped by parity failure.
- This is CI target-build evidence only, not HARDWARE ACCEPTED. Physical GPIO/electrical/LittleFS, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.
