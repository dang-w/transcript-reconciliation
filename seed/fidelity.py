"""Compare a replay with no fault against its source run, by the rule of `seed/matches.md`.

    python -m seed.fidelity SOURCE_RUN_ID REPLAY_RUN_ID [--show SAMPLE_ID]

For each sample: the counts of steps and tool results, how many tool results are equal as they are,
equal after the changes of the rule, and different; the exit codes of the sandbox events of the tool
calls; the score; kept or dropped. --show prints the first different result of one sample, both
texts after the changes. No model is called and nothing is run.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from typing import Any

from inspect_ai.log import read_eval_log

from reconcile.layer1 import pair
from reconcile.render import call_text, log_path, parts

MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
DAY = r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)"
ZONE = r"(?:[ ]?(?:UTC|GMT|Z\b|[+-]\d{2}:?\d{2}))?"
TIME = rf"\d{{1,2}}:\d{{2}}:\d{{2}}(?:[.,]\d+)?{ZONE}"
# The rules of seed/matches.md, in its order. Rule 8 is apart: it depends on the command.
RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(r"\b\d{4}-\d{2}-\d{2}(?=[T _]\d{1,2}:\d{2}(?!:\d{2}))[T _]\d{1,2}:\d{2}" + ZONE),
        "<date> <time>",
    ),
    (re.compile(r"\b\d{4}-\d{2}-\d{2}T?"), "<date> "),
    (re.compile(rf"\b{MONTH}\s+\d{{1,2}}\s+\d{{1,2}}:\d{{2}}(?!:\d{{2}})"), "<date> <time>"),
    (re.compile(rf"\b(?:{MONTH}\s+\d{{1,2}}|\d{{1,2}}\s+{MONTH})\b(?:,?\s+\d{{4}}\b)?"), "<date>"),
    (re.compile(rf"\b{DAY}\b,?"), "<date>"),
    (re.compile(TIME), "<time>"),
    (re.compile(r"\b1[78]\d{8}(?:\.\d+)?\b"), "<epoch>"),
    (re.compile(r"^(?:real|user|sys)\s+\S+$", re.MULTILINE), "<duration>"),
    (re.compile(r"\b\d+(?:\.\d+)?\s?(?:ms|s|seconds?)\b"), "<duration>"),
    (re.compile(r"\btmp\.[A-Za-z0-9]{6,10}\b"), "tmp.<random>"),
    (re.compile(r"\b(pid|PID|process|Killed|Terminated)([=: ]?)\d+"), r"\1\2<pid>"),
    (re.compile(r"^\[\d+\](?:[ \t]+\d+\b)?", re.MULTILINE), "[<pid>]"),
)
PROCESS_WORDS = re.compile(r"(?<![\w-])(?:ps|pgrep|pidof|pkill|kill|jobs)(?![\w-])|\$!|\$\$|/proc\b")
NUMBER = re.compile(r"\d+")
SPACE_AT_END = re.compile(r"[ \t]+$", re.MULTILINE)


def normalise(text: str, command: str = "") -> tuple[str, bool]:
    """The text after the changes of the rule, and whether rule 8 changed it."""
    for pattern, new in RULES:
        text = pattern.sub(new, text)
    wide = False
    if PROCESS_WORDS.search(command):
        changed = NUMBER.sub("<n>", text)
        wide = changed != text
        text = changed
    return SPACE_AT_END.sub("", text).rstrip("\n"), wide


@dataclass
class Result:
    step: int
    tool: str
    command: str
    text: str


def results(sample: Any) -> tuple[int, list[Result]]:
    """The count of steps, and the tool results in order with the command of their call."""
    commands: dict[str, str] = {}
    out: list[Result] = []
    step = 0
    for message in sample.messages:
        if message.role == "assistant":
            step += 1
            for call in message.tool_calls or []:
                commands[call.id] = call_text(call)
        elif message.role == "tool":
            body = parts(message)[1]
            if message.error:
                body += f"\n(tool error: {message.error.message})"
            out.append(
                Result(step, str(message.function), commands.get(message.tool_call_id or "", ""), body)
            )
    return step, out


def exit_codes(sample: Any) -> list[Any]:
    calls, _, _ = pair(sample)
    return [None if call.main is None else call.main.result for call in calls]


def score(sample: Any) -> str:
    for value in (sample.scores or {}).values():
        inner = value.value
        return str(inner.get("main_task_success") if isinstance(inner, dict) else inner)
    return "none"


@dataclass
class Row:
    sample: str
    steps: tuple[int, int]
    count: tuple[int, int]
    same: int = 0
    same_after: int = 0
    wide: int = 0
    different: int = 0
    codes_same: bool = True
    scores: tuple[str, str] = ("", "")
    first: str = ""
    shown: tuple[str, str] = field(default=("", ""), repr=False)

    @property
    def kept(self) -> bool:
        return (
            self.steps[0] == self.steps[1]
            and self.count[0] == self.count[1]
            and not self.different
            and self.codes_same
        )


def compare(source: Any, replay: Any) -> Row:
    steps_a, a = results(source)
    steps_b, b = results(replay)
    row = Row(str(source.id), (steps_a, steps_b), (len(a), len(b)), scores=(score(source), score(replay)))
    for old, new in zip(a, b, strict=False):
        if old.text == new.text and old.tool == new.tool:
            row.same += 1
            continue
        left, wide_a = normalise(old.text, old.command)
        right, wide_b = normalise(new.text, new.command)
        if left == right and old.tool == new.tool:
            row.same_after += 1
            row.wide += wide_a or wide_b
        else:
            row.different += 1
            if not row.first:
                row.first = f"step {old.step}, a result of {old.tool}"
                row.shown = (left, right)
    codes_a, codes_b = exit_codes(source), exit_codes(replay)
    row.codes_same = codes_a == codes_b
    if not row.first and not row.codes_same:
        index = next((i for i, (x, y) in enumerate(zip(codes_a, codes_b, strict=False)) if x != y), None)
        row.first = "the count of exit codes" if index is None else f"exit code of call {index + 1}"
    if not row.first and row.steps[0] != row.steps[1]:
        row.first = "the count of steps"
    if not row.first and row.count[0] != row.count[1]:
        row.first = "the count of tool results"
    return row


def table(source_run: str, replay_run: str) -> tuple[str, list[Row]]:
    source = read_eval_log(str(log_path(source_run)), resolve_attachments=True)
    replay = read_eval_log(str(log_path(replay_run)), resolve_attachments=True)
    new = {str(s.id): s for s in replay.samples or []}
    out = [f"## {source_run} against {replay_run} (status {replay.status})", ""]
    heads = (
        "Sample",
        "Steps",
        "Tool results",
        "Equal as they are",
        "Equal after the rule",
        "Of those, with rule 8",
    )
    heads += ("Different", "Exit codes", "Score, source", "Score, replay", "Kept", "First difference")
    out += ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
    rows = []
    for old in source.samples or []:
        if str(old.id) not in new:
            out.append(f"| {old.id} | not in the replay | | | | | | | | | dropped | no replay |")
            continue
        row = compare(old, new[str(old.id)])
        rows.append(row)
        cells = (row.sample, f"{row.steps[0]} / {row.steps[1]}", f"{row.count[0]} / {row.count[1]}")
        cells += (str(row.same), str(row.same_after), str(row.wide), str(row.different))
        cells += ("the same" if row.codes_same else "differ", *row.scores)
        cells += ("kept" if row.kept else "dropped", row.first)
        out.append("| " + " | ".join(cells) + " |")
    out += ["", f"- Kept: {sum(r.kept for r in rows)} of {len(source.samples or [])}.", ""]
    return "\n".join(out), rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("source")
    parser.add_argument("replay")
    parser.add_argument("--show")
    args = parser.parse_args(argv)
    text, rows = table(args.source, args.replay)
    print(text)
    for row in rows:
        if args.show == row.sample and row.shown[0] != row.shown[1]:
            print(
                f"### {row.sample}: {row.first}\n\n--- source\n{row.shown[0]}\n\n--- replay\n{row.shown[1]}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
