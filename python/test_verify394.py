"""Run from this directory: python -m unittest -v."""

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import verify394 as v


class TestVerification(unittest.TestCase):
    def test_finite_against_original(self):
        result = v.verify_finite()
        with (v.HERE / "original/python-verification.json").open(encoding="utf-8") as source:
            reported = json.load(source)
        # All originally reported values, including the matching produced by
        # its deterministic search, agree with the independent verifier.
        self.assertEqual({key: result[key] for key in reported}, reported)

    def test_original_replay(self):
        proc = subprocess.run([sys.executable, str(v.HERE / "original/verify394.py")],
                              check=True, capture_output=True, text=True)
        saved = json.loads((v.HERE / "original/python-verification.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(proc.stdout), saved)

    def test_all_family_samples(self):
        for r in range(1, 31):
            with self.subTest(r=r):
                stats = v.verify_chain(r)
                self.assertEqual(stats["excess"], r // 2)

    def test_chain_dp_against_generic_exhaustion(self):
        for r in range(1, 3):
            self.assertEqual(v.chain_domination_histogram(r), v.domination_histogram(v.construct_family(r)))

    def test_binary_but_nonsymmetric_matrix_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            with v.MATRIX_FILE.open(encoding="utf-8", newline="") as source:
                rows = list(csv.reader(source))
            rows[1][3] = "0"  # remove the arc a1 -> c1, but keep c1 -> a1
            with path.open("w", encoding="utf-8", newline="") as target:
                csv.writer(target).writerows(rows)
            with self.assertRaisesRegex(ValueError, "not symmetric"):
                v.read_matrix(path)

    def test_simple_graph_checks(self):
        with self.assertRaisesRegex(ValueError, "loop"):
            v.Graph(("v",), (1,))
        with self.assertRaisesRegex(ValueError, "duplicate edge"):
            v.Graph.from_edges(("u", "v"), [(0, 1), (1, 0)])


if __name__ == "__main__":
    unittest.main()
