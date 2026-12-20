"""Exercise the documented commands without starting a shell or external tools."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TOOL = Path("plugins/redteam-kit/scripts/main.py")


class Walkthrough(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.repo = self.home / "local checkout"
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns(
            ".git", ".venv", ".env*", "__pycache__", "promo"))
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.repo)
        # Load the copied modules even if another test imported the originals.
        for context in (patch.dict(os.environ, {"HOME": str(self.home)}, clear=True),
                        patch.object(sys, "path", [str(self.repo / TOOL.parent)] + sys.path),
                        patch.dict(sys.modules)):
            context.start()
            self.addCleanup(context.stop)
        for module in TOOL.parent.glob("*.py"):
            sys.modules.pop(module.stem, None)

    def cli(self, script, *args):
        self.assertEqual(Path(script).resolve(), self.repo / TOOL)
        output, errors = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", [script, *args]), redirect_stdout(output), redirect_stderr(errors):
            with self.assertRaises(SystemExit) as result:
                runpy.run_path(script, run_name="__main__")
        self.assertEqual(result.exception.code, 0, (args, errors.getvalue(), output.getvalue()))
        return output.getvalue()

    def walkthrough(self, name, lang):
        doc = Path(name).read_text(encoding="utf-8")
        blocks = re.findall(r"^```sh\n(.*?)^```$", doc, re.M | re.S)
        variables = {"PWD": str(self.repo)}
        actions = []
        # Only support the file and variable operations used in these guides.
        # Unknown commands fail the test instead of running arbitrary shell text.
        for block in blocks:
            if ' setup --directory ' in block:
                break
            for line in block.splitlines():
                if line.startswith(("git clone ", "cd redteam-kit", "claude ")):
                    continue
                if line == "practice=$(mktemp -d)":
                    variables["practice"] = tempfile.mkdtemp(dir=self.home)
                    continue
                words = [re.sub(r"\$(\w+)", lambda m: variables[m[1]], word)
                         for word in shlex.split(line)]
                if words[0].startswith("tool="):
                    variables["tool"] = words[0].split("=", 1)[1]
                elif words[0] == "export":
                    key, value = words[1].split("=", 1)
                    self.assertTrue(key.startswith("REDTEAM_KIT_"))
                    os.environ[key] = value
                elif words[0] == "unset":
                    for key in words[1:]:
                        del os.environ[key]
                elif words[0] == "cp":
                    dest = Path(words[-1])
                    self.assertTrue(dest.resolve().is_relative_to(Path(variables["practice"])))
                    for src in words[1:-1]:
                        self.assertTrue(Path(src).resolve().is_relative_to(self.repo))
                        shutil.copy(src, dest)
                else:
                    env = {}
                    if words[0].startswith("XDG_CONFIG_HOME="):
                        env["XDG_CONFIG_HOME"] = words.pop(0).split("=", 1)[1]
                    self.assertEqual(words[0], "python3", line)
                    actions.append(words[2])
                    with patch.dict(os.environ, env):
                        output = self.cli(*words[1:])
                    if words[2] == "escalations":
                        self.assertEqual(json.loads(output), [])
                    if words[2] == "summary":
                        self.assertEqual(json.loads(output)["capture"]["rate"], 0.5)
        self.assertEqual(actions, "example brief check table record escalations gate measure summary".split())
        practice = Path(variables["practice"])
        events = (practice / "ledger.jsonl").read_text(encoding="utf-8").splitlines()
        review, measure = map(json.loads, events)
        self.assertEqual(review["language"], lang)
        self.assertEqual(Path(review["directory"]), practice)
        self.assertEqual(measure["source"], "manual")
        self.assertFalse((self.home / ".config/redteam-kit/config.json").exists())
        self.assertFalse((self.home / ".local/state/redteam-kit/ledger.jsonl").exists())
        self.assertFalse((practice / "config/redteam-kit/config.json").exists())
        self.assertFalse(any(k.startswith("REDTEAM_KIT_") for k in os.environ))
        return practice

    def test_readme_commands(self):
        for name, lang in (("README.md", "ko"), ("README.en.md", "en")):
            with self.subTest(name=name):
                first = self.walkthrough(name, lang)
                self.assertNotEqual(first, self.walkthrough(name, lang))

    def test_example_documents(self):
        for lang in ("en", "ko"):
            with self.subTest(lang=lang):
                common = ["--directory", "examples/" + lang, "--language", lang]
                self.cli(str(TOOL), "check", "--verify-cites", "REDTEAM.md", *common)
                db = self.home / (lang + ".jsonl")
                self.cli(str(TOOL), "record", "--run", "export-v1-plan", "--stage", "plan",
                         "--no-blind", "--latency-min", "3", "--table", "PROCESSING.md",
                         "--redteam", "REDTEAM.md", "--ledger", str(db), *common)
                items = json.loads(db.read_text(encoding="utf-8"))["items"]
                self.assertEqual([item["id"] for item in items], ["R-01", "I-01", "P-01", "T-01"])
