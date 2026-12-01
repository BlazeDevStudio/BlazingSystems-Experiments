# PHX-HARDWARE UTC12 — ESP32 Preferences partial-commit reboot model

**Observed at:** 2026-11-30T12:47Z  
**Role:** PHX-HARDWARE  
**PR:** [#388](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/388), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-esp32-nvs-partial-commit-model-20261130-utc12`  
**Parent:** #386 at `a778e12f82371e8fe064f7fb3bb6fc419e7e1517`  
**Source/test commit:** `86bc29635de407860e207661d8669a88eda92296`  
**Master task ID:** null; self-directed Hardware lab within current ownership.

## Scope

This is a host-only, source-linked model of the current ESP32 configuration persistence sequence. It does not change production firmware or NVS schema.

The ESP32 candidate's `saveConfig(const Config &candidate)` contains 13 sequential Preferences writes. It returns false on a zero-byte result, but earlier successful key writes are not rolled back. `loadConfig()` reads those same keys individually after reboot.

## Implementation

Added:

- `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/esp32_nvs_partial_commit_lab.py`
- A step in `.github/workflows/phx-hw-poll-preflight-inhibit.yml` to execute the model.

The lab extracts the actual save/load function bodies using the shared lexical-safe source extractor. It checks all 13 key/type pairs, models interruption after each successful write, and verifies a mixed old/new state at every interior boundary. It also rejects a missing real write and ignores a comment-only decoy.

## Exact evidence

- Source/test HEAD: `86bc29635de407860e207661d8669a88eda92296`
- PR Poll [#46421729424](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46421729424):
  - exact source job `141858325336` PASS
  - ESP32 PSA 3.3.13 job `141858324737` PASS
  - ESP32 PSA 4.0.0 job `141858325120` PASS
- Push Poll [#46421719952](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46421719952):
  - exact source job `141858292578` PASS
  - ESP32 PSA 3.3.13 job `141858292998` PASS
  - ESP32 PSA 4.0.0 job `141858293042` PASS
- Exact-source log:
  - `ESP32_NVS_CONFIG_SOURCE_CONTRACT_PASS keys=13`
  - `ESP32_NVS_PARTIAL_COMMIT_MODEL_REPRODUCED writes=13 failure_points=13 mixed_reboots=12`
  - `ESP32_NVS_COMMENT_DECOY_IGNORED`
  - `ESP32_NVS_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED`

An intermediate exact-source run at `cc87884563cb673b151aa7d1026d1cff92125e87` failed because the missing-write mutation regex was over-escaped. The regex was corrected in `86bc29635de407860e207661d8669a88eda92296`; final exact-source and both core builds passed.

## Limitations and safety boundary

The model assumes each successful key write is individually durable before the next call. It does not emulate ESP-IDF NVS flash internals, establish torn-write guarantees, or count as a physical power-cut test. It is evidence of the multi-key transaction gap in the current source, not proof of actual device behavior.

No firmware sketch, config schema, migration, controller API, relay/coin admission, financial journal, signer, witness, or COE destination was changed. No hardware was flashed or reset.

Full validation run [#46421728888](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46421728888) passed the CI-0701 docs-only classifier but its validation job `141858525669` failed the mandatory handover freshness check because source/test `86bc296` postdated the previous handover. This checkpoint refreshes the handover; a docs-head Full rerun is required. Parent #386 Full remains blocked by QA-owned controller parity.

## Next exact action

PHX-MASTER / PHX-QA review the 13-key persistence evidence and specify acceptable config record versioning, legacy-key migration, crash recovery, and rollback semantics before Hardware integrates any storage-schema change. Hardware continues to deny coin/relay admission.

**Classification:** model CI VERIFIED; actual NVS power-loss recovery and physical hardware acceptance NOT TESTED; HARDWARE ACCEPTED NO; PRODUCTION READY NO.
