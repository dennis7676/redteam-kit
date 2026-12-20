"""Build a handoff without starting a reviewer."""
from hashlib import sha256
import json
from pathlib import Path
import re
import shlex
from string import Template

from common import HERE, IMAGE, create, field, header, project, read, require, reviewer_name, row, single, stamp
from ledger import read_runs


def choose(a):
    t = a.lang
    excluded = {single(v, t).strip().casefold() for v in
                (a.author_vendor if a.author_vendor is not None else a.cfg["author_vendor"],
                 a.executor_vendor)}
    pool = a.cfg["reviewers"]
    require(isinstance(pool, list), t["invalid_reviewers"])
    known = {}
    eligible = []
    for item in pool:
        require(isinstance(item, dict), t["invalid_reviewers"])
        name = reviewer_name(item.get("name"), t)
        vendor = single(item.get("vendor"), t).strip().casefold()
        cmd = item.get("command", "")
        require(name not in known and isinstance(cmd, str) and len(cmd.splitlines()) <= 1
                and "\n" not in cmd and "\r" not in cmd, t["invalid_reviewers"])
        known[name] = cmd.strip()
        if vendor not in excluded:
            eligible.append(name)
    if eligible:
        name = eligible[0]
        require(a.same_vendor_reason is None and a.reviewer in (None, name), t["eligible"], name)
    else:
        require(a.reviewer and a.same_vendor_reason, t["no_candidate"])
        name = reviewer_name(a.reviewer, t)
        single(a.same_vendor_reason, t)
    return name, known.get(name, "")


def companions(a):
    if not a.card:
        return
    card = project(a, a.card)
    if a.log is None:
        log = Path(a.card).with_suffix(".log.md")
        if project(a, log, existing=False).is_file():
            a.log = str(log)
    if a.cut_list is not None:
        return
    body = read(card)
    value = field(body, "cut_list")
    if value in (None, "null", "~") or re.fullmatch(r"\[\s*\]", value):
        return
    if not value and not re.search(r"^\s*cut_list:\s*(?:#.*)?\n\s*-\s+\S", body, re.M):
        return
    if re.search(r"\.(md|txt|ya?ml|json)$", value, re.I):
        a.cut_list = value if project(a, value, existing=False).is_file() else str(Path(a.card).parent / value)
    else:
        a.cut_list = a.card


def inputs(a):
    t = a.lang
    require(a.card or a.log or a.feedback or a.principles, t["sources"])
    require(a.stage != "result" or a.shots or a.no_shots, t["shots"])
    companions(a)
    allowed = {project(a, p).resolve() for p in a.target + a.evidence}
    spans = {}
    for spec in a.section:
        m = re.fullmatch(r"(.+):(\d+)-(\d+)", spec)
        require(m, t["section"])
        key = project(a, m[1]).resolve()
        require(key in allowed, t["section"])
        spans.setdefault(key, []).append((int(m[2]), int(m[3])))
    groups = [a.target, a.evidence, a.shots, [a.card], [a.log], [a.cut_list], [a.feedback], [a.principles]]
    lines = [header(t["manifest"])]
    sizes, limited = {}, {}
    for i, names in enumerate(groups):
        for name in names:
            if name is None:
                continue
            path = project(a, name)
            key = path.resolve()
            data = path.read_bytes()
            size, scope = len(data), t["whole"]
            if i == 2:
                require(re.fullmatch(IMAGE, path.suffix[1:], re.I), t["image"], name)
            elif i < 2 and key in spans:
                parts = data.splitlines(keepends=True)
                size = 0
                ranges = []
                for start, end in spans[key]:
                    require(1 <= start <= end <= len(parts), t["range"], name, start, end, len(parts))
                    size += sum(len(p) for p in parts[start-1:end])
                    ranges.append(f"{start}-{end}")
                scope = ", ".join(ranges)
            else:
                limited[key] = size
            if i != 2:
                sizes[key] = size
            lines.append(row([t["roles"][i], name, scope, size, sha256(data).hexdigest()[:12], stamp(path)]))
    cap = a.cfg["max_brief_kb"]
    require(type(cap) is int and cap > 0, t["max"])
    used = sum(limited.values())
    require(used <= cap * 1024, t["limit"], used, cap * 1024)
    if spans:
        lines.extend(["", t["scope"]])
    return "\n".join(lines), sum(sizes.values()), used


def generate(a):
    t = a.lang
    reviewer, command = choose(a)
    for value in (a.revision, a.no_shots, a.no_measure, a.prev_run):
        if value is not None:
            single(value, t)
    require(not a.feedback or a.prev_run, t["needs_run"])
    if a.feedback and not a.no_measure:
        previous = read_runs(a).get(a.prev_run, {})
        require(previous.get("pointed") is not None, t["needs_measure"], shlex.quote(a.prev_run))
    manifest, total, used = inputs(a)
    out = project(a, a.out, existing=False)
    result = str(Path(a.out).with_name("REDTEAM.md"))
    dest = project(a, result, existing=False)
    require(out.resolve() != dest.resolve() and not dest.exists() and not dest.is_symlink(),
            t["exists"], result)
    warnings = ["> " + t["warning"].format(t["omitted"].format(t["roles"][i]))
                for i, val in enumerate((a.card, a.log, a.cut_list), 3) if not val]
    check = shlex.join(["python3", "plugins/redteam-kit/scripts/main.py", "check",
                        "--verify-cites", "--brief", a.out, result, "--language", a.language, "--directory", "."])
    revision = [t[key].format(value) for key, value in
                (("revision", a.revision), ("prior", a.prev_run)) if value]
    values = {k: getattr(a, k) or t["absent"] for k in ("card", "log", "feedback", "principles")}
    values.update({f"table{i}": row(cols) for i, cols in enumerate(t["columns"], 1)})
    body = Template(read(HERE / "lang" / (a.language + ".md"))).substitute(
        values, stage=a.stage, warnings="\n".join(warnings), revision="\n".join(revision),
        cuts=(a.cut_list or t["absent"]) + (" (cut_list)" if a.card and a.cut_list == a.card else ""),
        targets="\n".join("- " + t["artifact"] + " " + p for p in a.target),
        inputs=manifest, result=result, check=check, focus=t["focus"][a.stage],
        no_shots=t["no_shots"].format(a.no_shots) if a.no_shots else "",
        measurement="redteam_no_measure: " + json.dumps(a.no_measure, ensure_ascii=False) + "\n"
        if a.no_measure else "")
    names = {"brief": shlex.quote(a.out), "out": shlex.quote(result)}
    hint = re.sub(r"\{(brief|out)\}", lambda m: names[m[1]], command)
    create(a, a.out, body)
    messages = [t["saved"].format(a.out, total, used), t["reviewer"].format(reviewer),
                t["result"].format(result), *warnings]
    if a.same_vendor_reason:
        messages.append(t["reason"].format(a.same_vendor_reason))
    messages.append(hint or t["exception" if a.same_vendor_reason else "instruction"].format(result))
    return messages
