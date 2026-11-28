# Local AI Chat

<p align="center">
  <img src="app_logo.png" alt="Local AI Chat logo" width="112">
</p>

Version **0.0.2** · [MIT License](./LICENSE)

A desktop chat app for running an AI agent against a local Ollama server. It uses a dark graphite-and-gold theme, saves conversations on this device, and makes the selected workspace available to the agent.

![Local AI Chat showing the main chat window](assets/app_screenshot.png)

## Requirements

- Python 3.10 or newer
- [Ollama](https://ollama.com/) installed; the app connects at `http://localhost:11434` and can start the local server
- At least one model installed in Ollama
- Windows speech recognition and a configured microphone for **Dictate**; macOS users can use their configured system Dictation shortcut in the composer
- Wispr Flow installed for **Voice chat**

## Setup

In PowerShell, from the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Install a model if needed:

```powershell
ollama serve
ollama pull <model-name>
```

If Ollama is installed but not running, use **Start Ollama** in the app.

Then run the app:

```powershell
python local_chat_app.py
```

On Windows, double-click [`Local AI Chat.bat`](./Local%20AI%20Chat.bat) to launch the app using the project's `.venv`.

To build a single-file Windows executable, install the build dependencies with `.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt`, then double-click [`build_windows.bat`](./build_windows.bat). The executable is written to `dist\Local AI Chat.exe`. It includes the app and UI assets, but Ollama and its models must still be installed separately.

## macOS app

Download a platform build from [GitHub Releases](https://github.com/kunal144-GH/local-ai-chat/releases):

- `Local.AI.Chat.exe` is for Windows.
- `Local.AI.Chat-macOS-arm64.zip` is for Apple silicon Macs.
- `Local.AI.Chat-macOS-x86_64.zip` is for Intel Macs.

Unzip the download and move **Local AI Chat.app** to Applications. These builds are not code-signed or notarized; the first launch may require Control-clicking the app and choosing **Open**. Ollama requires macOS 14 or newer and must be installed separately.

To run or build from source on a Mac:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 local_chat_app.py
```

For a packaged `.app` bundle, install `requirements-build.txt` and run `bash build_macos.sh`. The script creates an architecture-specific ZIP in `dist/`; the macOS release workflow builds both architectures.

When the app cannot find Ollama, **Install Ollama** opens the official download page. After installing, use **↻** to reconnect. If Ollama is running but has no models, **Get a model** offers approximate RAM/VRAM-based Qwen 2.5 recommendations; a model is downloaded only after the user selects and confirms it. Internet access is needed for Ollama and model downloads.

Choose an installed model from the menu in the app. Use **Change** to choose the workspace the agent can work in. Attachments support text and source-code files up to 250 KB.

The model picker widens for longer model names and shows the detected format, context window, and an uncensored marker when the model metadata identifies one. **Load** starts Ollama if needed, loads the selected model with the active `num_ctx`, and keeps it ready for ten minutes. The **NUM_CTX** slider sets the active context for each request from 4K to 128K in 4K steps. It can change the model's saved `num_ctx` setting without changing that saved model. The model's native maximum is shown separately, and requests are capped at that maximum. The memory estimate includes the model file and an FP16 KV-cache estimate; it turns green when that estimate fits available RAM plus detected NVIDIA VRAM, and red when it exceeds available memory. Actual allocations can differ with GPU offload and cache settings.

The composer checks spelling locally and underlines likely misspellings. Right-click in the composer for Cut, Copy, Paste, and Select All; an underlined word also offers spelling replacements and a session-only ignore option. Right-click chat text to copy it or select it all. Text is never corrected automatically, and the spelling checker does not use the network.

**Voice chat** opens Wispr Flow; focus the chat composer and use the shortcut configured in Flow to dictate. The app's **Dictate** button uses Windows speech recognition and inserts the transcript directly into the composer. On macOS, use the Dictation shortcut configured in System Settings > Keyboard while the composer is focused.

Choose an installed Windows or macOS system voice (offline) to keep spoken replies local. Aria, Guy, Sonia, and Neerja are available through Edge TTS. Those online voices send reply text to Edge TTS for synthesis. Use **Speak replies** for automatic playback or the speaker icon on an individual response.

Use **Summary** to ask the selected local model for a compact Markdown handoff and save it alongside an HTML reading copy. Markdown is the recommended file to feed back to an AI model because it uses less formatting markup and fewer tokens.

## Chat history

Chats are saved under `%LOCALAPPDATA%\LocalAIChat\chats.json` on Windows and `~/Library/Application Support/LocalAIChat/chats.json` on macOS. They stay on this device and can be reopened from the Recents list. Use the × on a recent chat to delete it after confirmation.

The Ollama HTTP client and chat-history store are separate from the desktop UI and exposed through small protocols, so these dependencies can be substituted independently. History writes are atomic; if the saved file cannot be parsed, the app preserves it and warns rather than overwriting it.

## Files

- `local_chat_app.py` — desktop chat interface and local agent integration
- `app_paths.py` — platform-specific application data directories
- `ollama_service.py` — Ollama API client, independent of Tkinter
- `chat_history.py` — validated, atomic local chat persistence
- `spelling_service.py` — offline spelling checks and suggestions
- `local_chat.py` — command-line agent
- `run_local_agent.py` — small agent example
- `requirements.txt` — Python dependencies
- `requirements-build.txt` — optional packaging dependencies
- `build_windows.bat` — builds the single-file Windows executable
- `build_macos.sh` — builds a macOS `.app` bundle and ZIP
- `VERSION` — current release version
- `LICENSE` — MIT open-source license
- `pyspellchecker` — bundled offline English spelling dictionary
- `tests/` — focused unit tests for the Ollama client and chat-history store
- `app_logo.svg` — scalable vector source for the gold bat-inspired logo
- `app_logo_desktop.ico` — transparent multi-resolution Windows icon exported from the vector logo for the app window/taskbar
- `app_logo.ico` — fallback multi-resolution window icon
