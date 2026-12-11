# frLEAN reference

[Français](REFERENCE.fr.md)

frLEAN models the French Constitution from promulgation on 4 October 1958
through the DILA consolidation of 10 March 2024. The current text is the Conseil
constitutionnel's integral edition as consulted on 10 December 2026.
[Manifest](../data/MANIFEST.json)

| Quantity | Value |
| --- | ---: |
| Revision laws | 25 |
| Dated versions | 24 |
| Provision identifiers across the history | 140 |
| Current articles, titles and préambule | 108 articles, 17 titles, 1 préambule |
| Historical edits after normalization | 370 |
| Historical mutations rejected | 2,005 of 2,005 |
| Current-edition adjustment mutations rejected | 72 of 72 |
| Lean toolchain | `leanprover/lean4:v4.36.0` |

## Corpus and dates

- `data/versions/YYYY-MM-DD.json` contains an ordered list of dated DILA article
  bodies, the Préambule and title headings. Each row carries its DILA XML
  identifier. Dates follow DILA's consolidation, with the original represented
  on its promulgation date. Several revision laws share a date and two later
  consolidation dates incorporate deferred text.
- `data/current.json` contains the Conseil's ordered current text, including
  article labels and title headings. The bracketed editorial note on Art. 88-5
  is stored in `annotations`.
- `data/revisions.json` lists the 25 laws in the Conseil catalogue.
  `data/instruments.json` holds selected passages from supporting official
  instruments. `data/references.json` contains the three texts named in the
  Préambule, as published by the Conseil constitutionnel.
- `data/original-jorf.json` records readings verified against the 5 October
  1958 *Journal officiel* scan and identifies the DILA XML records they correct.
  `data/original-senat.json` contains the Sénat's independent transcription. `data/original-apparatus.json` holds the visas and signatures
  supplied by the DILA text version. `data/never-effective.json` preserves
  DILA's eight versions marked `MODIFIE_MORT_NE`.
- `data/history.json` contains normalized texts, exact edit batches and expected
  checkpoints by provision. Its `typography` and `edition_differences` arrays
  show which changes were suppressed or recorded as edition adjustments.
  [Corpus directory](../data/)

The XML extraction selects article and section links whose half-open dates
contain the requested day. It preserves their document order and skips entries
DILA marks as never effective. The manifest hashes the downloaded LEGI stock,
web pages, *Journal officiel* facsimile and JSON extracts. It names the DILA archive
member so the article IDs can be found in the stock. [Fetch implementation](../tools/fetch.py)

## Normalization and edits

HTML entities become their Unicode characters. Paragraphs have blank lines
between them and explicit line breaks remain newlines. Article bodies have no
outer whitespace. The current document joins title and label blocks and
article bodies with two LF bytes and adds one closing LF. Inline editorial
markers and the Art. 88-5 applicability note sit outside the current document's
constitutional text. [Text extraction](../tools/sources.py)

Before diffing, the parser applies the readings checked against the printed
1958 text. Each correction names the DILA article-version IDs that carry the
same transcription error. The parser requires each old fragment to appear
exactly once in the named record. The raw DILA files remain available for
comparison. [1958 readings](../data/original-jorf.json)

Historical comparisons recognize presentation differences such as casing,
spacing, quotation marks, apostrophe forms, capital accents and ligatures.
The parser projects the later spelling backward through consecutive equivalent
versions. It retains words and meaningful punctuation in mixed changes and
keeps the original source extracts alongside the normalized history. When
DILA and the Conseil diverge, 16 explicit edition adjustments across eight
provisions bridge the two current editions. [Normalization and diff](../tools/parse.py)

Each splice stores its byte position, the exact old bytes and the exact new
bytes. Positions are zero-based in the intermediate UTF-8 text after earlier
splices in that batch. Creation requires absence. Repeal checks the full old
text before removing it. Identifiers follow the printed number, so Art. 77
can be removed and later reintroduced with a different subject. [History kernel](../FrLEAN/Kernel/History.lean)

## Findings and word counts

`data/faults.json` is the findings catalogue. A **Lean** entry cites
kernel-checked quotations and any named model theorem. A **Read** entry uses
checked quotations to support a historical or legal reading. The corpus audit
checks the quotations in their specified editions. The Lean audit checks that
each cited model theorem exists in the compiled library.

