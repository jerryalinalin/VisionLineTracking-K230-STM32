"""
ROI (Region of Interest) management utilities.

Provides scaling of ROI definitions from a reference resolution
(e.g., 320x240) to the actual camera resolution at runtime.
"""

from typing import List, Tuple

# Type alias for ROI: (x, y, w, h, weight)
ROI = Tuple[int, int, int, int, float]


class ROIManager:
    """
    Scale ROIs from a reference resolution to target resolution.

    Usage:
        rois_320 = [(0, 200, 320, 40, 0.7)]  # defined for 320x240
        manager = ROIManager(target_w=800, target_h=480)
        rois_800 = manager.scale_rois(rois_320)
    """

    def __init__(self, target_width: int, target_height: int) -> None:
        """
        Args:
            target_width: Target image width (e.g., camera width).
            target_height: Target image height (e.g., camera height).
        """
        self.target_width = target_width
        self.target_height = target_height

    def scale_rois(
        self,
        source_rois: List[ROI],
        source_width: int = 320,
        source_height: int = 240,
    ) -> List[ROI]:
        """
        Scale ROIs from source resolution to the configured target resolution.

        Args:
            source_rois: List of (x, y, w, h, weight) tuples.
            source_width: Reference width the source ROIs were defined for.
            source_height: Reference height the source ROIs were defined for.

        Returns:
            List of scaled (x, y, w, h, weight) tuples.
        """
        scaled = []
        for x, y, w, h, weight in source_rois:
            x_s = int(x * self.target_width / source_width)
            y_s = int(y * self.target_height / source_height)
            w_s = int(w * self.target_width / source_width)
            h_s = int(h * self.target_height / source_height)
            scaled.append((x_s, y_s, w_s, h_s, weight))
        return scaled
