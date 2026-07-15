#ifndef VISION_PROTOCOL_H
#define VISION_PROTOCOL_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    int16_t line_angle_deg;
    int16_t line_offset_px;
    bool line_valid;
    bool object_detected;
    int16_t object_x_px;
    int16_t object_y_px;
    bool object_valid;
    bool horizontal_line;
} VisionFrame_t;

bool VisionProtocol_Parse(const uint8_t *data, uint16_t length, VisionFrame_t *frame);

#endif
