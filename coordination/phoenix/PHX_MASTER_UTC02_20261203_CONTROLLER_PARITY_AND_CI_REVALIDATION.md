# PHX-MASTER UTC02 — controller parity contract and current CI revalidation

**Observed:** 2026-12-03T02:35Z  
**Role:** PHX-MASTER — coordination, architecture contract and integration evidence only  
**Execution mode:** ordinary GitHub connector operations; STRICT NO CODEX.

## Scope and starting control-plane state

Re-read CONTROL PLANE issue #172, cleanup issue #266, Master PR #288 and its changed-path list, the Master ownership routing manifest, current relevant role PR records, COE main and COE PR #26. The latest prior Master checkpoint visible in #172 was UTC01 at commit `ec10842cc2e6aa8dd5ebaa19fd23d1914881574e`; no UTC02 Master checkpoint existed before this run. PR #288 remained OPEN / DRAFT / UNMERGED at last read. Its current changed-path list contains 377 paths, all under `coordination/phoenix/`; zero out-of-scope paths.

Live refs confirmed:
- Experiments main: `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`
- Active v0.6 audit foundation: `2fbd2475e9f54878c316fa7cea2f228386b0e859`
- Legacy development: `aad3aade72c1156eecba1fed30907c6d0283b2c5`
- COE main: `a6513ab4412b4c014eee2863e45cbe32d06cb243`
- COE #26 candidate: `b382d233ff06c8791b1028bed3c617cc7b670d12`

The live ownership manifest `coordination/phoenix/OWNERSHIP_ROUTES.json` was read back. It remains 11 routes, `DRAFT_REVIEW_ONLY`, Master destination null, and COE candidate separately pinned. No route was changed.

## Source-exact controller parity finding

The active v0.6 test file `experiment/openwrt/BlazePwifi/tests/controllers.sh` at the active foundation branch has blob `53a7af25fdee9a650e10e870c4204e0fb43239c6`. It requires the literal `config_revision` token in both sketches.

At HARDWARE #400 source/test commit `ccb9a2665d55836c151c043ddba38c512fe0720d`, exact candidate sketch blobs are:
- ESP8266 `bb3198137dc85156c5b6cf9a2292b54419fee900`
- ESP32 `6e2b8a95d1c9cffe385ced7fde6a7fa9f1cb4658`

Static source inspection counted zero `config_revision` occurrences and zero `config_auth` / `response_sig` references in each candidate sketch; each retains an `applyRemoteConfig` symbol. This reproduces the lexical mismatch with the current v0.6 parity script. It does **not** prove protocol incompatibility or correctness by itself. The source/test SHA is distinct from the PR documentation HEAD.

The current docs-head #400 run set at `169f4981b9435ccaca5be25c1e68254103ead1fd`:
- Poll [#46990152310](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152310): SUCCESS.
- Native synthetic [#46990152443](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152443): SUCCESS, LAB only.
- Full [#46990152379](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379): FAILURE. Validation job [143854794569](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379/job/143854794569) failed at Controller protocol parity, step 14. Handover freshness, HND-0700, CI-0701 and preceding validations passed. ESP8266, ESP32, Android and all 14/14 target/platform jobs passed. Downstream update, simulation, signing, candidate and publication jobs were skipped.
- Source-only Poll [#46988877464](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46988877464) passed; the associated Native and Build runs were cancelled as the documentation branch advanced.

CORE #252 exact head `c82705f2de865c89ab733b10efa84f26f56a5cc4` has Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) SUCCESS. That build does not establish the missing independent authenticated controller response contract or protected freshness witness.

## Ownership and next action

- PHX-CORE owns the authenticated register/poll response schema, canonical signed bytes, key identity, freshness/anti-replay binding and golden vectors.
- PHX-QA owns replacing the stale lexical positive-presence assertion with independent negative/semantic tests; do not weaken the test or add placeholder fields.
- PHX-HARDWARE owns its firmware consumers and reruns after the producer contract and QA tests are reviewed.
- PHX-MASTER owns only this cross-role contract/evidence record. No subsystem source was edited.

## COE and registry boundary

COE main and PR #26 remain pinned at the refs above. PR #26 remains frozen; no destination staging, copy, move, overwrite or migration was performed. The existing intake/test/license/route discrepancies remain unresolved and were not re-counted in this run. The private canonical Drive registry v11 and newer corrections were not recovered. The Library search found the November production checkpoint referencing v11 plus older registry snapshots, not the canonical v11 bytes. No older snapshot was substituted and no private IDs/data were published.

## Documentation and governance limits

- Repository `AGENTS.md` was read. Root `README_FIRST` and a separate `COMMUNICATION_PROTOCOL` file were not found by repository path/code search; the uploaded master prompt's embedded BLAZE-COMMS/1 contract was followed.
- Cleanup #266 remains OPEN; Master canonical/duplicate/dead-code inventory remains incomplete and its checkbox stays unchecked.
- Current repository protection/ruleset authority was not verified.
- Master test suite was NOT RUN. Master exact-head Actions were not returned. This report records source inspection and existing CI only, not a new test execution.
- No Google Drive read connector was available for the canonical private registry.

## Release classification

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified. No merge, release, flash, secret provisioning, real payment operation, financial migration or physical test occurred.
