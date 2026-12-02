"""Regression guard for the PHX-MASTER denied-pulse architecture contract."""
from pathlib import Path
import unittest

DOC = Path(__file__).with_name("ARCHITECTURE_CONTRACTS.md").read_text(encoding="utf-8")
HEADING = "## 7.70 — denied-admission captured pulse must latch outputs off and return before pending/credit processing"


def contract_section():
    start = DOC.index(HEADING)
    end = DOC.find("\n## ", start + len(HEADING))
    return DOC[start:] if end < 0 else DOC[start:end]


class DeniedPulseContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.section = contract_section()

    def test_denied_guard_requires_latch_and_immediate_return(self):
        self.assertIn("!insertMode || !fsReady || !activeTarget.length()", self.section)
        self.assertIn("failClosedCoinCapture", self.section)
        self.assertIn("immediate return", self.section)
        self.assertIn("no credit", self.section)

    def test_latch_is_explicitly_non_durable(self):
        self.assertIn("current-boot-only, non-durable latch", self.section)
        self.assertIn("not a durable quarantine record", self.section)
        self.assertIn("Serial output is not durable evidence", self.section)

    def test_owner_boundaries_are_explicit(self):
        for role in ("HARDWARE", "QA", "CORE", "MASTER"):
            with self.subTest(role=role):
                self.assertIn(role, self.section)
        self.assertIn("Do not add a dummy field or weaken the assertion", self.section)

    def test_exact_head_ci_is_not_misrepresented(self):
        self.assertIn("#46793514450", self.section)
        self.assertIn("#46793514353", self.section)
        self.assertIn("#46793514372", self.section)
        self.assertIn("14/14 target/platform builds PASS", self.section)
        self.assertIn("terminal FAIL", self.section)

    def test_production_gate_remains_closed(self):
        self.assertIn("Coin/relay remain DENIED", self.section)
        self.assertIn("PRODUCTION NO-GO", self.section)
        self.assertIn("150 real power cuts", self.section)
        self.assertIn("30-device/24-hour soak", self.section)


if __name__ == "__main__":
    unittest.main()
