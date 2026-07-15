# System architecture

## Responsibility split

The system separates perception from deterministic motion control.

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

The K230 never sends direct motor commands. It sends observations. The STM32 converts validated observations into actuator commands, which keeps motor timing and task sequencing on one controller.

## K230 perception pipeline

`vision/k230/src/main.py` owns the frame loop and composes four modules:

1. `camera.py` configures the image sensor and selected display backend.
2. `detectors/line.py` fuses weighted black-line ROIs into centre, offset and angle.
3. `detectors/object.py` reports a colour blob and its image-relative coordinates.
4. `detectors/horizontal_line.py` combines column ROIs and rejects vertical or strongly tilted structures.
5. `comm/uart.py` rate-limits and serializes the combined observation.

Thresholds, coordinate references and UART parameters are centralized in `config.py`. Hardware-specific imports stay behind test doubles so formatting and detector boundary logic can run under CPython.

## Communication boundary

Each UART line contains six ordered fields. The parser rejects malformed lengths, prefixes, signs, sentinels or flags before updating control state. A valid frame is applied as one snapshot with `Vision_ApplyFrame`, preventing line, object and horizontal-line values from different frames from being mixed.

The protocol deliberately uses readable fixed-width ASCII for field inspection and simple embedded parsing. Its current trade-off is that it has no checksum or sequence number; deployment should therefore use newline framing, bounded buffers and a data-age timeout if the link is exposed to significant interference. See [`../protocol/uart_protocol.md`](../protocol/uart_protocol.md).

## STM32 control pipeline

`Core/Src/main.c` performs four periodic duties:

1. service the two operator keys;
2. parse a completed DMA UART buffer;
3. atomically apply the validated vision frame;
4. call `SM_Run()` and yield for a short loop interval.

`App/CarStateMachine.c` owns mission phase transitions. Tracking and object approach remain data-driven; the post-grab sequence advances by elapsed tick time. Long blocking delays are absent from the mission sequence, so new UART frames can be consumed between stages.

`App/MyCar_Param.c` maps line angle/offset and object image offsets to motion primitives. `App/MyMotor.c`, `App/MySE.c`, and `App/Emm_V5.c` form the actuator-facing layer.

## Safety and failure behavior

- A malformed frame is not partially applied; vision state is invalidated.
- Missing line data enters the existing line-search behavior rather than reusing an arbitrary parse result.
- KEY2 stops the state machine and releases the servo; KEY3 restarts from tracking.
- `STATE_ERROR` stops motion, while explicit `SM_Stop()` returns to idle.
- Electrical disconnect, stale-but-valid frames and actuator faults are outside the ASCII protocol; production use should add a watchdog and hard emergency stop.

## Verification boundary

CPython tests verify formatting, shared vectors, module defaults and source-level integration contracts. XML parsing verifies the Keil project structure. Hardware APIs, ARM compilation, UART signal integrity, kinematics and closed-loop performance require the target hardware procedure in [`deployment.md`](deployment.md).
