#include "MyMotor.h"
#include <stdlib.h>   // abs()



// 给某一台电机设置速度、正方向 、 反方向 
// speed = 0 则停车
void Motor_SetSpeed(uint8_t addr, uint8_t dir_forward, uint8_t dir_backward, int16_t speed, int8_t acc)
{
    if (speed == 0)
    {
        Emm_V5_Stop_Now(false);
        return;
    }

    uint16_t vel = (speed > 0) ? speed : -speed;
    uint8_t dir  = (speed > 0) ? dir_forward : dir_backward;

    Emm_V5_Vel_Control(addr,
                       dir,          // 方向
                       vel,          // 速度
                       acc, 		// 加速度
                       true);       
	HAL_Delay(10-1);
//	 while((&huart1)->gState!=HAL_UART_STATE_READY);//wait
}



// 设置左右两侧的线速度
// 左侧 = LF + LR，右侧 = RF + RR
void Car_SetLeftRightSpeed(int16_t vL, int16_t vR, uint8_t acc_L, uint8_t acc_R)
{
    // 左前、左后都用 vL,acc_L
    Motor_SetSpeed(LF_MOTOR_ADDR, DIR_LF_FORWARD, DIR_LF_BACKWARD, vL,acc_L);
    Motor_SetSpeed(LR_MOTOR_ADDR, DIR_LR_FORWARD, DIR_LR_BACKWARD, vL,acc_L);

    // 右前、右后都用 vR,acc_R
    Motor_SetSpeed(RF_MOTOR_ADDR, DIR_RF_FORWARD, DIR_RF_BACKWARD, vR, acc_R);
    Motor_SetSpeed(RR_MOTOR_ADDR, DIR_RR_FORWARD, DIR_RR_BACKWARD, vR, acc_R);
	
	Emm_V5_Synchronous_motion(00);
}






// 使能小车电机
void Car_Enable(void)
{
    Emm_V5_En_Control(LF_MOTOR_ADDR, true, false);
    Emm_V5_En_Control(LR_MOTOR_ADDR, true, false);
	Emm_V5_En_Control(RF_MOTOR_ADDR, true, false);
	Emm_V5_En_Control(RR_MOTOR_ADDR, true, false);
}



// 失能小车电机
void Car_Disable(void)
{
    Emm_V5_En_Control(LF_MOTOR_ADDR,false, false);
    Emm_V5_En_Control(LR_MOTOR_ADDR,false, false);
	Emm_V5_En_Control(RF_MOTOR_ADDR,false, false);
	Emm_V5_En_Control(RR_MOTOR_ADDR,false, false);
}



void Car_Stop(void)
{
    Emm_V5_Stop_Now(false);  

}


// 小车直线前进
void Car_Forward(uint16_t vel, uint16_t acc)
{
	
	Car_SetLeftRightSpeed(+vel,	+vel, acc,acc);
	
	
}

// 小车直线后退
void Car_Backward(uint16_t vel, uint16_t acc)
{
	Car_SetLeftRightSpeed(-vel, -vel, acc,acc);
}



// 小车原地左转：左轮后退，右轮前进
void Car_Turn_Left(uint16_t vel)
{
	Car_SetLeftRightSpeed(-vel,+vel,CAR_BASE_ACC,CAR_BASE_ACC);
}

// 小车原地右转：左轮前进，右轮后退
void Car_Turn_Right(uint16_t vel)
{
	Car_SetLeftRightSpeed(+vel,-vel,CAR_BASE_ACC,CAR_BASE_ACC);
}




// 向左弯：右边快，左边慢
void Car_Curve_Left(uint16_t base_vel, uint16_t delta)
{
    int16_t vL = base_vel - delta;
    int16_t vR = base_vel + delta;

    if (vL < 0) vL = 0;  // 保证还是前进

    Car_SetLeftRightSpeed(vL, vR,CAR_BASE_ACC,CAR_BASE_ACC);
}

// 向右弯：左边快，右边慢
void Car_Curve_Right(uint16_t base_vel, uint16_t delta)
{
    int16_t vL = base_vel + delta;
    int16_t vR = base_vel - delta;

    if (vR < 0) vR = 0;

    Car_SetLeftRightSpeed(vL, vR,CAR_BASE_ACC,CAR_BASE_ACC);
}



//位置模式


/**
 * @brief   单个电机做一次“相对位移”的位置控制
 * @param   addr        电机地址
 * @param   dir_forward 该电机“前进方向”对应的方向位（0 或 1）
 * @param   dir_backward该电机“后退方向”对应的方向位（0 或 1）
 * @param   pulse       需要运动的脉冲数（有符号，>0 表示前进，<0 表示后退）
 * @param   vel         速度 RPM
 * @param   acc         加速度档位（0 直接启动）
 * @param   sync        是否参与多机同步（true: 设置 snF=1）
 */
