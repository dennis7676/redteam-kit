"""Append review and measurement events under one local file lock."""
from collections import Counter
import fcntl
import json
import math
from pathlib import Path

from common import DECISIONS, LEVELS, project, require, reviewer_name, single, stamp
from review import original
from tables import measure, parse_date, processing


def load(a, stream):
    runs = {}
    for line in stream:
        event = json.loads(line)
        require(isinstance(event, dict), a.lang["ledger_error"])
        key = event["run"]
        if event["event"] == "review":
            require(key not in runs, a.lang["duplicate_run"])
            runs[key] = event
        else:
            require(event["event"] == "measure" and key in runs, a.lang["ledger_error"])
            runs[key].update(pointed=event["pointed"], caught=event["caught"], causes=event.get("causes", []))
    return runs


def read_runs(a):
    if not a.db.exists():
        return {}
    with a.db.open(encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_SH)
        return load(a, stream)


def review_event(a, now):
    t = a.lang
    require(math.isfinite(a.latency_min) and a.latency_min >= 0, t["latency"])
    if a.reviewer is not None:
        reviewer_name(a.reviewer, t)
    if a.same_vendor_reason is not None:
        require(a.reviewer, t["no_candidate"])
        single(a.same_vendor_reason, t)
    for target in a.target:
        project(a, target)
    table = project(a, a.table)
    if not a.redteam:
        sibling = Path(a.table).with_name("REDTEAM.md")
        if project(a, sibling, existing=False).is_file():
            a.redteam = str(sibling)
    review = project(a, a.redteam) if a.redteam else None
    items = processing(a, table, review)
    ids = {r["id"]: (t["kinds"][r["type"]], t["levels"].get(r["severity"], "-")) for r in items}
    if review:
        expected = original(a)
        required = {k for k in expected if not k.startswith("N-")}
        require(required <= ids.keys() and all(expected.get(k) == v for k, v in ids.items()), t["mismatch"])
        ids = expected
    reviewed = parse_date(a.reviewed_at, t).isoformat() if a.reviewed_at else stamp(review) if review else now
    return dict(stage=a.stage, directory=str(a.root), language=a.language, table=a.table, blind=a.blind,
                review_ts=reviewed, redteam=a.redteam, ids=list(ids), targets=a.target, reviewer=a.reviewer,
                same_vendor_reason=a.same_vendor_reason, items=items, latency_min=a.latency_min,
                reject_codes={r["id"]: r["code"] for r in items if r["code"] != "-"},
                pointed=None, caught=None)


def summary(runs):
    objections = [item for r in runs for item in r["items"] if item["type"] == "objection"]
    counts = Counter((item["severity"], item["decision"]) for item in objections)
    accepted = sum(item["decision"] != "reject" for item in objections)
    status = dict.fromkeys(("measured", "measured_zero", "unmeasured"), 0)
    for r in runs:
        n = r["pointed"]
        status["unmeasured" if n is None else "measured" if n else "measured_zero"] += 1

    def ratio(n, d):
        return round(n / d, 4) if d else None

    def capture(blind):
        subset = [r for r in runs if r["pointed"] is not None and (not blind or r["blind"])]
        total = sum(r["pointed"] for r in subset)
        hits = sum(r["caught"] for r in subset)
        return dict(samples=len(subset), pointed=total, caught=hits, rate=ratio(hits, total))

    return dict(runs=len(runs), objections=len(objections), accepted=accepted,
                adoption_rate=ratio(accepted, len(objections)), capture=capture(False),
                blind_capture=capture(True), measurement_status=status,
                by_severity={s: {d: counts[s, d] for d in DECISIONS} for s in LEVELS},
                by_reviewer=Counter(r["reviewer"] or "unknown" for r in runs),
                high_reject_waived=sum(bool(o["waived"]) for o in objections))


def escalations(run):
    return [i for i in run.get("items", []) if i["escalations"]]


def execute(a):
    t = a.lang
    if a.action == "summary":
        return summary(list(read_runs(a).values()))
    single(a.run, t)
    if a.action == "escalations":
        runs = read_runs(a)
        require(a.run in runs, t["unknown"])
        return escalations(runs[a.run])
    if a.action == "record":
        a.db.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    else:
        require(a.db.is_file(), t["unknown"])
    with a.db.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        runs = load(a, stream)
        now = stamp()
        if a.action == "record":
            require(a.run not in runs, t["duplicate_run"])
            event = dict(event="review", **review_event(a, now))
        else:
            require(a.run in runs, t["unknown"])
            event = dict(event="measure", **measure(a, runs))
        event.update(ts=now, run=a.run)
        stream.write(json.dumps(event, ensure_ascii=False) + "\n")
        stream.flush()
    return escalations(event)
