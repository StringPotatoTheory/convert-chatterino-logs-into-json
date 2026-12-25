import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class TestRenderWindow(unittest.TestCase):
    def convert(self, text):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "chat.log"
            log.write_text(text, encoding="utf8")
            subprocess.run(
                [sys.executable, str(Path(__file__).resolve().with_name("main.py")), log.name],
                cwd=directory,
                check=True,
                stdout=subprocess.PIPE,
            )
            return json.loads(Path(directory, "chat.log.json").read_text(encoding="utf8"))

    def test_last_message_has_five_seconds_on_screen(self):
        chat = self.convert("[21:19:25] alex: first\n[21:19:30] pat: last\n")
        self.assertEqual(chat["video"], {"start": 76765, "end": 76775})
        self.assertEqual([c["message"]["body"] for c in chat["comments"]], ["first", "last"])

    def test_single_message_has_a_nonempty_render_window(self):
        chat = self.convert("[00:00:00] alex: hello")
        self.assertEqual(chat["video"], {"start": 0, "end": 5})
        self.assertEqual(len(chat["comments"]), 1)

    def test_render_end_can_cross_midnight(self):
        chat = self.convert("[23:59:59] alex: before\n[00:00:01] pat: after\n")
        self.assertEqual(chat["video"], {"start": 86399, "end": 86406})

    def test_no_messages(self):
        chat = self.convert("Logging started\n")
        self.assertEqual(chat["comments"], [])
        self.assertNotIn("video", chat)
