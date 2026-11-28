import unittest
from pathlib import Path

from app_paths import get_app_data_dir


class AppDataDirectoryTests(unittest.TestCase):
    def test_windows_uses_local_app_data(self):
        path = get_app_data_dir(
            "win32",
            home=r"C:\Users\Kunal",
            environ={"LOCALAPPDATA": r"C:\Users\Kunal\AppData\Local"},
        )

        self.assertEqual(
            path, Path(r"C:\Users\Kunal\AppData\Local") / "LocalAIChat"
        )

    def test_macos_uses_application_support(self):
        path = get_app_data_dir("darwin", home="/Users/kunal", environ={})

        self.assertEqual(
            path,
            Path("/Users/kunal/Library/Application Support/LocalAIChat"),
        )

    def test_linux_honors_xdg_data_home(self):
        path = get_app_data_dir(
            "linux",
            home="/home/kunal",
            environ={"XDG_DATA_HOME": "/mnt/data"},
        )

        self.assertEqual(path, Path("/mnt/data/LocalAIChat"))


if __name__ == "__main__":
    unittest.main()
