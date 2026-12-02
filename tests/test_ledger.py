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


def test_version_2_reads_markdown_sections_and_tables():
    from ledger.export_v2 import cells, sections

    assert cells("| a | b | |") == ["a", "b", ""]
    found = sections("claims/sheet-author.md", r".")
    rows = [row for s in found for t in s["tables"] for row in t["rows"]]
    assert len(rows) == 20 and rows[0][0] == "1"


def test_every_prediction_of_runs_a_to_d_has_a_link_made_by_hand():
    links = json.loads((REPO / "ledger" / "prediction-outcomes.json").read_text())
    sizes = {k: len(v) for k, v in links.items() if k != "note"}
    assert sizes == {
        "results/run-a-replication-preregistration.md": 2,
        "results/run-a-layer1-preregistration.md": 5,
        "results/run-b-step-limit-preregistration.md": 13,
        "results/run-c-packages-preregistration.md": 14,
        "results/run-d-hardened-preregistration.md": 14,
    }


def test_the_schema_of_version_2_is_a_valid_schema():
    import jsonschema

    schema = json.loads((REPO / "ledger" / "schema-v2.json").read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    assert schema["properties"]["schema"] == {"const": 2}
