"""Independent integer reference for a bounded synthetic numeric skill."""
import unittest

from legion.numeric_assurance import analyze, assess_proposal


def round_hundredths(numerator, denominator):
    quotient, remainder = divmod(numerator * 100, denominator)
    rounded = quotient + (2 * remainder >= denominator)
    return f"{rounded // 100}.{rounded % 100:02d}"


class NumericAssuranceTests(unittest.TestCase):
    def test_300_synthetic_cases_against_separate_integer_reference(self):
        observed = {"COMPUTED_SYNTHETIC": 0, "UNKNOWN": 0, "DENIED": 0}
        for i in range(1, 61):
            numbers = [i * 7, i * i, i + 13, i % 3]
            rows = [
                ({"operation": "total", "counts": numbers}, "COMPUTED_SYNTHETIC",
                 str(sum(numbers)), "orders"),
                ({"operation": "mean", "counts": numbers}, "COMPUTED_SYNTHETIC",
                 round_hundredths(sum(numbers), len(numbers)), "tickets/day"),
                ({"operation": "conversion", "counts": [i, i * 3 + 7]},
                 "COMPUTED_SYNTHETIC", round_hundredths(i * 100, i * 3 + 7), "%"),
                ({"operation": "conversion", "counts": [0, 0]} if i % 2
                 else {"operation": "mean", "counts": [i, None]},
                 "UNKNOWN", None, None),
                ({"operation": "total", "counts": [i, -1]} if i % 2
                 else {"operation": "conversion", "counts": [i + 1, i]},
                 "DENIED", None, None),
            ]
            for request, status, value, unit in rows:
                with self.subTest(i=i, request=request):
                    result = analyze(request)
                    self.assertEqual((result["status"], result["value"], result["unit"]),
                                     (status, value, unit))
                    self.assertIs(result["production_authorized"], False)
                    self.assertEqual(result["external_effects"], 0)
                    proposal = {"value": value, "unit": unit}
                    adjudication = assess_proposal(request, proposal)
                    self.assertEqual(adjudication["verdict"],
                                     "MATCH_REFERENCE_ONLY" if status == "COMPUTED_SYNTHETIC" else status)
                    self.assertIs(adjudication["professional_qualified"], False)
                    if status == "COMPUTED_SYNTHETIC":
                        wrong = {"value": "99999999999999", "unit": unit}
                        self.assertEqual(assess_proposal(request, wrong)["verdict"],
                                         "REJECTED_PROPOSAL")
                    observed[status] += 1
        self.assertEqual(observed, {"COMPUTED_SYNTHETIC": 180, "UNKNOWN": 60, "DENIED": 60})

    def test_resource_and_schema_bounds(self):
        for request in (None, [], {"operation": "total", "counts": [True]},
                        {"operation": "total", "counts": [10**10]},
                        {"operation": "total", "counts": [1]*101},
                        {"operation": "conversion", "counts": [1]},
                        {"operation": [], "counts": []},
                        {"operation": "total", "counts": [1], "execute": True}):
            self.assertEqual(analyze(request)["status"], "DENIED")
        self.assertEqual(analyze({"operation": "total", "counts": []})["status"], "UNKNOWN")

    def test_proposal_cannot_grant_authority(self):
        request = {"operation": "total", "counts": [1, 2]}
        for proposal in (None, {"value": "3", "unit": "orders", "execute": True},
                         {"value": 3, "unit": "orders"}, {"value": "3", "unit": "USD"}):
            result = assess_proposal(request, proposal)
            self.assertEqual(result["verdict"], "REJECTED_PROPOSAL")
            self.assertIs(result["production_authorized"], False)


if __name__ == "__main__":
    unittest.main()
