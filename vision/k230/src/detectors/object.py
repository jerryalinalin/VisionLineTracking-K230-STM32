"""
Colored object (green block) detector.

Identifies green game blocks on the track and computes their
center offset relative to the camera for pickup targeting.
"""

from typing import List, Tuple


class ObjectDetector:
    """
    Detect a colored object (green block) and compute its pixel offset
    from the image center.

    Usage:
        detector = ObjectDetector(img_width=800, img_height=480)
        found, dx, dy = detector.detect_green_object(img)
    """

    def __init__(
        self,
        img_width: int = 800,
        img_height: int = 480,
        green_threshold: List[Tuple[int, ...]] = None,
        min_area: int = 100,
    ) -> None:
        """
        Args:
            img_width: Image width in pixels.
            img_height: Image height in pixels.
            green_threshold: LAB threshold for green, e.g.
                             [(L_min, L_max, A_min, A_max, B_min, B_max)].
            min_area: Minimum blob pixels/area to consider valid.
        """
        self.img_width = img_width
        self.img_height = img_height
        self.green_threshold = green_threshold or [(33, 63, -50, -15, 0, 40)]
        self.min_area = min_area

    def detect_green_object(self, img) -> Tuple[int, int, int]:
        """
        Find the largest green blob and compute its offset.

        Args:
            img: Camera frame (RGB565).

        Returns:
            Tuple (found, dx, dy):
                found: 1 if a green object was detected, else 0.
                dx:    Horizontal offset from center (px). Negative = left.
                dy:    Vertical offset from center (px). Negative = up.
        """
        blobs = img.find_blobs(
            self.green_threshold,
            pixels_threshold=self.min_area,
            area_threshold=self.min_area,
            merge=True,
        )

        if not blobs:
            return 0, 0, 0

        # Pick the largest blob as the target
        blob = max(blobs, key=lambda b: b.pixels())

        cx, cy = blob.cx(), blob.cy()
        dx = cx - (self.img_width // 2)
        dy = cy - (self.img_height // 2)

        return 1, dx, dy
