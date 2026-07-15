#include "MyCar_Param.h"
#include "MySE.h"
#include <string.h>

static Vision_Data_t g_VisionData = {0, 0, 0};      // 视觉数据: {角度, 偏移, 有效标志}
static Block_Data_t g_BlockData = {0, 0, 0, 0};     // 物块数据: {检测标志, X偏差, Y偏差, 有效标志}
static Approach_State_t g_ApproachState = APPROACH_IDLE; // 靠近状态机
static uint8_t g_HLineDetected = 0;  // 横线检测: 0=没看到, 1=看到

void Vision_Init(void) { // 初始化视觉模块
    g_VisionData.angle = 0;
    g_VisionData.offset = 0;
    g_VisionData.valid = 0;
    g_BlockData.detected = 0;
    g_BlockData.x_offset = 0;
    g_BlockData.object_y_px = 0;
    g_BlockData.valid = 0;
	g_HLineDetected = 0;
    g_ApproachState = APPROACH_IDLE;
}

void Vision_ApplyFrame(const VisionFrame_t *frame)
{
    if(frame == NULL) {
        Vision_Init();
        return;
    }
    g_VisionData.angle = frame->line_angle_deg;
    g_VisionData.offset = frame->line_offset_px;
    g_VisionData.valid = frame->line_valid ? 1U : 0U;
    g_BlockData.detected = frame->object_detected ? 1U : 0U;
    g_BlockData.x_offset = frame->object_x_px;
    g_BlockData.object_y_px = frame->object_y_px;
    g_BlockData.valid = frame->object_valid ? 1U : 0U;
    g_HLineDetected = frame->horizontal_line ? 1U : 0U;
}

void Vision_LineTracking(void) // 视觉循迹控制(角度+偏移双变量)
{ 
    if(!g_VisionData.valid) { Car_Stop();HAL_GPIO_TogglePin(LED_GREEN_GPIO_Port, LED_GREEN_Pin); return; }

    int16_t angle = g_VisionData.angle;
    int16_t offset = g_VisionData.offset;

    // 双死区判断:角度和偏移都很小时直行
    if(angle > -VISION_DEAD_ZONE && angle < VISION_DEAD_ZONE &&
       offset > -VISION_OFFSET_DEAD && offset < VISION_OFFSET_DEAD) {
        Car_Forward(VISION_BASE_SPEED, CAR_BASE_ACC);
        return;
    }

    // 角度分量: 归一化到[-VISION_MAX_ADJUST, +VISION_MAX_ADJUST]
    int32_t adj_angle = (angle * VISION_MAX_ADJUST) / 90;
    // 偏移分量: 归一化到[-VISION_MAX_ADJUST, +VISION_MAX_ADJUST] 
    int32_t adj_offset = (offset * VISION_MAX_ADJUST) / VISION_MAX_OFFSET;

    // 加权求和: adjust = K_ANGLE*adj_angle + K_OFFSET*adj_offset (权重/10)
    int16_t adjust = (adj_angle * VISION_K_ANGLE + adj_offset * VISION_K_OFFSET) / 10;

    // 限幅
    if(adjust > VISION_MAX_ADJUST) adjust = VISION_MAX_ADJUST;
    if(adjust < -VISION_MAX_ADJUST) adjust = -VISION_MAX_ADJUST;

    // 差速转向: 线在右边需右转(右轮减速,左轮加速)
    int16_t left_speed  = VISION_BASE_SPEED + adjust;
    int16_t right_speed = VISION_BASE_SPEED - adjust;

    if(left_speed < 0) left_speed = 0; // 限速保护
    if(right_speed < 0) right_speed = 0;
    if(left_speed > 3000) left_speed = 3000;
    if(right_speed > 3000) right_speed = 3000;

    Car_SetLeftRightSpeed(left_speed, right_speed, CAR_BASE_ACC, CAR_BASE_ACC);
}

int16_t Vision_GetAngle(void) { return g_VisionData.angle; }
int16_t Vision_GetOffset(void) { return g_VisionData.offset; }
uint8_t Vision_IsDataValid(void) { return g_VisionData.valid; }

uint8_t Block_IsDetected(void) { return g_BlockData.detected; }
int16_t Block_GetXOffset(void) { return g_BlockData.x_offset; }
int16_t Block_GetObjectYPx(void) { return g_BlockData.object_y_px; }
uint8_t Block_IsDataValid(void) { return g_BlockData.valid; }


static Approach_State_t g_GrabState = APPROACH_IDLE; // 抓取状态机

 void Block_GrabStart(void) { g_GrabState = APPROACH_ALIGN; } // 启动抓取流程

Approach_State_t Block_GrabUpdate(void) // 抓取控制(对准→靠近→抓取,需周期调用)
{
    if(!g_BlockData.valid || !g_BlockData.detected) { Car_Stop(); return g_GrabState; }

    int16_t x_off = g_BlockData.x_offset;
    int16_t y_pos = g_BlockData.object_y_px;

    switch(g_GrabState) {
        case APPROACH_ALIGN: // 阶段1: 对准X
            if(x_off > BLOCK_X_DEAD) Car_Turn_Right(BLOCK_ALIGN_SPEED);
            else if(x_off < -BLOCK_X_DEAD) Car_Turn_Left(BLOCK_ALIGN_SPEED);
            else { Car_Stop(); g_GrabState = APPROACH_FORWARD; }
            break;
        case APPROACH_FORWARD: // 阶段2: 靠近到目标Y
            if(x_off > BLOCK_X_DEAD || x_off < -BLOCK_X_DEAD) g_GrabState = APPROACH_ALIGN;
            else if(y_pos < BLOCK_TARGET_Y - BLOCK_Y_DEAD) Car_Forward(BLOCK_APPROACH_SPEED, CAR_BASE_ACC);
            else { Car_Stop(); Servo_Grab(); g_GrabState = APPROACH_DONE; } // 到达后抓取
            break;
        case APPROACH_DONE: break;
        default: break;
    }
    return g_GrabState;
}



uint8_t HLine_IsDetected(void) { return g_HLineDetected; }







