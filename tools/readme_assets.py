#!/usr/bin/env python3
"""Generate the README figures and its spent-text tally from the corpus."""

from __future__ import annotations

import argparse
import re
from collections import Counter
from html import escape

from parse import apply
from sources import DATA, ROOT, load

THEMES = {
    "light": {
        "ink": "#173132", "muted": "#49615e", "panel": "#f0f7f4",
        "spent": "#934923", "eras": ("#264948", "#32706a", "#46897a", "#80aaa0", "#acbcb7", "#d0dbd6", "#e3c9b7"),
    },
    "dark": {
        "ink": "#edf7f3", "muted": "#acbfba", "panel": "#182927",
        "spent": "#efaa7d", "eras": ("#9ed0c3", "#7bb5a7", "#5a998b", "#477c70", "#365d58", "#284541", "#8d5d42"),
    },
}
ERAS = ("1958 original", "1960–1989", "1990–1999", "2000–2007", "2008–2009", "2010 onward", "Edition wording")
ERAS_FR = ("Texte de 1958", "1960–1989", "1990–1999", "2000–2007", "2008–2009", "Depuis 2010", "Ajustements d’édition")
ERA_STARTS = (1958, 1960, 1990, 2000, 2008, 2010)
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
START = "<!-- spent-summary:start -->"
END = "<!-- spent-summary:end -->"


def localized_number(value: str, language: str) -> str:
    if language == "fr":
        return value.replace(",", "\u202f").replace(".", ",").replace("%", "\u00a0%")
    return value


def words(text: str):
    return (match for match in re.finditer(r"\S+", text) if any(c.isalnum() for c in match[0]))


def era(date: str) -> int:
    return sum(int(date[:4]) >= start for start in ERA_STARTS) - 1


def word_eras(row: dict, adjustments: list[dict], expected: str) -> Counter:
    text = row["original"]
    tags = [0] * len((text or "").encode("utf-8"))
    for edit in [*row["edits"], *adjustments]:
        origin = era(edit["date"]) if "date" in edit else len(ERAS) - 1
        text = apply(text, [edit])
        match edit["op"]:
            case "create":
                tags = [origin] * len(edit["new"].encode("utf-8"))
            case "omit":
                tags = []
            case "splice":
                start = edit["pos"]
                end = start + len(edit["old"].encode("utf-8"))
                tags[start:end] = [origin] * len(edit["new"].encode("utf-8"))
    if text != expected or len(tags) != len(expected.encode("utf-8")):
        raise ValueError("Current text differs from the provenance replay")
    return Counter(tags[len(expected[:match.start()].encode("utf-8"))] for match in words(expected))


def statistics() -> dict:
    history = load(DATA / "history.json")
    current = {
        row["id"]: row["text"] for row in load(DATA / "current.json")["provisions"]
        if not row["id"].startswith("title_")
    }
    edition = next(reversed(history["versions"]))
    adjustments = {row["id"]: row["edits"] for row in history["edition_differences"]}
    spent = load(DATA / "spent.json")
    spent_ids = {row["id"] for row in spent}
    if len(spent_ids) != len(spent):
        raise ValueError("Spent provisions must be unique")
    for row in spent:
        if row["event_date"] > edition or row["anchor"] not in current[row["id"]]:
            raise ValueError(f"Spent classification no longer matches {row['id']}")

    origins = Counter()
    spent_words = 0
    for identifier, text in current.items():
        counts = word_eras(history["provisions"][identifier], adjustments.get(identifier, []), text)
        origins.update(counts)
        if identifier in spent_ids:
            spent_words += counts.total()
    total = origins.total()
    return {
        **history["summary"], "edition": edition, "total_words": total, "spent_words": spent_words,
        "spent_share": spent_words / total, "eras": {name: origins[i] for i, name in enumerate(ERAS)},
    }


def svg(width: int, height: int, title: str, parts: list[str], description: str = "", language: str = "en") -> str:
    lang_attr = ' xml:lang="fr"' if language == "fr" else ""
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg"{lang_attr} width="{width}" height="{height}" viewBox="0 0 {width} {height}"',
        f'     role="img" aria-labelledby="title{" desc" if description else ""}" font-family="{escape(FONT)}">',
        f'  <title id="title">{escape(title)}</title>',
    ]
    if description:
        lines.append(f'  <desc id="desc">{escape(description)}</desc>')
    return "\n".join([*lines, *parts, "</svg>", ""])


def text(x, y, value, fill, size=17, weight=400, anchor="start"):
    return (f'  <text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(str(value))}</text>')


def rect(x, y, width, height, fill, radius=0):
    return f'  <rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}"/>'


def logo(theme: dict) -> str:
    ink, muted = theme["ink"], theme["muted"]
    return svg(360, 132, "frLEAN", [
        f'  <g stroke="{muted}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">',
        '    <path d="M170 12h16l7 7v20h-23z M186 12v8h7 M175 25h12 M175 31h12"/>',
        '    <path d="M165 17v27h23"/>',
        '  </g>',
        f'  <text x="180" y="105" text-anchor="middle" fill="{ink}" font-size="66" letter-spacing="-3">'
        '<tspan font-weight="400">fr</tspan><tspan font-weight="780">LEAN</tspan></text>',
    ])


