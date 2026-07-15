# Third-party components

The root MIT license applies to the project-specific vision, protocol, control, test, and documentation code unless a file states otherwise. It does not replace licenses or notices shipped with third-party components.

| Path | Component | License or notice |
| --- | --- | --- |
| `firmware/stm32f407/Drivers/STM32F4xx_HAL_Driver/` | STMicroelectronics STM32F4 HAL | [`LICENSE.txt`](firmware/stm32f407/Drivers/STM32F4xx_HAL_Driver/LICENSE.txt) |
| `firmware/stm32f407/Drivers/CMSIS/` | Arm CMSIS and device support | [`LICENSE.txt`](firmware/stm32f407/Drivers/CMSIS/LICENSE.txt) and device-level [`LICENSE.txt`](firmware/stm32f407/Drivers/CMSIS/Device/ST/STM32F4xx/LICENSE.txt) |
| `firmware/stm32f407/RTE/` | Keil-generated CMSIS integration metadata | Governed by the referenced CMSIS/Keil components and retained notices |
| `firmware/stm32f407/App/Emm_V5.*` | Stepper-driver communication sample adapted for the application | Original source notice retained in the files; not relicensed by the root MIT license |
| `firmware/stm32f407/Core/`, `Car_VET6.ioc` | STM32CubeMX-generated project support | Generated from ST tooling; file notices and ST component licenses apply |

Before redistributing a modified hardware project, review the license file nearest each third-party component and retain its copyright and attribution notices.
