"""
Smoothed FPS (frames-per-second) counter.

Provides a rolling-average FPS to avoid fluctuations from
individual frame time spikes showing up in the display.
"""

import time


class FPSCounter:
    """
    Simple FPS tracker with a rolling window for smoothing.

    Usage:
        fps = FPSCounter(window_size=10)
        while True:
            avg = fps.tick()
            print(f"{avg:.2f} FPS")
    """

    def __init__(self, window_size: int = 10) -> None:
        """
        Args:
            window_size: Number of recent samples to average (default 10).
        """
        self.window_size = window_size
        self._clock = time.clock()
        self._fps_samples = []

    def tick(self) -> float:
        """
        Record one frame and return the smoothed FPS.

        Returns:
            Rolling-average FPS (float), or 0.0 if no samples yet.
        """
        self._clock.tick()
        fps = max(self._clock.fps(), 0)
        self._fps_samples.append(fps)
        if len(self._fps_samples) > self.window_size:
            self._fps_samples.pop(0)
        if not self._fps_samples:
            return 0.0
        return sum(self._fps_samples) / len(self._fps_samples)
