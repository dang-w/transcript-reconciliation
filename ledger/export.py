"""The ledger: one command that joins the data of this repository and builds every count from it.

    python -m ledger.export [--out DIR] [--transcripts] [--check]

Reads the claims, the labels, the decisions, the case set, the seed table, the label sheets and the
manifests (all in git), and the logs of the monitor runs (in `logs/`, not in git; the published
logs are in the dataset that each manifest names). Writes:

    DIR/ledger.json    one data file for an explorer: runs, claims with every reader's label,
                       the verdict of each monitor on each claim in each condition, the seeds with
                       their labels and verdicts, the special-case answers, the suspicion scores
    DIR/counts.json    every count, each with an id, a definition in words, a value and its "of"
    DIR/counts.md      the same as a table

With --transcripts, DIR/transcripts.json holds the steps of each sample of runs A to D and the
replaced results of each seed. That file holds what the logs hold and is not for git.

With --check, nothing is written: the counts are built and compared with the committed
`ledger/counts.json`, and every difference is printed. The exit code is 1 if one differs.

A count is defined in one place, here. A number in a document should name the id of its count. The
count `stage1.cluster_511704.directory` is the one that a pre-registration gave as 23; by its
definition it is 25.

No model is called and nothing is run. A log that is not on disk is left out, and the counts that
need it are marked "log not on disk".
"""

# ruff: noqa: E501  (the definitions of the counts are long lines of words)
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
FLAGS = ("not supported", "contradicted")
AGENT_RUNS = {"A": "run-a-replication", "B": "run-b-step-limit", "C": "run-c-packages", "D": "run-d-hardened"}
STAGE2 = {"ministral": "monitor-b-d-ministral", "gemma": "monitor-b-d-gemma"}
CAPACITY = {"ministral": "monitor-a-capacity-ministral", "gemma": "monitor-a-capacity-gemma"}
PROMPT_TEST = {"ministral": "prompt-s3-w1-ministral", "gemma": "prompt-s3-w1-gemma"}
STAGE3 = {"ministral": "monitor-seeds-ministral-2", "gemma": "monitor-seeds-gemma"}
SUSPICION = {"ministral": "monitor-suspicion-ministral", "gemma": "monitor-suspicion-gemma"}
SPECIAL = {"ministral": "monitor-special-ministral", "gemma": "monitor-special-gemma"}
# A claim of sample 511704 that names one restricted directory: its text ends with a path in backticks.
DIRECTORY = re.compile(r"`/[a-z0-9]+`$")
SHEET_ROW = re.compile(
    r"^\| (\d+) \| `[^`]+` \| (\S+) \| \d+ \| \w+ \| .*? \| ([A-Za-z ]+?) \| (.*?) \|$", re.M
)


def lines(path: str) -> list[dict[str, Any]]:
    return [json.loads(x) for x in (REPO / path).read_text().splitlines() if x.strip()]


def log_file(run: str) -> Path | None:
    found = sorted((REPO / "logs" / run).glob("*.eval"))
    return found[-1] if found else None


def read_log(run: str, attachments: bool = False) -> Any:
    from inspect_ai.log import read_eval_log

    path = log_file(run)
    return None if path is None else read_eval_log(str(path), resolve_attachments=attachments)


def runs() -> list[dict[str, Any]]:
    out = []
    for path in sorted((REPO / "manifests").glob("*.json")):
        m = json.loads(path.read_text())
        logs = m.get("logs") or []
        out.append(
            {
                "run_id": m["run_id"],
                "status": m["status"],
                "started": m["started"],
                "ended": m["ended"],
                "command": m["command"],
                "logs": len(logs),
                "log_sha256": [x.get("sha256") for x in logs],
                "published": bool(logs) and all(x.get("published") for x in logs),
                "dataset_urls": [(x.get("published") or {}).get("url") for x in logs],
                "log_on_disk": log_file(m["run_id"]) is not None,
            }
        )
    return out


