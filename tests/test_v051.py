"""Second skill, packaging and the offline tool. A mock server stands in for Ollama."""
import contextlib
import http.server
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "skills/bc-learn/scripts"))
import offline_tutor
import progress


class Mock(http.server.BaseHTTPRequestHandler):
    seen = []
    redirect = False
    counts = {"prompt_eval_count": 3000, "eval_count": 200}

    def reply(self, body):
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if Mock.redirect:
            self.send_response(302)
            self.send_header("Location", "http://example.invalid/api/tags")
            self.end_headers()
            return
        self.reply({"models": [{"name": "small:latest"}, {"name": "big:latest", "remote_host": "https://example.invalid"}]})

    def do_POST(self):
        Mock.seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.reply({"message": {"content": "mock answer"}, **Mock.counts})

    def log_message(self, *args):
        pass


class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.HTTPServer(("127.0.0.1", 0), Mock)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.host = f"127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def run_tool(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = offline_tutor.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_sends_core_guide_and_question_to_the_local_model(self):
        code, out, _ = self.run_tool("Where does it run?", "--guide", "transactions", "--model", "small", "--host", self.host)
        self.assertEqual((code, out.strip()), (0, "mock answer"))
        sent = Mock.seen[-1]
        text = sent["messages"][0]["content"]
        self.assertIn("compact core", text)
        self.assertIn("OnAfterPostSalesDoc", text)
        self.assertTrue(text.endswith("Request: Where does it run?"))
        self.assertEqual((sent["model"], sent["stream"], sent["options"]["num_ctx"]), ("small:latest", False, 8192))

    def test_refuses_remote_hosts_remote_models_and_missing_models(self):
        before = len(Mock.seen)
        for args, reason in [
            (("--model", "small", "--host", "example.invalid:11434"), "Loopback"),
            (("--model", "small", "--host", "10.0.0.5:11434"), "Loopback"),
            (("--model", "small", "--host", "localhost:11434"), "Loopback"),
            (("--model", "big", "--host", self.host), "cloud"),
            (("--model", "absent", "--host", self.host), "not pulled"),
        ]:
            code, _, err = self.run_tool("x", "--guide", "transactions", *args)
            self.assertEqual(code, 2, args)
            self.assertIn(reason, err)
        self.assertEqual(len(Mock.seen), before)

    def test_every_guide_fits_the_requested_context_and_overflow_stops(self):
        for skill in ("business-central", "bc-learn"):
            for guide in (ROOT / "skills" / skill / "references").glob("*.md"):
                offline_tutor.budget(offline_tutor.compose(skill, guide.stem, "x"), 8192)
        code, _, err = self.run_tool("x", "--guide", "pitfalls", "--num-ctx", "2048", "--dry-run")
        self.assertEqual(code, 2)
        self.assertIn("rough estimate", err)

    def test_a_redirect_is_refused_and_nothing_else_is_requested(self):
        before = len(Mock.seen)
        Mock.redirect = True
        self.addCleanup(setattr, Mock, "redirect", False)
        code, _, err = self.run_tool("x", "--guide", "transactions", "--model", "small", "--host", self.host)
        self.assertEqual(code, 2)
        self.assertIn("redirect", err)
        self.assertEqual(len(Mock.seen), before)

    def test_guides_come_only_from_the_references_folder(self):
        for guide in ("../../../tools/core", "..\\..\\..\\tools\\core", "/etc/passwd", "missing"):
            code, _, err = self.run_tool("x", "--guide", guide, "--dry-run")
            self.assertEqual(code, 2, guide)
            self.assertIn("Unknown guide", err)

    def test_a_full_context_is_reported_from_the_server_count(self):
        self.addCleanup(setattr, Mock, "counts", Mock.counts)
        Mock.counts = {"prompt_eval_count": 8192, "eval_count": 0}
        code, out, err = self.run_tool("x", "--guide", "transactions", "--model", "small", "--host", self.host)
        self.assertEqual((code, out.strip()), (1, "mock answer"))
        self.assertIn("was filled", err)
        Mock.counts = {}
        code, _, err = self.run_tool("x", "--guide", "transactions", "--model", "small", "--host", self.host)
        self.assertEqual(code, 0)
        self.assertIn("did not report", err)

    def test_the_answer_is_limited_and_a_cut_answer_is_reported(self):
        # qwen2.5-coder:7b on Ollama 0.40.15 wrote 11,947 tokens into a context of 4,120.
        self.addCleanup(setattr, Mock, "counts", Mock.counts)
        Mock.counts = {"prompt_eval_count": 2000, "eval_count": 900, "done_reason": "length"}
        code, _, err = self.run_tool("x", "--guide", "transactions", "--model", "small", "--host", self.host, "--num-ctx", "4096")
        self.assertEqual(code, 1)
        self.assertIn("was cut", err)
        options = Mock.seen[-1]["options"]
        prompt = len(Mock.seen[-1]["messages"][0]["content"])
        self.assertEqual(options["num_predict"], 4096 - prompt // 3)
        self.assertGreaterEqual(options["num_predict"], offline_tutor.RESERVE)


class Learning(unittest.TestCase):
    def test_every_lab_has_goal_starter_hint_and_proof(self):
        labs = progress.labs()
        self.assertEqual(len(labs), 11)
        self.assertEqual({lab[0] for lab in labs}, set("123456"))
        for path in (ROOT / "skills/bc-learn/references").glob("*.md"):
            for section in path.read_text(encoding="utf-8").split("\n## Lab ")[1:]:
                for part in ("**Goal.**", "**Starter.**", "**Hint.**", "**Proof.**"):
                    self.assertEqual(section.count(part), 1, (path.name, section[:20], part))

    def test_progress_is_local_and_rejects_unknown_labs(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "nested" / "progress.json"
            with contextlib.redirect_stdout(io.StringIO()) as out:
                progress.main(["--file", str(file), "done", "3.1", "--hint"])
                progress.main(["--file", str(file), "done", "3.2"])
            self.assertIn("3 Objects    2/2 done, 1 with hint, pending: -", out.getvalue())
            self.assertEqual(set(json.loads(file.read_text(encoding="utf-8"))), {"3.1", "3.2"})
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                progress.main(["--file", str(file), "done", "9.9"])


class Packaging(unittest.TestCase):
    def test_each_plugin_ships_only_its_skill_folder(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual([p["name"] for p in market["plugins"]], ["business-central", "bc-learn"])
        for plugin in market["plugins"]:
            folder = ROOT / plugin["source"]
            self.assertEqual((plugin["strict"], plugin["skills"]), (False, ["./"]))
            # A plugin manifest inside the folder makes Codex list the skill as name:name.
            self.assertFalse((folder / ".claude-plugin").exists())
            self.assertIn(f"name: {plugin['name']}\n", (folder / "SKILL.md").read_text(encoding="utf-8"))
            self.assertEqual((folder / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
            self.assertFalse(list(folder.rglob("expected*.json")))

    def test_both_readmes_give_the_install_without_the_marketplace_option(self):
        # Claude Code 2.1.220 on macOS rejects `plugin install --marketplace`.
        for name in ("README.md", "README.es.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("claude plugin marketplace add Romen-Adama-Dev/business-central-skills", text)
            self.assertIn("claude plugin install business-central@business-central-skills", text)

    def test_audit_fixes_stay_fixed(self):
        refs = ROOT / "skills/business-central/references"
        self.assertIn('== "ALLAB0001"', (refs / "telemetry.md").read_text(encoding="utf-8"))
        self.assertIn("a second time", (refs / "report-run.md").read_text(encoding="utf-8"))
        runner = (ROOT / "examples/local-tests/local-tests.ps1").read_text(encoding="utf-8")
        self.assertIn("hostHelperFolder", runner)
        self.assertNotIn("GetTempPath", runner)
        self.assertFalse((ROOT / "skills/business-central/scripts/check_release.py").exists())
        self.assertIsNone(re.search(r"local-tests|check_release", (ROOT / "skills/business-central/SKILL.md").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
