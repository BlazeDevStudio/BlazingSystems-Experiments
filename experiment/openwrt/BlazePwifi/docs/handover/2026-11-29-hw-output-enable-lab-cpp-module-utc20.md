# PHX-HARDWARE UTC20 — output-enable C++ fixture module extraction

Task: PHX-HW-383-OUTPUT-CPP-FIXTURE-MODULE-20261129T20Z
Repository: BlazeDevStudio/BlazingSystems-Experiments
PR: #383 — OPEN / DRAFT / UNMERGED
Branch: phoenix/hw-active-v06-output-preload-20261129-utc17
Parent: #382@89660598ea4d375a4c4b249c87e9e0cae2814c4d
Source commit: 8e42c4612b8a0743e5729dd2780dfff64cc4c01c
Docs synchronization is this commit; Full CI must be re-read at its exact head.

## Scope and source change

Moved the exact 2,480-byte C++ raw-literal block from output_enable_sequence_lab.py into adjacent output_enable_sequence_lab_cpp.py. The Python runner imports CPP from the new module. The fixture bytes are identical to the old block at parent #383@9e09035fad7aeba24871c4db03842ec768c19272. The runner no longer owns an inline CPP assignment.

Added .github/scripts/phx-hw-output-enable-module-contract.py and a Poll workflow step/path filters. The structural test requires one adjacent CPP import, one non-empty literal fixture and exactly one of each four substitution markers.

## Test-first evidence

- RED commit 7020141f18620339dde062f004c2fb8a55820f7d.
- Expected RED: Poll #46309039440, exact-source job 141490971129, failed with OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL because the old runner still defined CPP inline.
- Mbed TLS 3.3.13 job 141490971434 PASS; 4.0.0 job 141490971389 PASS.
- Native synthetic journal #46309039462, job 141490971267 PASS (test/workflow checkpoint; not a physical test).

## Green focused CI at source SHA

- Source commit 8e42c4612b8a0743e5729dd2780dfff64cc4c01c.
- Poll #46309423220 SUCCESS.
- Exact-source job 141492203885 PASS, including OUTPUT_FIXTURE_MODULE_CONTRACT_PASS, append-only ledger guard, source-extracted poll/startup-deny/GPIO writer checks, both-board OUTPUT_SEQUENCE_PASS and 4/4 ordering checks.
- Mbed TLS core 3.3.13 job 141492203568 PASS.
- Mbed TLS core 4.0.0 job 141492203844 PASS.
- PSA SHA-256 mutation and failure-injection checks passed.

## Full integration and blockers

The source-only Full run #46309418078 had validate job 141492238979 fail at the mandatory handover freshness gate because this source commit preceded the present documentation sync. This is an expected source-before-docs checkpoint, not the final Full disposition. Re-read the synchronized Full workflow after this commit.

The known controller protocol parity failure remains separate: candidate sketches lack config_revision while main has it and QA's controllers.sh requires it. CORE owns the producer contract; QA owns the assertion. Do not add a decoy field or weaken fail-closed behavior.

## Safety and release state

This is host-test organization only. No production .ino/GPIO, coin/relay admission, controller/API, pending journal, finance, signer/witness, migration, QA-owned source or COE destination changed. #382 remains deny-only. P0 #177 remains OPEN. Physical coin pulse, GPIO/relay, electrical recovery, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. PRODUCTION NO-GO.

## Next exact action

Inspect synchronized Full CI at the final docs head. If HND-0700 passes and controller parity still fails, retain the blocker and request CORE/QA contract resolution; do not self-authorize any admission.