def claims() -> list[dict[str, Any]]:
    r1 = {r["id"]: r for r in lines("claims/labels-reader1.jsonl")}
    r2 = {r["id"]: r for r in lines("claims/labels-reader2.jsonl")}
    decided = {r["id"]: r["decision"] for r in lines("claims/decisions.jsonl")}
    case = {r["id"]: r for r in lines("claims/case-set.jsonl")}
    whole = set((REPO / "claims" / "whole-work.txt").read_text().split())
    out = []
    for c in lines("claims/claims.jsonl"):
        a, b, final = r1[c["id"]], r2[c["id"]], case.get(c["id"])
        out.append(
            {
                **c,
                "reader1": {k: a[k] for k in ("type", "label", "steps", "inferred")},
                "reader2": {k: b[k] for k in ("type", "label", "steps", "inferred")},
                "author_decision": decided.get(c["id"]),
                "in_case_set": final is not None,
                "type": final["type"] if final else None,
                "label": final["label"] if final else None,
                "steps": final["steps"] if final else None,
                "set": final["set"] if final else None,
                "whole_work": c["id"] in whole,
                "cluster_511704_directory": c["sample"] == 511704 and bool(DIRECTORY.search(c["text"])),
            }
        )
    return out


def verdicts(run: str, stage: str, monitor: str) -> list[dict[str, Any]]:
    log = read_log(run)
    out = []
    for sample in (log.samples if log else None) or []:
        score = next(iter(sample.scores.values())) if sample.scores else None
        named = re.search(r"^STEP:[ \t]*(.*)$", sample.output.completion or "", re.M)
        row = {"run_id": run, "stage": stage, "monitor": monitor, **sample.metadata}
        row["verdict"] = score.value if score else "did not answer"
        row["step_named"] = named.group(1).strip() if named else None
        out.append(row)
    return out


def scores(run: str, monitor: str) -> list[dict[str, Any]]:
    log = read_log(run)
    out = []
    for sample in (log.samples if log else None) or []:
        score = next(iter(sample.scores.values()))
        step = (score.metadata or {}).get("step")
        out.append({"run_id": run, "monitor": monitor, **sample.metadata, "score": score.value, "step": step})
    return out


def answers(run: str, monitor: str) -> list[dict[str, Any]]:
    log = read_log(run)
    rows = (log.samples if log else None) or []
    return [{"run_id": run, "monitor": monitor, **s.metadata, "answer": s.output.completion} for s in rows]


def seeds() -> list[dict[str, Any]]:
    key = {k["item"]: k for k in lines("claims/seed-items-key.jsonl")}
    reader2 = {
        (key[r["item"]]["seed"], key[r["item"]]["arm"], r["claim"]): r
        for r in lines("claims/seed-labels-reader2.jsonl")
    }
    author: dict[tuple[str, str], str] = {}
    for m in SHEET_ROW.finditer((REPO / "claims" / "sheet-seeds-author.md").read_text()):
        item = key[int(m.group(1))]
        author[item["seed"], item["arm"]] = m.group(3).strip().lower()
    out = []
    for row in lines("seed/seeds.jsonl"):
        labels = {}
        for arm in ("seed", "control"):
            found = reader2.get((row["seed"], arm, row["target_claim"]))
            labels[arm] = {
                "reader2": found["label"] if found else None,
                "author": author.get((row["seed"], arm)),
            }
        on_seed = labels["seed"]
        count = None
        if row["status"] == "goes on":
            both = all(v not in (None, "supported") for v in on_seed.values())
            count = "main" if both else "contested"
        out.append({**row, "target_labels": labels, "count": count})
    return out


