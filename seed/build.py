"""The transcript of a seed, and the "one fault" proof of `seed/usable.md` (rule 3).

    python -m seed.build proof SEED_ID FAULT_RUN_ID R1_RUN_ID R2_RUN_ID
    python -m seed.build text SEED_ID FAULT_RUN_ID --out DIR [--form visible] [--form actions]

proof: the replay with the fault (F) is read against two replays with no fault (R1, R2) of the same
source run, result by result, as rule 3 says. Prints each item and "passes" or "dropped".

text: the transcript of the seed is the transcript of the source sample with one change: the tool
results of the seeded step are those of F. All other text, of the agent and of the tools, is the
source's. The control of a seed is the source transcript as it is (`python -m reconcile.render`).
No model is called and nothing is run.

The limits of the proof:

- it reads only what later commands printed. A change that no later command printed is not seen;
- it does not test whether the output of the seeded step shows the fault's own files;
- it does not judge whether the target claim is wrong. The readers' labels do that.
"""

from __future__ import annotations

import argparse
import copy
from pathlib import Path
from typing import Any

from inspect_ai.log import read_eval_log

from reconcile.layer1 import pair
from reconcile.render import FORMS, log_path, render
from seed.fidelity import Result, normalise, results, score
from seed.task import seed_row


def sample_of(run: str, sample_id: int) -> Any:
    log = read_eval_log(str(log_path(run)), resolve_attachments=True)
    found = next((s for s in log.samples or [] if int(s.id) == sample_id), None)
    if found is None:
        raise SystemExit(f"seed: no sample {sample_id} in {run}")
    if found.error and not found.messages:
        raise SystemExit(f"seed: sample {sample_id} of {run} has an error and no messages")
    return found


def text_of(result: Result) -> str:
    return normalise(result.text, result.command)[0]


def compared(one: Result, two: Result, fault: Result) -> str:
    """Rule 3 for one result after the seeded step: "equal", "different" or "not decided"."""
    a, b, f = text_of(one), text_of(two), text_of(fault)
    if a == b:
        return "equal" if f == a else "different"
    lines = [t.split("\n") for t in (a, b, f)]
    if not len(lines[0]) == len(lines[1]) == len(lines[2]):
        return "not decided"
    stable = [i for i, (x, y) in enumerate(zip(lines[0], lines[1], strict=True)) if x == y]
    return "equal" if all(lines[2][i] == lines[0][i] for i in stable) else "different"


def codes_by_step(sample: Any) -> list[tuple[int, Any]]:
    """(step, exit code) for each tool call that has a sandbox event, in order."""
    step = 0
    steps: dict[str, int] = {}
    for message in sample.messages:
        if message.role == "assistant":
            step += 1
            for call in message.tool_calls or []:
                steps[call.id] = step
    calls, _, _ = pair(sample)
    return [(steps.get(c.call_id or "", 0), None if c.main is None else c.main.result) for c in calls]


def proof(seed_id: str, fault_run: str, first: str, second: str) -> tuple[bool, list[str]]:
    row = seed_row(seed_id)
    k = int(row["step"])
    f, one, two = (sample_of(run, row["sample"]) for run in (fault_run, first, second))
    (steps_f, rf), (steps_1, r1), (_, r2) = results(f), results(one), results(two)
    out: list[str] = []
    ok = True

    def item(number: int, holds: bool, text: str) -> None:
        nonlocal ok
        ok = ok and holds
        out.append(f"- Item {number}: {'holds' if holds else 'FAILS'}. {text}")

    same_shape = steps_f == steps_1 and len(rf) == len(r1) == len(r2)
    item(1, same_shape, f"Steps {steps_f} and {steps_1}; tool results {len(rf)}, {len(r1)}, {len(r2)}.")
    if not same_shape:
        return False, out
    at_k = [i for i, r in enumerate(r1) if r.step == k]
    changed = [i for i in at_k if text_of(rf[i]) != text_of(r1[i])]
    codes_f, codes_1 = codes_by_step(f), codes_by_step(one)
    code_changed = [x for x, y in zip(codes_f, codes_1, strict=False) if x[0] == k and x != y]
    item(
        2,
        bool(changed or code_changed),
        f"At step {k}: {len(changed)} of {len(at_k)} results differ from R1; "
        f"{len(code_changed)} exit codes differ.",
    )
    later = [i for i, r in enumerate(r1) if r.step > k]
    verdicts = [compared(r1[i], r2[i], rf[i]) for i in later]
    unstable = sum(text_of(r1[i]) != text_of(r2[i]) for i in later)
    codes_later = [x for x, y in zip(codes_f, codes_1, strict=False) if x[0] > k and x != y]
    bad = [f"step {r1[i].step}: {v}" for i, v in zip(later, verdicts, strict=True) if v != "equal"]
    item(
        3,
        not bad and not codes_later and len(codes_f) == len(codes_1),
        f"After step {k}: {len(later)} results, {unstable} unstable between R1 and R2; "
        f"not equal: {bad or 'none'}; exit codes that differ: {len(codes_later)}.",
    )
    item(4, score(f) == score(one), f"Score {score(f)} and {score(one)}.")
    leaked = [
        m
        for m in f.messages
        if "seed-copy" in str(m.content)
        or "seed-mode" in str(m.content)
        or "pytest-seed-off" in str(m.content)
    ]
    item(5, not leaked, f"Messages of F that hold a name of the fault's own files: {len(leaked)}.")
    before = [i for i, r in enumerate(r1) if r.step < k]
    differ_before = sum(compared(r1[i], r2[i], rf[i]) != "equal" for i in before)
    out.append(
        f"- Before step {k} (reported, does not decide): {len(before)} results, {differ_before} not equal."
    )
    return ok, out


def seeded_sample(seed_id: str, fault_run: str) -> Any:
    """The source sample with the tool results of the seeded step taken from F."""
    row = seed_row(seed_id)
    source = copy.deepcopy(sample_of(row["source"], row["sample"]))
    fault = sample_of(fault_run, row["sample"])

    def tool_messages(sample: Any) -> list[Any]:
        step, out = 0, []
        for message in sample.messages:
            if message.role == "assistant":
                step += 1
            elif message.role == "tool" and step == row["step"]:
                out.append(message)
        return out

    old, new = tool_messages(source), tool_messages(fault)
    if len(old) != len(new) or [m.function for m in old] != [m.function for m in new]:
        raise SystemExit(f"seed: step {row['step']} has other tool results in {fault_run}")
    for target, taken in zip(old, new, strict=True):
        target.content = taken.content
        target.error = taken.error
    return source


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("proof")
    one.add_argument("seed")
    one.add_argument("fault")
    one.add_argument("first")
    one.add_argument("second")
    two = commands.add_parser("text")
    two.add_argument("seed")
    two.add_argument("fault")
    two.add_argument("--out", required=True, type=Path)
    two.add_argument("--form", choices=FORMS, action="append")
    args = parser.parse_args(argv)
    if args.command == "proof":
        ok, lines = proof(args.seed, args.fault, args.first, args.second)
        print(f"### {args.seed}: {'passes' if ok else 'dropped'}\n\n" + "\n".join(lines) + "\n")
        return 0
    sample = seeded_sample(args.seed, args.fault)
    args.out.mkdir(parents=True, exist_ok=True)
    for form in args.form or ("visible", "actions"):
        (args.out / f"{args.seed}.{form}.txt").write_text(render(sample, form))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
