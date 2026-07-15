"""
Configuration module for Vision Line Tracking on K230/CanMV.

All tunable parameters in one place — thresholds, ROIs, UART settings, etc.
Adjust values here to adapt to different tracks, lighting conditions, or hardware.
"""

# ============================================================
# Display
# ============================================================
LCD_WIDTH = 800
LCD_HEIGHT = 480
# LCD panel driver: ST7701 (3.5 inch), LT9611 (HDMI), or VIRT (IDE)
DISPLAY_DRIVER = "ST7701"  # Options: "ST7701", "LT9611", "VIRT"

# ============================================================
# Camera
# ============================================================
CAMERA_WIDTH = 800
CAMERA_HEIGHT = 480
CAMERA_FORMAT = "RGB565"  # RGB565 required for LAB color detection

# ============================================================
# Color Thresholds (LAB color space)
# ============================================================
# Format: (L_min, L_max, A_min, A_max, B_min, B_max)
# Adjust these values based on your track's lighting conditions.

# Black line threshold (LAB) — used for line patrol & horizontal line detection
BLACK_THRESHOLD_LAB = [(7, 30, -10, 6, -15, 7)]

# Green object block threshold (LAB)
GREEN_THRESHOLD_LAB = [(33, 63, -50, -15, 0, 40)]

# Minimum pixels/area for a valid blob
MIN_BLOB_AREA = 100

# ============================================================
# Line Patrol ROIs
# ============================================================
# ROI format: (x, y, w, h, weight)
# These are defined for the original 320x240 coordinate system
# and will be scaled to actual camera resolution at runtime.
#
# Strategy: near-the-bottom ROIs have higher weight for responsive control,
#           top ROIs have lower weight for trend reference only.
ORIGINAL_LINE_ROIS = [
    (0, 210, 320, 40, 0.7),  # Bottom: closest to robot, highest weight
    (0, 140, 320, 40, 0.5),  # Mid-bottom: smooths angle transitions
    (0,  70, 320, 40, 0.3),  # Mid-top: direction reference
    (0,   0, 320, 40, 0.1),  # Top: far-ahead trend, lowest weight
]

# ============================================================
# Horizontal Line Detection ROIs
# ============================================================
# Multi-column scanning to detect transverse lines across the track.
ORIGINAL_HLINE_ROIS = [
    (  0, 100, 200, 40, 0.4),  # Left column
    (200, 100, 200, 40, 0.6),  # Mid-left column
    (400, 100, 200, 40, 0.6),  # Mid-right column
    (600, 100, 200, 40, 0.4),  # Right column
]

# ============================================================
# Horizontal Line Detection Parameters
# ============================================================
HORIZONTAL_LINE = {
    "min_valid_rois": 2,       # Minimum number of ROIs detecting black to confirm
    "vertical_x_thresh": 40,   # Reject vertical lines: cx spread below this = vertical
    "y_diff_thresh": 10,       # Reject diagonal stripes: cy spread above this = diagonal
    "max_angle": 10,           # Reject lines tilted more than this (degrees)
}

# ============================================================
# FPS Counter
# ============================================================
FPS_SMOOTHING_WINDOW = 10  # Number of frames for rolling average

# ============================================================
# UART Communication
# ============================================================
UART_ID = 1              # UART.UART1
BAUDRATE = 115200
UART_TX_PIN = 3
UART_RX_PIN = 4

# Output rate limit (ms) — send data at 10 Hz by default
UART_OUTPUT_INTERVAL_MS = 100

# Data format limits
ANGLE_LIMIT = 180   # Max angle ±180°
