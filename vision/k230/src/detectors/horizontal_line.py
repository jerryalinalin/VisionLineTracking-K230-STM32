"""
Horizontal (transverse) stop line detector.

Scans multiple column-wise ROIs to detect black lines running
horizontally across the track, while rejecting vertical lines
and diagonal noise.

Used to signal the robot to stop at designated line markings.
"""

import math
from typing import List, Tuple


class HorizontalLineDetector:
    """
    Detect transverse black lines across the track.

    Scans several column ROIs; if enough ROIs contain a black blob
    and the blobs are aligned horizontally, a valid stop line is
    considered present.

    Usage:
        detector = HorizontalLineDetector(rois, img_width=800, img_height=480)
        found = detector.detect(img)  # True / False
    """

    def __init__(
        self,
        rois: List[Tuple[int, int, int, int, float]],
        img_width: int = 800,
        img_height: int = 480,
        black_threshold: List[Tuple[int, ...]] = None,
        min_valid_rois: int = 2,
        vertical_x_thresh: int = 40,
        y_diff_thresh: int = 10,
        max_angle: float = 10.0,
    ) -> None:
        """
        Args:
            rois: List of (x, y, w, h, weight) — column ROIs to scan.
            img_width: Image width in pixels.
            img_height: Image height in pixels.
            black_threshold: LAB threshold for black line.
            min_valid_rois: Minimum ROIs that must detect black to confirm.
            vertical_x_thresh: If cx spread < this, reject as vertical line.
            y_diff_thresh: If cy spread > this, reject as diagonal noise.
            max_angle: Reject lines tilted more than this (degrees).
        """
        self.rois = rois
        self.img_width = img_width
        self.img_height = img_height
        self.black_threshold = black_threshold or [(7, 30, -10, 6, -15, 7)]
        self.min_valid_rois = min_valid_rois
        self.vertical_x_thresh = vertical_x_thresh
        self.y_diff_thresh = y_diff_thresh
        self.max_angle = max_angle

    def detect(self, img) -> bool:
        """
        Run horizontal line detection.

        Args:
            img: Camera frame (RGB565).

        Returns:
            True if a horizontal line is detected, False otherwise.
        """
        cx_list: List[float] = []
        cy_list: List[float] = []
        weights: List[float] = []
        weighted_x_sum = 0.0
        weight_sum = 0.0

        for x, y, w, h, wt in self.rois:
            blobs = img.find_blobs(
                self.black_threshold,
                roi=(x, y, w, h),
                merge=True,
            )
            if not blobs:
                continue

            b = max(blobs, key=lambda b: b.pixels())
            cx_list.append(b.cx())
            cy_list.append(b.cy())
            weights.append(wt)
            weighted_x_sum += b.cx() * wt
            weight_sum += wt

        # Not enough ROIs detected → no line
        if len(cx_list) < self.min_valid_rois:
            return False

        # Reject vertical lines: all blobs have similar cx
        if max(cx_list) - min(cx_list) < self.vertical_x_thresh:
            return False

        # Reject diagonal stripes: cy varies too much
        if max(cy_list) - min(cy_list) > self.y_diff_thresh:
            return False

        # Reject extreme tilt
        center_x = weighted_x_sum / weight_sum
        x_offset = center_x - (self.img_width / 2)
        angle = math.degrees(math.atan2(x_offset, self.img_height / 2))
        if abs(angle) > self.max_angle:
            return False

        return True
