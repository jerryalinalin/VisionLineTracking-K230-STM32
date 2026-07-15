"""
Tests for LineDetector.

These tests verify the detection logic using synthetic or
recorded images. Since CanMV hardware is not available in
a standard Python environment, they serve as documentation
and smoke tests rather than fully automated CI checks.
"""

import unittest


class TestLineDetector(unittest.TestCase):
    """Sanity checks for line detection logic."""

    def test_weight_sum_nonzero(self):
        """ROI weight sum must be > 0 to avoid division by zero."""
        from src.detectors.line import LineDetector
        rois = [(0, 0, 320, 40, 0.5), (0, 50, 320, 40, 0.5)]
        detector = LineDetector(rois, [(0, 30, -128, 127, -128, 127)], img_width=320)
        self.assertGreater(detector.weight_sum, 0)

    def test_empty_rois_no_crash(self):
        """Detector should handle empty ROI list gracefully."""
        from src.detectors.line import LineDetector
        detector = LineDetector([], [(0, 30, -128, 127, -128, 127)], img_width=320)
        self.assertGreater(detector.weight_sum, 0)  # epsilon fallback


if __name__ == "__main__":
    unittest.main()
