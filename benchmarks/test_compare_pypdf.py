import importlib.util
import unittest
import tempfile
from pathlib import Path

from compare_pypdf import compare_workload, summarize_pairs
from generate_workloads import make_workloads

HAS_PYPDF = importlib.util.find_spec("pypdf") is not None


class ComparePypdfTests(unittest.TestCase):
    def test_summarizes_paired_ratios_and_engine_medians(self) -> None:
        pairs = [
            {"pypdf_over_glyphjet": 1.0, "pypdf_ns": 10.0, "glyphjet_ns": 10.0},
            {"pypdf_over_glyphjet": 2.0, "pypdf_ns": 20.0, "glyphjet_ns": 10.0},
            {"pypdf_over_glyphjet": 3.0, "pypdf_ns": 30.0, "glyphjet_ns": 10.0},
        ]

        result = summarize_pairs(pairs)

        self.assertEqual(result["pairs"], 3)
        self.assertEqual(result["pypdf_over_glyphjet_ratio_median"], 2.0)
        self.assertEqual(result["ratio_p10"], 1.0)
        self.assertEqual(result["ratio_p90"], 3.0)
        self.assertEqual(result["pypdf_process_median_ns"], 20.0)
        self.assertEqual(result["glyphjet_process_median_ns"], 10.0)

    @unittest.skipUnless(HAS_PYPDF, "pypdf is an optional development benchmark")
    def test_mismatching_output_is_marked_ineligible_before_timing(self) -> None:
        pdf, _ = make_workloads()["tiny-simple"]
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "input.pdf"
            gold_path = Path(directory) / "wrong.gold"
            pdf_path.write_bytes(pdf)
            gold_path.write_bytes(b"not the extraction output")

            result = compare_workload(
                pdf_path,
                gold_path,
                Path(directory) / "missing-glyphjet.exe",
                runs=1,
                samples=1,
                iterations=1,
                timeout=5,
            )

        self.assertFalse(result["eligible"])
        self.assertIn("differs from gold", result["diagnostic"])


if __name__ == "__main__":
    unittest.main()
