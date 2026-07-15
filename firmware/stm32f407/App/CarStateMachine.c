#include "CarStateMachine.h"

#define POST_GRAB_FORWARD_TIME_MS  1400U
#define POST_GRAB_CURVE_TIME_MS    1800U
#define COMMAND_SETTLE_TIME_MS       10U

CarContext_t g_CarCtx = {0};

static uint32_t s_lastTick = 0;
static uint8_t s_grabStarted = 0;

static void ChangeState(CarState_t newState)
{
    g_CarCtx.state = newState;
    g_CarCtx.stateTimer = 0;

    switch (newState) {
        case STATE_GRAB:
            Task_GrabReset();
            break;
        case STATE_POST_GRAB_FORWARD:
            Car_Forward(3000, 5);
            break;
        case STATE_POST_GRAB_CURVE:
            Car_Curve_Left(500, 200);
            break;
        case STATE_PLACE:
            Car_Stop();
            Action_Place();
            break;
        case STATE_MOVE_FORWARD:
            Car_Forward_Rev(1.8f, 3000, 5);
            break;
        case STATE_MOVE_BACKWARD:
            Car_Backward_Rev(2.0f, 3000, 5);
            break;
        case STATE_FINAL_TURN:
            Car_Turn_Right_Angle(150, 800, 20);
            break;
        default:
            break;
    }
}

void SM_Init(void)
{
    g_CarCtx.state = STATE_IDLE;
    g_CarCtx.stateTimer = 0;
    g_CarCtx.hasGrabbed = false;
    g_CarCtx.isRunning = false;
    s_lastTick = HAL_GetTick();
    Task_GrabReset();
    Vision_Init();
}

void SM_Run(void)
{
    uint32_t now = HAL_GetTick();

    g_CarCtx.stateTimer += now - s_lastTick;
    s_lastTick = now;

    if (!g_CarCtx.isRunning && g_CarCtx.state != STATE_IDLE) {
        return;
    }

    switch (g_CarCtx.state) {
        case STATE_IDLE:
            break;
        case STATE_TRACKING:
            if (!g_CarCtx.hasGrabbed && Block_IsDetected()) {
                ChangeState(STATE_GRAB);
            } else {
                Task_LineTracking();
            }
            break;
        case STATE_GRAB:
            if (Task_GrabBlock()) {
                g_CarCtx.hasGrabbed = true;
                ChangeState(STATE_POST_GRAB_FORWARD);
            }
            break;
        case STATE_POST_GRAB_FORWARD:
            if (g_CarCtx.stateTimer >= POST_GRAB_FORWARD_TIME_MS) {
                ChangeState(STATE_POST_GRAB_CURVE);
            }
            break;
        case STATE_POST_GRAB_CURVE:
            if (g_CarCtx.stateTimer >= POST_GRAB_CURVE_TIME_MS) {
                ChangeState(STATE_PLACE);
            }
            break;
        case STATE_PLACE:
            if (g_CarCtx.stateTimer >= COMMAND_SETTLE_TIME_MS) {
                ChangeState(STATE_MOVE_FORWARD);
            }
            break;
        case STATE_MOVE_FORWARD:
            if (g_CarCtx.stateTimer >= COMMAND_SETTLE_TIME_MS) {
                ChangeState(STATE_MOVE_BACKWARD);
            }
            break;
        case STATE_MOVE_BACKWARD:
            if (g_CarCtx.stateTimer >= COMMAND_SETTLE_TIME_MS) {
                ChangeState(STATE_FINAL_TURN);
            }
            break;
        case STATE_FINAL_TURN:
            if (g_CarCtx.stateTimer >= COMMAND_SETTLE_TIME_MS) {
                ChangeState(STATE_FINISH);
            }
            break;
        case STATE_FINISH:
            g_CarCtx.isRunning = false;
            break;
        case STATE_ERROR:
            Car_Stop();
            break;
        default:
            ChangeState(STATE_ERROR);
            break;
    }
}

void SM_Start(void)
{
    g_CarCtx.hasGrabbed = false;
    Task_GrabReset();
    Car_Enable();
    g_CarCtx.isRunning = true;
    s_lastTick = HAL_GetTick();
    ChangeState(STATE_TRACKING);
}

void SM_Stop(void)
{
    Car_Stop();
    g_CarCtx.isRunning = false;
    ChangeState(STATE_IDLE);
}

CarState_t SM_GetState(void)
{
    return g_CarCtx.state;
}

void Action_Grab(void)
{
    Servo_Grab();
}

void Action_Place(void)
{
    Servo_Release();
}

void Task_LineTracking(void)
{
    Vision_LineTracking();
}

uint8_t Task_GrabBlock(void)
{
    if (!s_grabStarted) {
        Block_GrabStart();
        s_grabStarted = 1;
    }
    return (Block_GrabUpdate() == APPROACH_DONE) ? 1U : 0U;
}

void Task_GrabReset(void)
{
    s_grabStarted = 0;
}
