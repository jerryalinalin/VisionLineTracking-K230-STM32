# 第三方组件与许可边界

仓库根目录的 MIT License 适用于项目自有的视觉、通信协议、控制、测试和文档代码，文件中另有明确声明的情况除外。该许可证不会替代第三方组件附带的许可证或来源声明。

| 路径 | 组件 | 许可证或来源声明 |
| --- | --- | --- |
| `firmware/stm32f407/Drivers/STM32F4xx_HAL_Driver/` | STMicroelectronics STM32F4 HAL | [`LICENSE.txt`](firmware/stm32f407/Drivers/STM32F4xx_HAL_Driver/LICENSE.txt) |
| `firmware/stm32f407/Drivers/CMSIS/` | Arm CMSIS 与 device support | [`LICENSE.txt`](firmware/stm32f407/Drivers/CMSIS/LICENSE.txt) 以及 device-level [`LICENSE.txt`](firmware/stm32f407/Drivers/CMSIS/Device/ST/STM32F4xx/LICENSE.txt) |
| `firmware/stm32f407/RTE/` | Keil 生成的 CMSIS integration metadata | 遵循所引用 CMSIS/Keil 组件的条款，并保留原始声明 |
| `firmware/stm32f407/App/Emm_V5.*` | 根据项目需要调整的步进电机驱动通信示例 | 文件中保留原始来源声明，不由仓库根目录的 MIT License 重新授权 |
| `firmware/stm32f407/Core/`、`Car_VET6.ioc` | STM32CubeMX 生成的 project support | 适用文件内声明及 ST 组件许可证 |

重新分发修改后的硬件项目之前，应检查距离每个第三方组件最近的许可证文件，并保留其著作权和 attribution notices。
