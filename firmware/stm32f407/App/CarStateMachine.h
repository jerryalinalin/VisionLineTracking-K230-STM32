#ifndef __CAR_STATE_MACHINE_H
#define __CAR_STATE_MACHINE_H

#include "stdint.h"
#include "stdbool.h"
#include "MyMotor.h"
#include "MyCar_Param.h"
#include "MySE.h"

typedef enum {
    STATE_IDLE = 0,
    STATE_TRACKING,
    STATE_GRAB,
    STATE_POST_GRAB_FORWARD,
    STATE_POST_GRAB_CURVE,
    STATE_PLACE,
    STATE_MOVE_FORWARD,
    STATE_MOVE_BACKWARD,
    STATE_FINAL_TURN,
    STATE_FINISH,
    STATE_ERROR
} CarState_t;

typedef struct {
    CarState_t state;
    uint32_t stateTimer;
    bool hasGrabbed;
    bool isRunning;
} CarContext_t;

extern CarContext_t g_CarCtx;

void SM_Init(void);
void SM_Run(void);
void SM_Start(void);
void SM_Stop(void);
CarState_t SM_GetState(void);

void Action_Grab(void);
void Action_Place(void);
void Task_LineTracking(void);
uint8_t Task_GrabBlock(void);
void Task_GrabReset(void);

#endif
