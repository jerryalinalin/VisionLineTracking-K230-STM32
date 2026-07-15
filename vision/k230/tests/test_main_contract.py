"""Static regressions for the hardware-only K230 entry point."""

import ast
from pathlib import Path
import unittest


MAIN_PATH = Path(__file__).resolve().parents[1] / "src" / "main.py"


class TestMainContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = ast.parse(MAIN_PATH.read_text(encoding="utf-8"))

    def test_camera_format_is_imported(self):
        imported = {
            alias.name
            for node in ast.walk(self.tree)
            if isinstance(node, ast.ImportFrom) and node.module == "src.config"
            for alias in node.names
        }
        self.assertIn("CAMERA_FORMAT", imported)

    def test_line_detector_result_is_unpacked_in_declared_order(self):
        expected = ["_", "offset", "angle"]
        matching_targets = []
        for node in ast.walk(self.tree):
            if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Call):
                continue
            func = node.value.func
            if not isinstance(func, ast.Attribute) or func.attr != "find_line_center":
                continue
            for target in node.targets:
                if isinstance(target, ast.Tuple):
                    matching_targets.append(
                        [item.id for item in target.elts if isinstance(item, ast.Name)]
                    )
        self.assertIn(expected, matching_targets)


if __name__ == "__main__":
    unittest.main()
