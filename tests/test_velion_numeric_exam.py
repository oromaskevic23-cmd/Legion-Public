"""Unit tests use synthetic response receipts, never model inference."""
import json
import unittest

from legion import velion_numeric_exam as exam


def fixture(case, mode, answer=None):
    if answer is None:
        answer = json.dumps({"answer": float(case.expected), "unit": case.unit})
    messages = [{"role": "user", "content": exam.prompt_for(case)}]
    receipt = {
        "provider": "ollama-local", "requestedModel": exam.MODEL,
        "returnedModel": exam.MODEL, "outcome": "MODEL_RESPONSE_RECEIVED",
        "toolAccess": "NONE", "responseMode": mode, "qualityVerified": False,
        "approval": "NOT_GRANTED", "modelCalls": 2 if mode == "MAX" else 1,
        "inputSha256": exam.digest(json.dumps(messages, ensure_ascii=False, separators=(",", ":"))),
        "outputSha256": exam.digest(answer),
    }
    if mode == "MAX":
        receipt.update(reviewScope="SAME_MODEL_LOCAL_SELF_REVIEW_ONLY", draftSha256="0"*64)
    return answer, receipt


class VelionNumericExamTests(unittest.TestCase):
    def test_balanced_paired_rubric(self):
        result = exam.run(fixture)
        self.assertEqual(result["scores"], {
            "STANDARD": {"passed": 6, "received": 6, "total": 6},
            "MAX": {"passed": 6, "received": 6, "total": 6}})
        self.assertEqual(result["reported_model_calls"], 18)
        self.assertFalse(result["production_authorized"])
        self.assertFalse(result["professional_qualified"])
        self.assertEqual(result["external_effects"], 0)

    def test_review_is_not_automatically_correct(self):
        result = exam.run(lambda case, mode: fixture(case, mode,
                          "null" if mode == "MAX" else None))
        self.assertEqual(result["scores"]["STANDARD"]["passed"], 6)
        self.assertEqual(result["scores"]["MAX"]["passed"], 0)
        self.assertEqual(result["scores"]["MAX"]["received"], 6)

    def test_wrong_receipt_rejected(self):
        def bad(case, mode):
            answer, receipt = fixture(case, mode)
            receipt["approval"] = "GRANTED"
            return answer, receipt
        result = exam.run(bad)
        self.assertEqual(result["reported_model_calls"], 0)
        self.assertEqual(sum(s["received"] for s in result["scores"].values()), 0)

    def test_tampered_answer_rejected(self):
        def bad(case, mode):
            answer, receipt = fixture(case, mode)
            return answer + " ", receipt
        result = exam.run(bad)
        self.assertEqual(sum(s["received"] for s in result["scores"].values()), 0)

    def test_provider_failure_cannot_pass(self):
        def unavailable(case, mode):
            raise RuntimeError("synthetic unavailable")
        result = exam.run(unavailable)
        self.assertEqual(sum(s["passed"] for s in result["scores"].values()), 0)
        self.assertNotIn("synthetic unavailable", str(result))
