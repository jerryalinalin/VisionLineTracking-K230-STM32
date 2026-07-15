"""Static regressions for the STM32 integration boundary.

These checks do not replace a Keil or ARM compiler build. They protect the
repository-level protocol and scheduling decisions that can be verified on a
host machine.
"""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIRMWARE = ROOT / "firmware" / "stm32f407"
APP = FIRMWARE / "App"
MAIN = FIRMWARE / "Core" / "Src" / "main.c"
PROJECT = FIRMWARE / "MDK-ARM" / "Car_VET6.uvprojx"


class TestFirmwareContract(unittest.TestCase):
    def test_unified_protocol_parser_exists(self):
        self.assertTrue((APP / "VisionProtocol.c").is_file())
        self.assertTrue((APP / "VisionProtocol.h").is_file())
        parser = (APP / "VisionProtocol.c").read_text(encoding="utf-8")
        self.assertIn("VisionProtocol_Parse", parser)
        self.assertIn("object_y_px", parser)

    def test_main_uses_parser_and_state_machine(self):
        main = MAIN.read_text(encoding="utf-8")
        self.assertIn("VisionProtocol_Parse", main)
        self.assertIn("SM_Run();", main)
        self.assertNotIn("uint8_t Count=", main)
        self.assertIsNone(re.search(r"HAL_Delay\((1400|1800|2000)", main))

    def test_object_y_is_not_described_as_distance(self):
        source = (APP / "MyCar_Param.c").read_text(encoding="utf-8")
        header = (APP / "MyCar_Param.h").read_text(encoding="utf-8")
        self.assertNotIn("g_BlockData.distance", source)
        self.assertNotIn("int16_t distance", header)

    def test_duplicate_uart_sample_is_removed(self):
        self.assertFalse((FIRMWARE / "BSP" / "UART" / "bsp_UART.c").exists())
        project = PROJECT.read_text(encoding="utf-8")
        self.assertNotIn("bsp_UART", project)
        self.assertIn("VisionProtocol.c", project)


if __name__ == "__main__":
    unittest.main()
