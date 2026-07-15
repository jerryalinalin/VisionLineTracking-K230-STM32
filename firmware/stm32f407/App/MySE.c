#include "MySE.h"


/*********************************************************************************
 * 函  数：AnalogServo_1_SetAngle
 * 功  能：180°舵机角度控制
 * 参  数：float  angle ; 角度; 有效范围：0.0°~180.0°
 * 返回值：无
 ********************************************************************************/
void AnalogServo_1_SetAngle(float angle)
{
    uint16_t ccrValue = 0;
 
    if (angle > 180) angle = 180;     // 限制最大值，防止出错
    if (angle < 0) angle = 0;         // 限制最小值，防止出错
 
    ccrValue = angle * 11.11 + 500;   // 角度转为CCR值(脉宽), 单位us; 500us是0度，2500us是180度，因此每1度是11.11us
    TIM2->CCR1 = ccrValue;            // 设置比较器CCR的值(控制脉宽)
 
}


void Servo_Grab(void)
{
	AnalogServo_1_SetAngle(100);
}

void Servo_Release(void)
{
	AnalogServo_1_SetAngle(0);
}



