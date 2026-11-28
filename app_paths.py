"""Platform-specific paths used by Local AI Chat."""

import os
import sys
from pathlib import Path


def get_app_data_dir(platform_name=None, home=None, environ=None):
    platform_name = platform_name or sys.platform
    home_path = Path.home() if home is None else Path(home)
    environment = os.environ if environ is None else environ

    if platform_name == "win32":
        base_path = Path(environment.get("LOCALAPPDATA", home_path))
    elif platform_name == "darwin":
        base_path = home_path / "Library" / "Application Support"
    else:
        base_path = Path(
            environment.get("XDG_DATA_HOME", home_path / ".local" / "share")
        )

    return base_path / "LocalAIChat"
