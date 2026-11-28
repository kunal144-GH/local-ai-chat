"""Bot management: scheduling, Telegram/WhatsApp polling, and wake-from-sleep."""

import json
import os
import re
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from app_paths import get_app_data_dir

OLLAMA_API = "http://localhost:11434"

BOT_CONFIG_DIR = get_app_data_dir()
BOT_CONFIG_PATH = BOT_CONFIG_DIR / "bot_config.json"


# ---------------------------------------------------------------------------
#  Persistence
# ---------------------------------------------------------------------------

def load_bots() -> list[dict]:
    """Load all saved bot configurations from disk."""
    try:
        with BOT_CONFIG_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
    except (OSError, json.JSONDecodeError, TypeError):
        pass
    return []


def save_bots(bots: list[dict]) -> None:
    """Persist the bot list to disk atomically."""
    BOT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    tmp = BOT_CONFIG_PATH.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(bots, f, ensure_ascii=False, indent=2)
    os.replace(tmp, BOT_CONFIG_PATH)


def new_bot_record() -> dict:
    """Create a blank bot configuration dict."""
    return {
        "id": uuid.uuid4().hex,
        "name": "New Bot",
        "system_prompt": "You are a helpful assistant.",
        "schedule_enabled": False,
        "schedule_interval_minutes": 60,
        "auto_start": False,
        "telegram_bot_token": "",
        "telegram_chat_id": "",
        "whatsapp_webhook_url": "",
        "wake_on_lan_mac": "",
        "created_at": time.time(),
    }


# ---------------------------------------------------------------------------
#  Telegram helpers
# ---------------------------------------------------------------------------

def send_telegram(token: str, chat_id: str, text: str) -> bool:
    """Post a message to a Telegram chat.  Returns True on success."""
    if not token or not chat_id:
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": text}).encode()
    req = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read())
        return result.get("ok", False)
    except Exception:
        return False


def poll_telegram(token: str, offset: int = 0, timeout: int = 5) -> tuple[list[dict], int]:
    """Long-poll the Telegram Bot API for new messages.

    Returns (list_of_messages, next_offset).
    """
    if not token:
        return [], offset
    url = (
        f"https://api.telegram.org/bot{token}/getUpdates?"
        f"offset={offset}&timeout={timeout}&allowed_updates=message"
    )
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=timeout + 10) as resp:
            data = json.loads(resp.read())
    except Exception:
        return [], offset

    messages = []
    new_offset = offset
    for update in data.get("result", []):
        uid = int(update.get("update_id", 0))
        if uid >= new_offset:
            new_offset = uid + 1
        msg = update.get("message", {})
        text = msg.get("text", "")
        chat_id = str(msg.get("chat", {}).get("id", ""))
        if text:
            messages.append({"text": text, "chat_id": chat_id, "update_id": uid})
    return messages, new_offset


# ---------------------------------------------------------------------------
#  WhatsApp helpers (generic webhook / Twilio-compatible)
# ---------------------------------------------------------------------------

def send_whatsapp(webhook_url: str, text: str) -> bool:
    """POST a JSON payload to the configured WhatsApp webhook.

    Works with generic webhooks (n8n, Make, Zapier) or Twilio-style endpoints.
    """
    if not webhook_url:
        return False
    payload = json.dumps({"body": text, "message": text}).encode()
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20):
            pass
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
#  Wake-from-sleep  (Windows-only)
# ---------------------------------------------------------------------------

def prevent_sleep():
    """Tell Windows to stay awake (ES_CONTINUOUS | ES_SYSTEM_REQUIRED).

    This keeps the PC from going back to sleep when our polling thread is
    active.  Call it once when starting the listener loop.
    """
    if os.name != "nt":
        return
    try:
        import ctypes
        ES_CONTINUOUS = 0x80000000
        ES_SYSTEM_REQUIRED = 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(
            ES_CONTINUOUS | ES_SYSTEM_REQUIRED
        )
    except Exception:
        pass


def allow_sleep():
    """Allow Windows to sleep again (clear the flag)."""
    if os.name != "nt":
        return
    try:
        import ctypes
        ES_CONTINUOUS = 0x80000000
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
    except Exception:
        pass


def send_wake_on_lan(mac_address: str) -> bool:
    """Send a Wake-on-LAN magic packet on the local broadcast.

    This is useful when the bot receives a message on Telegram/WhatsApp and
    wants to wake the local PC from sleep.  The MAC should be the PC's own
    Ethernet/Wi-Fi adapter address (useful for remote wake scenarios over LAN
    relay or when this script runs as a service on a companion device).
    """
    mac_clean = re.sub(r"[^0-9a-fA-F]", "", mac_address)
    if len(mac_clean) != 12:
        return False
    mac_bytes = bytes.fromhex(mac_clean)
    magic = b"\xff" * 6 + mac_bytes * 16
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(magic, ("<broadcast>", 9))
        sock.close()
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
#  Ollama chat helper (used by scheduled bot runs)
# ---------------------------------------------------------------------------

