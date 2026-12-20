"""Shared file boundaries and Markdown primitives."""
from datetime import datetime
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
STAGES = ("plan", "brief", "result", "fork")
KINDS = dict(zip("RINPT", ("objection", "improvement", "note", "drop", "conflict")))
LEVELS = ("high", "medium", "low")
DECISIONS = ("adopt", "partial", "reject")
IMAGE = r"(?:png|jpe?g|gif|webp|bmp|avif|svg|heic|tiff?)"
CODE = re.compile(r"(?<!\x60)(\x60+)(?!\x60).*?(?<!\x60)\1(?!\x60)")


def language(name):
    valid = name in ("en", "ko")
    path = HERE / "lang" / ((name if valid else "en") + ".json")
    t = json.loads(path.read_text(encoding="utf-8"))
    require(valid, t["language_error"])
    return t


def require(valid, message, *args):
    if not valid:
        raise ValueError(message.format(*args))


def reviewer_name(value, lang):
    require(isinstance(value, str) and value.strip() and value.splitlines() == [value],
            lang["invalid_reviewers"])
    return value


def single(value, lang):
    require(isinstance(value, str) and value.strip() and not re.search(r'[\x00-\x1f"\x60]', value),
            lang["single"])
    return value


def project(a, name, *, existing=True):
    single(str(name), a.lang)
    part = Path(name)
    require(not part.is_absolute() and ".." not in part.parts and not str(name).startswith("~"),
            a.lang["outside"], name)
    path = a.root / part
    require(path.resolve().is_relative_to(a.root), a.lang["outside"], name)
    if existing:
        require(path.is_file(), a.lang["missing"], name)
    return path


def read(path):
    return path.read_text(encoding="utf-8-sig")


def create(a, name, text):
    path = project(a, name, existing=False)
    require(not path.exists() and not path.is_symlink(), a.lang["exists"], name)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(text)


def stamp(path=None):
    value = datetime.fromtimestamp(path.stat().st_mtime) if path else datetime.now()
    return value.astimezone().isoformat()


def cells(line):
    protected = CODE.sub(lambda m: re.sub(r"(?<!\\)\|", r"\\|", m[0]), line)
    return [p.strip().replace(r"\|", "|") for p in re.split(r"(?<!\\)\|", protected[1:-1])]


def row(values):
    return "| " + " | ".join(str(v).replace("|", r"\|") for v in values) + " |"


def header(cols):
    return row(cols) + "\n|" + "---|" * len(cols)


def divider(values, count):
    return len(values) == count and all(re.fullmatch(r":?-{3,}:?", v) for v in values)


def field(text, key):
    found = re.search(r"^[ \t]*" + key + r"[ \t]*:[ \t]*(.*)$", text, re.M)
    if found:
        return re.split(r"(?:^|\s+)#", found[1], 1)[0].strip().strip("'\"")
