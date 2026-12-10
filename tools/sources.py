"""Read the DILA LEGI structure and the Conseil constitutionnel's text fields."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CACHE = ROOT / ".cache" / "sources"
CONSEIL = "https://www.conseil-constitutionnel.fr"
BLOC = "/le-bloc-de-constitutionnalite/"
LEGI_ID = "LEGITEXT000006071194"
LEGI_MEMBER = (
    "legi/global/code_et_TNC_en_vigueur/TNC_en_vigueur/JORF/TEXT/00/00/00/57/13/"
    "JORFTEXT000000571356"
)
LEGI_START = "1958-10-05"
ORIGINAL = "1958-10-04"
OPEN_END = "2999-01-01"


def digest(path: Path) -> dict:
    with path.open("rb") as stream:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class ConseilText(HTMLParser):
    """Read the editorial body, skipping the navigation, related links and image galleries."""

    def __init__(self) -> None:
        super().__init__()
        self.depth = 0
        self.blocks: list[dict] = []
        self.block: dict | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        fields = dict(attrs)
        if tag == "div":
            if self.depth or "field--name-field-texte" in (fields.get("class") or "").split():
                self.depth += 1
        if not self.depth:
            return

        if self.block is None and tag in {"p", "h2", "h3", "li"}:
            self.block = {"tag": tag, "id": fields.get("id"), "parts": [], "links": []}
        elif self.block is not None:
            if tag == "br":
                self.block["parts"].append(None)
            elif tag == "a":
                self.block["links"].append(fields.get("href"))

    def handle_data(self, data: str) -> None:
        if self.block is not None:
            self.block["parts"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "div" and self.depth:
            self.depth -= 1
        if self.block is not None and tag == self.block["tag"]:
            parts = self.block.pop("parts")
            raw = "".join(part if part is not None else "\0" for part in parts)
            self.block["text"] = "\n".join(
                re.sub(r"[ \t\r\n\f]+", " ", line).strip(" ") for line in raw.split("\0")
            )
            if self.block["text"]:
                self.blocks.append(self.block)
            self.block = None


def conseil_blocks(path: Path) -> list[dict]:
    parser = ConseilText()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    if not parser.blocks or parser.block is not None:
        raise ValueError(f"No complete Conseil text fields in {path}")
    return parser.blocks


def title_id(label: str) -> str:
    match = re.match(r"Titre (premier|[IVX]+)( bis)?\s*[:\-]", label, re.IGNORECASE)
    if not match:
        raise ValueError(f"Unrecognized title: {label}")
    num, bis = match.groups()
    return f"title_{'I' if num.lower() == 'premier' else num.upper()}{'_bis' if bis else ''}"


def article_id(num: str) -> str:
    if num == "PREAMBULE":
        return "preamble"
    if not re.fullmatch(r"[0-9]+(?:-[0-9]+)?", num):
        raise ValueError(f"Unrecognized article number: {num}")
    return "a" + num.replace("-", "_")


def conseil_current(path: Path) -> dict:
    provisions = []
    annotations = []
    for block in conseil_blocks(path):
        label = block["text"]
        match block["tag"]:
            case "h2" if block["id"] == "preambule":
                provisions.append({"id": "preamble", "label": label, "text": ""})
            case "h2":
                provisions.append({"id": title_id(label), "text": label})
            case "h3":
                number = block["id"].removeprefix("article_").replace("_", "-")
                if number == "premier":
                    number = "1"
                provisions.append({"id": article_id(number), "label": label, "text": ""})
            case "p" if provisions:
                current = provisions[-1]
                if current["id"] == "a88_5" and label.startswith("[cet article n'est pas applicable"):
                    annotations.append({"id": current["id"], "text": label})
                else:
                    current["text"] = "\n\n".join(filter(None, (current["text"], label)))
    if not provisions or provisions[0]["id"] != "preamble" or provisions[-1]["id"] != "a89":
        raise ValueError("Incomplete Conseil integral text")
    if len(annotations) != 1:
        raise ValueError("Review the Conseil Article 88-5 editorial annotation")
    validate(provisions)
    return {"provisions": provisions, "annotations": annotations}


def validate(provisions: list[dict]) -> None:
    identifiers = Counter(row["id"] for row in provisions)
    errors = [key for key, count in identifiers.items() if count != 1]
    errors += [row["id"] for row in provisions if not row["text"]]
    if errors:
        raise ValueError(f"Duplicate or empty provisions: {errors}")


def xml_text(node: ET.Element) -> str:
    """Map XML presentation breaks to newlines, preserving legal punctuation."""
    pieces = [node.text or ""]
    for child in node:
        match child.tag:
            case "br":
                pieces.append("\n")
            case "p":
                pieces.extend(("\n\n", xml_text(child), "\n\n"))
            case _:
                raise ValueError(f"Unexpected LEGI text tag: {child.tag}")
        tail = child.tail or ""
        pieces.append(tail if tail.strip() else "")
    text = "".join(pieces)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(line.strip() for line in text.split("\n"))).strip()


class Legi:
    def __init__(self, path: Path) -> None:
        self.struct = ET.parse(path / "texte" / "struct" / f"{LEGI_ID}.xml").getroot()
        self.version = ET.parse(path / "texte" / "version" / f"{LEGI_ID}.xml").getroot()
        self.sections = {file.stem: ET.parse(file).getroot()
                         for file in sorted((path / "section_ta").rglob("*.xml"))}
        self.articles = {file.stem: ET.parse(file).getroot()
                         for file in sorted((path / "article").rglob("*.xml"))}
        self.nodes = [self.struct.find("STRUCT"), *(x.find("STRUCTURE_TA") for x in self.sections.values())]

    def dates(self) -> list[str]:
        boundaries = {link.get(edge) for node in self.nodes for link in node
                      if link.get("etat") != "MODIFIE_MORT_NE" for edge in ("debut", "fin")}
        boundaries.remove(OPEN_END)
        return sorted(boundaries)

    def excluded(self) -> list[dict]:
        return [{"id": uid, "article": node.findtext("META/META_SPEC/META_ARTICLE/NUM"),
                 "from": node.findtext("META/META_SPEC/META_ARTICLE/DATE_DEBUT"),
                 "until": node.findtext("META/META_SPEC/META_ARTICLE/DATE_FIN"),
                 "text": xml_text(node.find("BLOC_TEXTUEL/CONTENU"))}
                for uid, node in self.articles.items()
                if node.findtext("META/META_SPEC/META_ARTICLE/ETAT") == "MODIFIE_MORT_NE"]

    def provisions(self, date: str) -> list[dict]:
        def walk(node: ET.Element) -> list[dict]:
            rows = []
            for link in node:
                if link.get("etat") == "MODIFIE_MORT_NE" or not link.get("debut") <= date < link.get("fin"):
                    continue
                uid = link.attrib["id"]
                if link.tag == "LIEN_ART":
                    article = self.articles[uid]
                    rows.append({"id": article_id(link.attrib["num"]), "source_id": uid,
                                 "text": xml_text(article.find("BLOC_TEXTUEL/CONTENU"))})
                elif link.tag == "LIEN_SECTION_TA":
                    heading = (link.text or "").strip()
                    rows.append({"id": title_id(heading), "source_id": uid, "text": heading})
                    rows.extend(walk(self.sections[uid].find("STRUCTURE_TA")))
                else:
                    raise ValueError(f"Unexpected structure link {link.tag}")
            return rows

        rows = walk(self.struct.find("STRUCT"))
        validate(rows)
        return rows


def senate_original(path: Path) -> list[dict]:
    """Extract the Sénat transcription of the 5 October 1958 Journal officiel."""

    class Fragment(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.parts: list[str] = []

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            if tag == "br":
                self.parts.append("\n")

        def handle_endtag(self, tag: str) -> None:
            if tag == "p":
                self.parts.append("\n\n")

        def handle_data(self, data: str) -> None:
            self.parts.append(data)

    def plain(html: str) -> str:
        fragment = Fragment()
        fragment.feed(html)
        fragment.close()
        lines = (re.sub(r"[^\S\n]+", " ", line).strip()
                 for line in "".join(fragment.parts).split("\n"))
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()

    html = path.read_text(encoding="utf-8").split("<strong>CONSTITUTION DE LA RÉPUBLIQUE</strong>", 1)[1]
    html = html.split("Fait à Paris, le 4 octobre 1958.", 1)[0]
    matches = list(re.finditer(r'<a [^>]+name="(Pr|[IVX]+|a\d+)"[^>]*></a>', html))
    ends = [m.start() for m in matches[1:]] + [len(html)]
    rows = []
    for match, end in zip(matches, ends, strict=True):
        name = match[1]
        chunk = html[match.end():end]
        if name == "Pr":
            rows.append({"id": "preamble", "text": plain(chunk.split("</h4>", 1)[1])})
        elif name.startswith("a"):
            rows.append({"id": name, "text": plain(re.split(r"</strong>|</b>", chunk, maxsplit=1)[1])})
        else:
            rows.append({"id": "title_" + name, "text": plain(chunk.split("</h4>", 1)[0])})
    if len(rows) != 108:
        raise ValueError(f"Incomplete Sénat original text, found {len(rows)} provisions")
    validate(rows)
    return rows
