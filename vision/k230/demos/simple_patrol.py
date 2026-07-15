"""
Simplified single-file demo of line patrol for CanMV K230.

This is a minimal version that only does black-line detection —
useful for quick testing or as a starting point for beginners.
"""

import time, math
from media.sensor import Sensor
from media.display import Display
from media.media import MediaManager

# === Configuration ===
LCD_WIDTH = 800
LCD_HEIGHT = 480

# LAB black line threshold
BLACK_THRESHOLD = [(7, 30, -10, 6, -15, 7)]

# Multi-ROI definition (scaled from 320×240 reference)
ORIGINAL_ROIS = [
    (0, 200, 320, 40, 0.7),
    (0, 100, 320, 40, 0.3),
    (0,   0, 320, 40, 0.1),
]

ROIS = [
    (int(x * LCD_WIDTH / 320), int(y * LCD_HEIGHT / 240),
     int(w * LCD_WIDTH / 320), int(h * LCD_HEIGHT / 240), wt)
    for (x, y, w, h, wt) in ORIGINAL_ROIS
]
WEIGHT_SUM = sum(wt for *_, wt in ROIS)

# === Init ===
Display.init(Display.ST7701, width=LCD_WIDTH, height=LCD_HEIGHT, to_ide=True)

sensor = Sensor()
sensor.reset()
sensor.set_framesize(width=LCD_WIDTH, height=LCD_HEIGHT)
sensor.set_pixformat(Sensor.RGB565)

MediaManager.init()
sensor.run()

# === Main Loop ===
clock = time.clock()
fps_samples = []

while True:
    clock.tick()
    img = sensor.snapshot()

    centroid_sum = 0.0
    for x, y, w, h, wt in ROIS:
        blobs = img.find_blobs(BLACK_THRESHOLD, roi=(x, y, w, h), merge=True)
        if blobs:
            blob = max(blobs, key=lambda b: b.pixels())
            centroid_sum += blob.cx() * wt
            img.draw_rectangle(blob.rect(), color=(0, 255, 0))
            img.draw_cross(blob.cx(), blob.cy(), color=(255, 0, 0))

    # Smoothed FPS
    fps = max(clock.fps(), 0)
    fps_samples.append(fps)
    if len(fps_samples) > 10:
        fps_samples.pop(0)
    avg_fps = sum(fps_samples) / len(fps_samples)

    # Draw FPS
    fps_text = f"FPS: {avg_fps:.2f}"
    img.draw_string_advanced(LCD_WIDTH - len(fps_text) * 12 - 2, 2, 20,
                             fps_text, color=(255, 255, 255))

    # Line center → offset → angle
    cx = centroid_sum / WEIGHT_SUM if centroid_sum else None
    if cx is not None:
        offset = cx - LCD_WIDTH // 2
        angle = math.degrees(math.atan(offset / (LCD_WIDTH / 3)))
        print(f"cx={cx:.0f}  offset={offset:+.0f}  angle={angle:+.1f}°")
    else:
        print("No line detected")

    Display.show_image(img)