def run_ollama_chat(
    model: str,
    system_prompt: str,
    user_prompt: str,
    context_tokens: int = 16384,
) -> str:
    """Send a simple chat completion to Ollama and return the reply text."""
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "options": {"num_ctx": context_tokens},
    }).encode()
    req = urllib.request.Request(
        f"{OLLAMA_API}/api/chat",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        data = json.loads(resp.read())
    return data.get("message", {}).get("content", "").strip()


# ---------------------------------------------------------------------------
#  BotRunner  –  manages one bot's lifecycle (timer + telegram polling)
# ---------------------------------------------------------------------------

class BotRunner:
    """Runs one bot: scheduled prompts and optional Telegram/WhatsApp polling."""

    def __init__(self, bot_cfg: dict, model: str, ui_queue=None,
                 context_tokens: int = 16384):
        self.cfg = dict(bot_cfg)
        self.bot_id = self.cfg["id"]
        self.model = model
        self.context_tokens = context_tokens
        self.ui_queue = ui_queue
        self._stop = threading.Event()
        self._threads: list[threading.Thread] = []
        self._telegram_offset = 0

    # -- public API ---------------------------------------------------------

    def start(self):
        self._stop.clear()
        if self.cfg.get("schedule_enabled"):
            t = threading.Thread(target=self._schedule_loop, daemon=True)
            t.start()
            self._threads.append(t)
        if self.cfg.get("telegram_bot_token"):
            t = threading.Thread(target=self._telegram_poll_loop, daemon=True)
            t.start()
            self._threads.append(t)
            prevent_sleep()

    def stop(self):
        self._stop.set()
        allow_sleep()
        for t in self._threads:
            t.join(timeout=8)
        self._threads.clear()

    def run_now(self, user_prompt: str = "Hello!") -> str:
        """Execute the bot once synchronously and return the reply."""
        reply = run_ollama_chat(
            self.model,
            self.cfg.get("system_prompt", ""),
            user_prompt,
            self.context_tokens,
        )
        self._broadcast(reply)
        return reply

    @property
    def running(self) -> bool:
        return not self._stop.is_set() and bool(self._threads)

    # -- internals ----------------------------------------------------------

    def _emit(self, kind: str, *args):
        if self.ui_queue is not None:
            self.ui_queue.put((kind, self.bot_id, *args))

    def _broadcast(self, text: str):
        """Send the bot reply to configured external channels."""
        token = self.cfg.get("telegram_bot_token", "")
        chat_id = self.cfg.get("telegram_chat_id", "")
        wh = self.cfg.get("whatsapp_webhook_url", "")
        if token and chat_id:
            send_telegram(token, chat_id, text)
        if wh:
            send_whatsapp(wh, text)

    def _schedule_loop(self):
        interval = max(1, int(self.cfg.get("schedule_interval_minutes", 60))) * 60
        while not self._stop.wait(interval):
            try:
                reply = self.run_now("Scheduled check-in. Provide a status update.")
                self._emit("bot_scheduled_reply", reply)
            except Exception as e:
                self._emit("bot_error", str(e))

    def _telegram_poll_loop(self):
        """Continuously poll Telegram for inbound messages."""
        while not self._stop.is_set():
            try:
                token = self.cfg.get("telegram_bot_token", "")
                messages, self._telegram_offset = poll_telegram(
                    token, self._telegram_offset, timeout=10
                )
                for msg in messages:
                    # Wake-from-sleep on inbound message
                    prevent_sleep()
                    mac = self.cfg.get("wake_on_lan_mac", "")
                    if mac:
                        send_wake_on_lan(mac)
                    try:
                        reply = run_ollama_chat(
                            self.model,
                            self.cfg.get("system_prompt", ""),
                            msg["text"],
                            self.context_tokens,
                        )
                        send_telegram(token, msg["chat_id"], reply)
                        self._emit("bot_telegram_reply", msg["text"], reply)
                    except Exception as e:
                        send_telegram(
                            token, msg["chat_id"],
                            f"⚠ Bot error: {e}"
                        )
                        self._emit("bot_error", str(e))
            except Exception:
                pass
            # Brief sleep between poll cycles even on error
            self._stop.wait(2)
