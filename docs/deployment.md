# 部署与验证

## 1. 运行离线检查

在仓库根目录执行：

```bash
python -m unittest discover -s vision/k230/tests -t vision/k230 -v
python tests/test_firmware_contract.py
python tests/test_repository_contract.py
python tests/check_markdown_links.py
```

这些检查只使用 Python standard library，用于验证序列化逻辑和源码契约，不会编译目标 firmware。

## 2. 准备 K230 application

1. 安装能够提供项目所需 `media`、`image`、`machine` 和 `time` API 的 CanMV firmware。
2. 将 `vision/k230/` 的内容复制到开发板上的同一目录，并保留 `src/` package 结构。
3. 在 `src/config.py` 中选择实际使用的 display driver，并核对图像分辨率、UART pins 和 LAB thresholds。
4. 从包含 `src` package 的目录启动 `src/main.py`。
5. 连接 STM32 前，使用 115200 8N1 logic analyzer 或串口接收设备观察 UART 输出，并与 `protocol/test_vectors.json` 对照。

不同版本的 CanMV firmware API 可能存在差异。遇到 API 或 pin-mux 问题时，应以目标开发板实际安装的 firmware 文档为准。

## 3. 构建并烧录 STM32 firmware

1. 在已安装 STM32F4 device support pack 的 Keil 环境中打开 `firmware/stm32f407/MDK-ARM/Car_VET6.uvprojx`。
2. 确认目标芯片为 STM32F407VETx，并检查 `Car_VET6.ioc` 中的 CubeMX 配置。
3. 构建项目并处理 compiler warnings 后再烧录。
4. 连接 debugger 并烧录控制板，初次测试时保持电机电源关闭。
5. 向 USART2 RX 输入协议测试帧，在启用执行器前检查解析后的状态。

仓库 CI 不运行 Keil 或 ARM 编译，因此本地目标工程构建成功是发布前必须完成的检查。

## 4. 分阶段联调

1. 保持执行器断电，先连接 UART signal 与 ground。
2. 分别验证有效巡线、丢线、目标物和横线帧能否正确接收。
3. 逐个启用执行器子系统：servo、左右电机，最后进行组合巡线。
4. 使用 KEY2 检查软件停止行为，并单独验证硬件断电装置。
5. 在低速状态下调整巡线增益和死区。
6. 在抓取机构不带负载时调整目标阈值和目标像素位置。
7. 观察并确认各状态转换后，再运行完整赛道任务。

## 5. 验收记录

为了形成可复现的硬件实验结果，建议记录：

- 开发板版本以及 firmware/toolchain 版本；
- 相机、显示设备型号和配置分辨率；
- UART 逻辑电平与实测 baud rate；
- 最终视觉阈值、控制器增益和任务参数；
- 目标工程构建结果与 warnings；
- 测试场地、运行次数、失败模式和代表性视频。

本地标定文件或包含身份信息的材料在公开前应单独审阅，未经确认不要提交到公共仓库。
