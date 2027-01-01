import importlib.util
import tempfile
import unittest
from pathlib import Path

from generate_workloads import make_workloads
from pypdf_baseline import extract_bytes, run


HAS_PYPDF = importlib.util.find_spec("pypdf") is not None


@unittest.skipUnless(HAS_PYPDF, "pypdf is an optional development benchmark")
class PypdfBaselineTests(unittest.TestCase):
    def test_adapter_matches_exact_gold_for_supported_workload_subset(self) -> None:
        workloads = make_workloads()

        for name, (pdf, gold) in workloads.items():
            if gold is None or name == "repeated-forms":
                continue
            with self.subTest(workload=name):
                self.assertEqual(extract_bytes(pdf), gold)

    def test_benchmark_rejects_nonmatching_gold(self) -> None:
        pdf, _ = make_workloads()["tiny-simple"]
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "input.pdf"
            gold_path = Path(directory) / "wrong.gold"
            pdf_path.write_bytes(pdf)
            gold_path.write_bytes(b"not the extraction output")

            with self.assertRaisesRegex(ValueError, "differs from gold"):
                run(pdf_path, gold_path, samples=1, iterations=1)


if __name__ == "__main__":
    unittest.main()
