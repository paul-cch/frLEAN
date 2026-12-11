#!/usr/bin/env python3
"""Download the official sources, reconstruct dated LEGI versions and hash the extracts."""

from __future__ import annotations

import argparse
import concurrent.futures
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

from sources import (BLOC, CACHE, CONSEIL, DATA, LEGI_ID, LEGI_MEMBER, LEGI_START, ORIGINAL, ROOT,
                     Legi, conseil_blocks, conseil_current, digest, dump, load, senate_original, xml_text)

ARCHIVE = "https://echanges.dila.gouv.fr/OPENDATA/LEGI/Freemium_legi_global_20261108-140000.tar.gz"
ARCHIVE_DATE = "2026-11-08"
CURRENT = BLOC + "texte-integral-de-la-constitution-du-4-octobre-1958-en-vigueur"
CATALOGUE = "/rubrique-principale/les-revisions-constitutionnelles"
REFERENCES = {
    "ddhc": BLOC + "declaration-des-droits-de-l-homme-et-du-citoyen-de-1789",
    "preambule1946": BLOC + "preambule-de-la-constitution-du-27-octobre-1946",
    "charte": BLOC + "charte-de-l-environnement-de-2004",
}
SENATE_ORIGINAL = "https://www.senat.fr/evenement/revision/texte_originel.html"


def download(url: str, dest: Path, refresh: bool = False) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if refresh or not dest.exists():
        temp = dest.with_suffix(dest.suffix + ".part")
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "frLEAN/1.0"})
            with urllib.request.urlopen(request, timeout=90) as response, temp.open("wb") as stream:
                shutil.copyfileobj(response, stream)
            if not temp.stat().st_size:
                raise ValueError(f"Empty download from {url}")
            temp.replace(dest)
        finally:
            temp.unlink(missing_ok=True)
    return {"file": str(dest.relative_to(ROOT)), "url": url, **digest(dest)}


def extract_archive(archive: Path, sha256: str) -> Legi:
    extracted = CACHE / ("legi-" + sha256)
    if not extracted.exists():
        with tempfile.TemporaryDirectory(dir=CACHE) as scratch:
            subprocess.run(["tar", "-xzf", str(archive), "-C", scratch, "--wildcards",
                            LEGI_MEMBER + "/*"], check=True)
            (Path(scratch) / LEGI_MEMBER).rename(extracted)
    return Legi(extracted)


def get_conseil(refresh: bool) -> tuple[list[dict], list[dict], list[dict]]:
    def web(pair: tuple[str, str]) -> dict:
        name, url = pair
        return download(urljoin(CONSEIL, url), CACHE / (name + ".html"), refresh)

    jobs = {"current": CURRENT, "revisions": CATALOGUE, "original_senat": SENATE_ORIGINAL, **REFERENCES}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        web_entries = list(pool.map(web, jobs.items()))
        revisions = []
        for block in conseil_blocks(CACHE / "revisions.html"):
            if block["tag"] == "li" and (match := re.search(r"n°\s*(\d{2,4}-\d+)", block["text"])):
                number = match[1]
                if len(block["links"]) != 1:
                    raise ValueError(f"No unique official revision link for {number}")
                revisions.append({"number": number, "label": block["text"],
                                  "url": urljoin(CONSEIL, block["links"][0])})
        if len(revisions) != 25 or len({row["number"] for row in revisions}) != 25:
            raise ValueError("The Conseil revision catalogue changed; review its coverage")
        urls = list(dict.fromkeys(row["url"] for row in revisions))
        web_entries.extend(pool.map(web, (("law-" + url.rsplit("/", 1)[-1], url) for url in urls)))

    references = [
        {"id": key, "url": urljoin(CONSEIL, slug),
         "text": "\n\n".join(block["text"] for block in conseil_blocks(CACHE / (key + ".html")))}
        for key, slug in REFERENCES.items()
    ]
    return web_entries, revisions, references


def instrument_passages(revisions: list[dict]) -> list[dict]:
    selected = [
        ("route1960", "60-525", "Adoptée par le Parlement et le Sénat de la Communauté"),
        ("decree1962", "62-1292", "Le projet de loi annexé au présent décret sera soumis au référendum"),
        ("commencement1993", "93-952", "entreront en vigueur à la date de publication des lois organiques"),
        ("commencement2008", "2008-724", "II. ― Les articles 41, 42, 43"),
    ]
    instruments = []
    for identifier, number, fragment in selected:
        url = next(row["url"] for row in revisions if row["number"] == number)
        path = CACHE / ("law-" + url.rsplit("/", 1)[-1] + ".html")
        matches = [block["text"] for block in conseil_blocks(path) if fragment in block["text"]]
        if len(matches) != 1:
            raise ValueError(f"No unique official passage for {identifier}")
        instruments.append({"id": identifier, "related_revision": number, "url": url, "text": matches[0]})
    return instruments


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-web", action="store_true", help="Download fresh Conseil and Sénat pages")
    args = parser.parse_args()
    archive = CACHE / "legi.tar.gz"
    archived = download(ARCHIVE, archive)
    print(f"Extracting {LEGI_ID} from the DILA archive", flush=True)
    legi = extract_archive(archive, archived["sha256"])
    web_entries, revisions, references = get_conseil(args.refresh_web)
    original_evidence = DATA / "original-jorf.json"
    facsimile = load(original_evidence)["facsimile"]
    original = download(facsimile["url"], CACHE / "original_jorf.pdf")
    if original["sha256"] != facsimile["sha256"]:
        raise ValueError("The Journal officiel scan differs from the reviewed facsimile")

    editions = []
    for effective in legi.dates():
        date = ORIGINAL if effective == LEGI_START else effective
        path = DATA / "versions" / f"{date}.json"
        dump(path, {"date": date, "legi_date": effective, "provisions": legi.provisions(effective)})
        editions.append({"date": date, "legi_date": effective, "file": str(path.relative_to(ROOT)),
                         "url": ARCHIVE, **digest(path)})

    outputs = {
        "current": conseil_current(CACHE / "current.html"),
        "references": references,
        "instruments": instrument_passages(revisions),
        "revisions": revisions,
        "never-effective": legi.excluded(),
        "original-senat": senate_original(CACHE / "original_senat.html"),
        "original-apparatus": {tag.lower(): xml_text(legi.version.find(f"{tag}/CONTENU"))
                               for tag in ("VISAS", "SIGNATAIRES")},
    }
    for key, payload in outputs.items():
        dump(DATA / f"{key}.json", payload)
    dump(DATA / "MANIFEST.json", {
        "constitution": LEGI_ID,
        "dila": {**archived, "date": ARCHIVE_DATE, "archive_path": LEGI_MEMBER},
        "jorf_original": {**facsimile, **original},
        "web": web_entries,
        "versions": editions,
        "extracts": [{"file": str(path.relative_to(ROOT)), **digest(path)}
                     for path in [*(DATA / f"{key}.json" for key in outputs), original_evidence]],
    })
    print(f"Wrote {len(editions)} dated versions, {len(revisions)} revision laws and {len(references)} references")


if __name__ == "__main__":
    main()
