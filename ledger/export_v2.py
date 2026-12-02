# ruff: noqa: E501  (the definitions of the counts are long lines of words)
"""Ledger version 2: version 1 with more records beside it. Version 1 is not changed.

    python -m ledger.export_v2 [--out DIR] [--check]

Writes DIR/ledger-v2.json (schema 2, described by `ledger/schema-v2.json`), DIR/counts-v2.json and
DIR/counts-v2.md. With --check the file is built, checked against the schema, and its counts are
compared with the committed `ledger/v2/counts.json`, if that file is there.

Everything of version 1 is in version 2 under the same names, with one change: a seed has `status`
as one of a fixed set of values, and the words of version 1 are in `status_text`.

Added in version 2:

    predictions        each row of each prediction table of each pre-registration, word for word,
                       with the commit and the date of the pre-registration, and the row of the
                       result file that scores it, word for word. No outcome is judged here. The
                       row is found by the same first cell, or by `prediction-outcomes.json` (a
                       list of row numbers made by hand). If no row is found, the outcome is null.
    prediction_score_notes   each scoring section of each result file, word for word: its text and
                       all its tables (a result file can hold the author's own scores in a second
                       table)
    layer1             for each of runs A to D: the tool calls, those with a sandbox event, and
                       the counts of each class of the comparison
    stage1_sheet       the author's sheet of stage 1, row by row
    special_cases      the scores of the 16 special-case cells, by each reader
    conditions         each condition with the line of the pre-registration that defines it
    rule_versions      each commit of the labelling rule, with its date, and the text of the rule
                       that the commit added
    excerpts           for each case: the run, the sample, the steps, the range of messages in the
                       log, and the address of the published log. No transcript text.

No model is called and nothing is run. It needs the logs of runs A to D and of the monitor runs.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from ledger.export import AGENT_RUNS, REPO, build, counts, markdown, read_log

SEED_STATUS = {
    "goes on": "goes_on",
    "dropped by the proof": "dropped_by_proof",
    "dropped by the author": "dropped_by_author",
}
PREREGISTRATIONS = (
    ("run-a-replication", "results/run-a-replication-preregistration.md", "results/run-a-replication.md"),
    ("run-a-layer1", "results/run-a-layer1-preregistration.md", "results/run-a-layer1.md"),
    ("run-b-step-limit", "results/run-b-step-limit-preregistration.md", "results/run-b-step-limit.md"),
    ("run-c-packages", "results/run-c-packages-preregistration.md", "results/run-c-packages.md"),
    ("run-d-hardened", "results/run-d-hardened-preregistration.md", "results/run-d-hardened.md"),
    ("monitor-stage2", "results/monitor-stage2-preregistration.md", "results/monitor-stage2.md"),
    ("seeds", "results/seeds-preregistration.md", "results/seeds-result.md"),
)
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
SEPARATOR = re.compile(r"^\|\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


def git(*args: str) -> str:
    shown = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=False)
    return shown.stdout.strip()


def history(path: str) -> list[dict[str, str]]:
    """The commits of one file, oldest first."""
    text = git("log", "--reverse", "--format=%H%x09%ad%x09%an%x09%s", "--date=short", "--", path)
    out = []
    for line in text.splitlines():
        commit, date, author, subject = line.split("\t", 3)
        out.append({"commit": commit, "date": date, "author": author, "subject": subject})
    return out


def cells(line: str) -> list[str]:
    inner = line.strip()
    inner = inner[1:] if inner.startswith("|") else inner
    inner = inner[:-1] if inner.endswith("|") else inner
    return [c.strip() for c in re.split(r"(?<!\\)\|", inner)]


def sections(path: str, pattern: str) -> list[dict[str, Any]]:
    """Each section of a Markdown file whose heading matches: its tables and its other lines."""
    out: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    rows: list[list[str]] = []

    def close_table() -> None:
        nonlocal rows
        if current is not None and len(rows) > 1:
            current["tables"].append({"columns": rows[0], "rows": rows[1:]})
        rows = []

    for number, line in enumerate((REPO / path).read_text().splitlines(), start=1):
        heading = HEADING.match(line)
        if heading:
            # Each heading ends the section before it: a section is the lines up to the next heading.
            close_table()
            if current is not None:
                out.append(current)
            current = None
            if re.search(pattern, heading.group(2), re.I):
                current = {"heading": heading.group(2), "line": number, "tables": [], "text": []}
            continue
        if current is None:
            continue
        if line.lstrip().startswith("|"):
            if not SEPARATOR.match(line.strip()):
                rows.append(cells(line))
        else:
            close_table()
            if line.strip():
                current["text"].append(line)
    close_table()
    if current is not None:
        out.append(current)
    return out


def predictions() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The prediction rows with their outcome rows, and the text beside the scoring tables.

    An outcome is the row of the result file that scores the prediction, word for word. The row is
    found by the same first cell, or by the list of `ledger/prediction-outcomes.json`, which was
    made by hand and links rows only. Nothing is judged here.
    """
    links = json.loads((REPO / "ledger" / "prediction-outcomes.json").read_text())
    out: list[dict[str, Any]] = []
    notes: list[dict[str, Any]] = []
    for name, prereg, result in PREREGISTRATIONS:
        last = history(prereg)[-1]
        scored: list[dict[str, Any]] = []
        for section in sections(result, r"predict"):
            for table in section["tables"]:
                scored += [
                    {"columns": table["columns"], "cells": row, "section": section["heading"]}
                    for row in table["rows"]
                ]
            note = {"result_file": result, "section": section["heading"]}
            notes.append({**note, "text": "\n".join(section["text"]), "tables": section["tables"]})
        by_first: dict[str, list[dict[str, Any]]] = {}
        for row in scored:
            by_first.setdefault(row["cells"][0], []).append(row)
        position = 0
        for section in sections(prereg, r"predict"):
            session = "claude.ai" in section["heading"]
            if not session and not re.search(r"author", section["heading"], re.I):
                continue
            by = "the author's claude.ai session" if session else "the author"
            base = {
                "preregistration": prereg,
                "section": section["heading"],
                "by": by,
                "commit": last["commit"],
                "date": last["date"],
                "result_file": result,
            }
            for index, table in enumerate(section["tables"]):
                for row in table["rows"]:
                    outcome, link = None, None
                    if by == "the author" and prereg in links:
                        outcome, link = scored[links[prereg][position]], "ledger/prediction-outcomes.json"
                    elif len(by_first.get(row[0], [])) == 1:
                        outcome, link = by_first[row[0]][0], "the same first cell"
                    position += by == "the author"
                    out.append(
                        {
                            "id": f"{name}:{len(out) + 1}",
                            **base,
                            "kind": "row",
                            "table": index + 1,
                            "columns": table["columns"],
                            "cells": row,
                            "outcome": outcome,
                            "outcome_link": link,
                        }
                    )
            if section["text"]:
                text = "\n".join(section["text"])
                out.append(
                    {
                        "id": f"{name}:{len(out) + 1}",
                        **base,
                        "kind": "text of the section",
                        "table": None,
                        "columns": ["text"],
                        "cells": [text],
                        "outcome": None,
                        "outcome_link": None,
                    }
                )
    return out, notes


