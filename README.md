# frLEAN

The French Constitution of 4 October 1958 as a Lean 4 program. Lean's kernel
replays **370 edits across 24 dated versions**, covering all **25 revision
laws**. It then checks the result byte for byte against the current integral
text published by the Conseil constitutionnel. [Corpus and proof details](docs/REFERENCE.md)

The replay starts from DILA's 1958 transcription with corrections verified
against the 5 October 1958 *Journal officiel*, issue 234. The source record
gives the printed pages and the readings used to resolve differences.
[Original issue facsimile](https://archive.org/details/sim_journal-officiel-de-la-republique-francaise_1958-10-05_234)
· [1958 readings](data/original-jorf.json)

## What the text says

| Provision | Checked in Lean | Reading |
| --- | --- | --- |
| **Art. 89** | Both chambers must vote « en termes identiques ». The Congrès threshold is « trois cinquièmes des suffrages exprimés ». | The approval model allows either initiative to go to referendum. It limits the Congrès option to a government project submitted by the President. [Amendment model](FrLEAN/Model/Amendment.lean) |
| **Arts. 11 and 6, 1962** | The referendum decree invokes « l'article 11 de la Constitution ». The resulting Art. 6 reads « élu pour sept ans au suffrage universel direct ». | Charles de Gaulle used Art. 11 for this revision. The theorem establishes the documented route and change in wording. [Official decree extract](data/instruments.json) |
| **Art. 16** | The 2008 edition adds referral « Après trente jours » and review « de plein droit » at sixty days and beyond. The original emergency conditions and dissolution bar are also quoted. | These are review thresholds. The text describes a public opinion on whether the conditions still hold. [Emergency powers](FrLEAN/Cases/Emergency.lean) |
| **Art. 49.3** | From 1 March 2009, the text names finance and social security financing bills and allows « un autre projet ou une proposition de loi par session ». | The session model allows one use in the other-bill category. The censure provision remains in the same paragraph. [Confidence motions](FrLEAN/Cases/Confidence.lean) |
| **Communauté and New Caledonia** | The Communauté title moved from XII to XIII in 1993 and disappeared in 1995. Art. 1 loses « Communauté ». Today's Art. 76 still reads « avant le 31 décembre 1998 ». | The Art. 76 deadline has passed. Art. 77 still sets out what the organic law determines, and Art. 72-3 still points to Title XIII. [Transitional provisions](FrLEAN/Cases/Transitional.lean) |
| **Préambule and Art. 34** | The Préambule names the 1789 declaration, the 1946 preamble and the 2004 environmental charter. In 2024, Art. 34 gained « la liberté garantie à la femme d’avoir recours à une interruption volontaire de grossesse ». | The three cited texts are included in full, with sample quotations verified by Lean. [Rights and references](FrLEAN/Cases/Rights.lean) |

The quotations and their dates are in [data/findings.json](data/findings.json).
The findings distinguish the wording, the behavior of the models and historical
interpretation. frLEAN is for research and education and provides no legal advice.

## How it works

1. [tools/fetch.py](tools/fetch.py) downloads the DILA LEGI stock and the Conseil's
   current text, revision pages and cited texts. It also checks the facsimile's
   hash and records the sources for the dated versions. [Source manifest](data/MANIFEST.json)
2. [tools/parse.py](tools/parse.py) diffs consecutive versions into article-level
   creations, splices and repeals. It applies the verified 1958 readings, folds
   eight typography-only transitions and records current edition differences. [Edition gaps](docs/GAPS.md)
3. [tools/gen_lean.py](tools/gen_lean.py) emits Lean definitions whose text
   elaborates to UTF-8 byte counts and base-256 natural numbers. The kernel checks
   each splice and every dated checkpoint. [Replay theorem](FrLEAN/Constitution.lean)
4. The kernel rejects **2,005 of 2,005** historical mutations and **72 of 72**
   mutations of the current-edition adjustments. Historical mutations include
   omissions, duplication, date shifts, offset shifts and changed bytes. [Mutation proofs](FrLEAN/MutationReport.lean)

## Run it

You need [elan](https://github.com/leanprover/elan), Python 3.11+ and
[ripgrep](https://github.com/BurntSushi/ripgrep).

```bash
lake build
bash tools/audit.sh
```

The build and audit use the committed corpus and run offline once the pinned
toolchain is installed. The audit checks generated files, rejects `sorry` and
`native_decide`, and verifies that proof dependencies use only Lean's standard
axioms. [Reference](docs/REFERENCE.md)

## Sources and license

The code is [Apache-2.0](LICENSE). The official French constitutional texts are
public domain. frLEAN adapts the design and parts of the kernel of
[chiLEAN / LeanCarta](https://github.com/maria-rcks/chiLEAN), which follows
[leanvidhan](https://github.com/Kuberwastaken/leanvidhan). [Attribution and source licenses](NOTICE)
