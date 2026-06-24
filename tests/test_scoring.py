import unittest

from investment_intel.score.credibility import credibility_score
from investment_intel.score.opportunity import research_label


class ScoringTest(unittest.TestCase):
    def test_confirmed_source_gets_credibility_bonus(self):
        self.assertEqual(credibility_score(0.6, "confirmed"), 0.8)

    def test_high_risk_signal_is_ignored(self):
        self.assertEqual(research_label(confidence=0.9, materiality=0.9, risk=0.85), "Ignore")

    def test_balanced_strong_signal_is_research_candidate(self):
        self.assertEqual(
            research_label(confidence=0.8, materiality=0.7, risk=0.2),
            "Research Candidate",
        )


if __name__ == "__main__":
    unittest.main()
