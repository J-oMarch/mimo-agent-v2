"""End-to-end pipeline test."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from code_reviewer.pipeline import ReviewPipeline


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.output_dir = tempfile.mkdtemp(prefix="review_test_")

    def tearDown(self):
        shutil.rmtree(self.output_dir, ignore_errors=True)

    def test_local_pipeline_with_sample(self):
        """Run the pipeline on sample code in local mode (no API key)."""
        sample_dir = str(Path(__file__).resolve().parent.parent / "examples" / "sample_code")
        pipeline = ReviewPipeline()  # No API key — local mode
        result = pipeline.run(sample_dir, self.output_dir, title="Test Review")

        # Should complete without error
        self.assertNotIn("error", result)
        self.assertGreater(result["files_reviewed"], 0)
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)
        self.assertFalse(result["ai_used"])

        # Reports should exist
        report_md = Path(self.output_dir) / "review_report.md"
        report_json = Path(self.output_dir) / "review_scores.json"
        self.assertTrue(report_md.exists(), "review_report.md should exist")
        self.assertTrue(report_json.exists(), "review_scores.json should exist")

        # JSON should be valid
        scores = json.loads(report_json.read_text())
        self.assertIn("total_score", scores)
        self.assertIn("file_scores", scores)

    def test_empty_path(self):
        """Pipeline should handle empty/nonexistent paths gracefully."""
        pipeline = ReviewPipeline()
        result = pipeline.run("/nonexistent/path/xyz", self.output_dir)
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
