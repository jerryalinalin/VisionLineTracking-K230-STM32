# K230 → STM32 UART protocol

This document is the source of truth for perception frames sent by the K230
vision computer to the STM32 motion controller.

## Transport

- UART: 115200 baud, 8 data bits, no parity, 1 stop bit
- Encoding: ASCII
- Framing: one record per line, terminated by `\n`
- Direction: K230 to STM32

The receiver must buffer bytes until a newline is available. A DMA callback is
not guaranteed to contain exactly one complete frame.

## Frame

```text
A±ddd|D±ddd|V0/1|X±ddd|Y±ddd|H0/1\n
```

| Field | Meaning | Unit | Valid range |
| --- | --- | --- | --- |
| `A` | line angle | degrees | -180 to +180 |
| `D` | line-center horizontal offset | pixels | camera-dependent |
| `V` | object detected flag | boolean | 0 or 1 |
| `X` | object horizontal offset from image center | pixels | camera-dependent |
| `Y` | object vertical offset from image center | pixels | camera-dependent |
| `H` | horizontal stop-line detected flag | boolean | 0 or 1 |

`Y` is an image-space coordinate offset. It is not a physical distance in
millimetres. Any distance estimate requires a separately calibrated model and
a new protocol field.

When line angle or offset is unavailable, its field uses the error sentinel
`A00E` or `D00E`. When `V0` is sent, `X000|Y000` are placeholders and must not
be interpreted as a detected position.

## Receiver rules

1. Accept a frame only after its newline terminator is received.
2. Require every field exactly once and in the documented order.
3. Reject malformed numbers and out-of-range values.
4. Mark line data invalid when either `A` or `D` uses the `00E` sentinel.
5. Mark object coordinates invalid when `V0` is present.
6. Stop or enter a safe state when no valid frame arrives within the
   application timeout.

The current protocol has no sequence number or checksum. It is suitable for a
short point-to-point UART link; stronger integrity requirements should be
introduced as a versioned protocol change.

Machine-readable examples are maintained in [`test_vectors.json`](test_vectors.json).
