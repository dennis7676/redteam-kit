"""Run the public workflow with a disposable project and ledger."""
from argparse import Namespace
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import brief
from common import HERE, cells, create, header, language, read, require, row
import ledger
import review
import settings
import tables


def document(t, data):
    parts = [data["intro"]]
    for i, values in enumerate(data["rows"]):
        parts.extend([f"## {i+1}. {t['titles'][i]}", header(t["columns"][i]) + "\n" + row(values)])
    return "\n\n".join(parts) + "\n"


def example():
    data = json.loads(read(HERE / "example.json"))
    with TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        t = language("en")
        a = Namespace(root=root, db=root / "ledger.jsonl", lang=t, language="en",
                      cfg=settings.read(settings.DEFAULTS), stage="plan", revision="v1",
                      author_vendor=None, executor_vendor="anthropic", reviewer=None,
                      same_vendor_reason=None, log=None, card="goal.md", principles=None,
                      cut_list=None, target=["plan.md"], feedback=None, prev_run=None,
                      evidence=[], shots=[], section=[], no_measure=None, no_shots=None,
                      out="BRIEF.md", file="REDTEAM.md", redteam="REDTEAM.md", brief="BRIEF.md")
        for name, body in data["files"].items():
            create(a, name, body)
        brief.generate(a)
        a.reviewer = brief.choose(a)[0]
        create(a, a.file, document(t, data))
        errors, items = review.validate(a, root / a.file, True)
        require(not errors, t["violations"], len(errors))
        a.table = a.out = "PROCESSING.md"
        tables.make_table(a)
        table = root / a.table
        lines = read(table).splitlines()
        for i, decision in enumerate(data["decisions"], 2):
            lines[i] = row(cells(lines[i])[:3] + decision)
        table.write_text("\n".join(lines) + "\n", encoding="utf-8")
        a.action, a.run, a.blind, a.latency_min, a.reviewed_at = "record", "v1-plan", False, 0, None
        pending = ledger.execute(a)
        a.action = "summary"
        stats = ledger.execute(a)
        print("Synthetic review | Export a copy")
        print(f"BRIEF.md | plan | reviewer: {a.reviewer} (no model call)")
        print(f"REDTEAM.md | {len(items)} findings | {len(errors)} format or citation violations")
        print(f"PROCESSING.md | {len(lines)-2} decisions | {len(pending)} escalations")
        print(f"Ledger | {stats['runs']} run | {stats['accepted']}/{stats['objections']} objections adopted")
        print(f"Adoption: {stats['adoption_rate']:.0%} | Capture: unmeasured")
    print("Temporary project and ledger removed.")
