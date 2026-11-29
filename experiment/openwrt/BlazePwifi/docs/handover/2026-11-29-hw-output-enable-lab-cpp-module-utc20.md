# PHX-HARDWARE UTC20 — output-enable C++ fixture module extraction

Task: PHX-HW-383-OUTPUT-CPP-FIXTURE-MODULE-20261129T20Z
Repository: BlazeDevStudio/BlazingSystems-Experiments
PR: #383 — OPEN / DRAFT / UNMERGED
Branch: phoenix/hw-active-v06-output-preload-20261129-utc17
Parent: #382@89660598ea4d375a4c4b249c87e9e0cae2814c4d
Source commit: 8e42c4612b8a0743e5729dd2780dfff64cc4c01c
Current docs checkpoint before this final synchronization: b7451753d9ed04288ad18e99d8381d650af88ae0

## Scope and source change

Moved the exact 2,480-byte C++ raw-literal block from output_enable_sequence_lab.py into adjacent output_enable_sequence_lab_cpp.py. The runner imports CPP. The original block at parent #383@9e09035fad7aeba24871c4db03842ec768c19272 is byte-for-byte present in the new module. The runner no longer defines CPP inline.

Added .github/scripts/phx-hw-output-enable-module-contract.py and wired it into .github/workflows/phx-hw-poll-preflight-inhibit.yml. The structural contract requires one adjacent CPP import, one non-empty literal definition and exactly one occurrence of each of four substitution markers.

## Test-first and focused CI

- RED commit 7020141f18620339dde062f004c2fb8a55820f7d.
- Expected RED: Poll #46309039440, exact-source job 141490971129, failed because the old runner still defined CPP inline.
- GREEN source commit: 8e42c4612b8a0743e5729dd2780dfff64cc4c01c.
- Final docs-head Poll #46309781061 SUCCESS: exact-source 141493316052 PASS; Mbed TLS 3.3.13 job 141493315785 PASS; Mbed TLS 4.0.0 job 141493316084 PASS.
- Poll logs: OUTPUT_FIXTURE_MODULE_CONTRACT_PASS; source-extracted poll/startup-deny/GPIO writer checks pass; both-board OUTPUT_SEQUENCE_PASS; 4/4 ordering checks; PSA SHA-256 failure injection pass; append-only ledger guard pass (base 1,091,352 bytes, candidate 1,105,962 bytes, prefix preserved).
- Native #46309781007 SUCCESS; synthetic-native job 141493315570 PASS. This is synthetic CI only.

## Full integration

- Final docs-head Full #46309781093 overall FAILURE.
- Mandatory handover freshness gate, HND-0700 and CI-0701 PASS.
- Controller protocol parity validation job 141493425963 FAIL.
- All 14/14 target/platform build jobs PASS.
- Update bundle, v0.4 simulations, signing handoff, candidate gate and publication SKIPPED.
- The earlier source-only Full run #46309423283 failed HND freshness because source preceded docs synchronization; it is superseded by the synchronized Full result above.

The remaining parity mismatch is outside this task: candidate sketches have zero config_revision while main sketches have one and tests/controllers.sh requires it. PHX-CORE owns the versioned authenticated producer contract; PHX-QA owns semantic parity. Do not add a decoy field, ad-hoc signature or weaken default-deny.

## Safety and release status

This is host-test organization only. No production .ino/GPIO, coin/relay admission, controller/API, pending journal, finance, signer/witness, migration, QA-owned source or COE destination changed. #382 remains deny-only. P0 #177 remains OPEN. Physical coin pulse, GPIO/relay, electrical recovery, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. PRODUCTION NO-GO.

## Next exact action

Master refreshes #383 exact pins; CORE publishes the approved controller response/receipt contract and golden vectors; QA reconciles parity; Hardware keeps admission denied and only then re-audits a coordinated event-capture implementation.
