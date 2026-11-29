# PHX-HARDWARE UTC20 — output-enable C++ fixture module extraction

Task: PHX-HW-383-OUTPUT-CPP-FIXTURE-MODULE-20261129T20Z
Repository: BlazeDevStudio/BlazingSystems-Experiments
PR: #383 — OPEN / DRAFT / UNMERGED
Branch: phoenix/hw-active-v06-output-preload-20261129-utc17
Parent: #382@89660598ea4d375a4c4b249c87e9e0cae2814c4d
Current checkpoint HEAD: 7020141f18620339dde062f004c2fb8a55820f7d

## Scope and intent

Separate the 67-line C++ harness template from the Python output-enable lab into an adjacent fixture module. Keep the fixture text byte-for-byte identical, retain all four substitution markers, and make the runner import the constant. Add a structural CI guard so the boundary cannot silently collapse back into the runner.

This is Hardware-owned test tooling only. No production sketch, GPIO runtime, coin/relay admission, controller contract, pending journal, finance, signer, witness, migration, QA-owned source or CoinOperatedEcosystem destination is in scope.

## Test-first RED

- Test/workflow commit: 7020141f18620339dde062f004c2fb8a55820f7d.
- Poll #46309039440, exact-source job 141490971129: expected failure at the new structural step with OUTPUT_FIXTURE_MODULE_BOUNDARY_FAIL: CPP is still defined inline in the runner. Earlier poll/preflight tests in that job passed.
- Native #46309039462, job 141490971267: PASS.
- Mbed TLS 3.3.13/4.0.0 and Full #46309039444 were still running at this checkpoint.

## Safety and release status

Parent #382 remains deny-only. P0 #177 remains OPEN. This work does not capture coin pulses during the synchronous poll and does not change firmware runtime behavior. Physical GPIO/relay/coin/electrical acceptance, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. PRODUCTION NO-GO.

## Next exact action

Move the exact existing CPP literal into output_enable_sequence_lab_cpp.py, import it from output_enable_sequence_lab.py, verify byte equality against the parent source, and rerun exact-head Poll/Mbed plus synchronized Full.
