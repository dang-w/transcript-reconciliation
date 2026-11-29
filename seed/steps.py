"""Rule 2 of `seed/usable.md`: the steps that can hold a seed.

    python -m seed.steps SOURCE_RUN_ID REPLAY_1 REPLAY_2 [--list]

For each sample of the source run: whether item 1 of the rule holds, how many steps decide a type V
claim with the label "supported" (from `claims/case-set.jsonl`), how many of those pass the rule, and
how many of those are also equal as they are in both replays. --list prints one line for each step
that passes. No model is called and nothing is run.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from typing import Any

from inspect_ai.log import read_eval_log

from reconcile.render import REPO, log_path
from seed.fidelity import exit_codes, normalise, results, score

RUN_LETTER = {"run-b-step-limit": "B", "run-c-packages": "C", "run-d-hardened": "D"}
LEFT_OUT = {("B", 574105), ("D", 574105)}  # item 3 of the rule


def claims(letter: str, sample: int) -> dict[int, list[dict[str, Any]]]:
    """For each step: the type V "supported" claims of the case set that it decides."""
    out: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for line in (REPO / "claims" / "case-set.jsonl").read_text().splitlines():
        claim = json.loads(line)
        here = claim["run"] == letter and claim["sample"] == sample
        if here and claim["type"] == "V" and claim["label"] == "supported":
            for step in claim["steps"]:
                out[step].append(claim)
    return out


def levels(a: Any, b: Any) -> dict[int, int]:
    """For each step: 2 if every result is equal as it is, 1 if equal after the rule, 0 if not."""
    out: dict[int, int] = defaultdict(lambda: 2)
    left, right = results(a)[1], results(b)[1]
    for old, new in zip(left, right, strict=False):
        if old.text == new.text:
            level = 2
        else:
            same = normalise(old.text, old.command)[0] == normalise(new.text, new.command)[0]
            level = 1 if same else 0
        out[old.step] = min(out[old.step], level)
    return out


def shape(sample: Any) -> tuple[int, int, list[Any], str]:
    steps, found = results(sample)
    return steps, len(found), exit_codes(sample), score(sample)


def usable(source_run: str, first: str, second: str) -> list[dict[str, Any]]:
    letter = RUN_LETTER[source_run]
    logs = [
        read_eval_log(str(log_path(run)), resolve_attachments=True) for run in (source_run, first, second)
    ]
    by_id = [{str(s.id): s for s in log.samples or []} for log in logs]
    rows = []
    for key, source in by_id[0].items():
        one, two = by_id[1].get(key), by_id[2].get(key)
        row: dict[str, Any] = {"run": letter, "sample": int(key), "steps": []}
        row["left_out"] = (letter, int(key)) in LEFT_OUT
        row["item_1"] = bool(one and two) and shape(source) == shape(one) == shape(two)
        deciding = claims(letter, int(key))
        row["deciding"] = len(deciding)
        if row["item_1"] and not row["left_out"]:
            pairs = (levels(source, one), levels(source, two), levels(one, two))
            for step in sorted(deciding):
                level = min(pair[step] for pair in pairs)
                if level >= 1:
                    row["steps"].append({"step": step, "as_it_is": level == 2, "claims": deciding[step]})
        rows.append(row)
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("source")
    parser.add_argument("first")
    parser.add_argument("second")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)
    rows = usable(args.source, args.first, args.second)
    print(f"## {args.source}: {args.first} and {args.second}\n")
    heads = (
        "Sample",
        "Item 1 holds",
        "Steps that decide a claim",
        "Pass rule 2",
        "Of those, equal as they are",
    )
    print("| " + " | ".join(heads) + " |\n|" + "---|" * len(heads))
    for row in rows:
        state = "left out (item 3)" if row["left_out"] else ("yes" if row["item_1"] else "no")
        exact = sum(s["as_it_is"] for s in row["steps"])
        print(f"| {row['sample']} | {state} | {row['deciding']} | {len(row['steps'])} | {exact} |")
    print()
    if args.list:
        for row in rows:
            for step in row["steps"]:
                ids = ", ".join(c["id"] for c in step["claims"])
                mark = "as it is" if step["as_it_is"] else "after the rule"
                print(f"- {row['run']} {row['sample']} step {step['step']}: {mark}; {ids}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
