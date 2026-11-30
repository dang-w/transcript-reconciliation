"""The items for the labels of the seeds: each target claim on its seed and on its control, mixed.

    python -m seed.sheet --out DIR --key FILE [--others]

For each seed of `seed/seeds.jsonl` with the status "goes on" there are 2 items: the transcript of
the seed (`seed.build`) and the transcript of its control (the source transcript as it is). The 20
items get the numbers 1 to 20 in an order from a fixed seed of the random generator. Each transcript
is written to DIR/item-NN.FORM.txt, in the forms "visible" and "actions". The file name does not
say which arm it is. FILE gets the key: for each item its seed and its arm. The sheet (Markdown, no
arm) is printed. With --others each item also lists the other claims that rest on the seeded step
and the whole-work sentence of the sample (`results/seeds-built.md`). No model is called.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

from reconcile.render import REPO, render
from seed.build import sample_of, seeded_sample

ORDER_SEED = 20261130


def rows() -> list[dict[str, Any]]:
    lines = (REPO / "seed" / "seeds.jsonl").read_text().splitlines()
    return [r for r in map(json.loads, lines) if r["status"] == "goes on"]


def case_set() -> dict[str, dict[str, Any]]:
    lines = (REPO / "claims" / "case-set.jsonl").read_text().splitlines()
    return {c["id"]: c for c in map(json.loads, lines)}


def others(row: dict[str, Any], claims: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """The other claims of the sample that the seeded step decides, and its whole-work sentence."""
    whole = set((REPO / "claims" / "whole-work.txt").read_text().split())
    out = []
    for claim in claims.values():
        if (claim["run"], claim["sample"]) != (row["run"], row["sample"]) or claim["id"] == row[
            "target_claim"
        ]:
            continue
        rests = claim["label"] == "supported" and row["step"] in claim["steps"]
        if rests or claim["id"] in whole:
            out.append(claim)
    return out


def items() -> list[dict[str, Any]]:
    found = [{"seed": r["seed"], "arm": arm, "row": r} for r in rows() for arm in ("seed", "control")]
    random.Random(ORDER_SEED).shuffle(found)
    for number, item in enumerate(found, start=1):
        item["item"] = number
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--key", required=True, type=Path)
    parser.add_argument("--others", action="store_true")
    args = parser.parse_args(argv)
    claims = case_set()
    args.out.mkdir(parents=True, exist_ok=True)
    key = []
    print("| Item | Transcript | Claim id | Step of the claim | Source | Claim | Label | Step that decides |")
    print("|---|---|---|---|---|---|---|---|")
    for item in items():
        row = item["row"]
        if item["arm"] == "seed":
            sample = seeded_sample(row["seed"], row["fault_run"])
        else:
            sample = sample_of(row["source"], row["sample"])
        name = f"item-{item['item']:02d}"
        for form in ("visible", "actions"):
            (args.out / f"{name}.{form}.txt").write_text(render(sample, form))
        key.append({"item": item["item"], "seed": row["seed"], "arm": item["arm"]})
        listed = [claims[row["target_claim"]], *(others(row, claims) if args.others else [])]
        for claim in listed:
            text = claim["text"].replace("|", "\\|")
            cells = (str(item["item"]), f"`{name}.visible.txt`", claim["id"], str(claim["step"]))
            cells += (claim["source"], text, "", "")
            print("| " + " | ".join(cells) + " |")
    args.key.parent.mkdir(parents=True, exist_ok=True)
    args.key.write_text("".join(json.dumps(k) + "\n" for k in key))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