static void Motor_MoveRelative(uint8_t  addr,
                               uint8_t  dir_forward,
                               uint8_t  dir_backward,
                               int32_t  pulse,
                               uint16_t vel,
                               uint8_t  acc,
                               bool     sync)
{
    if (pulse == 0)
    {
        return;
    }

    uint8_t  dir = (pulse > 0) ? dir_forward : dir_backward;
    uint32_t clk = (pulse > 0) ? (uint32_t)pulse : (uint32_t)(-pulse);

    Emm_V5_Pos_Control(addr,
                       dir,          // 方向
                       vel,          // 速度(RPM)
                       acc,          // 加速度
                       clk,          // 脉冲数
                       false,        // raF = false => 相对位移
                       sync );  	// snF：是否参与同步

    HAL_Delay(1);
}

/**
 * @brief   根据需要转的车身角度(°)，换算出每个轮子要走多少脉冲
 *          公式：轮子脉冲 = CAR_TURN_360_PULSE * angle / 360
 */
static uint32_t Car_AngleToPulse(uint16_t angle_deg)
{
    // 简单整数运算：先乘后除
    uint32_t pulse = ((uint32_t)CAR_TURN_360_PULSE * (uint32_t)angle_deg) / 360U;

    if (pulse == 0 && angle_deg != 0)
    {
        pulse = 1;   // 至少走 1 个脉冲，避免小角度被整除成 0
    }

    return pulse;
}



/**
 * @brief 小车原地左转：按指定角度转完自动停下
 * @param angle_deg  需要转的角度（单位：度），比如 90、45、180…
 * @param vel        电机转速 RPM（0~3000）
 * @param acc        加速度档位（0~255，0 为直接启动）
 */
void Car_Turn_Left_Angle(uint16_t angle_deg, uint16_t vel, uint8_t acc)
{
    if (angle_deg == 0)
    {
        return;
    }

    uint32_t pulse = Car_AngleToPulse(angle_deg);

    // 左边两个轮子后退，右边两个轮子前进
    // 注意这里的正负号和你速度模式下 Car_Turn_Left 保持一致：
    // Car_Turn_Left: 左轮 -vel，右轮 +vel
    Motor_MoveRelative(LF_MOTOR_ADDR, DIR_LF_FORWARD, DIR_LF_BACKWARD, -(int32_t)pulse, vel, acc, true);
    Motor_MoveRelative(LR_MOTOR_ADDR, DIR_LR_FORWARD, DIR_LR_BACKWARD, -(int32_t)pulse, vel, acc, true);

    Motor_MoveRelative(RF_MOTOR_ADDR, DIR_RF_FORWARD, DIR_RF_BACKWARD, +(int32_t)pulse, vel, acc, true);
    Motor_MoveRelative(RR_MOTOR_ADDR, DIR_RR_FORWARD, DIR_RR_BACKWARD, +(int32_t)pulse, vel, acc, true);

    // 发一次同步启动命令，让四个轮子同时开始动
    Emm_V5_Synchronous_motion(0x00);
}



/**
 * @brief 小车原地右转：按指定角度转完自动停下
 * @param angle_deg  需要转的角度（单位：度）
 * @param vel        电机转速 RPM（0~5000）
 * @param acc        加速度档位（0~255，0 为直接启动）
 */
void Car_Turn_Right_Angle(uint16_t angle_deg, uint16_t vel, uint8_t acc)
{
    if (angle_deg == 0)
    {
        return;
    }

    uint32_t pulse = Car_AngleToPulse(angle_deg);

    // 和左转相反：左轮前进，右轮后退
    Motor_MoveRelative(LF_MOTOR_ADDR, DIR_LF_FORWARD, DIR_LF_BACKWARD, +(int32_t)pulse, vel, acc, true);
    Motor_MoveRelative(LR_MOTOR_ADDR, DIR_LR_FORWARD, DIR_LR_BACKWARD, +(int32_t)pulse, vel, acc, true);

    Motor_MoveRelative(RF_MOTOR_ADDR, DIR_RF_FORWARD, DIR_RF_BACKWARD, -(int32_t)pulse, vel, acc, true);
    Motor_MoveRelative(RR_MOTOR_ADDR, DIR_RR_FORWARD, DIR_RR_BACKWARD, -(int32_t)pulse, vel, acc, true);

    Emm_V5_Synchronous_motion(0x00);
}



/**
 * @brief 单个电机按“转多少圈”做相对位移
 * @param addr         电机地址
 * @param dir_forward  正转方向位
 * @param dir_backward 反转方向位
 * @param rev          转动圈数（有符号，+ 正转，- 反转）
 * @param vel          速度 RPM
 * @param acc          加速度
 * @param sync         是否同步
 */
static void Motor_MoveRelative_Rev(uint8_t addr,
                                   uint8_t dir_forward,
                                   uint8_t dir_backward,
                                   float rev,
                                   uint16_t vel,
                                   uint8_t acc,
                                   bool sync)
{
    if (rev == 0)
    {
        return;
    }

    int32_t  pulse = rev * (int32_t)MOTOR_PULSE_PER_REV;
    uint8_t  dir   = (pulse > 0) ? dir_forward : dir_backward;
    uint32_t clk   = (pulse > 0) ? (uint32_t)pulse : (uint32_t)(-pulse);

    Emm_V5_Pos_Control(addr,
                       dir,
                       vel,
                       acc,
                       clk,
                       false,   // 相对位移
                       sync);

    HAL_Delay(10);
}


