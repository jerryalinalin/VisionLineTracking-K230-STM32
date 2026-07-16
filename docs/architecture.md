# 系统架构

## 职责划分

系统将视觉感知与确定性的运动控制分离：

```text
Image sensor
    |
    v
K230 camera -> ROI/colour detectors -> frame formatter
                                      |
                                      | UART 115200 8N1, newline framed
                                      v
STM32 DMA receiver -> VisionProtocol parser -> control data snapshot
                                              |
                                              v
                                    task state machine
                                      |            |
                                      v            v
                                 stepper pair     servo
```

K230 不直接发送电机指令，而是发送视觉观测结果。STM32 将通过校验的观测数据转换为执行器指令，使电机时序和任务流程统一由运动控制器负责。

## K230 感知流水线

`vision/k230/src/main.py` 管理帧循环，并组合以下模块：

1. `camera.py` 配置图像传感器和选定的 display backend。
2. `detectors/line.py` 融合多个加权黑线 ROI，计算中心位置、偏移量和角度。
3. `detectors/object.py` 检测颜色 blob，并输出其相对图像坐标。
4. `detectors/horizontal_line.py` 组合多个 column ROI，排除竖直或倾斜角度过大的结构。
5. `comm/uart.py` 对组合后的观测结果进行发送频率限制与序列化。

阈值、坐标参考和 UART 参数集中在 `config.py` 中。硬件相关 import 通过 test doubles 隔离，使格式化和检测边界逻辑能够在 CPython 下测试。

## 通信边界

每个 UART 数据行包含六个顺序固定的字段。parser 会先检查长度、前缀、符号、sentinel 和 flag，只有全部有效时才更新控制状态。有效数据帧通过 `Vision_ApplyFrame` 作为一个完整 snapshot 应用，避免将不同帧中的巡线、目标物和横线数据混合。

协议采用便于观察的定长 ASCII，方便现场检查字段和在嵌入式端实现解析。当前协议不包含 checksum 或 sequence number，因此在干扰较强的环境中应结合 newline framing、bounded buffer 和 data-age timeout 使用。详细定义见 [`../protocol/uart_protocol.md`](../protocol/uart_protocol.md)。

## STM32 控制流水线

`Core/Src/main.c` 周期执行四项任务：

1. 处理两个操作按键；
2. 解析通过 DMA 接收完成的 UART buffer；
3. 原子地应用经过校验的视觉数据帧；
4. 调用 `SM_Run()`，随后短暂让出循环执行时间。

`App/CarStateMachine.c` 管理任务阶段转换。巡线和目标接近由实时观测数据驱动；抓取后的动作序列按 elapsed tick time 推进。任务流程不使用长时间 blocking delay，因此各阶段之间仍可接收新的 UART frame。

`App/MyCar_Param.c` 将巡线角度、位置偏差和目标图像偏差映射为运动 primitive。`App/MyMotor.c`、`App/MySE.c` 和 `App/Emm_V5.c` 构成面向执行器的控制层。

## 安全与故障行为

- 格式错误的数据帧不会被部分应用，当前视觉状态会被标记为无效。
- 丢失巡线数据时进入既有寻线行为，不会继续使用任意解析结果。
- KEY2 停止状态机并释放 servo；KEY3 从巡线阶段重新启动。
- `STATE_ERROR` 停止运动，显式调用 `SM_Stop()` 后系统回到 idle。
- 电气断连、仍满足格式但已经过期的数据帧以及执行器故障不在 ASCII 协议的检测范围内；面向实际运行时应增加 watchdog 和硬件 emergency stop。

## 验证边界

CPython tests 用于验证格式化、共享测试向量、模块默认值和源码级集成契约；XML 解析用于检查 Keil project 结构。硬件 API、ARM 编译、UART signal integrity、kinematics 和 closed-loop performance 应按照 [`deployment.md`](deployment.md) 在目标硬件上验收。