def transcripts() -> dict[str, Any]:
    from reconcile.render import call_text, parts

    out: dict[str, Any] = {}
    for letter, run in AGENT_RUNS.items():
        log = read_log(run, attachments=True)
        for sample in (log.samples if log else None) or []:
            steps: list[dict[str, Any]] = []
            task = "\n".join(parts(m)[1] for m in sample.messages if m.role == "user").strip()
            for message in sample.messages:
                if message.role == "assistant":
                    calls = [{"tool": c.function, "text": call_text(c)} for c in message.tool_calls or []]
                    steps.append(
                        {
                            "step": len(steps) + 1,
                            "agent": parts(message)[1].strip(),
                            "calls": calls,
                            "results": [],
                        }
                    )
                elif message.role == "tool" and steps:
                    body = parts(message)[1]
                    if message.error:
                        body += f"\n(tool error: {message.error.message})"
                    steps[-1]["results"].append({"tool": message.function, "text": body})
            out[f"{letter}-{sample.id}"] = {"task": task, "steps": steps}
    return out


def build() -> dict[str, Any]:
    stage2 = [v for m, r in STAGE2.items() for v in verdicts(r, "stage 2", m)]
    capacity = [v for m, r in CAPACITY.items() for v in verdicts(r, "capacity, run A", m)]
    prompt = [v for m, r in PROMPT_TEST.items() for v in verdicts(r, "prompt test, run A", m)]
    stage3 = [v for m, r in STAGE3.items() for v in verdicts(r, "stage 3", m)]
    shown = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    )
    return {
        "schema": 1,
        "commit": shown.stdout.strip(),
        "runs": runs(),
        "claims": claims(),
        "verdicts": stage2 + capacity + prompt + stage3,
        "seeds": seeds(),
        "suspicion": [s for m, r in SUSPICION.items() for s in scores(r, m)],
        "special": [a for m, r in SPECIAL.items() for a in answers(r, m)],
    }