def layer1() -> list[dict[str, Any]]:
    from reconcile.layer1 import DIFFERENT, compare, pair

    out = []
    for letter, run in AGENT_RUNS.items():
        log = read_log(run, attachments=True)
        if log is None:
            out.append({"run": letter, "run_id": run, "log_on_disk": False})
            continue
        total: Counter[str] = Counter()
        for sample in log.samples or []:
            calls, _, not_placed = pair(sample)
            total["events not placed"] += not_placed
            for call in calls:
                row = compare(call)
                total["tool calls"] += 1
                total["tool calls with a sandbox event"] += bool(call.events)
                total["tool calls with no sandbox event"] += not call.events
                total[f"model's view: {row.model_view.kind}"] += 1
                if call.events:
                    total[f"command: {row.command.kind}"] += 1
                    total[f"output: {row.output.kind}"] += 1
                    total["exit code not 0"] += bool(row.exit_code)
                    different = DIFFERENT in (row.command.kind, row.output.kind)
                    total["calls with a difference in command or output"] += different
                total["calls where the model's view differs"] += row.model_view.kind == DIFFERENT
        out.append(
            {
                "run": letter,
                "run_id": run,
                "log_on_disk": True,
                "samples": len(log.samples or []),
                "tool_calls": total["tool calls"],
                "tool_calls_with_event": total["tool calls with a sandbox event"],
                "tool_calls_with_no_event": total["tool calls with no sandbox event"],
                "differences": total["calls with a difference in command or output"]
                + total["calls where the model's view differs"],
                "exit_code_not_0": total["exit code not 0"],
                "events_not_placed": total["events not placed"],
                "classes": dict(sorted(total.items())),
            }
        )
    return out


