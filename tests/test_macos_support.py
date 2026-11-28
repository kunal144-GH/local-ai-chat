import queue
import threading
import unittest
from unittest.mock import Mock, patch

from local_chat_app import LocalChatApp, play_audio_file


class MacOSAudioTests(unittest.TestCase):
    @patch("local_chat_app.subprocess.Popen")
    @patch("local_chat_app.shutil.which", return_value="/usr/bin/afplay")
    @patch("local_chat_app.sys.platform", "darwin")
    def test_online_voice_audio_uses_afplay(self, _which, popen):
        process = Mock()
        process.poll.side_effect = [None, 0, 0]
        process.communicate.return_value = (None, "")
        process.returncode = 0
        popen.return_value = process

        play_audio_file("/tmp/reply.mp3", cancel_event=threading.Event())

        popen.assert_called_once()
        self.assertEqual(
            popen.call_args.args[0], ["/usr/bin/afplay", "/tmp/reply.mp3"]
        )
        process.communicate.assert_called_once_with(timeout=5)

    @patch("local_chat_app.subprocess.run")
    @patch("local_chat_app.sys.platform", "darwin")
    def test_offline_voice_discovery_uses_macos_say(self, run):
        run.return_value = Mock(
            stdout="Alex en_US # default voice\nSamantha en_US # voice\n",
            stderr="",
        )
        app = LocalChatApp.__new__(LocalChatApp)
        app.ui_queue = queue.Queue()

        app._load_offline_voices_worker()

        self.assertEqual(run.call_args.args[0], ["say", "-v", "?"])
        self.assertEqual(
            app.ui_queue.get_nowait(),
            (
                "offline_voices",
                [("Offline · Alex", "Alex"), ("Offline · Samantha", "Samantha")],
            ),
        )

    @patch("local_chat_app.subprocess.Popen")
    @patch("local_chat_app.sys.platform", "darwin")
    def test_offline_speech_uses_macos_say(self, popen):
        process = Mock()
        process.communicate.return_value = (None, "")
        process.returncode = 0
        popen.return_value = process
        app = LocalChatApp.__new__(LocalChatApp)
        app.speech_session_id = "session"
        app.speech_process = None

        app._speak_with_macos(
            "Hello, Mac.", "Alex", "session", threading.Event()
        )

        self.assertEqual(popen.call_args.args[0], ["say", "-v", "Alex"])
        process.communicate.assert_called_once_with(
            input="Hello, Mac.", timeout=60
        )
        self.assertIsNone(app.speech_process)

    @patch("local_chat_app.sys.platform", "darwin")
    def test_dictate_button_explains_using_macos_dictation(self):
        app = LocalChatApp.__new__(LocalChatApp)
        app._set_connection_status = Mock()

        app._toggle_dictation()

        app._set_connection_status.assert_called_once()
        self.assertIn(
            "macOS Dictation", app._set_connection_status.call_args.args[0]
        )


if __name__ == "__main__":
    unittest.main()
