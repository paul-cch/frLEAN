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
from readme_assets import statistics
from sources import DATA, ROOT, dump, load


def export_corpus() -> dict:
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
    }


def page(corpus: dict, stylesheet_version: str) -> str:
    stats = corpus["stats"]
    original = corpus["original"]
    grades = {finding["id"]: finding["grade"] for finding in corpus["findings"]}
    facsimile = load(DATA / "original-jorf.json")["facsimile"]
    facsimile_url = escape(facsimile["item_url"])
    first_page = facsimile["constitution_pages"][0]
    figures = [
        (stats["laws"], "revision laws"),
        (stats["versions"], "dated versions"),
        (stats["edits"], "edits replayed"),
    ]
    metrics = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for value, label in figures)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Read every dated version of the French Constitution, replayed in Lean and JavaScript.">
  <title>frLEAN · The French Constitution</title>
  <link rel="icon" href="logo-light.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css?v={stylesheet_version}">
  <script type="module" src="reader.js"></script>
</head>
<body>
  <a class="skip" href="#reader">Skip to reader</a>
  <header class="masthead">
    <div class="shell masthead-inner">
      <a class="brand" href="./" aria-label="frLEAN home">fr<strong>LEAN</strong></a>
      <nav aria-label="Main">
        <a href="#reader">Reader</a>
        <a href="#highlights">Findings</a>
        <a href="https://github.com/paul-cch/frLEAN">GitHub <span aria-hidden="true">↗</span></a>
      </nav>
    </div>
  </header>
  <main class="shell">
    <section class="intro" aria-labelledby="main-title">
      <div class="intro-copy">
        <p class="kicker intro-date"><time datetime="{original}">4 October 1958</time></p>
        <h1 id="main-title">The French Constitution</h1>
        <p class="dek">Read any dated edition and see what changed.</p>
        <dl class="metrics" aria-label="Corpus statistics">{metrics}</dl>
        <a class="original-link" href="?article=preamble&amp;date={original}#reader">Read the original text <span aria-hidden="true">→</span></a>
      </div>
      <figure class="facsimile">
        <img src="journal-officiel-1958.webp" width="1100" height="511" alt="Masthead and opening lines of the Constitution as printed in the Journal officiel">
        <figcaption>
          <a href="{facsimile_url}"><cite lang="fr">Journal officiel</cite> · 5 October 1958 · p. {first_page} <span aria-hidden="true">↗</span></a>
        </figcaption>
      </figure>
    </section>
    <section id="highlights" aria-labelledby="highlights-title">
      <div class="highlights-head">
        <h2 id="highlights-title">Highlights</h2>
        <a href="#findings">Full findings and evidence <span aria-hidden="true">↓</span></a>
      </div>
      <div class="highlights-grid">
        <article class="highlight highlight-lead">
          <div class="highlight-meta">
            <a href="?article=a76#reader">Article 76</a>
            <span class="tag">{grades["noumea-ballot"]}</span>
          </div>
          <h3>The Constitution still calls for a vote before 31 December 1998</h3>
          <p>New Caledonia approved the Nouméa Accord in that vote on 8 November 1998. Article 76 accounts for all <strong>{stats["spent_words"]} words</strong> frLEAN classifies as spent, or <strong>{stats["spent_share"]:.2%}</strong> of the current text.</p>
        </article>
        <article class="highlight">
          <div class="highlight-meta">
            <a href="?article=a11&amp;date={original}#reader">Article 11</a>
            <span class="tag">{grades["referendum-route"]}</span>
          </div>
          <h3>De Gaulle changed how France elects its president</h3>
          <p>The 1962 referendum used Article 11 to introduce direct election. Under <a href="?article=a89#reader">Article 89</a>, both houses must pass identical wording for a revision. The Conseil declined to review the referendum law.</p>
        </article>
        <article class="highlight">
          <div class="highlight-meta">
            <a href="?article=a16#reader">Article 16</a>
            <span class="tag">{grades["emergency-review"]}</span>
          </div>
          <h3>Day 60 triggers a review of emergency powers</h3>
          <p>The Conseil can be asked to review after 30 days and reviews automatically at 60 days. The text sets no fixed end date for the powers.</p>
        </article>
        <article class="highlight">
          <div class="highlight-meta">
            <a href="?article=a49#reader">Article 49.3</a>
            <span class="tag">{grades["session-limit"]}</span>
          </div>
          <h3>The one-bill limit has a major exception</h3>
          <p>Finance bills and social security financing bills sit outside the limit of one other bill per parliamentary session.</p>
        </article>
        <article class="highlight">
          <div class="highlight-meta">
            <a href="?article=a77#reader">Article 77</a>
            <span class="tag">{grades["reused-title"]}</span>
          </div>
          <h3>Article 77 came back with a different job</h3>
          <p>It belonged to the former French Community, was repealed in 1995, and returned in 1998 as a provision on New Caledonia.</p>
        </article>
      </div>
    </section>
    <section id="reader" aria-labelledby="reader-title">
      <h2 id="reader-title">Reader</h2>
      <p id="reader-status" role="status">Loading the constitutional text…</p>
      <div class="reader" id="workspace" hidden>
        <aside class="sidebar" aria-label="Provision index">
          <details id="provision-picker" open>
            <summary>Browse provisions</summary>
            <div class="index-content">
              <label for="article-search">Find a provision</label>
              <input id="article-search" type="search" placeholder="Article 16, référendum…" autocomplete="off">
              <nav id="article-index" aria-label="Provisions"></nav>
            </div>
          </details>
        </aside>
        <div class="reading">
          <div class="toolbar">
            <div class="field">
              <label for="edition">Edition</label>
              <select id="edition"><option value="conseil">Conseil text</option><option value="dated">Dated text</option></select>
            </div>
            <div class="field">
              <label for="recorded">Recorded dates</label>
              <select id="recorded"></select>
            </div>
            <div class="field">
              <label for="reading-date">Read on a date</label>
              <input type="date" id="reading-date">
            </div>
          </div>
          <article id="provision" aria-live="polite"></article>
          <section id="history" aria-label="Change history"></section>
        </div>
      </div>
    </section>
    <section id="findings" aria-labelledby="findings-title">
      <h2 id="findings-title">Findings</h2>
      <p class="muted"><strong>Lean</strong> marks proofs of wording or model properties. <strong>Read</strong> marks readings supported by checked quotations.</p>
      <div id="findings-list" class="findings-list"></div>
    </section>
  </main>
  <footer class="shell foot">
    <span>Sources and edition dates are in the <a href="https://github.com/paul-cch/frLEAN/blob/main/data/MANIFEST.json">manifest</a>.</span>
    <span>Research and education. No legal advice.</span>
  </footer>
</body>
</html>
"""


def main() -> None:
    corpus = export_corpus()
    output = SITE / "dist"
    output.mkdir(exist_ok=True)
    stylesheet = (SITE / "style.css").read_bytes()
    stylesheet_version = sha256(stylesheet).hexdigest()[:16]
    (output / "style.css").write_bytes(stylesheet)
    (output / "index.html").write_text(page(corpus, stylesheet_version), encoding="utf-8")
    dump(output / "corpus.json", corpus)
    for name in ("engine.js", "reader.js", "journal-officiel-1958.webp"):
        shutil.copyfile(SITE / name, output / name)
    shutil.copytree(SITE / "fonts", output / "fonts", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "assets" / "logo-light.svg", output / "logo-light.svg")
    print("Built site/dist")


if __name__ == "__main__":
    main()
