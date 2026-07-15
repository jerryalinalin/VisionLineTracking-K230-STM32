"""
UART communication module.

Provides a structured data sender that formats line patrol, object,
and horizontal line detection results into a compact string protocol
and transmits them over UART to the robot control board.

Protocol format (one line per frame):
    A±ddd|D±ddd|V0/1|X±ddd|Y±ddd|H0/1

    A    — Line angle (degrees)
    D    — Line offset (pixels)
    V    — Object found flag (0/1)
    X    — Object horizontal offset
    Y    — Object vertical offset
    H    — Horizontal line flag (0/1)
"""

try:
    from machine import UART
except ImportError:
    # Allow tests to run on standard CPython
    UART = object  # type: ignore


class UARTSender:
    """
    UART data sender with formatted output.

    Usage:
        sender = UARTSender(uart_instance, max_offset=400)
        sender.send_combined_data(angle, offset, found_obj, dx, dy, found_hline)
    """

    def __init__(self, uart: UART, max_offset: int = 400) -> None:
        """
        Args:
            uart: Initialised UART instance.
            max_offset: Max absolute offset value for clamping.
        """
        self.uart = uart
        self.max_offset = max_offset

    @staticmethod
    def _fmt(prefix: str, value: float | None, limit: int = 180) -> str:
        """
        Format a numeric value as a signed 3-digit prefixed string.

        Args:
            prefix: Single-character label (e.g. "A", "D", "X", "Y").
            value: Numeric value to format.
            limit: Clamp range [−limit, +limit].

        Returns:
            e.g. "A+003", "D-120", or "A00E" if value is None.
        """
        if value is None:
            return f"{prefix}00E"
        v = int(round(value))
        v = max(-limit, min(limit, v))
        sign = "+" if v >= 0 else "-"
        return f"{prefix}{sign}{abs(v):03d}"

    def send_combined_data(
        self,
        line_angle: float | None,
        line_offset: float | None,
        found_object: bool,
        object_dx: float | None,
        object_dy: float | None,
        found_hline: bool,
    ) -> None:
        """
        Format and send all detection results in one UART message.

        Args:
            line_angle: Line angle from LineDetector (degrees).
            line_offset: Line offset from LineDetector (pixels).
            found_object: Whether a green object was detected.
            object_dx: Object horizontal offset (pixels).
            object_dy: Object vertical offset (pixels).
            found_hline: Whether a horizontal line was detected.
        """
        angle_str = self._fmt("A", line_angle, 180)
        offset_str = self._fmt("D", line_offset, self.max_offset)

        if found_object:
            obj_str = (
                f"V1"
                f"|{self._fmt('X', object_dx, self.max_offset)}"
                f"|{self._fmt('Y', object_dy, self.max_offset)}"
            )
        else:
            obj_str = "V0|X000|Y000"

        hline_str = "H1" if found_hline else "H0"

        data = f"{angle_str}|{offset_str}|{obj_str}|{hline_str}\n"

        try:
            self.uart.write(data.encode())
        except Exception as e:
            print("UART write fail:", e)
