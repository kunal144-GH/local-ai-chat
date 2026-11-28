import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import platform_support

VM_STAT_OUTPUT = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages free:                                5000.
Pages active:                             90000.
Pages inactive:                            3000.
Pages speculative:                         1000.
Pages purgeable:                            500.
"""

SAY_OUTPUT = """Albert              en_US    # Hello! My name is Albert.
Eddy (English (US)) en_US    # Hello! My name is Eddy.
Kyoko               ja_JP    # こんにちは、私の名前はKyokoです。
Daniel              en_GB    # Hello! My name is Daniel.
"""


def completed(stdout):
    return subprocess.CompletedProcess(args=[], returncode=0, stdout=stdout, stderr="")


class MacosMemoryTests(unittest.TestCase):
    def test_available_memory_counts_reclaimable_pages(self):
        def fake_run(command, **_kwargs):
            if command[0] == "sysctl":
                return completed("34359738368\n")
            return completed(VM_STAT_OUTPUT)

        with patch("platform_support.subprocess.run", side_effect=fake_run):
            status = platform_support.macos_memory_status()

        self.assertEqual(status["total"], 34359738368)
        self.assertEqual(status["available"], (5000 + 3000 + 1000 + 500) * 16384)

    def test_memory_is_unknown_when_sysctl_fails(self):
        with patch("platform_support.subprocess.run", side_effect=OSError):
            status = platform_support.macos_memory_status()

        self.assertEqual(status, {"total": None, "available": None})


class MacosVoiceTests(unittest.TestCase):
    def test_lists_english_voices_including_names_with_spaces_and_parentheses(self):
        with patch("platform_support.subprocess.run", return_value=completed(SAY_OUTPUT)):
            voices = platform_support.list_macos_voices()

        self.assertEqual(
            voices,
            [
                ("Offline · Albert", "Albert"),
                ("Offline · Eddy (English (US))", "Eddy (English (US))"),
                ("Offline · Daniel", "Daniel"),
            ],
        )

    def test_voice_list_is_empty_when_say_is_missing(self):
        with patch("platform_support.subprocess.run", side_effect=OSError):
            self.assertEqual(platform_support.list_macos_voices(), [])


class PathTests(unittest.TestCase):
    def test_app_data_dir_is_named_after_the_app(self):
        self.assertEqual(platform_support.app_data_dir().name, "LocalAIChat")

    def test_macos_app_data_dir_is_in_application_support(self):
        with patch.object(platform_support, "IS_WINDOWS", False), patch.object(
            platform_support, "IS_MACOS", True
        ):
            self.assertEqual(
                platform_support.app_data_dir(),
                Path.home() / "Library" / "Application Support" / "LocalAIChat",
            )


if __name__ == "__main__":
    unittest.main()