The spent-text statistic counts the words of whole provisions that govern a
completed event. The current count covers Article 76. Article 77 still assigns
functions to the organic law and uses the electoral table from that vote.
The denominator includes the preamble and article bodies and excludes headings,
article labels and editorial annotations. A word is a whitespace-delimited
token containing a letter or digit. The era chart assigns each word to the
edit that last wrote its first UTF-8 byte. Bytes introduced by Conseil edition
adjustments have their own category. [Spent classification](../data/spent.json)
· [Figure generator](../tools/readme_assets.py)

## Lean interface

Import `FrLEAN`. Article identifiers use `a` plus the article number, with
underscores for hyphens. The Préambule is `preamble` and titles use names such
as `title_XIII`. Dates are natural numbers in `YYYYMMDD` form.

```lean
import FrLEAN
open FrLEAN

#eval ((a6.on 19621109).join.map Text.words)
#eval ((a76.on 19950805).join.map Text.words)
#check replayEqualsOfficialCurrent
#check Amendment.congress_threshold
#check Citations.abortionFreedom
```

`Provision.on` returns `none` on an invalid replay, `some none` for absence
and `some (some text)` for a present provision. On the covered timeline it
uses the latest recorded consolidated wording on or before that date.
`versionOrders` gives the provision order for each of the 24 dates. The
current document is available as `replayedCurrentBytes` and
`officialCurrentBytes`. [Public import](../FrLEAN.lean)

## What the kernel verifies

- `allHistoriesExact` checks each article against its original and each
  changed edition. It checks every dated batch in order and rejects leftover
  edits. `versionOrdersCoverEveryProvision` verifies that the version's
  provision list covers exactly the present articles and titles.
- `replayEqualsOfficialCurrent` proves equality of the assembled UTF-8 bytes
  after applying the recorded edition adjustments. The independently extracted
  Conseil text supplies each expected label and body.
- The mutation report replaces one edit at a time with an applicable
  corruption. For each historical edit the checker tests deletion,
  duplication and a changed date, plus changed offsets or bytes where
  applicable. Edition adjustments use the applicable mutations without
  date changes.
- `HasQuote.bytes` turns a quote witness into an exact byte-slice equality.
  `data/findings.json` supplies the exact text. The generated theorems use byte
  offsets and Lean verifies the bytes at those offsets. The rule models are
  explicit encodings of the cited clauses.
- `Audit.lean` checks the transitive axiom dependencies of declarations in
  the FrLEAN modules. It permits `propext`, `Classical.choice` and `Quot.sound`.
  [Axiom audit](../Audit.lean)

The proof starts from the committed transcriptions, dates and mappings.
The kernel establishes equality against those inputs. Source authenticity,
edition choice, extraction and legal commencement rely on the official
documents and the provenance checks. [Known gaps](GAPS.md)

## Static reader

`python3 site/build.py` writes `site/dist`. Serve that directory over HTTP.
The English edition is at the site root and French is at `fr/`. Both read
the same corpus. Switching languages preserves the selected provision and date.
The browser replays the original UTF-8 bytes and ordered edits. It uses the
latest consolidation on or before a chosen date, with a separate option for
the current Conseil edition. The change history groups exact operations by
date and links to the revision laws. A link such as
`?article=a76&date=1998-07-21#reader` opens that provision and date.

`node tools/agree.mjs` builds the same site, runs the Lean replay and compares
the browser engine's UTF-8 output for every provision at every recorded date.
It checks absences, provision order and the full current Conseil document.
The workflow deploys the static files using GitHub Pages' built-in token.
[JavaScript engine](../site/engine.js) · [Lean export](../tools/ReplayExport.lean)

## Regeneration

```bash
python3 tools/fetch.py
python3 tools/parse.py
python3 tools/gen_lean.py
python3 tools/readme_assets.py
lake build
bash tools/audit.sh
```

`tools/fetch.py` needs network access and GNU tar. It caches the roughly
1.2 GB DILA stock under `.cache/sources/` and extracts only the Constitution
subtree. Add `--refresh-web` to re-download the official web pages. The two
generation scripts accept `--check` to compare their output with the committed
files. [Source manifest](../data/MANIFEST.json)
