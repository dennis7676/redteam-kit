"""Validate five review sections, preserving the original line numbers."""
import re

from common import CODE, KINDS, cells, divider, project, read
from citations import WEB, aliases, issues, locations

QUOTED = re.compile(CODE.pattern + r'''|"[^"]*"|'[^']*'|\u201c[^\u201d]*\u201d|\u2018[^\u2019]*\u2019''')


def visible_lines(lines):
    fence = ""
    for number, value in enumerate(lines, 1):
        s = value.strip()
        if fence:
            if s.startswith(fence) and not s.strip(fence[0]):
                fence = ""
        elif start := re.match(r"~{3,}|\x60{3,}", s):
            fence = start[0]
        elif s and not s.startswith(">"):
            yield number, s


def plain(s):
    return s.replace("**", "").strip()


def validate(a, path, verify=False):
    t = a.lang
    lines = read(path).splitlines()
    names = aliases(a) if verify else {}
    errors, items, sections = [], {}, {}

    def error(n, key, *values):
        errors.append((n, t[key].format(*values)))

    def prose(n, text, action=False, risk=False):
        value = QUOTED.sub("", plain(text))
        if re.search(t["question"], value, re.I):
            error(n, "question_error")
        if action:
            if re.search(t["hold"], value, re.I) and not (risk or re.search(t["risk"], value, re.I)):
                error(n, "hold_error")
            if n > 1 and re.search(t["evasion"], value, re.I):
                rest = re.sub(t["evasion"], " ", value, flags=re.I)
                rest = re.sub(t["filler"], " ", rest, flags=re.I)
                if not re.search(t["action"], rest, re.I):
                    error(n, "evasive")

    first = QUOTED.sub("", plain(lines[0])) if lines else ""
    if (not re.search(t["recommend"], first, re.I) or re.search(r"[.!]\s+\S", first)
            or first.startswith(("#", "|", ">")) or re.fullmatch(t["bare"], first, re.I)):
        error(1, "first")
    current = None
    for n, s in visible_lines(lines):
        heading = re.match(r"#{1,3}\s+(?:\d+[.)]?\s*)?(.+)", s)
        if heading:
            label = plain(heading[1])
            prose(n, label)
            current = next((i for i, title in enumerate(t["section_starts"])
                            if label.casefold().startswith(title.casefold())), None)
            if current is not None:
                if current in sections:
                    error(n, "duplicate_section", label)
                sections[current] = (n, [])
        elif current is None:
            prose(n, s, n == 1)
        else:
            sections[current][1].append((n, s))

    for i, prefix in enumerate(KINDS):
        title = t["titles"][i]
        if i not in sections:
            error(max(1, len(lines)), "missing_section", title)
            continue
        start, body = sections[i]
        if body and plain(body[0][1]).startswith(t["none"]):
            reason = " ".join(plain(s) for _, s in body)[len(t["none"]):]
            reason = re.sub(r"^[\s.:()\-]*" + t["explanation"] + "?", "", reason, flags=re.I)
            if not re.search(r"[^\W_]", reason) or any(s.startswith("|") for _, s in body):
                error(start, "explain", title)
            for n, s in body:
                prose(n, s)
            continue
        rows = []
        for n, s in body:
            if s.startswith("|") and s.endswith("|"):
                rows.append((n, cells(s)))
            else:
                prose(n, s)
                if re.search(r"(?<!\\)\|", CODE.sub("", s)):
                    error(n, "separator")
        if len(rows) < 3:
            error(start, "rows", title)
            continue
        cols = t["columns"][i]
        actual = [plain(c) for c in rows[0][1]]
        patterns = t.get("column_patterns", t["columns"])[i]
        if len(actual) != len(cols) or any(not re.match(pat, c, re.I) for pat, c in zip(patterns, actual)):
            error(rows[0][0], "header_error", title)
        if not divider(rows[1][1], len(cols)):
            error(rows[1][0], "separator")
        for n, parts in rows[2:]:
            if len(parts) != len(cols):
                error(n, "columns_error")
                continue
            ident = plain(parts[0])
            if not re.fullmatch(prefix + "-[0-9]{2}", ident):
                error(n, "id", prefix)
            if ident in items:
                error(n, "duplicate", ident)
            level = plain(parts[-1]) if i == 0 else "-"
            if i == 0 and level not in t["levels"].values():
                error(n, "severity")
            items[ident] = (t["kinds"][KINDS[prefix]], level)
            risk = re.search(t["risk"], QUOTED.sub("", " ".join(parts)), re.I)
            for j, value in enumerate(parts):
                if re.fullmatch(t["empty"], plain(value).strip("\x60").strip(), re.I):
                    error(n, "empty_cell", cols[j])
                elif (i, j) in ((0, 3), (3, 2)):
                    text = plain(value)
                    refs = list(locations(text, t))
                    if not refs and not WEB.search(text):
                        error(n, "citation")
                    if verify:
                        errors.extend((n, msg) for msg in issues(a, text, refs, names))
                else:
                    prose(n, value, j == (4, 2, None, 4, 3)[i], risk)
    return sorted(errors), items


def original(a):
    errors, items = validate(a, project(a, a.redteam))
    if errors:
        raise ValueError(a.lang["line"].format(*errors[0]))
    return items
