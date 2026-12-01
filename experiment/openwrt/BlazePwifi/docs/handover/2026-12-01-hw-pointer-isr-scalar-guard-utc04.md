# PHX-HARDWARE UTC04 — pointer declarator false-positive in ISR source guard

**Task ID:** `PHX-HW-ISR-POINTER-DECLARATOR-GUARD-20261201T04Z-001`  
**Role:** PHX-HARDWARE  
**Repository / branch:** `BlazeDevStudio/BlazingSystems-Experiments` / `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Parent:** PR #388 at `490c71e67c75a9c33b430759459d87689c7c244e`  
**PR:** #389 OPEN / DRAFT / UNMERGED.

## Finding and correction

The source guard's declaration pattern used `\**\s*` between a volatile scalar type and its identifier. That accepted pointer declarators such as `volatile uint32_t *coinPulsePtr`. In C/C++, this declares a pointer to volatile data; it does not make the pointer object itself volatile. The guard could therefore mistake an ISR that only reassigns a pointer for a loop-consumed scalar pulse counter and incorrectly suppress the known idle-poll first-sample gap.

The regression fixture adds a loop read of the pointer and an ISR that assigns it to a sample value. It uses a coin-pin interrupt registration, so the test isolates the declaration-classification error rather than the pin filter.

The fix removes pointer declarators from `_VOLATILE_SCALAR_DECL` and documents the scalar-only boundary. Indirect helper/atomic ISR implementations remain conservatively unrecognized until explicitly modeled. No runtime firmware or shared API was changed.

## Test-first evidence

- Test fixture commit `53e7b538a9ecb77adf49ed6057e349586c92ce77`: exact-source job `142390713431` in Poll run [#46573671613](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46573671613) **FAILED AS INTENDED** on ESP8266 with `pointer-to-volatile decoy was misclassified as scalar coin capture`. The earlier malformed fixture-escaping commit was corrected before this run and is not treated as evidence.
- Source fix commit `911b24f5b066268e8bd7235e47ccb37d0342421c`.
- Exact-source job `142391105512` in Poll run [#46573790139](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46573790139): **PASS**.
- ESP32 PSA 3.3.13 job `142391105873`: **PASS**.
- ESP32 PSA 4.0.0 job `142391105864`: **PASS**.
- Native Synthetic Journal run [#46573790129](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46573790129), job `142391163336`: **PASS**.

Exact-source output on both sketches: inert coin ISR decoys **8/8 per board, 16/16 total**; valid coin interrupt marker mutations **6/6**; non-coin interrupt decoys **6/6**; deny-only mutations **8/8**; poll-window mutations **14/14**; six-case idle-poll boundary matrix PASS with `MODEL_ONLY=1`.

## Scope and safety

- Changed only the Hardware-owned host/source guard and its negative fixture.
- ESP8266 and ESP32 production sketches, GPIO runtime, controller protocol, finance, journal schema, signer, witness, and COE destination were not changed.
- First-pulse schedule remains **SIMULATED** only. Physical GPIO/pulse/relay/electrical acceptance remains **NOT TESTED**.
- 150 real power cuts and 30-device/24-hour soak remain **NOT TESTED**.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay, and independent QA/release signoff remain **NOT ACCEPTED**.
- Coin and relay admission remain **DENIED**. HARDWARE ACCEPTED: **NO**. PRODUCTION READY: **NO**.

## Next exact action

Run and inspect the synchronized docs-head Full workflow after this handover refresh. Controller `config_revision` producer semantics/golden vectors remain CORE-owned; independent parity assertions remain QA-owned; first-pulse architecture and canonical #239/#254 stack selection remain MASTER-coordinated. Hardware will not invent a field, weaken QA, or alter actuation before those contracts are reviewed.
