import unittest, os
from unittest.mock import patch
from backend.app.services.agnes_service import agnes
from backend.app.services.waveform_parser import transitions
from backend.app.services.verifier import verify


class ServiceTests(unittest.TestCase):
    def test_missing_key(self):
        with patch.dict(os.environ, AGNES_API_KEY=""):
            with self.assertRaisesRegex(ValueError, "offline"):
                agnes("Full adder", "")

    def test_guard(self):
        with self.assertRaises(ValueError):
            verify("Full adder", "$finish;")

    def test_vcd(self):
        self.assertEqual(
            transitions("$var wire 1 ! a $end\n#5000\n1!")[0]["events"], [[5, "1"]]
        )
