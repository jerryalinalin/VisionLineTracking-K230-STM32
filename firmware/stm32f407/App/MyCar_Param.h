#ifndef __MyCar_Param_H
#define __MyCar_Param_H

#include "stdint.h"
#include "MyMotor.h"
#include "main.h"
#include "VisionProtocol.h"

// ========== 视觉循迹参数配置 ==========
#define VISION_BASE_SPEED    350    // 基础前进速度(RPM)
#define VISION_MAX_ADJUST    460       // 最大转向调整量(RPM)
#define VISION_DEAD_ZONE     3      // 角度死区(度)
#define VISION_OFFSET_DEAD   8        // 偏移死区(像素)
#define VISION_K_ANGLE       5      // 角度权重(0~10,实际/10)
#define VISION_K_OFFSET      5      // 偏移权重(0~10,实际/10)
#define VISION_MAX_OFFSET    400    // 最大偏移值(像素,用于归一化)

// ========== 物块靠近参数配置 ==========
#define BLOCK_TARGET_Y       130    // 目标停止Y坐标(像素,物块碰到底盘)
#define BLOCK_Y_DEAD         8     // Y坐标死区(像素)
#define BLOCK_X_DEAD         15     // X偏差死区(像素)
#define BLOCK_X_GRAB_RANGE   100    // X可抓取范围(像素,±200内可抓)
#define BLOCK_ALIGN_SPEED    100    // 对准旋转速度(RPM)
#define BLOCK_APPROACH_SPEED 300    // 靠近前进速度(RPM)

// ========== 视觉数据结构 ==========
typedef struct {
    int16_t angle;      // 线偏移角度: 正=线在右边, 负=线在左边
    int16_t offset;     // 线偏移距离: 正=线在右边, 负=线在左边(像素)
    uint8_t valid;      // 数据有效标志
} Vision_Data_t;

typedef struct {
    uint8_t detected;   // 物块检测标志: 0=未检测到, 1=检测到
    int16_t x_offset;   // 物块中心水平偏差(像素): 正=右偏, 负=左偏
    int16_t object_y_px; // 物块中心纵向偏差(像素)
    uint8_t valid;      // 数据有效标志
} Block_Data_t;

typedef enum {          // 靠近状态机
    APPROACH_IDLE = 0,  // 空闲
    APPROACH_ALIGN,     // 对准中
    APPROACH_FORWARD,   // 前进中
    APPROACH_DONE       // 完成
} Approach_State_t;

// ========== 函数声明 ==========
void Vision_Init(void);                             // 初始化视觉模块
void Vision_ApplyFrame(const VisionFrame_t *frame); // 应用已校验的组合视觉帧
void Vision_LineTracking(void);                     // 视觉循迹控制
int16_t Vision_GetAngle(void);                      // 获取当前角度
int16_t Vision_GetOffset(void);                     // 获取当前偏移
uint8_t Vision_IsDataValid(void);                   // 检查循迹数据是否有效
uint8_t Block_IsDetected(void);                     // 获取物块检测状态
int16_t Block_GetXOffset(void);                     // 获取物块水平偏差
int16_t Block_GetObjectYPx(void);                   // 获取物块纵向像素偏差
uint8_t Block_IsDataValid(void);                    // 检查物块数据是否有效
void Block_ApproachStart(void);                     // 启动靠近流程
Approach_State_t Block_ApproachUpdate(void);        // 更新靠近控制(需周期调用)
Approach_State_t Block_GetApproachState(void);      // 获取当前靠近状态
void Block_GrabStart(void);                         // 启动抓取流程
Approach_State_t Block_GrabUpdate(void);            // 更新抓取控制(需周期调用)

// ========== 寻线控制 ==========
#define SEARCH_LINE_SPEED    800    // 寻线基础速度(RPM)
#define SEARCH_TURN_BIAS     800    // 寻线右弧偏置(RPM),越大弧度越小
#define SEARCH_STOP_TIME     2000    // 抓完后行动时间(ms)
void Vision_SearchLineReset(void);                  // 重置寻线状态
uint8_t Vision_SearchLine(void);                    // 寻线(前进→右弧前进,返回1=找到线)




uint8_t HLine_IsDetected(void);                     // 获取横线检测状态(0=没看到,1=看到)












#endif

