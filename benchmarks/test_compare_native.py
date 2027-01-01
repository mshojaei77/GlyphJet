import unittest

from compare_native import summarize_pairs


class CompareNativeTests(unittest.TestCase):
    def test_summarizes_paired_latency_and_allocation_metrics(self) -> None:
        pairs = [
            {
                "baseline_over_candidate": 1.0,
                "baseline_ns": 10.0,
                "candidate_ns": 10.0,
                "baseline_allocs_per_iter": 5.0,
                "candidate_allocs_per_iter": 4.0,
                "baseline_heap_bytes_per_iter": 100.0,
                "candidate_heap_bytes_per_iter": 80.0,
            },
            {
                "baseline_over_candidate": 2.0,
                "baseline_ns": 20.0,
                "candidate_ns": 10.0,
                "baseline_allocs_per_iter": 7.0,
                "candidate_allocs_per_iter": 4.0,
                "baseline_heap_bytes_per_iter": 120.0,
                "candidate_heap_bytes_per_iter": 80.0,
            },
            {
                "baseline_over_candidate": 3.0,
                "baseline_ns": 30.0,
                "candidate_ns": 10.0,
                "baseline_allocs_per_iter": 9.0,
                "candidate_allocs_per_iter": 4.0,
                "baseline_heap_bytes_per_iter": 140.0,
                "candidate_heap_bytes_per_iter": 80.0,
            },
        ]

        result = summarize_pairs(pairs)

        self.assertEqual(result["pairs"], 3)
        self.assertEqual(result["baseline_over_candidate_ratio_median"], 2.0)
        self.assertEqual(result["baseline_process_median_ns"], 20.0)
        self.assertEqual(result["candidate_process_median_ns"], 10.0)
        self.assertEqual(result["baseline_allocs_per_iter_median"], 7.0)
        self.assertEqual(result["candidate_allocs_per_iter_median"], 4.0)
        self.assertEqual(result["baseline_heap_bytes_per_iter_median"], 120.0)
        self.assertEqual(result["candidate_heap_bytes_per_iter_median"], 80.0)


if __name__ == "__main__":
    unittest.main()
