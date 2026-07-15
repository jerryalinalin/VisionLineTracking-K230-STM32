# Hardware integration

## Reference components

| Function | Repository configuration |
| --- | --- |
| Vision controller | CanMV K230 running the code under `vision/k230/` |
| Camera | Sensor supported by the selected CanMV firmware |
| Display | ST7701 by default; LT9611 or IDE virtual display selectable in `config.py` |
| Motion controller | STM32F407VETx, LQFP100 |
| Drive | Two serial stepper drives addressed by the STM32 application |
| Gripper | PWM servo on STM32 TIM2 channel 1 |

The exact carrier board, camera module, motor drive and power topology must be checked against their own schematics before connection.

## UART link

Repository defaults:

| Endpoint | Signal | Configuration |
| --- | --- | --- |
| K230 | UART1 TX pin 3 | 115200 baud |
| K230 | UART1 RX pin 4 | Configured but observation traffic is K230 to STM32 |
| STM32 | USART2 RX on PA3 | DMA receive-to-idle |
| STM32 | USART2 TX on PA2 | Available for board-side communication |

Connect K230 TX to STM32 RX and connect signal ground. Confirm both boards use compatible logic voltage before wiring; do not infer voltage tolerance from pin names alone. Keep motor power wiring separate from the logic signal return where the hardware design permits.

## Actuator and power checklist

- Test with wheels lifted before placing the robot on the ground.
- Verify left/right motor direction and address mapping at low speed.
- Verify servo pulse range without attaching a load, then check mechanical end stops.
- Provide an accessible hardware power cut-off; software keys are not an emergency stop.
- Power motors and servo from supplies sized for stall/current transients, with a deliberate common-ground plan.
- Keep UART wiring short and away from motor phase wires; add level shifting or isolation if required by the selected boards.

## Tunable parameters

Vision thresholds, ROI geometry, image resolution and K230 UART settings live in `vision/k230/src/config.py`. STM32 line-control gains, dead zones, object target pixel and approach speeds live in `firmware/stm32f407/App/MyCar_Param.h`. Mission timing and post-grab movement parameters live in `firmware/stm32f407/App/CarStateMachine.c`.

Treat repository values as reference calibration values, not universal hardware limits.