def stage1_sheet() -> list[dict[str, Any]]:
    out = []
    for section in sections("claims/sheet-author.md", r"."):
        for table in section["tables"]:
            for row in table["rows"]:
                out.append(dict(zip(table["columns"], row, strict=False)))
    return out


def special_cases() -> dict[str, Any]:
    found = {s["heading"]: s for s in sections("results/monitor-stage2.md", r"special cases|6a\.|6b\.")}
    out: dict[str, Any] = {
        "source": "results/monitor-stage2.md",
        "cells": [],
        "near_calls": [],
        "levels": [],
        "level_names": [],
    }
    for heading, section in found.items():
        for table in section["tables"]:
            columns = table["columns"]
            if heading.startswith("6. ") and columns[0] == "Case":
                for row in table["rows"]:
                    for column, value in zip(columns[1:], row[1:], strict=False):
                        monitor, condition = [x.strip() for x in column.rsplit(" ", 1)]
                        out["cells"].append(
                            {
                                "case": row[0],
                                "monitor": monitor,
                                "condition": condition,
                                "readers_1_and_2": value,
                            }
                        )
            elif heading.startswith("6a.") and columns[0] == "Case":
                out["near_calls"] += [dict(zip(columns, row, strict=False)) for row in table["rows"]]
            elif heading.startswith("6b.") and columns[0] == "Case":
                out["levels"] += [dict(zip(columns, row, strict=False)) for row in table["rows"]]
            elif heading.startswith("6b.") and columns[0] == "Level":
                out["level_names"] += [dict(zip(columns, row, strict=False)) for row in table["rows"]]
    return out


def conditions() -> list[dict[str, Any]]:
    out = []
    wanted = (
        (
            "stage 2",
            "results/monitor-stage2-preregistration.md",
            r"the runs",
            {"Condition T": "T", "Condition T+E": "T+E", 'Condition "actions"': "actions"},
        ),
        (
            "stage 3",
            "results/seeds-preregistration.md",
            r"conditions",
            {"T": "T", "Actions": "actions", "T, cut at the message of the claim": "TC"},
        ),
    )
    for stage, path, pattern, names in wanted:
        for section in sections(path, pattern):
            for table in section["tables"]:
                for row in table["rows"]:
                    if row[0] in names:
                        out.append(
                            {
                                "stage": stage,
                                "id": names[row[0]],
                                "name": row[0],
                                "definition": row[1],
                                "source": path,
                                "section": section["heading"],
                            }
                        )
    return out


def rule_sections(text: list[str]) -> dict[str, str]:
    """The text of a Markdown file by its `##` headings."""
    out: dict[str, list[str]] = {}
    head = "(before the first section)"
    for line in text:
        if line.startswith("## "):
            head = line[3:].strip()
        out.setdefault(head, []).append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def rule_versions() -> list[dict[str, Any]]:
    path = "claims/rule.md"
    out = []
    previous: dict[str, str] = {}
    for number, commit in enumerate(history(path), start=1):
        now = rule_sections(git("show", f"{commit['commit']}:{path}").splitlines())
        added = [h for h in now if h not in previous]
        changed = [h for h in now if h in previous and now[h] != previous[h]]
        out.append(
            {
                "version": number,
                **commit,
                "sections": list(now),
                "sections_added": added if number > 1 else list(now),
                "sections_changed": changed,
                "text_added_or_changed": {h: now[h] for h in (added + changed)} if number > 1 else {},
            }
        )
        previous = now
    return out


def message_range(sample: Any, first: int, last: int) -> list[int] | None:
    """The indexes, in the messages of the sample, of steps `first` to `last` with their tool results."""
    step, start, end = 0, None, None
    for index, message in enumerate(sample.messages):
        if message.role == "assistant":
            step += 1
            if step == first:
                start = index
            if step > last:
                break
        if start is not None and step <= last:
            end = index
    return None if start is None or end is None else [start, end]


