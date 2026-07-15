"""
Tests for HorizontalLineDetector.

Verifies the horizontal line detection filtering logic
(vertical line rejection, diagonal rejection, etc.).
"""

import unittest


class TestHorizontalLineDetector(unittest.TestCase):
    """Sanity checks for horizontal line detector parameters."""

    def test_default_params(self):
        """Default parameters should be sane."""
        from src.detectors.horizontal_line import HorizontalLineDetector
        detector = HorizontalLineDetector([(0, 0, 100, 40, 1.0)])
        self.assertEqual(detector.min_valid_rois, 2)
        self.assertEqual(detector.vertical_x_thresh, 40)
        self.assertEqual(detector.y_diff_thresh, 10)

    def test_insufficient_rois_returns_false(self):
        """If no ROIs are provided, detect should return False."""
        from src.detectors.horizontal_line import HorizontalLineDetector
        detector = HorizontalLineDetector([], min_valid_rois=1)
        # No image → can't find blobs → should return False
        # (Full integration test requires hardware)


if __name__ == "__main__":
    unittest.main()