def tiles(theme: dict, stats: dict, language: str) -> str:
    title = "frLEAN en chiffres" if language == "fr" else "frLEAN in numbers"
    labels = (
        ("du texte est épuisé", "lois de révision", "versions datées", "modifications")
        if language == "fr" else ("of words are spent", "revision laws", "dated versions", "edits replayed")
    )
    items = [
        (localized_number(f"{stats['spent_share']:.2%}", language), labels[0], theme["spent"]),
        (localized_number(f"{stats['laws']:,}", language), labels[1], theme["ink"]),
        (localized_number(f"{stats['versions']:,}", language), labels[2], theme["ink"]),
        (localized_number(f"{stats['edits']:,}", language), labels[3], theme["ink"]),
    ]
    parts = []
    for i, (value, label, color) in enumerate(items):
        x = i * 212
        parts.extend([
            rect(x, 0, 204, 102, theme["panel"], 10),
            text(x + 16, 51, value, color, 38, 730),
            text(x + 16, 79, label, theme["muted"], 17),
        ])
    description = ", ".join(f"{value} {label}" for value, label, _ in items)
    return svg(840, 102, title, parts, description, language)


def charts(theme: dict, stats: dict, language: str) -> str:
    width = 840
    total, spent = stats["total_words"], stats["spent_words"]
    ink, muted, accent = theme["ink"], theme["muted"], theme["spent"]
    spent_width = width * spent / total
    spent_label = localized_number(f"{spent:,}", language)
    share_label = localized_number(f"{spent / total:.2%}", language)
    other_label = localized_number(f"{total - spent:,}", language)
    if language == "fr":
        title = "Dispositions épuisées et périodes de révision"
        status = "Mots du texte en vigueur"
        spent_summary = f"{spent_label} dans les dispositions épuisées · {share_label}"
        other_summary = f"{other_label} autres mots"
        by_era = "Mots en vigueur par période d’écriture du premier octet"
        description = f"{spent_label} mots sur {localized_number(f'{total:,}', language)} relèvent de dispositions épuisées."
        era_names = ERAS_FR
        era_description = "{name}, {count} mots"
    else:
        title = "Spent text and reform eras"
        status = "Current words by status"
        spent_summary = f"{spent_label} spent · {share_label}"
        other_summary = f"{other_label} other words"
        by_era = "Current words by era of their first byte"
        description = f"{spent} of {total} words are spent."
        era_names = ERAS
        era_description = "{name}: {count} words"
    parts = [
        text(0, 23, status, ink, 19, 650),
        rect(0, 37, width, 18, theme["panel"], 4),
        rect(0, 37, round(spent_width, 2), 18, accent, 1),
        text(0, 82, spent_summary, accent, 17, 650),
        text(width, 82, other_summary, muted, 17, anchor="end"),
        text(0, 132, by_era, ink, 19, 650),
    ]
    offset = 0.0
    descriptions = []
    for index, (name, count) in enumerate(zip(era_names, stats["eras"].values(), strict=True)):
        color = theme["eras"][index]
        size = width * count / total
        parts.append(rect(round(offset, 2), 146, round(size, 2), 18, color))
        offset += size
        col, row = index % 2, index // 2
        x, y = col * 420, 199 + row * 32
        count_label = localized_number(f"{count:,}", language)
        share = localized_number(f"{count / total:.2%}", language)
        parts.extend([
            rect(x, y - 12, 14, 14, color, 2),
            text(x + 23, y, name, ink),
            text(x + 393, y, f"{count_label} · {share}", muted, anchor="end"),
        ])
        descriptions.append(era_description.format(name=name, count=count_label))
    return svg(width, 310, title, parts, f"{description} {', '.join(descriptions)}.", language)


def outputs(stats: dict) -> dict:
    files = {}
    for mode, theme in THEMES.items():
        files[ROOT / "assets" / f"logo-{mode}.svg"] = logo(theme)
        for language, suffix in (("en", ""), ("fr", "-fr")):
            files[ROOT / "assets" / f"tiles{suffix}-{mode}.svg"] = tiles(theme, stats, language)
            files[ROOT / "assets" / f"text{suffix}-{mode}.svg"] = charts(theme, stats, language)
    share = f"{stats['spent_share']:.2%}"
    spent = f"{stats['spent_words']:,}"
    total = f"{stats['total_words']:,}"
    tallies = {
        "README.md": f"**{share} of the current text** ({spent} of {total} words) is classified as spent.",
        "README.fr.md": (
            f"**{localized_number(share, 'fr')} du texte en vigueur** "
            f"({localized_number(spent, 'fr')} mots sur {localized_number(total, 'fr')}) "
            "relèvent de dispositions dont l’objet est épuisé."
        ),
    }
    for name, tally in tallies.items():
        readme = ROOT / name
        before, remainder = readme.read_text(encoding="utf-8").split(START, 1)
        _, after = remainder.split(END, 1)
        files[readme] = f"{before}{START}\n{tally}\n{END}{after}"
    return files


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Check the committed figures and README tally")
    args = cli.parse_args()
    stats = statistics()
    for path, content in outputs(stats).items():
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Generated file differs: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    print(f"Spent text: {stats['spent_words']:,}/{stats['total_words']:,} words ({stats['spent_share']:.2%})")


if __name__ == "__main__":
    main()
