# PHX-HARDWARE UTC14 — runtime GPIO pin-width and stack reconciliation

**Audit time:** 2026-12-01T14:06:37Z  
**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard`  
**Pre-audit HEAD:** `fa168c384bca0811be5ca639db93af932bdb1367`  
**Base:** #392 @ `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e`  
**Disposition:** BLOCKED on MASTER stack selection; no firmware source was changed in this activation.

## Exact-head CI revalidation at `fa168c384bca0811be5ca639db93af932bdb1367`

- Poll [#46663011438](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46663011438): **3/3 PASS** — exact-source job `142697345566`, ESP32 PSA 4.0.0 job `142697346285`, ESP32 PSA 3.3.13 job `142697346471`.
- Native [#46663011431](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46663011431): **PASS**, job `142697344527`.
- Full [#46663011264](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46663011264): **TERMINAL FAIL** at controller protocol parity, validation job `142706067643`, step 14. The first ESP8266 package-install attempt failed with HTTP 618 in job `142697493510`; targeted retry job `142705960762` succeeded with ESP8266 core 3.1.2. ESP32 job `142705963705` succeeded with core 4.0.0. All **14/14 target/platform jobs passed** after the retry. Update bundle, V04 simulations, signing, release and publication stages were skipped after the parity failure.
- Controller parity remains CORE/QA-owned: candidate ESP8266 blob `ea2b30579fb26086c5a9ce0182933f3f66b966a7` and ESP32 blob `44632fa8c978e47ed6a72fac5b7adc4be07429d9` contain zero `config_revision` occurrences; current main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` and `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` contain one each. No placeholder field or weakened QA assertion was added.

## Proven source-level GPIO narrowing hazard

The two `CoinPulseCapture.h` copies at this PR head are identical blob `41af755ee36028ac23dd83bddaada12fb6d868f3`. `begin()` rejects a negative pin, null handler and negative `digitalPinToInterrupt()` result, but does not reject a value above the Arduino pin API's `uint8_t` range.

Both sketch setup paths assign stored pin values and call `configureRuntimePins()` **before** calling `coinPulseCapture.begin()`. Thus the later begin check cannot protect earlier pin configuration from narrowing.

For ESP32 Arduino core 4.0.0:
- `digitalPinToInterrupt(p)` at [Arduino.h:147](https://github.com/espressif/arduino-esp32/blob/4.0.0/cores/esp32/Arduino.h#L147) casts the GPIO mapping operand to `uint8_t`, then returns the original `p` when the narrowed mapping is valid.
- `attachInterrupt(uint8_t pin, ...)` is declared at [esp32-hal-gpio.h:78](https://github.com/espressif/arduino-esp32/blob/4.0.0/cores/esp32/esp32-hal-gpio.h#L78).
- Therefore a value such as `256` can map as GPIO0 for the validity expression, return integer 256, then narrow to GPIO0 at the attach call. The current setup also reaches `configureRuntimePins()` before begin.

For ESP8266, the sketch config stores pin roles in `uint8_t` fields and the portal assigns `web.arg(...).toInt()` directly to those fields. An input such as `256` can wrap to GPIO0 before any range validator can inspect the original value.

This is a source audit of a potential invalid-config alias, not a hardware reproduction. No pin-256 failure-injection was run on #393 in this activation.

## Existing Hardware-owned candidate guards — separate ancestry

- PR [#357](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/357), live branch head `963c37135797e0d570ef910596c098bb9d902779`, base #355 @ `9f7a8ecb915cf199a82c0b4d37c56c40d722037b`: current ESP32 source blob `321800051fac00828aa8830668c0c4f7e58c6e50` includes bounded decimal parsing and `validRuntimePins()` for GPIO range, flash-reserved pins, strap-role restrictions and role uniqueness. Its ESP8266 patch similarly parses before narrowing, rejects flash/strap pins, and rejects GPIO16 for the INPUT_PULLUP coin role. The PR body still cites older head `36d8e4f...`; the live branch ref is `963c371...`, so its evidence summary is stale.
- PR [#358](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/358), live head `fc8b429b9c73a6fee0b0732f6d82b2c5c550e75c`, base #353 @ `f527b33c9e391a9a66490388d96f06d6c8761dfa`: ESP8266 role policy also reserves UART0 GPIO1/GPIO3 while Serial remains on the default mapping, and checks strap/pull-up capability.
- These are separate DRAFT lineages from #392/#393. No cherry-pick, rebase, retarget, merge or force-push was performed.

## MASTER coordination gap

Master PR [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) is OPEN / DRAFT at `09597c6c3ce7e7cf496368eb20cbbc0afed24e03`, based on main @ `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`; live main is `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`. Its current ROLE_ASSIGNMENTS table lists Hardware #389/#390/#392 but omits #393 and the open #352/#357/#358 pin/toolchain candidates. Master UTC13 revalidated #392 but not this #393 child.

**Request to MASTER:** select the canonical hardware stack or explicitly mark #352/#357/#358 superseded; refresh ROLE_ASSIGNMENTS/INTEGRATION_MATRIX with exact live heads; decide whether the approved GPIO parser/role policy is to be restacked onto #393 or retained on its existing lineage. CORE should confirm no shared config-schema change is implied; QA should independently review pin-role and pre-narrowing failure injections before Hardware edits.

## Safety and exact next action

- No firmware, test, workflow, controller API, journal, financial or COE source changed. This activation is a source audit and coordination checkpoint; it deliberately avoids duplicating existing unintegrated Hardware guards.
- Coin admission remains DENIED; relay admission remains DENIED.
- Physical GPIO/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.
- **Next exact action:** MASTER records the canonical branch/stack decision in #172/#288 and refreshes the Hardware assignment matrix; then HARDWARE applies the selected pin-validation policy with test-first `256`/overflow and role-collision injection, verifies no narrowed GPIO is configured or attached, and reruns exact-head Poll/Native/Full.

No Codex, physical flashing, device reset, live payment, production migration, signer provisioning, release tagging, merge, deployment or cutover occurred.
