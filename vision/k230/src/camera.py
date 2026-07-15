"""
Camera and display initialization for K230/CanMV.

Provides a unified interface to start/stop the camera sensor
and display output (LCD, HDMI, or IDE virtual display).
"""

from media.sensor import Sensor
from media.display import Display
from media.media import MediaManager

# Display driver name -> Display class constant
_DISPLAY_DRIVERS = {
    "ST7701": Display.ST7701,   # 3.5-inch LCD
    "LT9611": Display.LT9611,   # HDMI output
    "VIRT":   Display.VIRT,     # IDE virtual display
}


def init_camera(
    width: int = 800,
    height: int = 480,
    pixformat: str = "RGB565",
    display_driver: str = "ST7701",
) -> Sensor:
    """
    Initialize camera sensor and display.

    Args:
        width: Camera capture width.
        height: Camera capture height.
        pixformat: Pixel format string ("RGB565" or "GRAYSCALE").
        display_driver: Display driver name ("ST7701", "LT9611", "VIRT").

    Returns:
        Initialized Sensor instance (already running).

    Raises:
        ValueError: If display_driver is unknown.
    """
    # --- Display ---
    driver = _DISPLAY_DRIVERS.get(display_driver)
    if driver is None:
        raise ValueError(
            f"Unknown display driver: {display_driver}. "
            f"Available: {list(_DISPLAY_DRIVERS.keys())}"
        )
    Display.init(driver, width=width, height=height, to_ide=True)

    # --- Sensor ---
    sensor = Sensor()
    sensor.reset()
    sensor.set_framesize(width=width, height=height)
    fmt = Sensor.RGB565 if pixformat == "RGB565" else Sensor.GRAYSCALE
    sensor.set_pixformat(fmt)

    MediaManager.init()
    sensor.run()

    return sensor


def deinit_display() -> None:
    """Release display resources."""
    Display.deinit()
