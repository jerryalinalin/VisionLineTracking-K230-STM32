"""
Tests for ObjectDetector.

Verifies the green object detection logic independently
from the camera hardware.
"""

import unittest


class TestObjectDetector(unittest.TestCase):
    """Sanity checks for object detection."""

    def test_default_threshold_not_none(self):
        """Default green threshold should be a non-empty list."""
        from src.detectors.object import ObjectDetector
        detector = ObjectDetector()
        self.assertIsNotNone(detector.green_threshold)
        self.assertGreater(len(detector.green_threshold), 0)

    def test_min_area_default(self):
        """Default minimum area should be 100."""
        from src.detectors.object import ObjectDetector
        detector = ObjectDetector()
        self.assertEqual(detector.min_area, 100)


if __name__ == "__main__":
    unittest.main()
