<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" width="360" alt="frLEAN">
  </picture>
</p>

<p align="center">
  The French Constitution of 4 October 1958 and every revision, checked in <a href="https://lean-lang.org">Lean</a>.
</p>

<p align="center">
  <a href="https://paul-cch.github.io/frLEAN/">Open the reader</a> · <a href="README.fr.md" lang="fr">Français</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/tiles-dark.svg">
  <img src="assets/tiles-light.svg" width="840" alt="Spent text share, revision laws, dated versions and checked edits">
</picture>

[![CI](https://github.com/paul-cch/frLEAN/actions/workflows/ci.yml/badge.svg)](https://github.com/paul-cch/frLEAN/actions/workflows/ci.yml)

## What is wrong with it

### It still calls a vote that already happened

Article 76 calls the people of New Caledonia to vote on the Nouméa Accord « avant le 31 décembre 1998 ». It still specifies eligibility and how to organize the ballot. The Conseil constitutionnel records that the consultation took place on 8 November 1998 and approved the accord. **Read** · [Article 76](FrLEAN/Cases/Transitional.lean) · [Decision 99-410 DC](https://www.conseil-constitutionnel.fr/decision/1999/99410DC.htm)

Article 77 still uses the electoral table drawn up for that ballot to define the electorate for New Caledonia’s assemblies. The spent-text count covers the completed consultation in Article 76. It leaves out Article 77 and the rest of Title XIII. **Lean** for the wording · [Title XIII](data/current.json)

<!-- spent-summary:start -->
**0.77% of the current text** (83 of 10,787 words) is classified as spent.
<!-- spent-summary:end -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/text-dark.svg">
  <img src="assets/text-light.svg" width="840" alt="Share of the text classified as spent and share of current words by reform era">
</picture>

### Its procedures have sharp edges

- **A revision took the ordinary referendum route.** Article 89 requires identical votes in both chambers. The 1962 decree invoked Article 11, and the resulting Article 6 switched to direct presidential election. Lean checks the decree and the change in wording. Reusing the route raises a separate legal question. **Read** · [Amendment model](FrLEAN/Model/Amendment.lean)
- **Emergency review can continue beyond sixty days.** Article 16 adds review on referral after thirty days and review by operation of law at sixty and later. The Conseil checks whether the conditions still hold and issues a public opinion. **Lean** · [Emergency powers](FrLEAN/Cases/Emergency.lean)
- **The session limit in Article 49.3 depends on the bill.** The text sets aside finance and social security financing bills, then allows « un autre projet ou une proposition de loi par session ». **Lean** · [Confidence motions](FrLEAN/Cases/Confidence.lean)
- **A vacancy suspends revision and confidence procedures.** Article 7 suspends Articles 49, 50 and 89 during a presidential vacancy. It also withholds the referendum and dissolution powers from the acting president. **Lean** · [Presidency](FrLEAN/Cases/Presidency.lean)
- **The presidential term shortened before the consecutive limit.** The 1962 direct election kept a seven-year term. The 2000 revision made it five years, and the 2008 revision capped consecutive terms at two. **Lean** · [Presidency](FrLEAN/Cases/Presidency.lean)
- **The same article number changed jobs.** Article 77 was part of the former Communauté title, disappeared in 1995 and returned in 1998 under New Caledonia. Article 1 lost its own Communauté wording in 1995. **Lean** · [Transitional provisions](FrLEAN/Cases/Transitional.lean)

**Lean** means the kernel verifies the cited wording or a stated model property. **Read** means the quotation is checked and the finding depends on interpretation or an event outside the Constitution. Our catalogue is smaller than chiLEAN’s. This project is for research and education and provides no legal advice. [Complete findings and evidence](data/faults.json)

## How it works

DILA’s dated versions supply the history. Readings checked against the original *Journal officiel* correct the starting text. The parser turns changes into exact UTF-8 splices. Lean checks the dated checkpoints, replays the splices and proves byte equality with the current Conseil constitutionnel edition. Mutations test whether a damaged history gets rejected. [Technical reference](docs/REFERENCE.md)

## Run it

[Open the online reader](https://paul-cch.github.io/frLEAN/) or the [French edition](https://paul-cch.github.io/frLEAN/fr/).

You need elan and Python. Node runs the agreement check.

```bash
lake build
bash tools/audit.sh
node tools/agree.mjs
```

The agreement check builds the static site and compares JavaScript with Lean
for every recorded date. Build and serve the reader locally with these commands.

```bash
python3 site/build.py
python3 -m http.server --directory site/dist
```

The build and audit run offline once the pinned Lean toolchain is installed. [Source manifest](data/MANIFEST.json)

## How it was made

frLEAN adapts the design and parts of the kernel of [chiLEAN / LeanCarta](https://github.com/maria-rcks/chiLEAN), which follows [leanvidhan](https://github.com/Kuberwastaken/leanvidhan). The text keeps the wording of the official editions and records editorial differences and deferred commencement dates. [Source gaps](docs/GAPS.md)

## Sources and license

Code and proofs are [Apache-2.0](LICENSE). The official French constitutional texts are public domain. The corpus uses DILA LEGI, the Conseil constitutionnel, the Sénat and the original *Journal officiel* facsimile. [Attribution and source licenses](NOTICE)
