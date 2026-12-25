from unittest import TestCase
from unittest.mock import patch
from backend.app.services.copilot import Brief, Question, extract, explain, changes
import json


class CopilotTests(TestCase):
    @patch("backend.app.services.copilot.complete")
    def test_contract(self, ask):
        for conflict, name, expected in [
            ("", "4-bit counter", "4-bit counter"),
            ("Different width", "4-bit counter", None),
            ("", "UART", None),
        ]:
            ask.return_value = {
                "text": json.dumps(
                    dict(
                        name=name,
                        questions=["Reset?"],
                        parameters={},
                        summary="counter",
                        conflict=conflict,
                    )
                )
            }
            response = extract(Brief(description="counter"))
            self.assertEqual(response["name"], expected)
            self.assertEqual(response["questions"], ["Reset?"])
        ask.return_value = {"text": "No JSON"}
        with self.assertRaises(ValueError):
            extract(Brief(description="counter"))

    @patch("backend.app.services.copilot.complete")
    def test_context(self, ask):
        explain(
            Question(
                name="XOR gate",
                mode="waveform",
                question="Why?",
                code="module dut",
                evidence="26 ns",
                history="previous question",
            )
        )
        prompt = ask.call_args.args[0]
        for term in ["26 ns", "module dut", "previous question", "Why?"]:
            self.assertIn(term, prompt)

    def test_diff(self):
        lines = changes("first\noriginal", "first\nreplacement")
        self.assertIn("-original", lines)
        self.assertIn("+replacement", lines)
