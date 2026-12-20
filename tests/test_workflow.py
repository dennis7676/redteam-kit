import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

TESTS = Path(__file__).resolve().parent
SCRIPTS = TESTS.parent / "plugins" / "redteam-kit" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import common
import demo
import main
import settings


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.root = self.home / "project"
        self.root.mkdir()
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        env = patch.dict(os.environ, {"HOME": str(self.home)}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.cfg = settings.config_path()
        self.db = self.home / ".local" / "state" / settings.NAME / "ledger.jsonl"
        self.sample = json.loads(common.read(SCRIPTS / "example.json"))
        self.ko = json.loads(common.read(TESTS / "ko.json"))
        for path, text in self.sample["files"].items():
            self.write(path, text)
        self.write("review.md", demo.document(common.language("en"), self.sample))
        self.brief = "brief --stage plan --target plan.md --card goal.md --executor-vendor anthropic --out".split()
        self.check = "check --verify-cites review.md".split()
        self.record = ("record --stage plan --blind --latency-min 3 --reviewed-at 2025-01-01T10:00:00Z "
                       "--redteam review.md --table table.md --run").split()

    def write(self, path, text):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def cli(self, *args, code=0):
        output, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(err):
            actual = main.main(list(args))
        self.assertEqual(actual, code, (args, output.getvalue(), err.getvalue()))
        self.assertNotIn("Traceback", err.getvalue())
        if code == 2:
            self.assertEqual(len(err.getvalue().splitlines()), 1)
        return output.getvalue() + err.getvalue()

    def config(self, **changes):
        cfg = dict(settings.read(settings.DEFAULTS), directory=str(self.root), **changes)
        self.write(self.cfg, json.dumps(cfg))
        return cfg

    def events(self):
        return [json.loads(line) for line in common.read(self.db).splitlines()]

    def table(self, change=None, lang="en", path="table.md"):
        data = self.sample if lang == "en" else self.ko
        t = common.language(lang)
        rows = [common.header(t["processing"])]
        for i, ident in enumerate(("R-01", "I-01", "P-01", "T-01")):
            values = [ident, t["kinds"][common.KINDS[ident[0]]], t["levels"]["high"] if i == 0 else "-"]
            values.extend(data["decisions"][i])
            if i == 0:
                for index, value in (change or {}).items():
                    values[index] = value
            rows.append(common.row(values))
        self.write(path, "\n".join(rows))

    def test_example_isolated(self):
        os.environ.update(REDTEAM_KIT_LANGUAGE="ko", REDTEAM_KIT_DIRECTORY=str(self.home / "missing"))
        self.write(self.cfg, "{")
        self.write(self.db, "original")
        output = self.cli("example")
        self.assertIn("5 findings", output)
        self.assertIn("1/1 objections adopted", output)
        self.assertLessEqual(len(output.splitlines()), 15)
        self.assertLessEqual(max(map(len, output.splitlines())), 90)
        self.assertEqual(self.cfg.read_bytes(), b"{")
        self.assertEqual(self.db.read_bytes(), b"original")

    def test_setup_and_upgrade(self):
        self.cli("setup", "--directory", str(self.root))
        self.cli("setup", "--language", "ko", code=2)
        cfg = self.config(ledger="", custom=False, author_vendor="", language="ko")
        before = self.cfg.read_bytes()
        future = self.home / "future.json"
        self.write(future, json.dumps(dict(settings.read(settings.DEFAULTS), version=2, extra="new")))
        with patch.object(settings, "DEFAULTS", future):
            self.cli("setup", "--directory", str(self.home))
            actual = json.loads(self.cli("config"))
        self.assertEqual(actual, dict(cfg, version=2, extra="new", resolved_ledger=str(self.db)))
        self.assertEqual(before, self.cfg.read_bytes())

    def test_configuration_priority(self):
        cfg = json.loads(self.cli("config"))
        self.assertEqual(cfg["directory"], str(self.home))
        self.assertEqual(cfg["resolved_ledger"], str(self.db))
        self.assertEqual(cfg["language"], "en")
        self.cli(*self.brief, "run/BRIEF.md")
        self.assertTrue((self.root / "run/BRIEF.md").exists())
        self.assertFalse(self.cfg.exists())
        self.config(language="ko", ledger="custom")
        cfg = json.loads(self.cli("config"))
        self.assertEqual([cfg[k] for k in ("directory", "language", "ledger")], [str(self.root), "ko", "custom"])
        os.environ.update(REDTEAM_KIT_DIRECTORY=str(self.home), REDTEAM_KIT_LANGUAGE="en",
                          REDTEAM_KIT_LEDGER="env")
        cfg = json.loads(self.cli("config"))
        self.assertEqual([cfg[k] for k in ("directory", "language", "ledger")], [str(self.home), "en", "env"])
        cfg = json.loads(self.cli("config", "--directory", ".", "--ledger", "arg", "--language", "ko"))
        self.assertEqual([cfg[k] for k in ("directory", "language", "ledger")], [str(self.root), "ko", "arg"])
        os.environ["XDG_STATE_HOME"] = "relative"
        self.cli("config", code=2)

    def test_bilingual_five_violations(self):
        for lang, data, evasion in (("en", self.sample, "Further review needed"),
                                    ("ko", self.ko, self.ko["defer"])):
            t = common.language(lang)
            self.cli(*self.brief, lang + "/BRIEF.md", "--language", lang)
            args = self.check + ["--language", lang, "--brief", lang + "/BRIEF.md"]
            doc = demo.document(t, data)
            self.write("review.md", doc)
            self.cli(*args)
            first = data["rows"][0]
            duplicate = common.row(first)
            for old, new, key in [(first[3], "unknown", "citation"), ("goal.md:1", "goal.md:99", "range"),
                                  ("Keep the original.", "Incorrect", "quote"), (first[4], evasion, "evasive"),
                                  (duplicate, duplicate + "\n" + duplicate, "duplicate")]:
                with self.subTest(lang=lang, key=key):
                    self.write("review.md", doc.replace(old, new))
                    self.assertIn(t[key].split("{")[0], self.cli(*args, code=1))

    def test_markdown_and_recommendations(self):
        doc = common.read(Path("review.md"))
        for value in ("Do it?", "Pause the work", "-", "Reconsider", "x | y"):
            self.write("review.md", doc.replace("Save a copy", value))
            self.cli(*self.check, code=1)
        for value in ("[Security] Pause the work", "\x60x|y\x60", r"x\|y", '"Do it?"',
                      "Save a copy and discuss later"):
            self.write("review.md", doc.replace("Save a copy", value) + "\n\x60\x60\x60\n## Improvements\n\x60\x60\x60")
            self.cli(*self.check)
        for old, new in [("I recommend", "We see"), ("R-01", "R-1"), ("High", "unknown"),
                         ("Benefit", "Detail"), ("---|", "--|"), ("goal.md:1", "missing.md:1")]:
            self.write("review.md", doc.replace(old, new))
            self.cli(*self.check, code=1)
        self.cli("check", "missing.md", code=2)

    def test_brief_lookup_and_quote_windows(self):
        self.write("docs/rules file.md", "One\nTwo\nThree\nFour\nFive\nSix")
        self.cli(*self.brief, "BRIEF.md", "--evidence", "docs/rules file.md")
        doc = common.read(Path("review.md"))
        for ref, code in [('\x60rules file.md:1\x60 "Three"', 0), ('\x60rules file.md\x60:1 "Six"', 1),
                          ('\x60rules file.md\x60:1 "One" plan.md:1 "One"', 1),
                          ('\x60rules file.md\x60:0', 1), ("missing.png", 1)]:
            self.write("review.md", doc.replace(self.sample["rows"][0][3], ref))
            self.cli(*self.check, "--brief", "BRIEF.md", code=code)

    def test_scopes_and_manifest(self):
        self.write("big.md", "x" * 40961 + "\nabc\n123\n")
        for role in ("--target", "--evidence"):
            args = self.brief + [role[2:] + "/BRIEF.md", role, "big.md"]
            self.cli(*args, code=2)
            for span in ("big.md:0-1", "big.md:1-4", "big.md:2-1", "goal.md:1-1"):
                self.cli(*args, "--section", span, code=2)
            self.cli(*args, "--section", "big.md:2-2", "--section", "big.md:3-3")
            body = common.read(Path(args[len(self.brief)]))
            self.assertIn("2-2, 3-3 | 8 |", body)
            self.assertRegex(body, r"\| [a-f0-9]{12} \| .*T.*[+-]\d{2}:\d{2}")
            self.assertIn("Read only the listed ranges", body)
        self.config(max_brief_kb=1)
        self.write("limit.md", "a" * (1024 - Path("goal.md").stat().st_size))
        self.cli(*self.brief, "max/b.md", "--target", "limit.md", "--section", "plan.md:1-1")
        self.cli(*self.brief, "above/b.md", "--target", "limit.md", code=2)
        self.assertFalse(Path("above/b.md").exists())

    def test_stages_inputs_and_auto_files(self):
        self.write("goal.md", "cut_list: cuts.md")
        self.write("goal.log.md", "notes")
        self.write("cuts.md", "removed")
        self.write("demo.png", "image")
        for stage in common.STAGES:
            path = stage + "/BRIEF.md"
            self.cli(*self.brief, path, "--stage", stage, "--no-shots", "no UI", "--principles", "goal.md")
            body = common.read(Path(path))
            for item in ("cuts.md", "goal.log.md", "no UI", common.language("en")["focus"][stage]):
                self.assertIn(item, body)
        self.cli(*self.brief, "b.md", "--stage", "result", code=2)
        self.cli(*self.brief, "b.md", "--shots", "goal.md", code=2)
        self.cli(*self.brief, "b.md", "--stage", "result", "--shots", "demo.png")
        self.cli(*self.brief, "b.md", code=2)
        self.cli(*self.brief[:-1], code=2)
        for flag in ("--card", "--log", "--principles", "--evidence", "--cut-list", "--target"):
            self.cli(*self.brief, "other.md", flag, "missing.md", code=2)
        for flag in ("--revision", "--no-shots", "--no-measure"):
            self.cli(*self.brief, "other.md", flag, "bad\nvalue", code=2)

    def test_reviewer_selection_and_quoting(self):
        cfg = json.loads(common.read(SCRIPTS.parents[2] / "config.example.json"))
        self.config(reviewers=cfg["reviewers"])
        output = self.cli(*self.brief, "my run/brief file.md")
        self.assertEqual(shlex.split(output.splitlines()[-1]),
                         ["your-reviewer-cli", "--input", "my run/brief file.md", "--output", "my run/REDTEAM.md"])
        self.assertIn("--brief 'my run/brief file.md' 'my run/REDTEAM.md'", common.read(Path("my run/brief file.md")))
        args = self.brief + ["new/brief.md"]
        self.cli(*args, "--reviewer", "google", code=2)
        self.cli(*args, "--same-vendor-reason", "limit", code=2)
        self.assertIn("Reviewer: google", self.cli(*args, "--author-vendor", "openai"))
        args = self.brief + ["last/brief.md", "--author-vendor", "openai", "--executor-vendor", "google"]
        self.cli(*args, code=2)
        self.cli(*args, "--reviewer", "google", code=2)
        self.cli(*args, "--same-vendor-reason", "limit", code=2)
        self.assertIn("Reviewer: other", self.cli(*args, "--reviewer", "other", "--same-vendor-reason", "limit"))
        self.table()
        self.cli(*self.record, "run", "--reviewer", "other", "--same-vendor-reason", "limit")
        self.assertEqual(self.events()[0]["same_vendor_reason"], "limit")
        self.assertEqual(self.events()[0]["reviewer"], "other")

    def test_processing_template_and_empty_review(self):
        self.cli("table", "--redteam", "review.md", "--out", "table.md")
        table = common.read(Path("table.md"))
        self.assertEqual(len(table.splitlines()), 6)
        self.assertNotIn("N-01", table)
        self.cli(*self.record, "draft", code=2)
        self.cli("table", "--redteam", "review.md", "--out", "table.md", code=2)
        t = common.language("en")
        doc = "I recommend keeping it.\n" + "\n".join(
            "## " + title + "\nNot applicable. No change needed." for title in t["titles"])
        self.write("review.md", doc.replace("No change needed.", ""))
        self.cli(*self.check, code=1)
        self.write("review.md", doc)
        self.cli("table", "--redteam", "review.md", "--out", "empty.md")
        self.cli(*self.record, "empty", "--table", "empty.md")
        self.assertIsNone(json.loads(self.cli("summary"))["adoption_rate"])

    def test_identity_and_high_evidence(self):
        for changes in ({2: "Low"}, {0: "R-02"}, {1: "Note"}, {5: "-"}, {5: "Mismatch"},
                        {3: "Partial", 4: "R2", 5: "-"}, {3: "Partial"}, {4: "R1"}, {6: "-"},
                        {8: "Both requested"}, {3: "Reject", 4: "R5"}):
            self.table(changes)
            self.cli(*self.record, "bad", code=2)
        self.table({3: "Partial", 4: "R2", 5: "Screen checked"})
        self.cli(*self.record, "ok")
        self.cli(*self.record, "ok", code=2)
        self.assertEqual(self.events()[0]["items"][0]["proof"], "screen_checked")
        self.assertEqual(json.loads(self.cli("summary"))["adoption_rate"], 1)

    def test_escalation_waivers(self):
        index = 0
        for code in ("R1", "R2"):
            for proof, why, expected in (("Mismatch", "wrong", "evidence_mismatch"),
                                         ("Document match", "plan.md:1-2", "countercitation"),
                                         ("Mismatch", "plan.md:2", "evidence_mismatch, countercitation")):
                self.table({3: "Reject", 4: code, 5: proof, 6: why})
                self.assertEqual(json.loads(self.cli(*self.record, str(index))), [])
                item = self.events()[-1]["items"][0]
                self.assertEqual(item["waived"], expected)
                self.assertEqual(item["escalations"], [])
                index += 1
        for code in ("R3", "R4"):
            change = {3: "Reject", 4: code, 5: "Mismatch", 6: "plan.md:1"}
            self.table(change)
            self.cli(*self.record, code, code=2)
            self.table({**change, 9: "A or B", 10: "A"})
            result = self.cli(*self.record, code)
            self.assertEqual(result, self.cli("escalations", "--run", code))
            self.assertEqual(json.loads(result)[0]["escalations"], ["high_reject"])
        change = {3: "Reject", 4: "R1", 5: "Mismatch", 8: "Card change"}
        self.table(change)
        self.cli(*self.record, "card", code=2)
        self.table({**change, 9: "A or B", 10: "A"})
        self.assertEqual(json.loads(self.cli(*self.record, "card"))[0]["escalations"], ["card_change"])
        stats = json.loads(self.cli("summary"))
        self.assertEqual(stats["high_reject_waived"], 7)
        self.assertEqual(stats["by_severity"]["high"]["reject"], 9)

    def test_counterexamples_must_be_independent_and_valid(self):
        Path("alias.md").symlink_to("review.md")
        self.write("a.png", "image")
        for why in ("review.md:1", "table.md:1", "alias.md:1", "plan.md:3", "plan.md:1 missing.md:1",
                    "plan.md:0", "plan.md:1~2", "plan.md:1-", "plan.md:1x", "a.png:1", "plan.md:2-1"):
            self.table({3: "Reject", 4: "R2", 6: why})
            self.cli(*self.record, "no", code=2)

    def test_path_boundaries(self):
        outside = self.home / "outside.md"
        self.write(outside, "outside")
        Path("escape.md").symlink_to(outside)
        Path("link").symlink_to(self.home)
        doc = common.read(Path("review.md"))
        for bad in ("escape.md", "../outside.md", "folder/../goal.md", str(outside), "link/outside.md"):
            with self.subTest(bad=bad):
                self.cli(*self.brief, "b.md", "--target", bad, code=2)
                self.write("review.md", doc.replace(self.sample["rows"][0][3], bad + ":1"))
                self.cli(*self.check, code=1)
                self.write("review.md", doc)
                self.table({3: "Reject", 4: "R2", 6: bad + ":1"})
                self.cli(*self.record, "bad", code=2)
                self.write("spec.md", "---\nredteam: done " + bad + "\n---")
                self.assertIn("relative path", self.cli("gate", "spec.md", "--enforce", code=2))
        self.cli(*self.brief, "link/b.md", code=2)
        self.cli("check", "escape.md", code=2)
        self.assertFalse((self.home / "b.md").exists())

    def test_gate_markers_and_registered_citation(self):
        for body, warning in (("---\nwrites: [a,b]\n---\n# Implementation", True),
                              ("---\nwrites: [a]\n---\n# Design", False),
                              ("---\nwrites:\n  - src/**\n---\n# Plan", True),
                              ("Previous brief", True), ("Goal card: missing.yaml", True)):
            self.write("spec.md", body)
            self.assertEqual(bool(self.cli("gate", "spec.md")), warning)
            self.cli("gate", "spec.md", "--enforce", code=2)
        self.write("spec.md", "---\nredteam: skip trivial\n---")
        self.cli("gate", "spec.md", "--enforce")
        self.write("spec.md", "---\nredteam: done table.md\n---")
        self.table({3: "Reject", 4: "R2", 6: "plan.md:2"})
        self.assertIn("not registered", self.cli("gate", "spec.md"))
        self.cli("gate", "spec.md", "--enforce", code=2)
        self.cli(*self.record, "r")
        self.write("plan.md", "one")
        self.cli("gate", "spec.md", "--enforce")
        self.table({3: "Reject", 4: "R2", 6: "other"})
        self.cli("gate", "spec.md", "--enforce", code=2)

    def test_mixed_ledger_summary_and_gate(self):
        self.table()
        self.cli(*self.record, "en", "--reviewer", "one")
        self.write("review.md", demo.document(common.language("ko"), self.ko))
        self.table(lang="ko", path="ko.md")
        self.cli(*self.record, "ko", "--table", "ko.md", "--no-blind", "--language", "ko")
        self.write("spec.md", "---\nredteam: done ko.md\n---")
        self.cli("gate", "spec.md", "--language", "en", "--enforce")
        self.write("spec.md", "---\nredteam: done table.md\n---")
        self.cli("gate", "spec.md", "--language", "ko", "--enforce")
        self.cli("measure", "--run", "ko", "--pointed", "2", "--caught", "1")
        self.cli("measure", "--run", "en", "--pointed", "1", "--caught", "1")
        stats = json.loads(self.cli("summary"))
        self.assertEqual(set(stats), set(("runs objections accepted adoption_rate capture blind_capture "
                                         "measurement_status by_severity by_reviewer high_reject_waived").split()))
        self.assertEqual(stats["by_severity"]["high"]["adopt"], 2)
        self.assertEqual(stats["by_reviewer"], {"one": 1, "unknown": 1})
        self.assertEqual(stats["capture"], dict(samples=2, pointed=3, caught=2, rate=0.6667))
        self.assertEqual(stats["blind_capture"]["rate"], 1)

    def test_measurement_causes_and_replacement(self):
        self.table()
        for run in "abc":
            self.cli(*self.record, run)
        t = common.language("en")
        head = common.header(t["measure"]) + "\n"
        def cause(key, when="11:00", exposed="No", match="R-01"):
            return common.row([key, "v1", "2025-01-01T" + when + "Z", "feedback", exposed, match, "same"]) + "\n"
        def apply(run, data, code=0):
            self.write("measure.md", data)
            self.cli("measure", "--run", run, "--table", "measure.md", code=code)
        for bad in (cause("x") * 2, cause("x", "10:00"), cause("x", exposed="Yes"),
                    cause("x", match="R-99"), cause("x", when="bad")):
            apply("a", head + bad, 2)
        data = cause("a") + cause("b", exposed="Yes") + cause("c", "09:00") + cause("d", match="Missed")
        apply("a", head + data)
        apply("b", head + cause("a"), 2)
        apply("b", "No feedback. Approved.\n" + head)
        stats = json.loads(self.cli("summary"))
        self.assertEqual(stats["measurement_status"], {"measured": 1, "unmeasured": 1, "measured_zero": 1})
        self.assertEqual(stats["capture"]["rate"], 0.5)
        apply("a", head + cause("new", match="N-01"))
        apply("b", head + cause("a"))
        self.cli("measure", "--run", "a", "--pointed", "1", "--caught", "2", code=2)
        self.cli("measure", "--run", "a", "--pointed", "1", "--caught", "0")
        self.assertEqual(self.events()[-1]["source"], "manual")

    def test_feedback_loop(self):
        self.table()
        self.cli(*self.record, "prev")
        args = self.brief + ["r/BRIEF.md", "--feedback", "goal.md"]
        self.cli(*args, code=2)
        args += ["--prev-run", "prev"]
        self.cli(*args, code=2)
        self.cli(*args, "--no-measure", "pending")
        self.assertIn('redteam_no_measure: "pending"', common.read(Path("r/BRIEF.md")))
        self.cli("measure", "--run", "prev", "--pointed", "0", "--caught", "0")
        self.cli(*args, "--out", "next/BRIEF.md")


    def test_readme_examples_and_generated_check(self):
        for lang, data, name in (("en", self.sample, "README.en.md"), ("ko", self.ko, "README.md")):
            readme = common.read(TESTS.parent / name)
            self.assertIn(self.cli("example").strip(), readme)
            doc = readme.split("</summary>\n\n", 1)[1].split("</details>", 1)[0]
            self.assertEqual(doc.strip(), demo.document(common.language(lang), data).strip())
            folder = "docs " + lang
            brief = folder + "/BRIEF.md"
            self.cli(*self.brief, brief, "--language", lang)
            self.write(folder + "/REDTEAM.md", doc)
            check = common.read(Path(brief)).split("~~~sh\n")[1].splitlines()[0]
            self.cli(*shlex.split(check)[2:])

    def test_requested_feature_conflict_and_korean_measurement(self):
        t = common.language("ko")
        self.table(lang="ko")
        self.write("review.md", demo.document(t, self.ko))
        lines = common.read(Path("table.md")).splitlines()
        for index, flag in ((4, "requested_feature"), (5, "both_requested")):
            parts = common.cells(lines[index])
            parts[-3:] = [t["triggers"][flag], "A, B", "A"]
            lines[index] = common.row(parts)
        self.write("table.md", "\n".join(lines))
        result = json.loads(self.cli(*self.record, "ko", "--language", "ko"))
        self.assertEqual([r["escalations"] for r in result], [["requested_feature"], ["both_requested"]])
        date = "2025-02-01 12:00"
        report = common.row(["c", "v1", date, "feedback", t["exposed"][0], "R-01", "same"])
        self.write("m.md", common.header(t["measure"]) + "\n" + report)
        self.cli("measure", "--language", "ko", "--run", "ko", "--table", "m.md")
        event = self.events()[-1]
        self.assertEqual(event["caught"], 1)
        self.assertRegex(event["causes"][0]["reported_at"], r"[+-]\d{2}:\d{2}$")

    def test_xdg_and_cli_overrides(self):
        os.environ.update(XDG_CONFIG_HOME=str(self.home / "prefs"), XDG_STATE_HOME=str(self.home / "state"))
        self.cli("setup", "--directory", ".")
        self.assertTrue((self.home / "prefs" / settings.NAME / "config.json").is_file())
        state = self.home / "state" / settings.NAME / "ledger.jsonl"
        self.assertEqual(json.loads(self.cli("config"))["resolved_ledger"], str(state))
        self.table()
        os.environ["REDTEAM_KIT_LEDGER"] = str(self.home / "custom.jsonl")
        self.cli(*self.record, "x", "--ledger", str(self.db))
        self.assertFalse(state.exists())
        self.assertEqual(json.loads(self.cli("summary"))["runs"], 0)
        self.assertEqual(json.loads(self.cli("summary", "--ledger", str(self.db)))["runs"], 1)
        os.environ["XDG_STATE_HOME"] = "bad"
        self.cli("gate", "request.md", code=2)

    def test_card_inline_and_large_screenshots(self):
        self.write("goal.md", "cut_list:\n  - old design")
        self.write("a.png", "x" * 42000)
        self.write("b.jpg", "x" * 42000)
        self.cli(*self.brief, "b.md", "--target", "goal.md", "--shots", "a.png", "--shots", "b.jpg")
        body = common.read(Path("b.md"))
        self.assertIn("goal.md (cut_list)", body)
        self.assertEqual(body.count("| Screenshot |"), 2)
        self.assertEqual(body.count("| Target | goal.md |"), 1)
        self.assertNotIn("openai", body)
        self.assertNotIn("anthropic", body)
        self.cli("brief", "--target", "plan.md", "--stage", "plan", "--executor-vendor", "x",
                 "--out", "no-card.md", code=2)
        self.cli("gate", "absent.md")
        self.cli(*self.record, "r", "--latency-min", "nan", code=2)

