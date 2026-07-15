#include "VisionProtocol.h"

#include <stddef.h>
#include <string.h>

#define VISION_FRAME_MAX_LENGTH 64U

static bool parse_signed_3(const char *field, char prefix, int16_t limit, int16_t *value)
{
    int16_t parsed;
    int16_t sign;

    if (field == NULL || value == NULL || strlen(field) != 5U || field[0] != prefix) {
        return false;
    }
    if (field[1] != '+' && field[1] != '-') {
        return false;
    }
    if (field[2] < '0' || field[2] > '9' ||
        field[3] < '0' || field[3] > '9' ||
        field[4] < '0' || field[4] > '9') {
        return false;
    }

    parsed = (int16_t)((field[2] - '0') * 100 +
                       (field[3] - '0') * 10 +
                       (field[4] - '0'));
    sign = (field[1] == '-') ? -1 : 1;
    parsed = (int16_t)(parsed * sign);
    if (parsed < -limit || parsed > limit) {
        return false;
    }
    *value = parsed;
    return true;
}

static bool split_fields(char *buffer, char *fields[6])
{
    uint8_t count = 0U;
    char *cursor = buffer;

    fields[count++] = cursor;
    while (*cursor != '\0') {
        if (*cursor == '|') {
            *cursor = '\0';
            if (count >= 6U) {
                return false;
            }
            fields[count++] = cursor + 1;
        }
        cursor++;
    }
    return count == 6U;
}

bool VisionProtocol_Parse(const uint8_t *data, uint16_t length, VisionFrame_t *frame)
{
    char buffer[VISION_FRAME_MAX_LENGTH];
    char *fields[6];
    bool angle_valid;
    bool offset_valid;

    if (data == NULL || frame == NULL || length == 0U ||
        length >= VISION_FRAME_MAX_LENGTH) {
        return false;
    }

    while (length > 0U && (data[length - 1U] == '\n' || data[length - 1U] == '\r')) {
        length--;
    }
    if (length == 0U) {
        return false;
    }

    memcpy(buffer, data, length);
    buffer[length] = '\0';
    if (!split_fields(buffer, fields)) {
        return false;
    }

    memset(frame, 0, sizeof(*frame));
    angle_valid = parse_signed_3(fields[0], 'A', 180, &frame->line_angle_deg);
    offset_valid = parse_signed_3(fields[1], 'D', 400, &frame->line_offset_px);
    if (!angle_valid && strcmp(fields[0], "A00E") != 0) {
        return false;
    }
    if (!offset_valid && strcmp(fields[1], "D00E") != 0) {
        return false;
    }
    frame->line_valid = angle_valid && offset_valid;

    if (strcmp(fields[2], "V0") == 0) {
        if (strcmp(fields[3], "X000") != 0 || strcmp(fields[4], "Y000") != 0) {
            return false;
        }
        frame->object_detected = false;
        frame->object_valid = false;
    } else if (strcmp(fields[2], "V1") == 0) {
        if (!parse_signed_3(fields[3], 'X', 400, &frame->object_x_px) ||
            !parse_signed_3(fields[4], 'Y', 400, &frame->object_y_px)) {
            return false;
        }
        frame->object_detected = true;
        frame->object_valid = true;
    } else {
        return false;
    }

    if (strcmp(fields[5], "H0") == 0) {
        frame->horizontal_line = false;
    } else if (strcmp(fields[5], "H1") == 0) {
        frame->horizontal_line = true;
    } else {
        return false;
    }
    return true;
}
