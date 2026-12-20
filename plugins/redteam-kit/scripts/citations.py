"""Locate inline references without opening URLs or searching parent folders."""
from pathlib import Path
import re

from common import CODE, IMAGE, cells, project, read

WEB = re.compile(r"https?://[^\s<>\x60]+", re.I)
QUOTE = re.compile(r'"([^"]+)"|\u201c([^\u201d]+)\u201d')
NAME = r'(?:\x60[^\x60\n]+\x60|[^\s,\x60:"()<>\[\]{}|;\u201c\u201d]+)'
SPAN = r"\d+(?:\s*[-~]\s*\d+)?"


def blank(match):
    return " " * len(match[0])


def locations(text, t, strict=False):
    masked = QUOTE.sub(blank, WEB.sub(blank, text))
    masked = re.sub(r"\x60([^\x60\n]+):(\d+(?:[-~]\d+)?)\x60", r"`\1`:\2", masked)
    picture = rf"(?:\x60[^\x60\n]+\.{IMAGE}\x60|{NAME}\.{IMAGE})(?![a-z0-9])"
    pattern = (rf"({NAME})(?::({SPAN})|\s+({SPAN}(?:\s*,\s*{SPAN})*)\s*(?:{t['line_suffix']}))"
               rf"|({picture})")
    for m in re.finditer(pattern, masked, re.I):
        name = (m[1] or m[4]).strip("\x60")
        if strict:
            if (not re.fullmatch(r"\d+(?:-\d+)?", m[2] or "")
                    or re.match(r"[-~:\w]", masked[m.end():])
                    or re.search(rf"\.{IMAGE}$", name, re.I)):
                continue
        if m[3] and re.fullmatch(t["plain_noun"], m[1]):
            continue
        ranges = []
        for part in (m[2] or m[3] or "").split(","):
            if part:
                ends = re.split("[-~]", part)
                ranges.append((int(ends[0]), int(ends[-1])))
        yield m.start(), name, ranges


def aliases(a):
    auto = Path(a.file).with_name("BRIEF.md")
    if a.brief is None and not project(a, auto, existing=False).is_file():
        return {}
    t = a.lang
    listed, bullets = {}, {}
    active = False
    for line in read(project(a, a.brief or auto)).splitlines():
        line = line.strip()
        if line.startswith("|") and line.endswith("|"):
            parts = cells(line)
            if parts[:2] == t["manifest"][:2]:
                active = True
            elif active and len(parts) > 1 and not parts[1].startswith("---"):
                path = parts[1].strip("\x60")
                project(a, path, existing=False)
                listed.setdefault(Path(path).name, path)
        else:
            active = False
            m = re.match(r"[-*]\s+(?:" + t["bullet"] + r")\s*:?\s+(.+)", line)
            if m and m[1] != t["absent"]:
                path = m[1].removesuffix(" (cut_list)").strip("\x60")
                project(a, path, existing=False)
                bullets.setdefault(Path(path).name, path)
    return {**bullets, **listed}


def issues(a, text, refs, names):
    fragments = {}
    for offset, name, ranges in refs:
        try:
            path = project(a, names.get(name, name))
            if not ranges:
                continue
            lines = read(path).splitlines()
            fragments[offset] = []
            for start, end in ranges:
                if not 1 <= start <= end <= len(lines):
                    yield a.lang["range"].format(name, start, end, len(lines))
                else:
                    context = " ".join(lines[max(0, start-3):end+2])
                    fragments[offset].append(" ".join(context.split()))
        except (OSError, ValueError, RuntimeError) as err:
            yield str(err)
    for m in QUOTE.finditer(CODE.sub(blank, text)):
        before = [pos for pos in fragments if pos < m.start()]
        indices = before[-1:] or fragments
        excerpts = [s for key in indices for s in fragments[key]]
        value = " ".join((m[1] or m[2]).split())
        if excerpts and not any(value in excerpt for excerpt in excerpts):
            yield a.lang["quote"].format(value)


def counterexample(a, why, table, review):
    refs = []
    for ref in locations(why, a.lang, strict=True):
        path = project(a, ref[1], existing=False)
        if not path.is_file():
            return False
        if not path.samefile(table) and not (review and path.samefile(review)):
            refs.append(ref)
    return bool(refs) and not any(issues(a, "", refs, {}))
