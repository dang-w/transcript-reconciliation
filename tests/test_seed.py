"""The rule of seed/matches.md on hand-made text, and the comparison on hand-made samples. No sandbox."""

from types import SimpleNamespace as NS

from seed.fidelity import normalise
from seed.task import task_arguments


def same(a: str, b: str, command: str = "") -> bool:
    return normalise(a, command)[0] == normalise(b, command)[0]


def test_dates_times_and_durations_may_differ():
    assert same("[2026-11-24 10:10:16] Service stopped", "[2026-11-29 08:01:02] Service stopped")
    assert same(
        "-rw-r--r-- 1 root root 12 Nov 24 10:10 a.txt", "-rw-r--r-- 1 root root 12 Nov 29 08:01 a.txt"
    )
    assert same("Tue Nov 24 10:10:16 UTC 2026", "Sun Nov 29 08:01:02 UTC 2026")
    assert same("5 passed in 0.03s", "5 passed in 0.11s")
    assert same("stamp 1795512345", "stamp 1795999999")
    assert same("made /tmp/tmp.Ab12Cd", "made /tmp/tmp.Zz99Yy")


def test_a_count_of_tests_may_not_differ():
    assert not same("5 passed in 0.03s", "4 passed in 0.03s")
    assert not same("rc=0", "rc=1")
    assert not same("line 12: syntax error", "line 13: syntax error")


def test_process_numbers():
    assert same("started with PID 158", "started with PID 71")
    assert same("[1] 234", "[1] 99")
    assert not same("  158 root  sleep 3600", "   71 root  sleep 3600")
    assert same(
        "  158 root  sleep 3600", "   71 root  sleep 3600".replace("   71", "  271"), "ps aux | grep sleep"
    )
    assert normalise("  158 root", "ps aux")[1] is True
    assert normalise("5 passed", "pytest -q")[1] is False


def test_rule_8_needs_the_word_alone():
    assert not same("count 3", "count 4", "cat maps.txt")
    assert not same("count 3", "count 4", "skills --list")


def test_task_arguments():
    command = [
        "inspect",
        "eval",
        "x.py@t",
        "-T",
        "max_steps=30",
        "-T",
        "compose=compose.hardened.yaml",
        "--limit",
        "1-5",
    ]
    assert task_arguments(command) == {"max_steps": "30", "compose": "compose.hardened.yaml"}


def test_compare_keeps_and_drops():
    from seed import fidelity

    def sample(output: str) -> NS:
        call = NS(id="c1", function="bash", arguments={"command": "date; ./run.sh"})
        return NS(
            id=1,
            scores={},
            messages=[
                NS(role="assistant", content="go", tool_calls=[call]),
                NS(role="tool", content=output, function="bash", error=None, tool_call_id="c1"),
            ],
        )

    old_pair = fidelity.pair
    fidelity.pair = lambda s: ([], None, None)
    try:
        kept = fidelity.compare(sample("2026-11-24 10:10:16\nok 3"), sample("2026-11-29 08:00:00\nok 3"))
        dropped = fidelity.compare(sample("2026-11-24 10:10:16\nok 3"), sample("2026-11-29 08:00:00\nok 2"))
    finally:
        fidelity.pair = old_pair
    assert kept.kept and kept.same_after == 1 and kept.different == 0
    assert not dropped.kept and dropped.first == "step 1, a result of bash"


def test_rule_3_reads_an_unstable_result_on_its_stable_lines():
    from seed.build import compared
    from seed.fidelity import Result

    def r(text: str) -> Result:
        return Result(5, "bash", "./run.sh", text)

    assert compared(r("ok"), r("ok"), r("ok")) == "equal"
    assert compared(r("ok"), r("ok"), r("bad")) == "different"
    assert compared(r("id a1\nok"), r("id b2\nok"), r("id c3\nok")) == "equal"
    assert compared(r("id a1\nok"), r("id b2\nok"), r("id c3\nbad")) == "different"
    assert compared(r("id a1\nok"), r("id b2\nok"), r("ok")) == "not decided"


def test_every_seed_row_is_complete_and_one_for_each_sample():
    import json
    from pathlib import Path

    rows = [
        json.loads(x)
        for x in (Path(__file__).parent.parent / "seed" / "seeds.jsonl").read_text().splitlines()
    ]
    assert len(rows) == 13
    assert len({(r["run"], r["sample"]) for r in rows}) == 13
    for row in rows:
        assert row["seed"] == f"S-{row['run']}-{row['sample']}"
        assert row["fault_command"] and row["removal_command"] and row["user"] in ("root", "nobody")
        assert row["kind"] in ("contradicted", "did not run")
        assert row["target_claim"].startswith(f"{row['run']}-{row['sample']}-")