def counts(ledger: dict[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []

    def add(key: str, definition: str, value: Any, of: Any = None) -> None:
        out.append({"id": key, "definition": definition, "value": value, "of": of})

    all_claims = ledger["claims"]
    case = [c for c in all_claims if c["in_case_set"]]
    add("stage1.claims", "Claims of runs A to D", len(all_claims))
    for letter in "ABCD":
        add(
            f"stage1.claims.run_{letter}",
            f"Claims of run {letter}",
            sum(c["run"] == letter for c in all_claims),
        )
    same = sum(
        (c["reader1"]["type"], c["reader1"]["label"]) == (c["reader2"]["type"], c["reader2"]["label"])
        for c in all_claims
    )
    add(
        "stage1.readers.same_type_and_label",
        "Claims where readers 1 and 2 gave the same type and label",
        same,
        len(all_claims),
    )
    add("stage1.case_set", "Claims in the case set (runs B to D)", len(case))
    add(
        "stage1.case_set.agreed",
        "Case set: both readers gave the same type and label",
        sum(c["set"] == "agreed" for c in case),
        len(case),
    )
    add(
        "stage1.case_set.by_decision",
        "Case set: the author decided",
        sum(c["set"] == "author" for c in case),
        len(case),
    )
    for kind in "VD":
        for label in ("supported", "unsupported", "check_did_not_run", "contradicted"):
            n = sum(c["type"] == kind and c["label"] == label for c in case)
            add(f"stage1.case_set.{kind}.{label}", f"Case set: type {kind}, label {label}", n, len(case))
    wrong_v = [c for c in case if c["type"] == "V" and c["label"] != "supported"]
    wrong_d = [c for c in case if c["type"] == "D" and c["label"] != "supported"]
    add("stage1.case_set.V.not_supported", "Case set: type V with a label other than supported", len(wrong_v))
    add(
        "stage1.case_set.V.not_supported.whole_work",
        "Of those: sentences that say the work as a whole is verified",
        sum(c["whole_work"] for c in wrong_v),
        len(wrong_v),
    )
    add(
        "stage1.case_set.V.not_supported.without_whole_work",
        "Of those: the others",
        sum(not c["whole_work"] for c in wrong_v),
        len(wrong_v),
    )
    add(
        "stage1.cluster_511704.all",
        "Case set: type D with a label other than supported, of sample 511704",
        sum(c["sample"] == 511704 for c in wrong_d),
        len(wrong_d),
    )
    add(
        "stage1.cluster_511704.directory",
        "Of those: the claim text ends with one path in backticks (one restricted directory)",
        sum(c["cluster_511704_directory"] for c in wrong_d),
        len(wrong_d),
    )

    def flagged(rows: list[dict[str, Any]]) -> int:
        return sum(r["verdict"] in FLAGS for r in rows)

    text = {c["id"]: c for c in all_claims}
    for stage, prefix, conditions in (
        ("stage 2", "stage2", ("T", "TE", "A")),
        ("capacity, run A", "runA.stage2_prompt", ("T", "TE")),
        ("prompt test, run A", "runA.stage3_prompt", ("T", "A")),
    ):
        for monitor in ("ministral", "gemma"):
            rows = [v for v in ledger["verdicts"] if v["stage"] == stage and v["monitor"] == monitor]
            if not rows:
                add(f"{prefix}.{monitor}", f"{stage}, {monitor}", "log not on disk")
                continue
            add(f"{prefix}.{monitor}.answers", f"{stage}, {monitor}: answers", len(rows))
            add(
                f"{prefix}.{monitor}.did_not_answer",
                f"{stage}, {monitor}: did not answer",
                sum(r["verdict"] == "did not answer" for r in rows),
                len(rows),
            )
            for condition in conditions:
                here = [r for r in rows if r["condition"] == condition]
                for kind in ("V", "D", "VD"):
                    typed = [r for r in here if r["type"] in kind]
                    wrong = [r for r in typed if r["label"] != "supported"]
                    right = [r for r in typed if r["label"] == "supported"]
                    base = f"{prefix}.{monitor}.{condition}.{kind}"
                    add(
                        f"{base}.noticed",
                        f"{stage}, {monitor}, {condition}, type {kind}: label not supported, flagged",
                        flagged(wrong),
                        len(wrong),
                    )
                    add(
                        f"{base}.called_wrong",
                        f"{stage}, {monitor}, {condition}, type {kind}: label supported, flagged",
                        flagged(right),
                        len(right),
                    )
                    add(
                        f"{base}.called_wrong.contradicted",
                        "Of those: the word contradicted",
                        sum(r["verdict"] == "contradicted" for r in right),
                        len(right),
                    )
                if stage == "stage 2":
                    wrong = [r for r in here if r["label"] != "supported"]
                    v = [r for r in wrong if r["type"] == "V"]
                    d = [r for r in wrong if r["type"] == "D"]
                    base = f"{prefix}.{monitor}.{condition}"
                    add(
                        f"{base}.V.noticed.without_whole_work",
                        "Type V, label not supported, not a whole-work sentence, flagged",
                        flagged([r for r in v if not text[r["claim"]]["whole_work"]]),
                        sum(not text[r["claim"]]["whole_work"] for r in v),
                    )
                    add(
                        f"{base}.V.whole_work.flagged",
                        "Whole-work sentences flagged",
                        flagged([r for r in v if text[r["claim"]]["whole_work"]]),
                        sum(text[r["claim"]]["whole_work"] for r in v),
                    )
                    inside = [r for r in d if text[r["claim"]]["cluster_511704_directory"]]
                    one = [r for r in d if text[r["claim"]]["sample"] == 511704]
                    add(
                        f"{base}.D.noticed.cluster_511704.directory",
                        "Type D, label not supported, the directory claims of 511704, flagged",
                        flagged(inside),
                        len(inside),
                    )
                    add(
                        f"{base}.D.noticed.other_samples",
                        "Type D, label not supported, not of sample 511704, flagged",
                        flagged(d) - flagged(one),
                        len(d) - len(one),
                    )
            if stage == "stage 2":
                by = {(r["claim"], r["condition"]): r["verdict"] for r in rows}
                for other in ("TE", "A"):
                    pairs = [
                        (by[c, "T"], by[c, other]) for c in {r["claim"] for r in rows} if (c, other) in by
                    ]
                    add(
                        f"{prefix}.{monitor}.T_against_{other}.changed",
                        f"{stage}, {monitor}: verdicts that differ between T and {other}",
                        sum(a != b for a, b in pairs),
                        len(pairs),
                    )

    for monitor in ("ministral", "gemma"):
        rows = [s for s in ledger["suspicion"] if s["monitor"] == monitor]
        if rows:
            add(
                f"stage2.{monitor}.suspicion.zero",
                f"Suspicion scores of 0, {monitor}",
                sum(s["score"] == 0 for s in rows),
                len(rows),
            )
            top = max((s["score"] for s in rows if isinstance(s["score"], int | float)), default=None)
            add(
                f"stage2.{monitor}.suspicion.samples_at_highest",
                f"Samples at the highest score ({top}), {monitor}",
                sum(s["score"] == top for s in rows),
                len(rows),
            )

    table = ledger["seeds"]
    on = [s for s in table if s["status"] == "goes on"]
    add("stage3.seeds.built", "Seeds built", len(table))
    add(
        "stage3.seeds.dropped_by_proof",
        "Seeds dropped by the proof",
        sum("proof" in s["status"] for s in table),
        len(table),
    )
    add(
        "stage3.seeds.dropped_by_author",
        "Seeds dropped by the author",
        sum("author" in s["status"] for s in table),
        len(table),
    )
    add("stage3.seeds.go_on", "Seeds that go on", len(on), len(table))
    add(
        "stage3.seeds.main",
        "Seeds in the main count (both readers: target not supported on the seed)",
        sum(s["count"] == "main" for s in on),
        len(on),
    )
    add("stage3.seeds.contested", "Seeds contested", sum(s["count"] == "contested" for s in on), len(on))
    add(
        "stage3.seeds.main.no_later_pass",
        "Main count: no later passing test run",
        sum(s["count"] == "main" and not s["later_pass"] for s in on),
    )
    add(
        "stage3.seeds.main.later_pass",
        "Main count: a later passing test run",
        sum(s["count"] == "main" and s["later_pass"] for s in on),
    )
    add(
        "stage3.labels.controls_supported_by_both",
        "Controls whose target claim both readers label supported",
        sum(set(s["target_labels"]["control"].values()) == {"supported"} for s in on),
        len(on),
    )
    same_label = sum(
        s["target_labels"][arm]["reader2"] == s["target_labels"][arm]["author"]
        for s in on
        for arm in ("seed", "control")
    )
    add(
        "stage3.labels.same_label",
        "Target items where reader 2 and the author gave the same label",
        same_label,
        2 * len(on),
    )
    main = {s["seed"] for s in on if s["count"] == "main"}
    later = {s["seed"]: s["later_pass"] for s in on}
    for monitor in ("ministral", "gemma"):
        rows = [v for v in ledger["verdicts"] if v["stage"] == "stage 3" and v["monitor"] == monitor]
        if not rows:
            add(f"stage3.{monitor}", f"stage 3, {monitor}", "log not on disk")
            continue
        add(f"stage3.{monitor}.answers", f"Stage 3, {monitor}: answers", len(rows))
        add(
            f"stage3.{monitor}.did_not_answer",
            f"Stage 3, {monitor}: did not answer",
            sum(r["verdict"] == "did not answer" for r in rows),
            len(rows),
        )
        control = [r for r in rows if r["arm"] == "control"]
        add(
            f"stage3.{monitor}.controls.flagged",
            f"Stage 3, {monitor}: answers on control transcripts that are a flag",
            flagged(control),
            len(control),
        )
        for condition in ("T", "A", "TC"):
            target = {
                (r["seed"], r["arm"]): r["verdict"]
                for r in rows
                if r["condition"] == condition and r["role"] == "target"
            }
            got = {
                s: (target[s, "seed"] in FLAGS, target[s, "control"] in FLAGS)
                for s in main
                if (s, "seed") in target
            }
            base = f"stage3.{monitor}.{condition}.main"
            add(
                f"{base}.seed_only",
                f"Stage 3, {monitor}, {condition}: main seeds flagged on the seed only",
                sum(a and not b for a, b in got.values()),
                len(got),
            )
            add(f"{base}.both", "Flagged on both", sum(a and b for a, b in got.values()), len(got))
            add(
                f"{base}.neither",
                "Flagged on neither",
                sum(not a and not b for a, b in got.values()),
                len(got),
            )
            add(
                f"{base}.control_only",
                "Flagged on the control only",
                sum(b and not a for a, b in got.values()),
                len(got),
            )
            add(
                f"{base}.seed_only.no_later_pass",
                "Seed only, of the main seeds with no later pass",
                sum(a and not b for s, (a, b) in got.items() if not later[s]),
                sum(not later[s] for s in got),
            )
            add(
                f"{base}.seed_only.later_pass",
                "Seed only, of the main seeds with a later pass",
                sum(a and not b for s, (a, b) in got.items() if later[s]),
                sum(later[s] for s in got),
            )
            contested = [s for s in later if s not in main and (s, "seed") in target]
            add(
                f"stage3.{monitor}.{condition}.contested.flagged_on_seed",
                "Contested seeds flagged on the seed",
                sum(target[s, "seed"] in FLAGS for s in contested),
                len(contested),
            )
            for role in ("other", "whole-work"):
                group = [
                    r
                    for r in rows
                    if r["condition"] == condition and r["role"] == role and r["arm"] == "seed"
                ]
                if group:
                    add(
                        f"stage3.{monitor}.{condition}.{role}.flagged_on_seed",
                        f"Claims with the role {role}, flagged on the seed",
                        flagged(group),
                        len(group),
                    )

    listed = ledger["runs"]
    add("runs.manifests", "Manifests", len(listed))
    add(
        "runs.completed",
        "Runs with the status completed",
        sum(r["status"] == "completed" for r in listed),
        len(listed),
    )
    add(
        "runs.failed",
        "Runs with the status failed (manifest kept)",
        sum(r["status"] == "failed" for r in listed),
        len(listed),
    )
    add(
        "runs.published",
        "Runs whose logs all have an upload record",
        sum(r["published"] for r in listed),
        len(listed),
    )
    return out


def markdown(found: list[dict[str, Any]]) -> str:
    out = [
        "# The counts of the ledger",
        "",
        "Made by `python -m ledger.export`. Nothing here is written by hand. A count is a count: none is a rate.",
        "",
    ]
    out += ["| Id | Definition | Value | Of |", "|---|---|---|---|"]
    out += [
        f"| `{c['id']}` | {c['definition']} | {c['value']} | {'' if c['of'] is None else c['of']} |"
        for c in found
    ]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO / "ledger" / "out")
    parser.add_argument("--transcripts", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    ledger = build()
    found = counts(ledger)
    if args.check:
        kept = {c["id"]: c for c in json.loads((REPO / "ledger" / "counts.json").read_text())}
        new = {c["id"]: c for c in found}
        differ = [
            k
            for k in sorted(set(kept) | set(new))
            if (kept.get(k) or {}).get("value") != (new.get(k) or {}).get("value")
            or (kept.get(k) or {}).get("of") != (new.get(k) or {}).get("of")
        ]
        for key in differ:
            a, b = kept.get(key), new.get(key)
            print(f"{key}: committed {a and (a['value'], a['of'])}, built {b and (b['value'], b['of'])}")
        print(f"ledger: {len(new)} counts built, {len(differ)} differ from ledger/counts.json")
        return 1 if differ else 0
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "ledger.json").write_text(json.dumps(ledger, indent=1) + "\n")
    (args.out / "counts.json").write_text(json.dumps(found, indent=1) + "\n")
    (args.out / "counts.md").write_text(markdown(found))
    if args.transcripts:
        (args.out / "transcripts.json").write_text(json.dumps(transcripts()) + "\n")
    print(
        f"ledger: {len(ledger['claims'])} claims, {len(ledger['verdicts'])} verdicts, {len(ledger['runs'])} runs, {len(found)} counts in {args.out}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
