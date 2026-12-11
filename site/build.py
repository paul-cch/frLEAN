#!/usr/bin/env python3
"""Build a portable static edition reader in site/dist."""

from __future__ import annotations

import shutil
import sys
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


def page(stats: dict) -> str:
    figures = [
        (f"{stats['spent_share']:.2%}", "spent wording"),
        (stats["laws"], "revision laws"),
        (stats["versions"], "dated versions"),
        (stats["edits"], "checked edits"),
    ]
    metrics = "".join(f"<div><dt>{escape(label)}</dt><dd>{value}</dd></div>" for value, label in figures)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Read every dated version of the French Constitution, replayed in Lean and JavaScript.">
  <title>frLEAN · The French Constitution</title>
  <link rel="icon" href="logo-light.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css">
  <script type="module" src="reader.js"></script>
</head>
<body>
  <a class="skip" href="#reader">Skip to reader</a>
  <header class="masthead">
    <div class="shell masthead-inner">
      <a class="brand" href="./" aria-label="frLEAN home">fr<strong>LEAN</strong></a>
      <nav aria-label="Main">
        <a href="#reader">Reader</a>
        <a href="#findings">Findings</a>
        <a href="https://github.com/paul-cch/frLEAN">GitHub <span aria-hidden="true">↗</span></a>
      </nav>
    </div>
  </header>
  <main class="shell">
    <section class="intro" aria-labelledby="main-title">
      <div>
        <p class="kicker">4 October 1958</p>
        <h1 id="main-title">The French Constitution</h1>
        <p>Every revision, from the original publication to the current Conseil constitutionnel edition.</p>
        <a class="primary" href="#reader">Browse the text <span aria-hidden="true">↓</span></a>
      </div>
      <aside class="spotlight">
        <p class="kicker">Article 76 · New Caledonia</p>
        <blockquote lang="fr">« avant le 31 décembre 1998 »</blockquote>
        <p>The Constitution still calls for the vote that approved the Nouméa Accord.</p>
        <a href="?article=a76#reader">Read the provision <span aria-hidden="true">→</span></a>
      </aside>
    </section>
    <dl class="metrics" aria-label="Corpus statistics">{metrics}</dl>
    <section id="reader" aria-labelledby="reader-title">
      <h2 id="reader-title">Read the Constitution</h2>
      <p id="reader-status" role="status">Loading the constitutional text…</p>
      <div class="reader" id="workspace" hidden>
        <aside class="sidebar" aria-label="Provision index">
          <label for="article-search">Find a provision</label>
          <input id="article-search" type="search" placeholder="Article 16, référendum…" autocomplete="off">
          <nav id="article-index" aria-label="Provisions"></nav>
        </aside>
        <div class="reading">
          <div class="toolbar">
            <div class="field">
              <label for="edition">Edition</label>
              <select id="edition"><option value="conseil">Current Conseil text</option><option value="dated">Dated consolidation</option></select>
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
    (output / "index.html").write_text(page(corpus["stats"]), encoding="utf-8")
    dump(output / "corpus.json", corpus)
    for name in ("engine.js", "reader.js", "style.css"):
        shutil.copyfile(SITE / name, output / name)
    shutil.copyfile(ROOT / "assets" / "logo-light.svg", output / "logo-light.svg")
    print("Built site/dist")


if __name__ == "__main__":
    main()