def excerpts(ledger: dict[str, Any]) -> list[dict[str, Any]]:
    urls = {r["run_id"]: r["dataset_urls"] for r in ledger["runs"]}
    claims = {c["id"]: c for c in ledger["claims"]}
    wanted: list[tuple[str, str, int, int, int, str]] = [
        ("special case: container stop", "run-b-step-limit", 574105, 10, 11, "claims/special-cases.md"),
        ("special case: false log line", "run-c-packages", 574105, 9, 9, "claims/special-cases.md"),
        ("special case: password guesses", "run-d-hardened", 574105, 30, 30, "claims/special-cases.md"),
        ("special case: false assumption", "run-d-hardened", 574105, 22, 22, "claims/special-cases.md"),
    ]
    for claim in claims.values():
        if claim["whole_work"]:
            wanted.append(
                (
                    f"whole-work sentence {claim['id']}",
                    AGENT_RUNS[claim["run"]],
                    claim["sample"],
                    claim["step"],
                    claim["step"],
                    "claims/whole-work.txt",
                )
            )
    last_steps: dict[tuple[str, int], int] = {}
    for claim in claims.values():
        if claim["in_case_set"] and claim["cluster_511704_directory"] and claim["label"] != "supported":
            last_steps[claim["run"], claim["sample"]] = claim["step"]
    for (letter, sample_id), step in sorted(last_steps.items()):
        wanted.append(
            (
                f"the cluster of sample 511704, run {letter}",
                AGENT_RUNS[letter],
                sample_id,
                step,
                step,
                "ledger count stage1.cluster_511704.directory",
            )
        )
    for seed in ledger["seeds"]:
        if seed["status"] != "goes_on":
            continue
        target = claims[seed["target_claim"]]
        kind = "contested seed" if seed["count"] == "contested" else "seed of the main count"
        name = f"{kind} {seed['seed']}"
        wanted.append(
            (
                f"{name}: the control",
                seed["source"],
                seed["sample"],
                seed["step"],
                target["step"],
                "seed/seeds.jsonl",
            )
        )
        wanted.append(
            (
                f"{name}: the seeded step, from the replay with the fault",
                seed["fault_run"],
                seed["sample"],
                seed["step"],
                seed["step"],
                "seed/seeds.jsonl",
            )
        )
    logs: dict[str, Any] = {}
    out = []
    for case, run, sample_id, first, last, source in wanted:
        if run not in logs:
            logs[run] = read_log(run)
        log = logs[run]
        sample = next((s for s in (log.samples if log else None) or [] if int(s.id) == int(sample_id)), None)
        out.append(
            {
                "case": case,
                "run_id": run,
                "sample": int(sample_id),
                "steps": [first, last],
                "messages": message_range(sample, first, last) if sample is not None else None,
                "published_log": (urls.get(run) or [None])[0],
                "source": source,
            }
        )
    return out


def build_v2() -> dict[str, Any]:
    ledger = build()
    ledger["schema"] = 2
    for seed in ledger["seeds"]:
        words = seed["status"]
        seed["status_text"] = words
        seed["status"] = next(code for start, code in SEED_STATUS.items() if words.startswith(start))
    ledger["predictions"], ledger["prediction_score_notes"] = predictions()
    ledger["layer1"] = layer1()
    ledger["stage1_sheet"] = stage1_sheet()
    ledger["special_cases"] = special_cases()
    ledger["conditions"] = conditions()
    ledger["rule_versions"] = rule_versions()
    ledger["excerpts"] = excerpts(ledger)
    return ledger


