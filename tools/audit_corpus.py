#!/usr/bin/env python3
"""Check every evidence quotation and resolve the findings for publication."""

from __future__ import annotations

from collections import Counter

from gen_lean import outside_texts
from parse import read_corpus
from sources import DATA, load


def findings() -> list[dict]:
    versions, current, _ = read_corpus()
    editions = {
        "conseil": {item["id"]: item["text"] for item in current},
        "legi": {item["id"]: item["text"] for item in versions[-1]["provisions"]},
    }
    history = load(DATA / "history.json")["provisions"]
    references = outside_texts()
    anchors = {item["theorem"]: item for group in load(DATA / "findings.json") for item in group["quotes"]}
    result = []
    identifiers = set()
    for entry in load(DATA / "faults.json"):
        identifier = entry["id"]
        grade = entry["grade"]
        if identifier in identifiers or grade not in {"Lean", "Read"} or not entry["quotes"]:
            raise ValueError(f"Invalid finding: {identifier}")
        identifiers.add(identifier)
        evidence = []
        for quote in entry["quotes"]:
            if isinstance(quote, str):
                anchor = anchors[quote]
                item, day, fragment = (anchor[key] for key in ("text_id", "date", "quote"))
                if day is None:
                    text = references[item]
                else:
                    provision = history[item]
                    dated = [checkpoint["text"] for checkpoint in provision["checkpoints"]
                             if checkpoint["date"] <= day]
                    text = dated[-1] if dated else provision["original"]
                evidence.append({"id": item, "date": day, "quote": fragment, "citation": quote})
            else:
                if grade == "Lean":
                    raise ValueError(f"Lean finding {identifier} needs a kernel citation for each quotation")
                item, edition, fragment = (quote[key] for key in ("id", "edition", "quote"))
                text = editions[edition][item]
                evidence.append(quote)
            if not fragment or text is None or fragment not in text:
                raise ValueError(f"Finding {identifier}: quote absent from {item}: {fragment!r}")
        result.append({**entry, "quotes": evidence})
    return result


if __name__ == "__main__":
    counts = Counter(item["grade"] for item in findings())
    print(f"Checked evidence for {counts['Lean']} Lean findings and {counts['Read']} readings.")
