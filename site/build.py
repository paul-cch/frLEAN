#!/usr/bin/env python3
"""Build a portable static edition reader in site/dist."""

from __future__ import annotations

import shutil
import sys
from hashlib import sha256
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parent
sys.path.insert(0, str(SITE.parent / "tools"))

from audit_corpus import findings
from readme_assets import localized_number, statistics
from sources import DATA, ROOT, dump, load


def export_corpus(locales: dict) -> dict:
    history = load(DATA / "history.json")
    current = load(DATA / "current.json")["provisions"]
    adjustments = {row["id"]: row["edits"] for row in history["edition_differences"]}
    versions = history["versions"]
    return {
        "original": next(iter(versions)), "latest": next(reversed(versions)),
        "versions": versions, "stats": statistics(),
        "provisions": {identifier: {"original": row["original"], "edits": row["edits"]}
                       for identifier, row in history["provisions"].items()},
        "edition": {row["id"]: {"label": row.get("label"), "adjustments": adjustments.get(row["id"], [])}
                    for row in current},
        "revisions": {row["number"]: row for row in load(DATA / "revisions.json")},
        "findings": findings(),
        "reader_copy": {language: copy["reader"] for language, copy in locales.items()},
    }


def highlights(corpus: dict, copy: dict, language: str) -> str:
    stats = corpus["stats"]
    grades = {finding["id"]: finding["grade"] for finding in corpus["findings"]}
    provisions = [
        ("noumea-ballot", "Article 76", "a76"),
        ("referendum-route", "Article 11", f"a11&amp;date={corpus['original']}"),
        ("emergency-review", "Article 16", "a16"),
        ("session-limit", "Article 49.3", "a49"),
        ("reused-title", "Article 77", "a77"),
    ]
    words = localized_number(f"{stats['spent_words']:,}", language)
    share = localized_number(f"{stats['spent_share']:.2%}", language)
    article_label = "article 89" if language == "fr" else "Article 89"
    entries = []
    for identifier, label, query in provisions:
        title, summary = copy["highlights"][identifier]
        body = escape(summary).format(
            words=f"<strong>{words}</strong>",
            share=f"<strong>{share}</strong>",
            article89=f'<a href="?article=a89#reader">{article_label}</a>',
        )
        lead = " highlight-lead" if identifier == "noumea-ballot" else ""
        grade = escape(copy["reader"][grades[identifier]])
        entries.append(f"""        <article class="highlight{lead}">
          <div class="highlight-meta">
            <a href="?article={query}#reader">{label}</a>
            <span class="tag">{grade}</span>
          </div>
          <h3>{escape(title)}</h3>
          <p>{body}</p>
        </article>""")
    return "\n".join(entries)


