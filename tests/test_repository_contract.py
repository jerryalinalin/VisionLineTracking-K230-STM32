from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class TestRepositoryContract(unittest.TestCase):
    def test_publication_documents_exist(self):
        required = [
            "README.md",
            "LICENSE",
            "THIRD_PARTY.md",
            "docs/architecture.md",
            "docs/hardware.md",
            "docs/deployment.md",
            "protocol/uart_protocol.md",
            ".github/workflows/ci.yml",
        ]
        for relative in required:
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_readme_describes_complete_system_and_verification_boundary(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for phrase in [
            "CanMV K230",
            "STM32F407",
            "UART",
            "已验证",
            "实机复验",
            "vision/k230",
            "firmware/stm32f407",
        ]:
            self.assertIn(phrase, text)

    def test_no_known_personal_or_affiliation_markers_in_project_docs(self):
        forbidden_patterns = [
            r"[A-Za-z]:\\(?:Users|Documents|Desktop|Workspace)\\",
            r"[\w.+-]+@(?!users\.noreply\.github\.com)[\w.-]+\.[A-Za-z]{2,}",
            r"(?:学校|院系|学号|队名|真实姓名)\s*[:：]",
        ]
        paths = [ROOT / "README.md", ROOT / "LICENSE", ROOT / "THIRD_PARTY.md"]
        paths.extend((ROOT / "docs").glob("*.md"))
        for path in paths:
            text = path.read_text(encoding="utf-8")
            for pattern in forbidden_patterns:
                self.assertIsNone(re.search(pattern, text), f"{pattern!r} found in {path}")

    def test_ci_runs_only_offline_checks(self):
        text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("unittest", text)
        self.assertIn("check_markdown_links.py", text)
        for command in ["arm-none-eabi", "uv4", "pio run", "apt-get"]:
            self.assertNotIn(command, text)

    def test_generated_and_private_material_is_not_tracked(self):
        forbidden_suffixes = {".pdf", ".mp4", ".hex", ".axf", ".o", ".map"}
        for path in ROOT.rglob("*"):
            if ".git" in path.parts or not path.is_file():
                continue
            self.assertNotIn(path.suffix.lower(), forbidden_suffixes, str(path))


if __name__ == "__main__":
    unittest.main()
