# PHX-HARDWARE UTC16 — GPIO pre-narrowing guard terminal reconciliation

**Recorded:** 2026-12-01T16:43Z  
**Task:** PHX-HW-GPIO-PRE-NARROWING-GUARD-20261201T15Z-001  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard`  
**Exact documentation HEAD tested:** `6b244bcba78c8cf6b67b6530e488511512175418`  
**Source/test HEAD:** `04b1d4e7da4ac678ff96c094238768ec3b48b5cb`  
**Base:** #392@ `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e`

## Implemented correction

Both board sketches parse raw GPIO strings into wide signed integers with digit-by-digit bounds/overflow checking before any narrowing. Invalid values and board-invalid roles are rejected before Wi-Fi verification, persistence, GPIO writes, `pinMode`, or interrupt mapping. The ESP8266 `uint8_t` configuration fields are assigned only after validation. Both capture headers independently reject unsupported coin pins before `digitalPinToInterrupt`.

The host matrix exercises 255/256, signed 32-bit limits, huge decimal overflow, malformed decimal input, role collisions, ESP8266 flash/strap/UART0/GPIO16 coin restrictions, ESP32 flash/strap/input-only output restrictions, missing invalid-return/persistence, decimal-overflow guard removal and widened capture pin-domain mutations.

## Exact-head CI

- Poll [#46686016029](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46686016029), attempt 3: **PASS 3/3** — exact-source `142811168518`, PSA 3.3.13 `142811095375`, PSA 4.0.0 `142811098042`. The PSA 3.3.13 package download hit upstream HTTP 618 twice before the targeted third attempt passed.
- Native [#46686016422](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46686016422): **PASS**, job `142780065713`.
- Full [#46686016221](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46686016221), attempt 2: CI-0701, mandatory handover freshness and HND-0700 **PASS**; validation job `142810502041` fails Controller protocol parity step 14. ESP8266 retry `142810499119` passed; target/platform matrix **14/14 PASS**. Downstream simulations/update/signing/release/publication skipped.

## Parity ownership

Candidate ESP8266/ESP32 blobs `fb3adec70a518521971545691e9857055da87391` / `b6c88299a235c0e2ffea6e3679171bf261fdce7d` contain zero `config_revision`; main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` / `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` contain one each. QA test blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` line 21 uses a lexical grep. The candidate is intentionally deny-only. QA owns semantic parity; CORE owns authenticated producer semantics/golden vectors. No dummy field was added.

## Disposition

GPIO parsing/role contract: **CI VERIFIED / HOST ONLY**. Physical GPIO/electrical pulse recovery, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. Protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**. Coin/relay DENIED. HARDWARE ACCEPTED NO. PRODUCTION READY NO-GO.

PR #394 remains a separate former-base cleanup child and is not automatically restacked. #239/#254/#283 remain untouched. Cleanup #266 is OPEN / 0-of-7; COE #26 is FROZEN / NO STAGING. Private Drive registry v11 was not recovered; no older registry snapshot was substituted.

**Next exact action:** QA fixes the deny-only semantic parity contract; CORE supplies the authenticated revision contract; MASTER updates the role/integration matrix. HARDWARE does not modify those role-owned contracts. No merge, flash, reset, migration, signing, release or deployment occurred.
