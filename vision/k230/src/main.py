"""
Main entry point for Vision Line Tracking on CanMV K230.

Initialises all modules and runs the main control loop:
    1. Capture frame from camera
    2. Run line patrol (weighted multi-ROI detection)
    3. Run optional green object detection
    4. Run optional horizontal stop-line detection
    5. Send combined results over UART
    6. Display FPS and visual overlays

Hardware required:
    - CanMV K230 (or compatible) development board
    - Camera module (OV5640 or similar)
    - 3.5-inch LCD (ST7701) or HDMI display
"""

import time
from machine import UART, Pin, FPIOA

from src.config import (
    LCD_WIDTH,
    LCD_HEIGHT,
    DISPLAY_DRIVER,
    CAMERA_WIDTH,
    CAMERA_HEIGHT,
    CAMERA_FORMAT,
    BLACK_THRESHOLD_LAB,
    GREEN_THRESHOLD_LAB,
    MIN_BLOB_AREA,
    ORIGINAL_LINE_ROIS,
    ORIGINAL_HLINE_ROIS,
    HORIZONTAL_LINE,
    FPS_SMOOTHING_WINDOW,
    UART_ID,
    BAUDRATE,
    UART_TX_PIN,
    UART_RX_PIN,
    UART_OUTPUT_INTERVAL_MS,
)
from src.camera import init_camera
from src.detectors import LineDetector, ObjectDetector, HorizontalLineDetector
from src.comm import UARTSender
from src.utils import ROIManager, FPSCounter


def _init_uart() -> UART:
    """Configure UART pins and return a UART instance."""
    fpioa = FPIOA()
    fpioa.set_function(UART_TX_PIN, FPIOA.UART1_TXD, oe=1)
    fpioa.set_function(UART_RX_PIN, FPIOA.UART1_RXD, ie=1)
    uart = UART(UART_ID, BAUDRATE)
    return uart


class LineFollowerApp:
    """
    Main application — wires all components together.

    Usage:
        app = LineFollowerApp()
        app.run()
    """

    def __init__(self) -> None:
        # --- Camera & Display ---
        self.sensor = init_camera(
            width=CAMERA_WIDTH,
            height=CAMERA_HEIGHT,
            pixformat=CAMERA_FORMAT,
            display_driver=DISPLAY_DRIVER,
        )

        # --- UART ---
        self.uart = _init_uart()

        # --- ROI scaling ---
        roi_mgr = ROIManager(CAMERA_WIDTH, CAMERA_HEIGHT)
        self.line_rois = roi_mgr.scale_rois(ORIGINAL_LINE_ROIS)
        self.hline_rois = roi_mgr.scale_rois(
            ORIGINAL_HLINE_ROIS,
            source_width=CAMERA_WIDTH,
            source_height=CAMERA_HEIGHT,
        )

        # --- Detectors ---
        self.line_detector = LineDetector(
            self.line_rois,
            BLACK_THRESHOLD_LAB,
            img_width=CAMERA_WIDTH,
            debug=True,
        )
        self.object_detector = ObjectDetector(
            img_width=CAMERA_WIDTH,
            img_height=CAMERA_HEIGHT,
            green_threshold=GREEN_THRESHOLD_LAB,
            min_area=MIN_BLOB_AREA,
        )
        self.hline_detector = HorizontalLineDetector(
            self.hline_rois,
            img_width=CAMERA_WIDTH,
            img_height=CAMERA_HEIGHT,
            black_threshold=BLACK_THRESHOLD_LAB,
            **HORIZONTAL_LINE,
        )

        # --- FPS ---
        self.fps_counter = FPSCounter(window_size=FPS_SMOOTHING_WINDOW)

        # --- UART sender ---
        self.uart_sender = UARTSender(self.uart, max_offset=CAMERA_WIDTH // 2)

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Capture → detect → send → display, looping forever."""
        last_output = time.ticks_ms()

        from media.display import Display

        while True:
            avg_fps = self.fps_counter.tick()
            img = self.sensor.snapshot()

            # --- Detection ---
            _, offset, angle = self.line_detector.find_line_center(img)

            found_obj, obj_dx, obj_dy = self.object_detector.detect_green_object(img)

            found_hline = self.hline_detector.detect(img)

            # --- Draw FPS overlay ---
            fps_text = f"FPS: {avg_fps:.2f}"
            text_w = len(fps_text) * 12
            img.draw_string_advanced(
                LCD_WIDTH - text_w - 2, 2, 20, fps_text,
                color=(255, 255, 255),
            )

            # --- Send UART data at limited rate (10 Hz default) ---
            now = time.ticks_ms()
            if time.ticks_diff(now, last_output) > UART_OUTPUT_INTERVAL_MS:
                last_output = now
                self.uart_sender.send_combined_data(
                    angle, offset,
                    bool(found_obj), obj_dx, obj_dy,
                    found_hline,
                )

            # --- Show ---
            Display.show_image(img)


if __name__ == "__main__":
    app = LineFollowerApp()
    app.run()