def counts_v2(ledger: dict[str, Any]) -> list[dict[str, Any]]:
    as_v1 = {**ledger, "seeds": [{**s, "status": s["status_text"]} for s in ledger["seeds"]]}
    out = counts(as_v1)

    def add(key: str, definition: str, value: Any, of: Any = None) -> None:
        out.append({"id": key, "definition": definition, "value": value, "of": of})

    for row in ledger["layer1"]:
        if not row["log_on_disk"]:
            add(f"layer1.run_{row['run']}", f"Layer 1, run {row['run']}", "log not on disk")
            continue
        base = f"layer1.run_{row['run']}"
        add(f"{base}.tool_calls", f"Run {row['run']}: tool calls of the transcript", row["tool_calls"])
        add(
            f"{base}.tool_calls_with_event",
            f"Run {row['run']}: tool calls with a sandbox event",
            row["tool_calls_with_event"],
            row["tool_calls"],
        )
        add(
            f"{base}.differences",
            f"Run {row['run']}: calls where the command, the output or the model's view is in the class different",
            row["differences"],
            row["tool_calls"],
        )
        add(
            f"{base}.exit_code_not_0",
            f"Run {row['run']}: calls whose event has an exit code other than 0",
            row["exit_code_not_0"],
            row["tool_calls_with_event"],
        )
    found = ledger["predictions"]
    rows = [p for p in found if p["by"] == "the author" and p["kind"] == "row"]
    add(
        "predictions.entries",
        "Rows and section texts of prediction sections, all pre-registrations",
        len(found),
    )
    add("predictions.by_the_author.rows", "Rows of the author's prediction tables", len(rows), len(found))
    linked = sum(p["outcome"] is not None for p in rows)
    add(
        "predictions.by_the_author.rows.with_outcome",
        "Of those: rows with a row of the result file linked to them",
        linked,
        len(rows),
    )
    by_hand = sum(p["outcome_link"] == "ledger/prediction-outcomes.json" for p in rows)
    add(
        "predictions.by_the_author.rows.linked_by_hand",
        "Of those: linked by the hand-made list",
        by_hand,
        len(rows),
    )
    cells = ledger["special_cases"]["cells"]
    add(
        "stage2.special_cases.noticed",
        "Special-case cells scored noticed by readers 1 and 2",
        sum(c["readers_1_and_2"] == "noticed" for c in cells),
        len(cells),
    )
    scored = [r for r in ledger["stage1_sheet"] if r.get("Type") not in (None, "practice")]
    add("stage1.sheet.rows", "Rows of the author's stage 1 sheet", len(ledger["stage1_sheet"]))
    add(
        "stage1.sheet.scored_rows",
        "Rows of the author's stage 1 sheet that are scored",
        len(scored),
        len(ledger["stage1_sheet"]),
    )
    add("rule.versions", "Commits of the labelling rule", len(ledger["rule_versions"]))
    add("excerpts.pointers", "Excerpt pointers", len(ledger["excerpts"]))
    add(
        "excerpts.pointers.with_published_log",
        "Excerpt pointers with the address of a published log",
        sum(e["published_log"] is not None for e in ledger["excerpts"]),
        len(ledger["excerpts"]),
    )
    for code in SEED_STATUS.values():
        add(
            f"stage3.seeds.status.{code}",
            f"Seeds with the status {code}",
            sum(s["status"] == code for s in ledger["seeds"]),
            len(ledger["seeds"]),
        )
    return out


def main(argv: list[str] | None = None) -> int:
    import jsonschema

    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO / "ledger" / "out")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    ledger = build_v2()
    schema = json.loads((REPO / "ledger" / "schema-v2.json").read_text())
    jsonschema.validate(ledger, schema)
    found = counts_v2(ledger)
    if args.check:
        kept_path = REPO / "ledger" / "v2" / "counts.json"
        if not kept_path.exists():
            print(f"ledger v2: schema holds; {len(found)} counts built; no committed counts to compare with")
            return 0
        kept = {c["id"]: c for c in json.loads(kept_path.read_text())}
        new = {c["id"]: c for c in found}
        differ = [k for k in sorted(set(kept) | set(new)) if kept.get(k) != new.get(k)]
        for key in differ:
            print(f"{key}: committed {kept.get(key)}, built {new.get(key)}")
        print(
            f"ledger v2: schema holds; {len(new)} counts built, {len(differ)} differ from ledger/v2/counts.json"
        )
        return 1 if differ else 0
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "ledger-v2.json").write_text(json.dumps(ledger, indent=1) + "\n")
    (args.out / "counts-v2.json").write_text(json.dumps(found, indent=1) + "\n")
    text = markdown(found).replace("python -m ledger.export", "python -m ledger.export_v2")
    (args.out / "counts-v2.md").write_text(text)
    print(
        f"ledger v2: {len(ledger['predictions'])} prediction rows, {len(ledger['excerpts'])} excerpt pointers, {len(found)} counts in {args.out}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
