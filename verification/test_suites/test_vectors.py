from verification.reference_models.catalog import catalog
import unittest, json, pathlib


class Tests(unittest.TestCase):
    def test_truth_tables(self):
        for d in catalog.values():
            if not d["clock"]:
                self.assertEqual(
                    len({tuple(t[0]) for t in d["tests"]}),
                    2 ** sum(d["inputs"].values()),
                )

    def test_contracts(self):
        self.assertEqual(
            json.loads(
                pathlib.Path("benchmarks/specifications/contracts.json").read_text()
            ),
            {k: d["spec"] for k, d in catalog.items()},
        )
