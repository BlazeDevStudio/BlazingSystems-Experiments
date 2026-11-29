## Terminal docs-head CI at `76baeb385e6c9cddae8b7944943bac0b97144c00` (source/test `9d0f8a91e01d097fe707c3e7c00deb129584abeb`)

- Poll [#46261556941](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261556941), job `141342180249`: PASS. Startup order plus six startup mutations across ESP8266/ESP32 pass; host poll model remains SIMULATED_ONLY; physical acceptance markers 0.
- Mbed [#46261556961](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261556961): 3/3 PASS (source contract and ESP32 core 3.3.13/4.0.0).
- Native [#46261557004](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261557004), job `141342180529`: FAIL at QA-owned PAY-0745.
- Full [#46261557122](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261557122): TERMINAL FAIL at Controller protocol parity; HND-0700/CI-0701 PASS; 14/14 target/platform and Android PASS; downstream release stages skipped.
- Physical coin/GPIO/relay/electrical/power-cut acceptance NOT TESTED; production NO-GO.

---

# PHX-HARDWARE UTC12 — startup deny order regression

**Work item:** GitHub issue [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) · **Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22` · **Base:** #354@\`fc842342596786e072630179acfbbc4feeb2ba02\`  
**Source/test SHA:** [`9d0f8a91e01d097fe707c3e7c00deb129584abeb`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/9d0f8a91e01d097fe707c3e7c00deb129584abeb)  
**Docs sync UTC:** 2026-11-29T12:17:57.680Z

## Change

Added `startup_guard_location()` to `poll_preflight_inhibit_lab_contract.py`. It extracts each board's real `setup()` and requires this order: runtime pin configuration → unconditional `denyRemoteControl()` → setup portal → station/network connection. It rejects executable statements between pin configuration and the deny call, and between deny and portal startup. The cases module invokes the contract on ESP8266 and ESP32; the AST module contract now owns and imports the new function explicitly.

Three deterministic failure injections run per board: missing startup deny, conditional startup deny, and deny moved after `connectSta()`. The first implementation run exposed diagnostic-precedence in the new test (not an unsafe mutation passing); the contract check order was corrected at source/test SHA 9d0f8a91e01d097fe707c3e7c00deb129584abeb.

## Exact-source CI

- Poll [#46261090779](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261090779), job `141340713785`: **PASS**. Both boards report `STARTUP_DENY_ORDER_PASS`; all six startup mutations rejected (3 per board); existing 4/4 polarity combinations, 3,500 ms blocking-wait model, 80 pulse ticks, zero samples/acceptance during wait, remote-config/request-auth/output/GPIO suites pass; 14/14 GPIO writer bypass mutations rejected per board. `SIMULATED_ONLY=1`.
- ESP32 Mbed TLS [#46261094494](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261094494): **3/3 PASS** — source contract `141340834805`, core 3.3.13 `141340834448`, core 4.0.0 `141340834778`; both target builds clean-staged twice and matched their A/B application images.
- Native Synthetic Journal [#46261094443](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261094443), job `141340735247`: **FAIL** at QA-owned PAY-0745 `clearPending(true/false)` assertion. No dummy disposition calls added.
- Full build [#46261094490](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261094490): **PENDING** at this source checkpoint; no result inferred. Final docs-head Full run must be checked after handover synchronization.
- Earlier Poll attempts at `c65475f2` / `c6352510` failed because the test expected the unconditional-guard diagnostic before the adjacency diagnostic. The corrected order is in `9d0f8a91e01d097fe707c3e7c00deb129584abeb`; the exact-source Poll above is green.

## Scope and status

No production `.ino`, controller API, finance, pending journal/disposition, signer, witness, migration, QA-owned test, COE destination, device or physical hardware was changed. Coin/relay admission remains DENIED.

- Startup deny source contract and host lab: **CI VERIFIED**.
- Blocking-poll pulse model: **SIMULATED** only.
- Active v0.6 baseline still has synchronous poll before first coin sample on both boards; P0 #177 remains OPEN. This test does not fix that production-source order or prove the physical relay is off.
- Physical coin/GPIO/relay/electrical acceptance, 150 power cuts, 30-device/24-hour soak: **NOT TESTED**.
- Protected signer/witness, v1→v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**.
- **HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.**

**Next exact action:** CORE publishes the authenticated/versioned register-poll-receipt-disposition contract and golden vectors; QA reconciles PAY-0745 and controller parity; Hardware keeps admission denied and awaits independent review before any positive actuation path.
