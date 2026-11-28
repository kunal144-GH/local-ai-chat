# Local AI Chat

<p align="center">
  <img src="app_logo.png" alt="Local AI Chat logo" width="112">
</p>

Version **0.0.1** · [MIT License](./LICENSE)

A desktop chat app for running an AI agent against a local Ollama server. It uses a dark graphite-and-gold theme, saves conversations on this device, and makes the selected workspace available to the agent. It runs on **Windows** and **macOS**. macOS support was tested on Apple silicon; Intel Macs have SDK wheels available but are untested.

- [Requirements](#requirements)
- [Setup on Windows](#setup-on-windows)
- [Setup on macOS](#setup-on-macos)
- [macOS user guide](#macos-user-guide)
- [macOS troubleshooting](#macos-troubleshooting)
- [Using the app](#using-the-app)
- [Chat history](#chat-history)

![Local AI Chat showing the main chat window](assets/app_screenshot.png)

## Requirements

- Python 3.10 or newer **with Tk support** (`tkinter`)
- [Ollama](https://ollama.com/) installed; the app connects at `http://localhost:11434` and can start the local server
- At least one model installed in Ollama
- Windows only: Windows speech recognition and a configured microphone for **Dictate**
- Optional: Wispr Flow (Windows or macOS) for **Voice chat**

| Feature | Windows | macOS |
|---|---|---|
| Chat, model picker, `NUM_CTX`, summaries, history, spell check | Yes | Yes |
| Web search toggle | Yes | Yes |
| Offline spoken replies | Windows voices | macOS `say` voices (English) |
| Online spoken replies (Edge TTS) | Yes | Yes |
| **Dictate** button | Windows speech recognition | Hidden. Use macOS Dictation (press **Fn** twice) in the composer. |
| **Voice chat** (Wispr Flow) | Yes | Yes |
| RAM estimate | System RAM plus NVIDIA VRAM | Unified memory (reclaimable RAM) |
| Single-file executable | `build_windows.bat` | Not provided; run from source |

## Setup on Windows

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

When the app cannot find Ollama, **Install Ollama** opens the official Ollama download page for your platform. After installing, use **↻** to reconnect. If Ollama is running but has no models, **Get a model** offers approximate RAM/VRAM-based Qwen 2.5 recommendations; a model is downloaded only after the user selects and confirms it. Internet access is needed for Ollama and model downloads.

## Setup on macOS

Tested on macOS with Homebrew Python 3.12 (Apple silicon). Use a Python that includes Tk: the Python from [python.org](https://www.python.org/downloads/macos/) or Homebrew works. The `/usr/bin/python3` that ships with Xcode Command Line Tools has an old Tk that renders a blank or broken window, so do not use it.

### 1. Install the prerequisites

```bash
brew install python@3.12 python-tk@3.12 ollama
```

`python-tk@3.12` provides `tkinter`; without it the app fails with `No module named '_tkinter'`. The Ollama desktop app from <https://ollama.com/download/mac> works too; the app finds either install.

### 2. Get the code and set up the environment

```bash
git clone https://github.com/kunal144-GH/local-ai-chat.git
cd local-ai-chat
./setup_mac.sh
```

`setup_mac.sh` checks the Python version and Tk, creates `.venv`, and installs `requirements.txt`. To use a specific interpreter: `PYTHON=/opt/homebrew/bin/python3.12 ./setup_mac.sh`. If the script is not executable, run `chmod +x setup_mac.sh run_mac.sh "Local AI Chat.command"` once.

Manual equivalent:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 3. Start Ollama and install a model

```bash
brew services start ollama     # or: ollama serve   (or open the Ollama app)
ollama pull qwen2.5:7b         # any model; see the sizing table below
ollama list
```

If Ollama is installed but not running when you open the app, click **Start Ollama** in the app. If no model is installed, **Get a model** recommends Qwen 2.5 sizes for your memory and downloads one after you confirm.

### 4. Run the app

```bash
./run_mac.sh
```

Or double-click **`Local AI Chat.command`** in Finder. The first time, macOS may block it because it was downloaded from the internet: right-click it, choose **Open**, then confirm. Alternatively run `python local_chat_app.py` inside the activated `.venv`.

### Choosing a model for your Mac

Apple silicon shares one pool of memory between the CPU and GPU, so the model plus its context cache must fit in unified memory with room left for macOS and your other apps. As a rough guide for 4-bit models at a 16K context:

| Unified memory | Comfortable model size |
|---|---|
| 8 GB | up to about 3B parameters |
| 16 GB | up to about 8B parameters |
| 32 GB | up to about 14B-32B parameters |
| 64 GB and up | 32B-70B parameters |

The **NUM_CTX** slider raises memory use quickly; the app's RAM estimate turns red when the model plus context exceeds available memory. Lower `NUM_CTX` first if responses become slow.

## macOS user guide

Layout: the left sidebar holds **New chat**, your **Recents**, and the **Workspace** folder. The main area holds the conversation and the composer. The model controls sit at the top.

1. **Pick a workspace.** Click **Change** under **WORKSPACE** and choose a folder. The agent can read and write inside it and, because tool permissions are set to allow-all, can run commands there without asking. Use a dedicated or throwaway folder, not your home directory or a repository you cannot afford to modify.
2. **Pick a model.** Open the model menu at the top. Models installed in Ollama are listed with their format, context window and size. Press **↻** to refresh the list after pulling a new model.
3. **Set the context window.** Drag **NUM_CTX** (4K to 128K in 4K steps). Requests are capped at the model's native maximum. Click **Load** to load the model into memory and keep it ready for ten minutes.
4. **Chat.** Type in the composer and press **Return** to send, or **Shift+Return** for a new line. Press **Stop** while a reply is streaming to cancel it. The starter cards on the empty screen send their prompt immediately when clicked.
5. **Attach files.** **Attach file** adds text and source-code files up to 250 KB. **Emoji** opens an emoji picker.
6. **Web search.** Click **Web search: Off** to turn it on for the next message. The app queries DuckDuckGo for that one request, passes the results to the model, and lists the sources under the reply. While it is on, the agent's file and shell tools are disabled for that turn.
7. **Speak replies.** Pick a voice, then either tick **Speak replies** to read every reply aloud or click the speaker icon on one reply. **Offline** voices use macOS `say` and stay on your Mac; the macOS default and the English voices installed in System Settings → Accessibility → Spoken Content → System Voice → Manage Voices appear in the list. **Aria, Guy, Sonia and Neerja** use Edge TTS and send the reply text to Microsoft for synthesis. Click the square icon to stop playback.
8. **Dictate by voice.** The **Dictate** button is hidden on macOS. Click in the composer and press **Fn** twice (or the shortcut set in System Settings → Keyboard → Dictation) to use macOS Dictation. For **Voice chat**, install [Wispr Flow](https://wisprflow.ai), click **Voice chat** to open it, focus the composer, then use the shortcut you configured in Flow.
9. **Summary.** Click **Summary ↓** to have the selected model write a Markdown handoff plus an HTML reading copy of the current chat. Feed the Markdown file back to a model in a new chat to continue the work.
10. **History.** Conversations are saved after each exchange and listed under **Recents**. Click the **×** on a recent chat to delete it after confirmation.
11. **Context menus.** Right-click (or Control-click) in the composer for Cut, Copy, Paste and Select All, or on an underlined word for spelling suggestions. Right-click chat text to copy it or select it all.

Where things are stored on macOS:

| Item | Location |
|---|---|
| Chat history | `~/Library/Application Support/LocalAIChat/chats.json` |
| Models | `~/.ollama/models` |
| Summaries | Wherever you choose in the save dialog (`.md` plus `.html`) |

Because the app is privacy-first, the only network traffic is Ollama and model downloads, web search when you enable it, and Edge TTS when you choose an online voice.

## macOS troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named '_tkinter'` | `brew install python-tk@3.12` (match your Python version), then re-run `./setup_mac.sh`. |
| Blank or tiny window, or a Tk deprecation warning | You are using the Xcode `/usr/bin/python3`. Use Homebrew or python.org Python and recreate `.venv`. |
| `Ollama executable was not found` | `brew install ollama`, or install the app from <https://ollama.com/download/mac>. |
| Status shows **Ollama is offline** | Run `brew services start ollama`, `ollama serve`, or click **Start Ollama**. |
| Model list is empty | Run `ollama pull <model>`, then press **↻**. |
| No sound | Check output volume and that `afplay` works: `afplay assets/response_chime.wav`. |
| Offline voices list only shows the default | Download voices in System Settings → Accessibility → Spoken Content → System Voice → Manage Voices. |
| **Voice chat** says Wispr Flow was not found | Install Wispr Flow for macOS and open it once. |
| `Local AI Chat.command` is blocked | Right-click → **Open** once, or run `xattr -d com.apple.quarantine "Local AI Chat.command"`. |
| Replies are slow or the Mac swaps | Choose a smaller model or lower **NUM_CTX**. |

## Using the app

These details apply on both platforms.

Choose an installed model from the menu in the app. Use **Change** to choose the workspace the agent can work in. Attachments support text and source-code files up to 250 KB.

The model picker widens for longer model names and shows the detected format, context window, and an uncensored marker when the model metadata identifies one. **Load** starts Ollama if needed, loads the selected model with the active `num_ctx`, and keeps it ready for ten minutes. The **NUM_CTX** slider sets the active context for each request from 4K to 128K in 4K steps. It can change the model's saved `num_ctx` setting without changing that saved model. The model's native maximum is shown separately, and requests are capped at that maximum. The memory estimate includes the model file and an FP16 KV-cache estimate; it turns green when that estimate fits available RAM plus detected NVIDIA VRAM, and red when it exceeds available memory. Actual allocations can differ with GPU offload and cache settings.

The composer checks spelling locally and underlines likely misspellings. Right-click in the composer for Cut, Copy, Paste, and Select All; an underlined word also offers spelling replacements and a session-only ignore option. Right-click chat text to copy it or select it all. Text is never corrected automatically, and the spelling checker does not use the network.

**Voice chat** opens Wispr Flow; focus the chat composer and use the shortcut configured in Flow to dictate. On Windows, the app's **Dictate** button uses Windows speech recognition and inserts the transcript directly into the composer. On macOS, use system Dictation (press **Fn** twice) instead.

Choose an installed offline voice (Windows voices, or macOS `say` voices) to keep spoken replies local. Aria, Guy, Sonia, and Neerja are available through Edge TTS. Those online voices send reply text to Edge TTS for synthesis. Use **Speak replies** for automatic playback or the speaker icon on an individual response.

Use **Summary** to ask the selected local model for a compact Markdown handoff and save it alongside an HTML reading copy. Markdown is the recommended file to feed back to an AI model because it uses less formatting markup and fewer tokens.

## Chat history

Chats are saved under `%LOCALAPPDATA%\LocalAIChat\chats.json` on Windows and `~/Library/Application Support/LocalAIChat/chats.json` on macOS. They stay on this device and can be reopened from the Recents list. Use the × on a recent chat to delete it after confirmation.

The Ollama HTTP client and chat-history store are separate from the desktop UI and exposed through small protocols, so these dependencies can be substituted independently. History writes are atomic; if the saved file cannot be parsed, the app preserves it and warns rather than overwriting it.

## Files

- `local_chat_app.py` — desktop chat interface and local agent integration
- `ollama_service.py` — Ollama API client, independent of Tkinter
- `chat_history.py` — validated, atomic local chat persistence
- `spelling_service.py` — offline spelling checks and suggestions
- `local_chat.py` — command-line agent
- `run_local_agent.py` — small agent example
- `requirements.txt` — Python dependencies
- `platform_support.py` — Windows/macOS differences: data folder, Ollama lookup, sounds, voices, memory, fonts
- `flat_button.py` — themed button used on macOS, where `tk.Button` ignores custom colours
- `setup_mac.sh`, `run_mac.sh`, `Local AI Chat.command` — macOS setup and launchers
- `requirements-build.txt` — optional Windows packaging dependencies
- `build_windows.bat` — builds the single-file Windows executable
- `VERSION` — current release version
- `LICENSE` — MIT open-source license
- `pyspellchecker` — bundled offline English spelling dictionary
- `tests/` — focused unit tests for the Ollama client and chat-history store
- `app_logo.svg` — scalable vector source for the gold bat-inspired logo
- `app_logo_desktop.ico` — transparent multi-resolution Windows icon exported from the vector logo for the app window/taskbar
- `app_logo.ico` — fallback multi-resolution window icon
