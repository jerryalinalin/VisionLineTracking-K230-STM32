"""
Black line patrol detector.

Scans multiple weighted ROIs to find the black line on the track,
computes a weighted centroid, and derives offset & angle for
motor control feedback.
"""

import math
from typing import List, Optional, Tuple

# Type alias for ROI: (x, y, w, h, weight)
ROI = Tuple[int, int, int, int, float]


class LineDetector:
    """
    Multi-ROI black line detector with weighted centroid fusion.

    The detector scans several horizontal strips (ROIs) in the image.
    Each ROI votes on where the line is; votes are weighted so that
    near ROIs dominate (responsive control) and far ROIs provide trend.

    Usage:
        detector = LineDetector(rois, black_threshold, img_width=800)
        cx, offset, angle = detector.find_line_center(img)
    """

    def __init__(
        self,
        rois: List[ROI],
        black_threshold: List[Tuple[int, ...]],
        img_width: int = 800,
        debug: bool = False,
    ) -> None:
        """
        Args:
            rois: List of (x, y, w, h, weight) tuples.
            black_threshold: LAB threshold(s) for black line detection,
                             e.g. [(L_min, L_max, A_min, A_max, B_min, B_max)].
            img_width: Image width in pixels (used for offset calculation).
            debug: If True, draw detection overlays on the image.
        """
        self.rois = rois
        self.black_threshold = black_threshold
        self.img_width = img_width
        self.center_x = img_width // 2
        self.debug = debug
        self.weight_sum = max(sum(r[4] for r in rois), 1e-6)

    def find_line_center(
        self, img
    ) -> Tuple[Optional[float], Optional[float], Optional[float]]:
        """
        Detect the black line in each ROI and compute the fused result.

        Args:
            img: Camera frame (RGB565, required by find_blobs).

        Returns:
            Tuple (cx, offset, angle):
                cx:     Weighted centroid x-coordinate (image coordinates).
                offset: Deviation from image center (px). Negative = left.
                angle:  Approximate line angle (degrees). Positive = right.
            Returns (None, None, None) if no line found in any ROI.
        """
        centroid_sum = 0.0
        found = False

        for x, y, w, h, weight in self.rois:
            blobs = img.find_blobs(
                self.black_threshold,
                roi=(x, y, w, h),
                merge=True,
            )

            if blobs:
                found = True
                blob = max(blobs, key=lambda b: b.pixels())
                centroid_sum += blob.cx() * weight

                if self.debug:
                    img.draw_rectangle(blob.rect(), color=(0, 255, 0))
                    img.draw_cross(blob.cx(), blob.cy(), color=(255, 0, 0))
            else:
                if self.debug:
                    img.draw_rectangle((x, y, w, h), color=(255, 0, 0))

        if not found:
            return None, None, None

        line_cx = centroid_sum / self.weight_sum
        offset = line_cx - self.center_x

        # Map pixel offset to an approximate angle for motor control.
        # The denominator (img_width / 3) is an empirical scaling factor.
        angle = math.degrees(math.atan(offset / (self.img_width / 3)))

        return line_cx, offset, angle


class AdaptiveLineDetector(LineDetector):
    """
    Line detector variant that computes a per-ROI adaptive binary threshold
    from the local region statistics, improving robustness under varying
    lighting conditions.
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        # Note: adaptive mode uses grayscale binary threshold internally,
        # even though the parent's black_threshold is in LAB format.
        # This detector is suited for grayscale camera mode.

    @staticmethod
    def _adaptive_threshold(img, roi: ROI) -> Tuple[int, int]:
        """
        Derive a binary threshold based on the mean luminance in the ROI.

        Args:
            img: Current camera frame.
            roi: (x, y, w, h) region.

        Returns:
            (lower, upper) grayscale threshold tuple.
        """
        stats = img.get_statistics(roi=roi[:4], bins=32)
        mean = stats.mean()  # Grayscale mean
        return (0, int(mean * 0.7))

    def find_line_center(self, img):
        """Override: compute per-ROI adaptive threshold before blob search."""
        centroid_sum = 0.0
        found = False

        for x, y, w, h, weight in self.rois:
            threshold = self._adaptive_threshold(img, (x, y, w, h))
            blobs = img.find_blobs([threshold], roi=(x, y, w, h), merge=True)

            if blobs:
                found = True
                blob = max(blobs, key=lambda b: b.pixels())
                centroid_sum += blob.cx() * weight

                if self.debug:
                    img.draw_rectangle(blob.rect(), color=(0, 255, 0))
                    img.draw_cross(blob.cx(), blob.cy(), color=(255, 0, 0))
            else:
                if self.debug:
                    img.draw_rectangle((x, y, w, h), color=(255, 0, 0))

        if not found:
            return None, None, None

        line_cx = centroid_sum / self.weight_sum
        offset = line_cx - self.center_x
        angle = math.degrees(math.atan(offset / (self.img_width / 3)))
        return line_cx, offset, angle
