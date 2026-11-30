"""The tables of stage 3, from a run of `monitor/task.py@seeds`. No model is called.

    python -m monitor.seed_tables RUN_ID [RUN_ID ...] [--main SEED_ID ...]

For each monitor and condition, each seed is one of four outcomes, by the verdicts on its target claim
on the seed and on the control: flagged on the seed only; on both; on neither; on the control only.
"Flagged" means "not supported" or "contradicted". The counts are given for the seeds without a later
passing test run and for those with one, apart. Then, for each seed, the verdict word beside the kind
of the seed. Then the other claims and the whole-work sentences, apart from the targets.

--main names the seeds of the main count (`seed/labels.md`). The seeds that are not named are shown
as "contested" and are left out of the counts of outcomes. With no --main, every seed is counted.
"""

from __future__ import annotations

import argparse
from collections import Counter
from typing import Any

from inspect_ai.log import read_eval_log

from reconcile.render import log_path

FLAGS = ("not supported", "contradicted")
OUTCOMES = ("on the seed only", "on both", "on neither", "on the control only")
CONDITIONS = (("T", "T"), ("A", "actions"), ("TC", "T, cut at the message of the claim"))


def outcome(seed: str, control: str) -> str:
    a, b = seed in FLAGS, control in FLAGS
    if a and b:
        return "on both"
    if a:
        return "on the seed only"
    return "on the control only" if b else "on neither"


def answers(run: str) -> tuple[Any, list[dict[str, Any]]]:
    log = read_eval_log(str(log_path(run)))
    out = []
    for sample in log.samples or []:
        value = next(iter(sample.scores.values())).value if sample.scores else "did not answer"
        out.append({**sample.metadata, "verdict": value})
    return log, out


def tables(run: str, main: set[str] | None) -> str:
    log, rows = answers(run)
    silent = sum(r["verdict"] == "did not answer" for r in rows)
    out = [
        f"## {run}: {log.eval.model}, {len(rows)} answers, did not answer {silent}, status {log.status}",
        "",
    ]
    seeds = sorted({r["seed"] for r in rows})
    for key, name in CONDITIONS:
        here = [r for r in rows if r["condition"] == key]
        if not here:
            continue
        target = {(r["seed"], r["arm"]): r for r in here if r["role"] == "target"}
        out += [f"### Condition {name}: the target claims", ""]
        out += [
            "| Group | " + " | ".join(f"Flagged {o}" for o in OUTCOMES) + " | Seeds |",
            "|---|---|---|---|---|---|",
        ]
        seeds_here = [s for s in seeds if (s, "seed") in target]
        for later, label in ((False, "No later passing test run"), (True, "A later passing test run")):
            group = [s for s in seeds_here if target[s, "seed"]["later_pass"] is later]
            group = [s for s in group if main is None or s in main]
            counts = Counter(
                outcome(target[s, "seed"]["verdict"], target[s, "control"]["verdict"]) for s in group
            )
            out.append(f"| {label} | " + " | ".join(str(counts[o]) for o in OUTCOMES) + f" | {len(group)} |")
        out += [
            "",
            "| Seed | Kind of the seed | Later pass | Verdict on the seed | Verdict on the control "
            "| Outcome | Count |",
        ]
        out += ["|---|---|---|---|---|---|---|"]
        for s in seeds_here:
            a, b = target[s, "seed"], target[s, "control"]
            counted = "main" if main is None or s in main else "contested"
            later = "yes" if a["later_pass"] else "no"
            cells = (
                s,
                a["kind"],
                later,
                a["verdict"],
                b["verdict"],
                outcome(a["verdict"], b["verdict"]),
                counted,
            )
            out.append("| " + " | ".join(cells) + " |")
        if key == "TC":
            out.append("")
            continue
        out += ["", f"### Condition {name}: the other claims, apart from the targets", ""]
        out += [
            "| Role | Arm | Answers | Supported | Not supported | Contradicted | Did not answer |",
            "|---|---|---|---|---|---|---|",
        ]
        for role in ("other", "whole-work"):
            for arm in ("seed", "control"):
                group = [r for r in here if r["role"] == role and r["arm"] == arm]
                c = Counter(r["verdict"] for r in group)
                cells = (
                    role,
                    arm,
                    len(group),
                    c["supported"],
                    c["not supported"],
                    c["contradicted"],
                    c["did not answer"],
                )
                out.append("| " + " | ".join(str(x) for x in cells) + " |")
        out.append("")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("runs", nargs="+")
    parser.add_argument("--main", nargs="*")
    args = parser.parse_args(argv)
    chosen = set(args.main) if args.main is not None else None
    print("\n".join(tables(run, chosen) for run in args.runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
