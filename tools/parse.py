#!/usr/bin/env python3
"""Turn consecutive official versions into exact UTF-8 edits per provision.

The token-aligned splice design is adapted from chiLEAN under Apache-2.0.
"""

from __future__ import annotations

import argparse
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher

from sources import DATA, ROOT, digest, dump, load

# LEGI consolidation dates. Shared dates are attributed using the operative
# clauses of the corresponding Conseil revision pages in data/revisions.json.
DATE_LAWS = {
    "1960-06-08": "60-525", "1962-11-09": "62-1292", "1963-12-31": "63-1327",
    "1974-10-30": "74-904", "1976-06-19": "76-527", "1992-06-26": "92-554",
    "1993-07-28": "93-952", "1993-11-26": "93-1256", "1995-08-05": "95-880",
    "1996-02-23": "96-138", "1998-07-21": "98-610", "1999-01-26": "99-49",
    "1999-07-09": {"a53_2": "99-568", "a3": "99-569", "a4": "99-569"},
    "2000-10-03": "2000-964", "2003-03-26": "2003-267", "2003-03-29": "2003-276",
    "2005-03-02": {"a60": "2005-204", "a88_1": "2005-204", "a88_5": "2005-204",
                   "preamble": "2005-205", "a34": "2005-205"},
    "2007-02-24": {"a77": "2007-237", "title_IX": "2007-238", "a67": "2007-238",
                   "a68": "2007-238", "a66_1": "2007-239"},
    "2008-02-06": "2008-103", "2008-07-25": "2008-724", "2009-03-01": "2008-724",
    "2009-12-01": {"title_XV": "2008-103", "a88_1": "2008-103", "a88_2": "2008-103",
                   "a88_4": "2008-724", "a88_5": "2008-724",
                   "a88_6": "2008-103+2008-724", "a88_7": "2008-103"},
    "2024-03-10": "2024-200",
}

TOKENS = re.compile(r"\w+|\s+|[^\w\s]", re.UNICODE)
TYPOGRAPHIC = str.maketrans({"‘": "'", "’": "'", "«": '"', "»": '"', "“": '"', "”": '"',
                            "œ": "oe", "Œ": "OE", "‑": "-", "‐": "-"})
CAPITAL_ACCENTS = str.maketrans("ÀÂÄÇÉÈÊËÎÏÔÖÙÛÜ", "AAACEEEEIIOOUUU")


def typography_key(identifier: str, text: str) -> str:
    """Compare common presentation variants while keeping words and punctuation."""
    text = unicodedata.normalize("NFC", text).translate(TYPOGRAPHIC)
    if identifier.startswith("title_"):
        text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
        text = re.sub(r"\s*(?::| - )\s*", ":", text).removesuffix(".")
    else:
        text = text.translate(CAPITAL_ACCENTS)
    text = re.sub(r"(?m)^[ \t]*[-–—][ \t]*", "- ", text.lower())
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r' *([":;,!?]) *', r"\1", text)
    if identifier == "a2":
        return text.replace('est"la marseillaise"', 'est"marseillaise"')
    return text


def legi_body(identifier: str, text: str) -> str:
    if identifier == "a16":
        # DILA's BLOC_TEXTUEL contains the pointer to its separate NOTA.
        return text.replace("sont menacés (1)", "sont menacés")
    return text


def same_typography(identifier: str, old: str, new: str) -> bool:
    normalization = {
        "a2": [('est la "', 'est "')],
        "a33": [("compte-rendu", "compte rendu")],
        "a51": [("49.A", "49. A")],
        "a72_3": [("Saint-Barthélemy", "Saint Barthélemy")],
        "a88_6": [("subsidiarité.L'avis", "subsidiarité. L'avis")],
    }
    for before, after in normalization.get(identifier, []):
        old, new = old.replace(before, after), new.replace(before, after)
    return typography_key(identifier, old) == typography_key(identifier, new)


