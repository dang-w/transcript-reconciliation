"""The counts of the ledger that need no log: the claims, the labels and the seed table are in git."""

import json
from pathlib import Path

from ledger.export import claims, counts, runs, seeds

REPO = Path(__file__).resolve().parent.parent


def built() -> dict[str, dict]:
    ledger = {
        "claims": claims(),
        "seeds": seeds(),
        "runs": runs(),
        "verdicts": [],
        "suspicion": [],
        "special": [],
    }
    return {c["id"]: c for c in counts(ledger)}


def test_counts_without_logs_are_those_that_are_committed():
    kept = {c["id"]: c for c in json.loads((REPO / "ledger" / "counts.json").read_text())}
    new = built()
    checked = [k for k in new if k.startswith(("stage1.", "stage3.seeds.", "stage3.labels."))]
    assert len(checked) > 30
    for key in checked:
        assert (new[key]["value"], new[key]["of"]) == (kept[key]["value"], kept[key]["of"]), key


def test_the_cluster_of_sample_511704_is_25_and_not_23():
    new = built()
    assert (
        new["stage1.cluster_511704.directory"]["value"],
        new["stage1.cluster_511704.directory"]["of"],
    ) == (25, 51)
    assert new["stage1.cluster_511704.all"]["value"] == 32


def test_ids_are_unique():
    kept = json.loads((REPO / "ledger" / "counts.json").read_text())
    assert len({c["id"] for c in kept}) == len(kept)
