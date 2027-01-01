import re
import unittest

from generate_workloads import make_workloads


class WorkloadGenerationTests(unittest.TestCase):
    def test_generates_deterministic_supported_workload_matrix(self) -> None:
        first = make_workloads()
        second = make_workloads()

        self.assertEqual(first, second)
        self.assertEqual(
            set(first),
            {
                "tiny-simple",
                "literal-large",
                "literal-fragmented",
                "type0-literal-composite",
                "type0-sparse-cmap",
                "type0-dense-cmap",
                "shared-font",
                "multiple-fonts",
                "uncompressed-content",
                "compressed-content",
                "repeated-forms",
                "large-pages",
                "shared-font-distinct-resources",
                "bounded-rejection",
            },
        )

        for name, (pdf, gold) in first.items():
            with self.subTest(workload=name):
                self.assertTrue(pdf.startswith(b"%PDF-1.4\n"))
                if name == "bounded-rejection":
                    self.assertIsNone(gold)
                else:
                    self.assertIsNotNone(gold)
                    self.assertTrue(gold.endswith(b"\n\x0c"))

    def test_positive_fixture_gold_tracks_declared_workload_shape(self) -> None:
        workloads = make_workloads()

        self.assertEqual(workloads["tiny-simple"][1], b"GlyphJet\n\x0c")
        self.assertEqual(
            workloads["literal-large"][1],
            b"A" * 1024 + b"\n\x0c",
        )
        self.assertEqual(
            workloads["literal-fragmented"][0].count(b"(A) Tj"),
            1024,
        )
        self.assertEqual(
            workloads["type0-literal-composite"][0].count(b"beginbfchar"),
            2,
        )
        self.assertIn(
            b"BT /F1 12 Tf (\x01\x80\x01\x81",
            workloads["type0-literal-composite"][0],
        )
        self.assertEqual(
            workloads["type0-literal-composite"][1],
            workloads["type0-dense-cmap"][1],
        )
        self.assertEqual(workloads["type0-sparse-cmap"][0].count(b"beginbfchar"), 1)
        self.assertEqual(workloads["type0-dense-cmap"][0].count(b"beginbfchar"), 2)
        self.assertNotIn(b"/Filter /FlateDecode", workloads["uncompressed-content"][0])
        self.assertIn(b"/Filter /FlateDecode", workloads["compressed-content"][0])
        self.assertEqual(
            workloads["uncompressed-content"][1],
            workloads["compressed-content"][1],
        )
        self.assertEqual(len(workloads["large-pages"][1].split(b"\n\x0c")) - 1, 128)
        self.assertEqual(len(workloads["repeated-forms"][1].split(b"\xd9\x85")) - 1, 128)
        self.assertEqual(workloads["large-pages"][0].count(b"/Resources 6 0 R"), 128)
        shared_font, shared_gold = workloads["shared-font-distinct-resources"]
        self.assertEqual(shared_font.count(b"/Font << /F1 5 0 R >>"), 128)
        resource_ids = re.findall(rb"/Resources (\d+) 0 R", shared_font)
        self.assertEqual(len(resource_ids), 128)
        self.assertEqual(len(set(resource_ids)), 128)
        self.assertEqual(shared_gold, ("\u0645\n\x0c" * 128).encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