def page(corpus: dict, copy: dict, language: str, versions: dict) -> str:
    stats = corpus["stats"]
    original = corpus["original"]
    labels = {key: escape(value) for key, value in copy["page"].items()}
    is_french = language == "fr"
    assets = "../" if is_french else ""
    other_language = "en" if is_french else "fr"
    other_edition = "../" if is_french else "fr/"
    repo_url = "https://github.com/paul-cch/frLEAN"
    repo_readme = f"{repo_url}/blob/main/README.fr.md" if is_french else repo_url
    sources = labels["sources"].format(
        manifest=f'<a href="{repo_url}/blob/main/data/MANIFEST.json">{labels["manifest"]}</a>'
    )
    facsimile = load(DATA / "original-jorf.json")["facsimile"]
    facsimile_url = escape(facsimile["item_url"])
    first_page = facsimile["constitution_pages"][0]
    figures = [
        (stats["laws"], labels["laws"]),
        (stats["versions"], labels["versions"]),
        (stats["edits"], labels["edits"]),
    ]
    metrics = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for value, label in figures)
    return f"""<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{labels['description']}">
  <title>frLEAN · {labels['title']}</title>
  <link rel="alternate" hreflang="{other_language}" href="{other_edition}">
  <link rel="icon" href="{assets}logo-light.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{assets}style.css?v={versions['style.css']}">
  <script id="reader-script" type="module" src="{assets}reader.js?v={versions['reader.js']}"
          data-corpus="{assets}corpus.json?v={versions['corpus.json']}"></script>
</head>
<body>
  <a class="skip" href="#reader">{labels['skip']}</a>
  <header class="masthead">
    <div class="shell masthead-inner">
      <a class="brand" href="./" aria-label="{labels['home']}">fr<strong>LEAN</strong></a>
      <nav aria-label="{labels['mainNav']}">
        <a href="#reader">{labels['reader']}</a>
        <a href="#highlights">{labels['findings']}</a>
        <a href="{repo_readme}">GitHub <span aria-hidden="true">↗</span></a>
        <a id="language-switch" class="language-link" href="{other_edition}" lang="{other_language}" hreflang="{other_language}"
           aria-label="{labels['switch']}">{other_language.upper()}</a>
      </nav>
    </div>
  </header>
  <main class="shell">
    <section class="intro" aria-labelledby="main-title">
      <div class="intro-copy">
        <p class="kicker intro-date"><time datetime="{original}">{labels['originalDate']}</time></p>
        <h1 id="main-title">{labels['title']}</h1>
        <p class="dek">{labels['intro']}</p>
        <dl class="metrics" aria-label="{labels['stats']}">{metrics}</dl>
        <a class="original-link" href="?article=preamble&amp;date={original}#reader">{labels['original']} <span aria-hidden="true">→</span></a>
      </div>
      <figure class="facsimile">
        <img src="{assets}journal-officiel-1958.webp" width="1100" height="511" alt="{labels['facsimileAlt']}">
        <figcaption>
          <a href="{facsimile_url}"><cite lang="fr">Journal officiel</cite> · {labels['publicationDate']} · p. {first_page} <span aria-hidden="true">↗</span></a>
        </figcaption>
      </figure>
    </section>
    <section id="highlights" aria-labelledby="highlights-title">
      <div class="highlights-head">
        <h2 id="highlights-title">{labels['highlights']}</h2>
        <a href="#findings">{labels['moreFindings']} <span aria-hidden="true">↓</span></a>
      </div>
      <div class="highlights-grid">
{highlights(corpus, copy, language)}
      </div>
    </section>
    <section id="reader" aria-labelledby="reader-title">
      <h2 id="reader-title">{labels['reader']}</h2>
      <p id="reader-status" role="status" data-error="{labels['loadError']}">{labels['loading']}</p>
      <div class="reader" id="workspace" hidden>
        <aside class="sidebar" aria-label="{labels['provisionNav']}">
          <details id="provision-picker" open>
            <summary>{labels['browse']}</summary>
            <div class="index-content">
              <label for="article-search">{labels['search']}</label>
              <input id="article-search" type="search" placeholder="Article 16, référendum…" autocomplete="off">
              <nav id="article-index" aria-label="{labels['provisions']}"></nav>
            </div>
          </details>
        </aside>
        <div class="reading">
          <div class="toolbar">
            <div class="field">
              <label for="edition">{labels['edition']}</label>
              <select id="edition"><option value="conseil">{labels['conseil']}</option><option value="dated">{labels['dated']}</option></select>
            </div>
            <div class="field">
              <label for="recorded">{labels['recorded']}</label>
              <select id="recorded"></select>
            </div>
            <div class="field">
              <label for="reading-date">{labels['date']}</label>
              <input type="date" id="reading-date">
            </div>
          </div>
          <article id="provision" aria-live="polite"></article>
          <section id="history" aria-label="{escape(copy['reader']['history'])}"></section>
        </div>
      </div>
    </section>
    <section id="findings" aria-labelledby="findings-title">
      <h2 id="findings-title">{labels['findings']}</h2>
      <p class="muted">{labels['grading']}</p>
      <div id="findings-list" class="findings-list"></div>
    </section>
  </main>
  <footer class="shell foot">
    <span>{sources}</span>
    <span>{labels['legal']}</span>
  </footer>
</body>
</html>
"""


def main() -> None:
    locales = load(SITE / "locales.json")
    corpus = export_corpus(locales)
    output = SITE / "dist"
    (output / "fr").mkdir(parents=True, exist_ok=True)
    dump(output / "corpus.json", corpus)
    for name in ("engine.js", "reader.js", "style.css", "journal-officiel-1958.webp"):
        shutil.copyfile(SITE / name, output / name)
    versions = {
        name: sha256((output / name).read_bytes()).hexdigest()[:16]
        for name in ("style.css", "reader.js", "corpus.json")
    }
    for language, copy in locales.items():
        target = output / "fr" if language == "fr" else output
        (target / "index.html").write_text(page(corpus, copy, language, versions), encoding="utf-8")
    shutil.copytree(SITE / "fonts", output / "fonts", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "assets" / "logo-light.svg", output / "logo-light.svg")
    print("Built site/dist")


if __name__ == "__main__":
    main()
