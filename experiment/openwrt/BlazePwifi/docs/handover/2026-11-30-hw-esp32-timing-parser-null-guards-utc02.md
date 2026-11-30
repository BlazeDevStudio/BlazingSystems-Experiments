# PHX-HARDWARE UTC02 — ESP32 persisted timing parser null-guard regression

- Updated: 2026-11-30T02:35:01Z
- Role: PHX-HARDWARE
- Task ID: null (MASTER has not assigned one)
- Repository: BlazeDevStudio/BlazingSystems-Experiments
- PR: [#385](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/385), OPEN / DRAFT / UNMERGED
- Branch: `phoenix/hw-active-v06-output-guard-offsets-20261130-utc00-timing-bounds`
- Source/test commit: [`f5d2c2bc58bc50cbe0b3288efd3edac12e047a3a`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/f5d2c2bc58bc50cbe0b3288efd3edac12e047a3a)
- Parent pin: #384@`f47d95e3855586a0350b1e7b4ef8c8755719c92d`

## Change

This activation extends the source-extracted ESP32 timing parser lab. It adds null-text and null-result guard-removal failure injections, then corrects a non-decimal test vector that did not actually distinguish the parser's decimal-only guard from its later range/overflow checks.

The earlier Poll at [#46341345309](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46341345309), exact-source job `141593494639`, failed at the non-decimal mutation because `40ms` remained invalid even after the digit guard was removed. That failure identified a harness gap, not a production firmware defect.

The corrected vector `10:` is intentionally chosen: without the decimal guard, colon's character offset from `'0'` is 10, producing 110, which is within the pulse-group range. The positive parser must reject it and leave the output unchanged.

## Exact test evidence

[Poll #46341614035](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46341614035) at `f5d2c2bc58bc50cbe0b3288efd3edac12e047a3a` completed SUCCESS:

| Job | Exact job ID | Result |
|---|---:|---|
| Exact source | `141594354803` | PASS |
| ESP32 PSA 4.0.0 | `141594355209` | PASS |
| ESP32 PSA 3.3.13 | `141594355255` | PASS |

The exact-source log includes:
- direct-narrowing rejection;
- exact Preferences key/default/min/max mutations;
- upper/lower clamp mutations;
- observable non-decimal mutation rejection;
- uint32 overflow mutation rejection;
- null-text and null-result guard mutation rejection;
- 12 persisted timing boundary/overflow cases;
- append-only ledger self-test and handover synchronization.

## Full integration

[Source/test Full #46341614053](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46341614053) at `f5d2c2bc58bc50cbe0b3288efd3edac12e047a3a` failed the handover freshness gate because the source/test commit preceded the documentation checkpoint. CI-0701 passed and 14/14 target/platform builds passed.

[Docs-head Full #46342140567](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46342140567) at `04facfcaf3971435c0d6f1934f98b91fa1420114` passed HND freshness and CI-0701, then failed the QA-owned Controller protocol parity step in validate job `141596085126`. The assertion at `experiment/openwrt/BlazePwifi/tests/controllers.sh:21` requires `config_revision`. The candidate ESP8266 and ESP32 sketches each contain zero occurrences; current main has one in each. This is a CORE/QA contract mismatch, not a reason to add an unauthenticated placeholder. All **14/14 target/platform build jobs passed**. Update bundle, simulations, signing and release/publication stages were skipped.


## Ownership and safety

- This activation changes the host-lab test only; the inherited firmware fix is at `78414f7e31818cdab7690d3bb51b701f25f16a21`.
- No production sketch, shared controller/event/receipt API, coin/relay admission, finance, signer, witness or migration source changed.
- P0 #177 poll-before-first-sample remains unresolved; keep coin and relay denied.
- #239, #254 and #283 remain protected OPEN/DRAFT/UNMERGED stacks.
- #385 duplicates older OPEN/DRAFT #299 and is based on #384@f47d95e while #384 has advanced to 2f727246. MASTER must select the canonical stack and refresh assignment/matrix pins. No rebase/retarget.
- Private Drive registry v11 is unavailable through the connected tool surface. No older snapshot was substituted.

## Next exact action

Revalidate the new documentation-head Poll and Full. MASTER selects the canonical timing PR (#299 versus #385) and refreshes role/matrix pins. HARDWARE makes no positive coin/relay admission change before CORE's authenticated controller/event contract and QA review.
