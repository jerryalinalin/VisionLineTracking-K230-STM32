"""
Tests for UARTSender formatting logic.

UARTSender uses string formatting for its output protocol.
These tests verify the formatting and clamping independently
of actual UART hardware.
"""

import json
from pathlib import Path
import unittest
from unittest.mock import MagicMock
from src.comm.uart import UARTSender


class TestUARTSenderFormatting(unittest.TestCase):
    """Test _fmt static method and combined message format."""

    def setUp(self):
        self.mock_uart = MagicMock()
        self.sender = UARTSender(self.mock_uart, max_offset=400)

    def test_fmt_positive(self):
        result = self.sender._fmt("A", 42, 180)
        self.assertEqual(result, "A+042")

    def test_fmt_negative(self):
        result = self.sender._fmt("D", -37, 400)
        self.assertEqual(result, "D-037")

    def test_fmt_zero(self):
        result = self.sender._fmt("X", 0, 400)
        self.assertEqual(result, "X+000")

    def test_fmt_none(self):
        result = self.sender._fmt("A", None, 180)
        self.assertEqual(result, "A00E")

    def test_fmt_clamp_upper(self):
        result = self.sender._fmt("D", 999, 400)
        self.assertEqual(result, "D+400")

    def test_fmt_clamp_lower(self):
        result = self.sender._fmt("D", -999, 400)
        self.assertEqual(result, "D-400")

    def test_combined_all_zeros(self):
        """When nothing is detected, send a safe 'all clear' message."""
        self.sender.send_combined_data(None, None, False, 0, 0, False)
        expected = "A00E|D00E|V0|X000|Y000|H0\n"
        self.mock_uart.write.assert_called_once_with(expected.encode())

    def test_combined_line_only(self):
        """When only line data is valid, object section should be V0."""
        self.sender.send_combined_data(15, -60, False, 0, 0, False)
        expected = "A+015|D-060|V0|X000|Y000|H0\n"
        self.mock_uart.write.assert_called_once_with(expected.encode())

    def test_combined_object_found(self):
        """When an object is found, V1 with coordinates."""
        self.sender.send_combined_data(None, None, True, 120, -45, False)
        expected = "A00E|D00E|V1|X+120|Y-045|H0\n"
        self.mock_uart.write.assert_called_once_with(expected.encode())

    def test_combined_hline_found(self):
        """When a horizontal line is found, H1."""
        self.sender.send_combined_data(None, None, False, 0, 0, True)
        expected = "A00E|D00E|V0|X000|Y000|H1\n"
        self.mock_uart.write.assert_called_once_with(expected.encode())

    def test_combined_everything(self):
        """All detection results present simultaneously."""
        self.sender.send_combined_data(23, -55, True, 100, -30, True)
        expected = "A+023|D-055|V1|X+100|Y-030|H1\n"
        self.mock_uart.write.assert_called_once_with(expected.encode())

    def test_shared_protocol_vectors(self):
        vectors_path = Path(__file__).resolve().parents[3] / "protocol" / "test_vectors.json"
        vectors = json.loads(vectors_path.read_text(encoding="utf-8"))["vectors"]

        for vector in vectors:
            with self.subTest(vector=vector["name"]):
                uart = MagicMock()
                sender = UARTSender(uart, max_offset=400)
                sender.send_combined_data(*vector["inputs"])
                uart.write.assert_called_once_with(vector["frame"].encode())


class TestUARTSenderEdgeCases(unittest.TestCase):
    """Corner cases for UART sending."""

    def test_uart_write_exception_handled(self):
        """A UART write failure should be caught and not crash."""
        mock = MagicMock()
        mock.write.side_effect = Exception("IO error")
        sender = UARTSender(mock, max_offset=400)
        # Should not raise
        sender.send_combined_data(0, 0, False, 0, 0, False)


if __name__ == "__main__":
    unittest.main()
