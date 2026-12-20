"""Translate Markdown to language-independent ledger entries."""
from datetime import datetime
import re

from common import KINDS, cells, create, divider, header, project, read, require, row
from citations import counterexample
from review import original


def make_table(a):
    t = a.lang
    data = [row([ident, kind, severity] + ["-"] * 8)
            for ident, (kind, severity) in original(a).items() if kind != t["kinds"]["note"]]
    lines = [] if data else [t["empty_table"] + " " + t["empty_reason"]]
    create(a, a.out, "\n".join(lines + [header(t["processing"])] + data) + "\n")


def rows(a, path, schema, empty):
    t = a.lang
    cols, label = t[schema], t[empty]
    reason = None
    lines = [s.strip() for s in read(path).splitlines()]
    for i, line in enumerate(lines):
        if re.fullmatch(re.escape(label) + r"\s+\S.*", line):
            reason = line[len(label):].strip()
        if line.startswith("|") and line.endswith("|") and cells(line) == cols:
            break
    else:
        raise ValueError(t["header_error"].format(path.name))
    sep = lines[i+1] if len(lines) > i+1 else ""
    require(sep.startswith("|") and sep.endswith("|") and divider(cells(sep), len(cols)),
            t["line"], i+2, t["separator"])
    data = []
    for n, s in enumerate(lines[i+2:], i+3):
        if not s:
            continue
        if "|" not in s:
            break
        parts = cells(s)
        require(s.startswith("|") and s.endswith("|") and len(parts) == len(cols) and all(parts),
                t["line"], n, t["columns_error"])
        data.append((n, parts))
    require(bool(reason) != bool(data), t["empty_error"], label)
    return data, reason


def translate(t, key, value):
    return next((k for k, v in t[key].items() if value == v), None)


def processing(a, path, review=None, registered=None):
    t = a.lang
    data, _ = rows(a, path, "processing", "empty_table")
    items = {}
    for n, parts in data:
        ident, kind, level, choice, code, proof, why, where, flags, options, advice = parts
        kind = translate(t, "kinds", kind)
        level = translate(t, "levels", level) if level != "-" else None
        choice = translate(t, "decisions", choice)
        proof = translate(t, "proof", proof) if proof != "-" else "-"
        require(ident not in items and re.fullmatch("[RINPT]-[0-9]{2}", ident)
                and kind == KINDS[ident[0]] and choice and why != "-" and proof
                and (level if kind == "objection" else parts[2] == "-"),
                t["line"], n, t["invalid_item"])
        require(code == "-" if choice == "adopt" else code in ("R1", "R2", "R3", "R4"),
                t["line"], n, t["code"])
        high = kind == "objection" and level == "high"
        require(not high or choice == "reject" or proof in ("doc_match", "screen_checked"),
                t["line"], n, t["proof_error"])
        triggers = [] if flags == "-" else [translate(t, "triggers", f.strip()) for f in flags.split(",")]
        for trigger in triggers:
            require(trigger == "card_change" or (trigger == "both_requested" and kind == "conflict")
                    or (trigger == "requested_feature" and kind == "drop"), t["line"], n, t["flags"])
        waived = []
        if high and choice == "reject":
            if code in ("R1", "R2"):
                if proof == "mismatch":
                    waived.append("evidence_mismatch")
                if registered is None:
                    cited = counterexample(a, why, path, review)
                else:
                    saved = registered.get(ident, {})
                    cited = (saved.get("reason") == why and saved.get("code") == code and
                             "countercitation" in (saved.get("waived") or ""))
                if cited:
                    waived.append("countercitation")
            if not waived:
                triggers.append("high_reject")
        require(not triggers or (options != "-" and advice != "-"), t["line"], n, t["options"])
        items[ident] = dict(id=ident, type=kind, severity=level, decision=choice, code=code,
                            proof=proof, reason=why, location=where, escalations=triggers,
                            options=options, recommendation=advice, waived=", ".join(waived) or None)
    return list(items.values())


def parse_date(value, t):
    require(re.search(r"[ T][0-9]{2}:[0-9]{2}", value), t["date"], value)
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone()
    except ValueError:
        raise ValueError(t["date"].format(value)) from None


def measure(a, runs):
    t = a.lang
    if a.table is None:
        require(a.pointed is not None and a.caught is not None and 0 <= a.caught <= a.pointed, t["counts"])
        return dict(pointed=a.pointed, caught=a.caught, source="manual")
    require(a.pointed is None and a.caught is None, t["counts"])
    data, reason = rows(a, project(a, a.table), "measure", "empty_measure")
    current = runs[a.run]
    cutoff = parse_date(current["review_ts"], t)
    seen = {(c["revision"], c["cause_id"]) for key, run in runs.items() if key != a.run
            for c in run.get("causes", [])}
    causes = []
    pointed = caught = 0
    for n, parts in data:
        cause, revision, date, source, exposed, match, why = parts
        require((revision, cause) not in seen, t["line"], n, t["duplicate_cause"])
        seen.add((revision, cause))
        require("-" not in parts and exposed in t["exposed"] and
                (match == t["miss"] or match in current["ids"]), t["line"], n, t["cause"])
        when = parse_date(date, t)
        exposed = exposed == t["exposed"][1]
        if not exposed and when > cutoff:
            pointed += 1
            caught += int(match != t["miss"])
        causes.append(dict(cause_id=cause, revision=revision, reported_at=when.isoformat(), source=source,
                           exposed=exposed, match=None if match == t["miss"] else match, reason=why))
    require(not data or pointed, t["excluded"])
    return dict(pointed=pointed, caught=caught, source="table", table=a.table, causes=causes, reason=reason)
