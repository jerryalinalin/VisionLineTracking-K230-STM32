# Vision Line Tracking — K230 + STM32F407

一套面向移动机器人任务的双控制器视觉闭环：CanMV K230 完成巡线、物块和横线感知，STM32F407 接收结构化 UART 帧，完成差速控制、物块接近、抓取与后续动作调度。

## 系统闭环

```text
Camera -> CanMV K230 perception -> ASCII UART frame -> STM32F407 parser
       -> line/object state -> non-blocking task state machine -> motors + servo
```

- K230：四层 ROI 加权巡线、LAB 颜色物块检测、横线检测、帧格式化。
- UART：固定字段、换行分帧；协议和测试向量由两端共享。
- STM32F407：DMA 空闲中断接收、整帧校验、视觉控制参数更新、非阻塞任务状态机。
- 执行端：双步进电机运动控制与 PWM 舵机抓放。

详细设计见[系统架构](docs/architecture.md)，接口定义见[UART 协议](protocol/uart_protocol.md)。

## 代码结构

```text
.
├── vision/k230/
│   ├── src/                 # K230 应用、检测器、通信与配置
│   ├── demos/               # 最小巡线示例
│   └── tests/               # 可在 CPython 运行的离线测试
├── firmware/stm32f407/
│   ├── App/                 # 协议、控制、状态机与执行器应用层
│   ├── Core/                # CubeMX 生成的初始化与主入口
│   ├── Drivers/             # STM32 HAL/CMSIS
│   ├── MDK-ARM/             # Keil 工程和启动文件
│   └── Car_VET6.ioc         # CubeMX 工程
├── protocol/                # 协议规范与跨端测试向量
├── docs/                    # 架构、硬件和部署说明
└── tests/                   # 固件与仓库静态契约测试
```

## 关键设计

### 多 ROI 巡线

图像按远近划分为四个水平 ROI，近端区域权重更高以增强即时响应，远端区域提供趋势参考。ROI 基于 320×240 参考坐标定义，并按实际画面分辨率缩放。相关参数集中在 [`vision/k230/src/config.py`](vision/k230/src/config.py)。

### 统一通信语义

K230 每 100 ms 最多发送一帧：

```text
A+023|D-055|V1|X+100|Y-045|H0\n
```

其中 `A/D` 描述巡线角度与横向像素偏移，`V/X/Y` 描述物块检测和图像坐标偏移，`H` 表示横线检测。`Y` 在两端均表示 `object_y_px`，不表示物理距离。完整错误处理和哨兵规则见[协议文档](protocol/uart_protocol.md)。

### 非阻塞任务调度

STM32 主循环持续处理 UART 与状态更新。抓取后的前进、转弯、放置和相对运动被拆为按 `HAL_GetTick()` 推进的状态，避免 1 秒级阻塞延时中断视觉数据处理。

## 部署

开始前请阅读[硬件连接](docs/hardware.md)和[部署步骤](docs/deployment.md)。最小入口为：

- K230：`vision/k230/src/main.py`
- STM32：`firmware/stm32f407/MDK-ARM/Car_VET6.uvprojx`

上电前需确认共地、UART 电平、急停方式、轮组悬空测试和舵机活动范围。颜色阈值、ROI 与运动参数必须针对实际相机、光照和机构复标。

## 离线验证

仓库的确定性检查不依赖开发板、摄像头或 Keil：

```bash
python -m unittest discover -s vision/k230/tests -t vision/k230 -v
python tests/test_firmware_contract.py
python tests/test_repository_contract.py
python tests/check_markdown_links.py
```

已验证：

- 21 项 K230/CPython 测试通过，覆盖检测器边界、主入口契约、UART 格式和共享向量。
- 4 项 STM32 静态契约通过，覆盖统一解析器、主循环接入、字段语义和重复 UART 清理。
- Keil 工程 XML 可解析，协议 JSON 与 Markdown 本地链接可检查。

需要实机复验：

- K230 固件版本、摄像头/显示驱动与引脚映射。
- STM32 工程的 Keil/ARM 完整编译与下载。
- UART 连续数据压力、轮向、舵机限位及完整任务轨迹。

离线测试用于验证软件契约，不能替代硬件安全检查和闭环调参。

## 文档

- [系统架构](docs/architecture.md)
- [硬件连接](docs/hardware.md)
- [部署与验证](docs/deployment.md)
- [UART 协议](protocol/uart_protocol.md)
- [第三方组件](THIRD_PARTY.md)

## 许可证

项目自有代码按 [MIT License](LICENSE) 发布。`firmware/stm32f407/Drivers/` 及带原始来源声明的文件不由根许可证重新授权，详见[第三方说明](THIRD_PARTY.md)。
