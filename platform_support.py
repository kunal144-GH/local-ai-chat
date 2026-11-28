"""Operating-system helpers kept apart from the Tkinter UI.

Windows keeps its original behaviour in ``local_chat_app.py``. This module
supplies the macOS equivalents (``afplay``, ``say``, ``vm_stat``, ``open``) and
the per-platform paths and labels the UI needs.
"""

import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"

APP_DIR_NAME = "LocalAIChat"

if IS_WINDOWS:
    DEFAULT_OFFLINE_VOICE_LABEL = "Windows default (offline)"
    OLLAMA_DOWNLOAD_URL = "https://ollama.com/download/windows"
    OFFLINE_VOICE_SOURCE = "Windows"
elif IS_MACOS:
    DEFAULT_OFFLINE_VOICE_LABEL = "macOS default (offline)"
    OLLAMA_DOWNLOAD_URL = "https://ollama.com/download/mac"
    OFFLINE_VOICE_SOURCE = "macOS"
else:
    DEFAULT_OFFLINE_VOICE_LABEL = "System default (offline)"
    OLLAMA_DOWNLOAD_URL = "https://ollama.com/download"
    OFFLINE_VOICE_SOURCE = "System"

_MACOS_OLLAMA_CANDIDATES = (
    "/opt/homebrew/bin/ollama",
    "/usr/local/bin/ollama",
    "/Applications/Ollama.app/Contents/Resources/ollama",
)
_SAY_VOICE_LINE = re.compile(
    r"^(?P<name>.+?)\s+(?P<lang>[A-Za-z]{2,3}[_-][A-Za-z0-9]+)\s+#"
)


def app_data_dir() -> Path:
    """Return the per-user folder for chat history and settings."""
    if IS_WINDOWS:
        base = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
    elif IS_MACOS:
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share")))
    return base / APP_DIR_NAME


def find_ollama_executable() -> str | None:
    """Locate the Ollama CLI on PATH or in its usual install locations."""
    executable = shutil.which("ollama")
    if executable:
        return executable
    if IS_WINDOWS:
        candidates = [
            Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
            / "Programs"
            / "Ollama"
            / "ollama.exe",
            Path(os.environ.get("ProgramFiles", "C:\\Program Files"))
            / "Ollama"
            / "ollama.exe",
        ]
    elif IS_MACOS:
        candidates = [Path(path) for path in _MACOS_OLLAMA_CANDIDATES]
    else:
        candidates = []
    return next((str(path) for path in candidates if path.is_file()), None)


def macos_memory_status() -> dict:
    """Return total and reclaimable RAM in bytes using sysctl and vm_stat."""
    unavailable = {"total": None, "available": None}
    try:
        total = int(
            subprocess.run(
                ["sysctl", "-n", "hw.memsize"],
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
            ).stdout.strip()
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return unavailable
    available = None
    try:
        output = subprocess.run(
            ["vm_stat"], capture_output=True, text=True, timeout=5, check=True
        ).stdout
        page_size_match = re.search(r"page size of (\d+) bytes", output)
        page_size = int(page_size_match.group(1)) if page_size_match else 16384
        pages = 0
        for label in (
            "Pages free",
            "Pages inactive",
            "Pages speculative",
            "Pages purgeable",
        ):
            match = re.search(rf"^{label}:\s+(\d+)\.", output, re.MULTILINE)
            if match:
                pages += int(match.group(1))
        available = min(total, pages * page_size)
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return {"total": total, "available": available}


def register_font_macos(path) -> bool:
    """Make a bundled font available to this process through CoreText."""
    if not IS_MACOS:
        return False
    try:
        import ctypes
        import ctypes.util

        core_foundation = ctypes.CDLL(ctypes.util.find_library("CoreFoundation"))
        core_text = ctypes.CDLL(ctypes.util.find_library("CoreText"))
        core_foundation.CFURLCreateFromFileSystemRepresentation.restype = ctypes.c_void_p
        core_foundation.CFURLCreateFromFileSystemRepresentation.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_long,
            ctypes.c_bool,
        ]
        core_foundation.CFRelease.argtypes = [ctypes.c_void_p]
        core_text.CTFontManagerRegisterFontsForURL.restype = ctypes.c_bool
        core_text.CTFontManagerRegisterFontsForURL.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_void_p,
        ]
        encoded = os.fsencode(os.path.abspath(path))
        url = core_foundation.CFURLCreateFromFileSystemRepresentation(
            None, encoded, len(encoded), False
        )
        if not url:
            return False
        try:
            # Scope 1 = kCTFontManagerScopeProcess: undone when the app exits.
            return bool(
                core_text.CTFontManagerRegisterFontsForURL(url, 1, ctypes.c_void_p())
            )
        finally:
            core_foundation.CFRelease(url)
    except (AttributeError, OSError, TypeError):
        return False


def play_sound_file(path) -> bool:
    """Start a short sound without blocking. Return whether it started."""
    if not IS_MACOS:
        return False
    try:
        subprocess.Popen(
            ["afplay", str(path)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except OSError:
        return False


def play_audio_file_macos(path, cancel_event=None, on_process=None) -> None:
    """Play an audio file with ``afplay`` until it ends or is cancelled."""
    process = subprocess.Popen(
        ["afplay", str(path)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    if on_process is not None:
        on_process(process)
    cancelled = threading.Event() if cancel_event is None else cancel_event
    while process.poll() is None:
        if cancelled.is_set():
            process.terminate()
            break
        cancelled.wait(0.05)
    stderr = process.stderr.read() if process.stderr else ""
    process.wait()
    if process.returncode and not cancelled.is_set():
        raise OSError(stderr.strip() or "macOS could not play the generated voice audio.")


def list_macos_voices(language_prefix: str = "en") -> list[tuple[str, str]]:
    """Return ``(label, voice_name)`` pairs for installed ``say`` voices."""
    try:
        output = subprocess.run(
            ["say", "-v", "?"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    voices = []
    seen = set()
    for line in output.splitlines():
        match = _SAY_VOICE_LINE.match(line)
        if not match:
            continue
        name = match.group("name").strip()
        language = match.group("lang").lower().replace("-", "_")
        if not language.startswith(language_prefix.lower()) or name in seen:
            continue
        seen.add(name)
        voices.append((f"Offline · {name}", name))
    return voices


def start_macos_speech(voice_name: str) -> subprocess.Popen:
    """Start ``say`` reading UTF-8 text from stdin with an optional voice."""
    command = ["say"]
    if voice_name:
        command += ["-v", voice_name]
    command += ["-f", "-"]
    return subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def open_macos_app(app_name: str) -> tuple[bool, str]:
    """Open an installed macOS application by name."""
    try:
        result = subprocess.run(
            ["open", "-a", app_name],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as error:
        return False, str(error)
    if result.returncode:
        return False, result.stderr.strip() or f"{app_name} could not be opened."
    return True, ""