/**
 * @brief 小车直线前进（位置模式，按圈数）
 * @param rev  每个轮子转动的圈数
 */
void Car_Forward_Rev(uint16_t dis, uint16_t vel, uint8_t acc)
{
	float rev=dis/(3.141*85);
    if (rev == 0) return;

    Motor_MoveRelative_Rev(LF_MOTOR_ADDR, DIR_LF_FORWARD, DIR_LF_BACKWARD, +rev, vel, acc, true);
    Motor_MoveRelative_Rev(LR_MOTOR_ADDR, DIR_LR_FORWARD, DIR_LR_BACKWARD, +rev, vel, acc, true);
    Motor_MoveRelative_Rev(RF_MOTOR_ADDR, DIR_RF_FORWARD, DIR_RF_BACKWARD, +rev, vel, acc, true);
    Motor_MoveRelative_Rev(RR_MOTOR_ADDR, DIR_RR_FORWARD, DIR_RR_BACKWARD, +rev, vel, acc, true);

    Emm_V5_Synchronous_motion(0x00);
}

/**
 * @brief 小车直线后退（位置模式，按圈数）
 */
void Car_Backward_Rev(uint16_t dis, uint16_t vel, uint8_t acc)
{
	float rev=dis/(3.141*85);
    if (rev == 0) return;

    Motor_MoveRelative_Rev(LF_MOTOR_ADDR, DIR_LF_FORWARD, DIR_LF_BACKWARD, -rev, vel, acc, true);
    Motor_MoveRelative_Rev(LR_MOTOR_ADDR, DIR_LR_FORWARD, DIR_LR_BACKWARD, -rev, vel, acc, true);
    Motor_MoveRelative_Rev(RF_MOTOR_ADDR, DIR_RF_FORWARD, DIR_RF_BACKWARD, -rev, vel, acc, true);
    Motor_MoveRelative_Rev(RR_MOTOR_ADDR, DIR_RR_FORWARD, DIR_RR_BACKWARD, -rev, vel, acc, true);

    Emm_V5_Synchronous_motion(0x00);
}


/**
 * @brief 弧线左转/右转通用：给左右轮“圈数”让车走一段弧
 * @param revL   左侧轮要走的圈数（>0前进，<0后退）
 * @param revR   右侧轮要走的圈数（>0前进，<0后退）
 */
void Car_Arc_ByRev(float revL, float revR, uint16_t vel, uint8_t acc)
{
    if (revL == 0 && revR == 0) return;

    // 左侧
    Motor_MoveRelative(LF_MOTOR_ADDR, DIR_LF_FORWARD, DIR_LF_BACKWARD,
                       revL * (int32_t)MOTOR_PULSE_PER_REV, vel, acc, true);
    Motor_MoveRelative(LR_MOTOR_ADDR, DIR_LR_FORWARD, DIR_LR_BACKWARD,
                       revL * (int32_t)MOTOR_PULSE_PER_REV, vel, acc, true);

    // 右侧
    Motor_MoveRelative(RF_MOTOR_ADDR, DIR_RF_FORWARD, DIR_RF_BACKWARD,
                       revR * (int32_t)MOTOR_PULSE_PER_REV, vel, acc, true);
    Motor_MoveRelative(RR_MOTOR_ADDR, DIR_RR_FORWARD, DIR_RR_BACKWARD,
                       revR * (int32_t)MOTOR_PULSE_PER_REV, vel, acc, true);

    Emm_V5_Synchronous_motion(0x00);
}



/**
 * @brief 前进弧线左转：右边比左边多走 delta_rev 圈
 * @param base_rev   基础圈数（前进）
 * @param delta_rev  差值圈数（转弯力度）
 */
void Car_Curve_Left_Rev(float base_rev, uint32_t delta_rev, uint16_t vel, uint8_t acc)
{
    int32_t revL = (int32_t)base_rev - (int32_t)delta_rev;
    int32_t revR = (int32_t)base_rev + (int32_t)delta_rev;

    // 你如果只想“前进弧线”，可以强制不让 revL 变成负数
    if (revL < 0) revL = 0;

    Car_Arc_ByRev(revL, revR, vel, acc);
}

/**
 * @brief 前进弧线右转
 */
void Car_Curve_Right_Rev(float base_rev, uint32_t delta_rev, uint16_t vel, uint8_t acc)
{
    int32_t revL = (int32_t)base_rev + (int32_t)delta_rev;
    int32_t revR = (int32_t)base_rev - (int32_t)delta_rev;

    if (revR < 0) revR = 0;

    Car_Arc_ByRev(revL, revR, vel, acc);
}

