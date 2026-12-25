import unittest
from verification.reference_models.catalog import catalog
from backend.app.services.verifier import verify


class ProtocolTests(unittest.TestCase):
    def test_fifo_flags(self):
        for width in (4, 8):
            tests = catalog[f"{width}-bit FIFO"]["tests"]
            self.assertEqual(tests[0][1], 1 << width)
            self.assertEqual(tests[5][1] >> width, 2)
            self.assertEqual(tests[6][1], tests[5][1])
            self.assertNotEqual(tests[7][1], tests[6][1])
            self.assertEqual(tests[7][1] >> width, 2)

    def test_shift_wrap(self):
        for width in (4, 8, 16):
            for inputs, q, label in catalog[f"{width}-bit shift register"]["tests"]:
                self.assertLess(q, 2**width)
                if label == "Shift":
                    self.assertEqual(q & 1, inputs[-1])

    def test_formal_finds_unseen_fault(self):
        name = "4-bit shift register"
        code = catalog[name]["code"].replace(
            "else if (enable)", "else if (q == 4'd15) q <= 0; else if (enable)"
        )
        result = verify(name, code)
        self.assertEqual(result["passed"], len(result["rows"]))
        self.assertEqual(result["formal"]["status"], "Counterexample")
        self.assertTrue(result["formal"]["witness"])
