"""Unit tests for the Madz AI core and terminal, using a fake Ollama server."""
import http.server
import json
import os
import sys
import tempfile
import threading
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "config/includes.chroot"
sys.path.insert(0, str(ROOT / "usr/lib/madz"))
os.environ["HOME"] = tempfile.mkdtemp()
import madz_ai as ai  # noqa: E402

madz = SourceFileLoader("madz_cli", str(ROOT / "usr/local/bin/madz")).load_module()


class FakeOllama(http.server.BaseHTTPRequestHandler):
    reply = "Sure.\n```bash\necho hello-madz\n```"

    def log_message(self, *a):
        pass

    def do_GET(self):
        body = json.dumps({"models": [{"name": "qwen2.5-coder:7b"}, {"name": "qwen3:4b"}]}).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeOllama.last = req
        self.send_response(200)
        self.end_headers()
        for word in self.reply.split(" "):
            self.wfile.write(json.dumps({"message": {"content": word + " "}, "done": False}).encode() + b"\n")
        self.wfile.write(json.dumps({"done": True}).encode() + b"\n")


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.cfg = dict(ai.DEFAULTS, ollama_url=f"http://127.0.0.1:{cls.srv.server_port}", user_name="Dev")

    def test_backend_picks_local_code_model(self):
        self.assertEqual(ai.pick_backend(self.cfg, "code"), ("ollama", "qwen2.5-coder:7b"))

    def test_stream(self):
        out = ai.chat([{"role": "user", "content": "hi"}], cfg=self.cfg)
        self.assertIn("echo hello-madz", out)
        self.assertEqual(FakeOllama.last["model"], "qwen3:4b")

    def test_no_backend_message(self):
        cfg = dict(self.cfg, ollama_url="http://127.0.0.1:9", provider="auto")
        os.environ.pop("NVIDIA_API_KEY", None)
        with self.assertRaises(ai.AIError):
            ai.pick_backend(cfg)

    def test_strip_thinking(self):
        self.assertEqual(ai.strip_thinking("<think>hmm</think>Answer"), "Answer")

    def test_terminal_runs_approved_command(self):
        s = madz.Session(auto=True)
        results = s.act("```bash\necho hello-madz\n```")
        self.assertIn("hello-madz", results[0])

    def test_terminal_blocks_dangerous_in_auto(self):
        s = madz.Session(auto=True)
        madz.ask = lambda *a, **k: "n"
        results = s.act("```bash\nrm -rf /\n```")
        self.assertIn("declined", results[0])

    def test_file_write_with_approval(self):
        d = tempfile.mkdtemp()
        os.chdir(d)
        madz.ask = lambda *a, **k: "y"
        madz.Session().act("```file:app/hello.py\nprint('hi')\n```")
        self.assertEqual(Path(d, "app/hello.py").read_text(), "print('hi')\n")

    def test_suggestions(self):
        tips = ai.suggestions({"disk_root": "90/100 GiB (90%)", "ram": "1/8 GiB (12%)"})
        self.assertTrue(any("Disk" in t for t in tips))

    def test_snapshot(self):
        self.assertIn("time", ai.system_snapshot())


if __name__ == "__main__":
    unittest.main(verbosity=2)
