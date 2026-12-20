"""Local review workflow. All project documents use root-relative paths."""
import argparse
import json
import os
from pathlib import Path
import sys

import brief
from common import STAGES, language, project, require
import gate
import ledger
import review
import settings
import tables


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def parser():
    cli = Parser(prog="redteam-kit", allow_abbrev=False)
    actions = cli.add_subparsers(required=True, dest="action")
    for name in ("setup", "config", "example", "brief", "check", "table", "record",
                 "measure", "escalations", "summary", "gate"):
        cmd = actions.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--directory")
        if name in ("setup", "example"):
            continue
        cmd.add_argument("--ledger")
        if name not in ("summary", "escalations"):
            cmd.add_argument("--language", choices=("en", "ko"))
        if name in ("brief", "record"):
            cmd.add_argument("--stage", choices=STAGES, required=True)
            cmd.add_argument("--reviewer")
            cmd.add_argument("--same-vendor-reason")
        if name in ("brief", "table"):
            cmd.add_argument("--out", required=True)
        if name in ("check", "gate"):
            cmd.add_argument("file")
        if name in ("record", "measure", "escalations"):
            cmd.add_argument("--run", required=True)
        if name in ("record", "measure"):
            cmd.add_argument("--table", required=name == "record")
        if name in ("record", "table"):
            cmd.add_argument("--redteam", required=name == "table")
        if name == "brief":
            cmd.add_argument("--executor-vendor", required=True)
            cmd.add_argument("--target", action="extend", nargs="+", required=True)
            for flag in ("evidence", "section"):
                cmd.add_argument("--" + flag, action="append", default=[])
            group = cmd.add_mutually_exclusive_group()
            group.add_argument("--shots", action="append", default=[])
            group.add_argument("--no-shots")
            for flag in ("card", "log", "cut-list", "feedback", "prev-run", "no-measure",
                         "principles", "revision", "author-vendor"):
                cmd.add_argument("--" + flag)
        elif name == "check":
            cmd.add_argument("--verify-cites", action="store_true")
            cmd.add_argument("--brief")
        elif name == "record":
            cmd.add_argument("--target", action="append", default=[])
            cmd.add_argument("--blind", action=argparse.BooleanOptionalAction, required=True)
            cmd.add_argument("--latency-min", type=float, required=True)
            cmd.add_argument("--reviewed-at")
        elif name == "measure":
            cmd.add_argument("--pointed", type=int)
            cmd.add_argument("--caught", type=int)
        elif name == "gate":
            cmd.add_argument("--enforce", action="store_true")
    return cli


def configure(a):
    directory = a.directory
    if (a.action != "config" and directory is None and "REDTEAM_KIT_DIRECTORY" not in os.environ
            and not settings.config_path().exists()):
        directory = str(Path.cwd())
    cfg = settings.load(directory)
    for key in ("language", "ledger"):
        choice = getattr(a, key, None)
        if choice is not None:
            cfg[key] = choice
        elif "REDTEAM_KIT_" + key.upper() in os.environ:
            cfg[key] = os.environ["REDTEAM_KIT_" + key.upper()]
    a.cfg, a.root = cfg, Path(cfg["directory"])
    a.language = cfg["language"]
    if a.action != "config" or a.language in ("en", "ko"):
        a.lang = language(a.language)
    state = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local" / "state")
    require(state.is_absolute(), a.lang["state"])
    a.db = (Path(cfg["ledger"]).expanduser() if cfg["ledger"]
            else state / settings.NAME / "ledger.jsonl")
    a.db = a.db.resolve()


def run(a):
    if a.action == "config":
        result = dict(a.cfg, resolved_ledger=str(a.db))
    elif a.action == "brief":
        print(*brief.generate(a), sep="\n")
        return 0
    elif a.action == "check":
        errors, _ = review.validate(a, project(a, a.file), a.verify_cites)
        for n, msg in errors:
            print(f"{a.file}:{n}: {msg}")
        print(a.lang["violations"].format(len(errors)))
        return int(bool(errors))
    elif a.action == "table":
        tables.make_table(a)
        return 0
    elif a.action == "gate":
        gate.check_gate(a)
        return 0
    else:
        result = ledger.execute(a)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def main(argv=None):
    a = None
    ready = False
    t = language("en")
    try:
        a = parser().parse_args(argv)
        if a.action == "example":
            from demo import example
            example()
            return 0
        if a.action == "setup":
            settings.setup(a.directory)
            return 0
        a.lang = t
        configure(a)
        ready = True
        return run(a)
    except (OSError, ValueError, RuntimeError, TypeError, KeyError, AttributeError, IndexError, OverflowError) as exc:
        t = getattr(a, "lang", t)
        warning = ready and a.action == "gate"
        message = " ".join(str(exc).splitlines())
        if warning:
            message = t["warning"].format(message)
        elif a is None:
            message = t["bad_args"].format(message)
        elif not ready and not isinstance(exc, ValueError):
            message = t["bad_config"].format(message)
        elif not isinstance(exc, ValueError) or isinstance(exc, (json.JSONDecodeError, UnicodeError)):
            message = t["storage"].format(message)
        print(message, file=sys.stderr)
        return 0 if warning and not a.enforce else 2


if __name__ == "__main__":
    sys.exit(main())
