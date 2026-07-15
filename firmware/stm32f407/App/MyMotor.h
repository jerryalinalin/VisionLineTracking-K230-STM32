#ifndef __MyMotor_H
#define __MyMotor_H

#include "Emm_V5.h"





#define LF_MOTOR_ADDR   1   // Left Front
#define LR_MOTOR_ADDR   3   // Left Rear
#define RF_MOTOR_ADDR   4   // Right Front
#define RR_MOTOR_ADDR   2   // Right Rear



#define CAR_BASE_VEL   1000   // 0~3000
#define CAR_BASE_ACC   5     // 0~255

//			0CW		1CCW

#define DIR_LF_FORWARD   0
#define DIR_LF_BACKWARD  1

#define DIR_LR_FORWARD   0
#define DIR_LR_BACKWARD  1

#define DIR_RF_FORWARD   1
#define DIR_RF_BACKWARD  0

#define DIR_RR_FORWARD   1
#define DIR_RR_BACKWARD  0



#define MOTOR_PULSE_PER_REV      3200UL  		

#define CAR_TURN_360_PULSE       13500UL


#define CAR_TURN_VEL        800    
#define CAR_TURN_ACC        20     



void Car_Enable(void);
void Car_Disable(void);
void Car_Stop(void);
void Car_SetLeftRightSpeed(int16_t vL, int16_t vR, uint8_t acc_L, uint8_t acc_R); 
void Car_Forward(uint16_t vel, uint16_t acc);
void Car_Backward(uint16_t vel, uint16_t acc);
void Car_Turn_Left(uint16_t vel);
void Car_Turn_Right(uint16_t vel);
void Car_Curve_Left(uint16_t base_vel, uint16_t delta);
void Car_Curve_Right(uint16_t base_vel, uint16_t delta);


void Car_Turn_Left_Angle(uint16_t angle_deg, uint16_t vel, uint8_t acc);
void Car_Turn_Right_Angle(uint16_t angle_deg, uint16_t vel, uint8_t acc);


void Car_Forward_Rev(uint16_t dis, uint16_t vel, uint8_t acc);
void Car_Backward_Rev(uint16_t dis, uint16_t vel, uint8_t acc);
void Car_Arc_ByRev(float revL, float revR, uint16_t vel, uint8_t acc);
void Car_Curve_Left_Rev(float base_rev, uint32_t delta_rev, uint16_t vel, uint8_t acc);
void Car_Curve_Right_Rev(float base_rev, uint32_t delta_rev, uint16_t vel, uint8_t acc);











#endif