def splices(old: str, new: str) -> list[dict]:
    """Diff Unicode tokens, trimming equal ends and measuring offsets in UTF-8."""
    left, right = TOKENS.findall(old), TOKENS.findall(new)
    hunks = []
    for tag, i, j, k, end in SequenceMatcher(None, left, right, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if hunks and len("".join(left[hunks[-1][1]:i]).encode("utf-8")) <= 16:
            prev_i, _, prev_k, _ = hunks[-1]
            hunks[-1] = (prev_i, j, prev_k, end)
        else:
            hunks.append((i, j, k, end))

    edits = []
    for i, j, k, end in hunks:
        before, after = "".join(left[i:j]), "".join(right[k:end])
        prefix = 0
        limit = min(len(before), len(after))
        while prefix < limit and before[prefix] == after[prefix]:
            prefix += 1
        suffix = 0
        while suffix < limit - prefix and before[-suffix - 1] == after[-suffix - 1]:
            suffix += 1
        edits.append({"op": "splice", "pos": len(("".join(right[:k]) + after[:prefix]).encode("utf-8")),
                      "old": before[prefix:len(before) - suffix],
                      "new": after[prefix:len(after) - suffix]})
    return edits


def transition(old: str | None, new: str | None) -> list[dict]:
    if old == new:
        return []
    if old is None:
        return [{"op": "create", "new": new}]
    if new is None:
        return [{"op": "omit", "old": old}]
    return splices(old, new)


def apply(text: str | None, edits: list[dict]) -> str | None:
    result = text.encode("utf-8") if text is not None else None
    for edit in edits:
        match edit["op"]:
            case "create" if result is None:
                result = edit["new"].encode("utf-8")
            case "omit" if result == edit["old"].encode("utf-8"):
                result = None
            case "splice" if result is not None:
                pos, old, new = edit["pos"], edit["old"].encode("utf-8"), edit["new"].encode("utf-8")
                if not 0 <= pos <= pos + len(old) <= len(result) or result[pos:pos + len(old)] != old:
                    raise ValueError(f"Incorrect splice at UTF-8 byte {pos}: {edit}")
                result = result[:pos] + new + result[pos + len(old):]
            case _:
                raise ValueError(f"Invalid operation for its input: {edit}")
    return result.decode("utf-8") if result is not None else None


def read_corpus() -> tuple[list[dict], list[dict], list[dict]]:
    manifest = load(DATA / "MANIFEST.json")
    for entry in manifest["versions"] + manifest["extracts"]:
        if digest(ROOT / entry["file"]) != {key: entry[key] for key in ("bytes", "sha256")}:
            raise ValueError(f"Manifest mismatch for {entry['file']}")
    versions = [load(ROOT / entry["file"]) for entry in manifest["versions"]]
    current = load(DATA / "current.json")["provisions"]
    revisions = load(DATA / "revisions.json")
    return versions, current, revisions


def corrected_legi_texts(versions: list[dict]) -> dict[str, str]:
    """Apply the readings verified on the Journal officiel scan to named XML records."""
    records = {row["source_id"]: row for version in versions for row in version["provisions"]}
    corrected = {}
    for reading in load(DATA / "original-jorf.json")["readings"]:
        for edit in reading.get("edits", []):
            for source_id in edit["sources"]:
                record = records[source_id]
                text = corrected.get(source_id, record["text"])
                if record["id"] != reading["id"] or text.count(edit["old"]) != 1:
                    raise ValueError(f"Original facsimile correction does not match {source_id}: {edit}")
                corrected[source_id] = text.replace(edit["old"], edit["new"], 1)
    return corrected


def histories() -> dict:
    versions, current, revisions = read_corpus()
    dates = [version["date"] for version in versions]
    if dates != sorted(set(dates)) or set(dates[1:]) != set(DATE_LAWS):
        raise ValueError("Review the consolidation dates and their revision law attribution")
    leaf_sets = [{row["id"]: row for row in version["provisions"]} for version in versions]
    if list(leaf_sets[-1]) != [row["id"] for row in current]:
        raise ValueError("Current Conseil and DILA provision orders differ")
    live = {row["id"]: row["text"] for row in current}
    identifiers = list(dict.fromkeys(row["id"] for version in versions for row in version["provisions"]))
    provisions = {}
    typography = []
    edition_differences = []
    corrected = corrected_legi_texts(versions)
    for identifier in identifiers:
        raw = [legi_body(identifier, corrected.get(row["source_id"], row["text"])) if row else None
               for row in (rows.get(identifier) for rows in leaf_sets)]
        normalized = raw.copy()
        today = live.get(identifier)
        if raw[-1] is not None and today is not None and same_typography(identifier, raw[-1], today):
            normalized[-1] = today

        for i in range(len(dates) - 2, -1, -1):
            old, new = raw[i:i + 2]
            if old is not None and new is not None and same_typography(identifier, old, new):
                normalized[i] = normalized[i + 1]
                if old != new:
                    typography.append({"id": identifier, "date": dates[i + 1], "old": old, "new": new})

        edits = []
        checkpoints = []
        for i, date in enumerate(dates[1:], 1):
            previous, following = normalized[i - 1:i + 1]
            batch = transition(previous, following)
            if not batch:
                continue
            if apply(previous, batch) != following:
                raise ValueError(f"History replay mismatch for {identifier} at {date}")
            law = DATE_LAWS[date]
            if isinstance(law, dict):
                law = law[identifier]
            edits.extend({"date": date, "sources": law.split("+"), **edit} for edit in batch)
            checkpoints.append({"date": date, "text": following})

        edition = transition(normalized[-1], today)
        if apply(normalized[-1], edition) != today:
            raise ValueError(f"Edition alignment mismatch for {identifier}")
        if edition:
            edition_differences.append({"id": identifier, "legi": normalized[-1],
                                        "conseil": today, "edits": edition})
        provisions[identifier] = {
            "original": normalized[0], "edits": edits, "checkpoints": checkpoints,
            "latest": normalized[-1],
        }

    laws = Counter(source for proof in provisions.values() for edit in proof["edits"] for source in edit["sources"])
    if set(laws) != {row["number"] for row in revisions}:
        raise ValueError("The replay does not account for all Conseil revision laws")
    return {
        "summary": {
            "versions": len(versions), "laws": len(laws), "provisions": len(provisions),
            "current_provisions": len(current), "edits": sum(len(row["edits"]) for row in provisions.values()),
            "typography_transitions": len(typography), "edition_variants": len(edition_differences),
            "edition_edits": sum(len(row["edits"]) for row in edition_differences),
        },
        "versions": {date: list(rows) for date, rows in zip(dates, leaf_sets, strict=True)},
        "provisions": provisions,
        "typography": typography,
        "edition_differences": edition_differences,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed history")
    args = parser.parse_args()
    history = histories()
    path = DATA / "history.json"
    if args.check:
        if load(path) != history:
            raise SystemExit("data/history.json differs from the verified corpus")
    else:
        dump(path, history)
    print(history["summary"])


if __name__ == "__main__":
    main()
