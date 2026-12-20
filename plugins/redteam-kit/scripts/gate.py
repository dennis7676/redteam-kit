"""Check a dispatch document against its latest registered processing table."""
from pathlib import Path
import re
import unicodedata

from common import field, language, project, read, require
from ledger import read_runs
from tables import processing


def needs_review(a, text, front):
    t = a.lang
    writes = field(front, "writes")
    files = []
    if writes is not None:
        files = [s.strip() for s in writes.strip("[]").split(",") if s.strip()]
        if not writes:
            tail = re.split(r"^writes\s*:", front, maxsplit=1, flags=re.M)[-1]
            for s in tail.splitlines()[1:]:
                if not s.strip() or s.strip().startswith("#"):
                    continue
                if not s.strip().startswith("- "):
                    break
                files.append(s.strip()[2:])
        if len(files) < 2 and not any(re.search(r"[*?\[]", f) for f in files):
            return False
    card = re.search(r"(?:" + t["card_word"] + r""")\s*:\s*['"\x60\[(]*([^'"\x60\n]+?\.ya?ml)\b""",
                     text, re.I)
    if card:
        source = project(a, card[1], existing=False)
        if not source.is_file() or field(read(source), "depth") in (None, "", "full"):
            return True
    title = re.search(r"^#\s+(.+)", text, re.M)
    kind = " ".join([title[1] if title else "", field(front, "task_type") or "", field(front, "type") or ""])
    return re.search(t["previous"], text, re.I) or (files and re.search(t["work_kind"], kind, re.I))


def normalized(path):
    return unicodedata.normalize("NFC", str(path.resolve()))


def check_gate(a):
    t = a.lang
    text = read(project(a, a.file))
    block = re.match(r"---[ \t]*\n(.*?)^---[ \t]*$", text, re.S | re.M)
    front = block[1] if block else ""
    marker = field(front, "redteam") or ""
    if re.fullmatch(r"skip\s+\S.*", marker):
        return
    if not re.fullmatch(r"done\s+\S.*", marker):
        require(not a.enforce and not needs_review(a, text, front), t["marker"])
        return
    name = marker.split(maxsplit=1)[1].strip("'\"\x60")
    path = project(a, name)
    entry = next((r for r in reversed(list(read_runs(a).values()))
                  if normalized(Path(r["directory"])) == normalized(a.root)
                  and normalized(project(a, r["table"], existing=False)) == normalized(path)), None)
    require(entry, t["unregistered"], name)
    a.lang = language(entry["language"])
    saved = {item["id"]: item for item in entry["items"]}
    require(processing(a, path, registered=saved) == entry["items"], t["changed"])
