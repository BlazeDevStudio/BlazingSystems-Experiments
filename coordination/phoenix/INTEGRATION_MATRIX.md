## PHX-MASTER UTC08 follow-up — first-pulse admission matrix

| Component | Current evidence | Disposition |
|---|---|---|
| HARDWARE #391 ISR queue | 20-count bounded queue; overflow surfaced; no per-edge timestamp/burst identity | SOURCE PRESENT / INCOMPLETE |
| HARDWARE #391 startup | ISR attach precedes deny-output call; Poll startup guard fails | CI FAIL |
| HARDWARE #391 controller parity | `config_revision` absent from both sketches; QA requires it | FULL FAIL |
| HARDWARE #391 paid pulse path | Idle poll denies before/after, discards response; consumer drops edges when `insertMode=false` | NO END-TO-END ADMISSION |
| HARDWARE #391 physical capture | No physical GPIO/coin-acceptor test | NOT TESTED |
| COE #26 | 205-path candidate, 103 outside explicit non-broad routes; workflows remain cancelled | FROZEN / NO STAGING |
| Production gates | Witness, crash-atomic state, reversible migration, native QA, power cuts, soak | NO-GO |

---

