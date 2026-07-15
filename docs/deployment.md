# Deployment and verification

## 1. Run offline checks

From the repository root:

```bash
python -m unittest discover -s vision/k230/tests -t vision/k230 -v
python tests/test_firmware_contract.py
python tests/test_repository_contract.py
python tests/check_markdown_links.py
```

These checks use only the Python standard library. They validate serialization and source contracts but do not compile target firmware.

## 2. Prepare the K230 application

1. Install a CanMV firmware version that provides the `media`, `image`, `machine` and `time` APIs used by the application.
2. Copy the contents of `vision/k230/` to one directory on the board, preserving the `src/` package layout.
3. In `src/config.py`, select the actual display driver and confirm image resolution, UART pins and LAB thresholds.
4. Start `src/main.py` from the directory containing the `src` package.
5. Before connecting the STM32, observe the UART output with a 115200 8N1 logic analyzer or serial receiver and compare it with `protocol/test_vectors.json`.

CanMV firmware APIs vary between releases. Resolve API or pin-mux differences against the firmware installed on the specific board.

## 3. Build and flash the STM32 firmware

1. Open `firmware/stm32f407/MDK-ARM/Car_VET6.uvprojx` in a Keil environment with the STM32F4 device support pack.
2. Confirm the target device is STM32F407VETx and review the CubeMX configuration in `Car_VET6.ioc`.
3. Build the project and address compiler warnings before flashing.
4. Connect a debugger, flash the board and initially keep motor power disabled.
5. Feed protocol test frames into USART2 RX and inspect the parsed state before enabling actuators.

The repository CI does not run Keil or ARM compilation, so a successful local target build is a required release check.

## 4. Integrate in controlled stages

1. Connect UART ground and signal with actuator power off.
2. Verify valid, no-line, object and horizontal-line frames are received correctly.
3. Enable one actuator subsystem at a time: servo, left/right motors, then combined tracking.
4. Use KEY2 to confirm software stop behavior and separately verify the hardware power cut-off.
5. Tune line gains and dead zones at low speed.
6. Tune object thresholds and target pixel position with the grab mechanism unloaded.
7. Run the complete track only after individual state transitions have been observed safely.

## 5. Acceptance record

For a reproducible hardware result, record:

- board revisions and firmware/toolchain versions;
- camera/display model and configured resolution;
- UART logic voltage and measured baud rate;
- final vision thresholds, controller gains and mission parameters;
- target build result and warnings;
- test course, number of trials, failure modes and representative video.

Keep local calibration or identity-bearing material outside the public repository unless it has been reviewed for publication.
