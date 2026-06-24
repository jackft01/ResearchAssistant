import unittest

from investment_intel.parse.schemas import EVENT_TYPES, ExtractedEvent


class EventSchemaTest(unittest.TestCase):
    def test_event_schema_accepts_planned_event_type(self):
        event = ExtractedEvent.from_dict(
            {
                "ticker": "aapl",
                "company_name": "Apple Inc.",
                "event_type": "product_launch",
                "claim": "Apple announced a product.",
                "event_date": "2024-01-02",
                "expected_date": None,
                "confirmation_status": "confirmed",
                "confidence_score": 0.8,
                "materiality_score": 0.5,
                "risk_score": 0.2,
                "risk_flags": [],
            }
        )

        self.assertEqual(event.ticker, "AAPL")
        self.assertIn(event.event_type, EVENT_TYPES)

    def test_event_schema_rejects_bad_scores(self):
        with self.assertRaises(ValueError):
            ExtractedEvent.from_dict(
                {
                    "ticker": "AAPL",
                    "event_type": "other",
                    "claim": "Test",
                    "confirmation_status": "unknown",
                    "confidence_score": 1.2,
                    "materiality_score": 0.5,
                    "risk_score": 0.2,
                }
            )


if __name__ == "__main__":
    unittest.main()
