# 硬件集成

## 参考组件

| 功能 | 仓库配置 |
| --- | --- |
| 视觉控制器 | CanMV K230，运行 `vision/k230/` 下的代码 |
| 相机 | 所选 CanMV firmware 支持的图像传感器 |
| 显示设备 | 默认使用 ST7701；也可在 `config.py` 中选择 LT9611 或 IDE virtual display |
| 运动控制器 | STM32F407VETx，LQFP100 |
| 驱动系统 | 由 STM32 application 寻址的两路串行步进电机驱动器 |
| 夹爪 | 连接 STM32 TIM2 channel 1 的 PWM servo |

实际接线前，应根据所用载板、相机模组、电机驱动器和供电方案的原理图逐项核对。仓库配置只描述软件接口，不替代具体硬件的数据手册。

## UART 连接

仓库默认配置如下：

| 端点 | 信号 | 配置 |
| --- | --- | --- |
| K230 | UART1 TX，pin 3 | 115200 baud |
| K230 | UART1 RX，pin 4 | 已配置；当前观测数据主要由 K230 发往 STM32 |
| STM32 | USART2 RX，PA3 | DMA receive-to-idle |
| STM32 | USART2 TX，PA2 | 可用于控制板侧通信 |

将 K230 TX 连接至 STM32 RX，并连接信号地。接线前确认两块开发板的逻辑电平兼容，不要只根据引脚名称推断耐压范围。在硬件条件允许时，将电机功率回路与逻辑信号回路分开布线。

## 执行器与供电检查

- 车辆落地前，先将车轮架空进行测试。
- 低速检查左右电机方向及驱动器地址映射。
- 夹爪不带负载时检查 servo pulse range，再确认机械限位。
- 设置便于触达的硬件断电装置；软件按键不能替代 emergency stop。
- 电机与 servo 电源应覆盖堵转电流和瞬态电流，并明确共地方案。
- UART 线尽量短并远离电机相线；所选开发板有需要时增加 level shifting 或隔离。

## 可调参数

视觉阈值、ROI 几何、图像分辨率和 K230 UART 配置位于 `vision/k230/src/config.py`。STM32 巡线控制增益、死区、目标像素位置和接近速度位于 `firmware/stm32f407/App/MyCar_Param.h`。任务时序与抓取后运动参数位于 `firmware/stm32f407/App/CarStateMachine.c`。

仓库中的参数是参考标定值，不应视为适用于所有硬件的固定极限。
