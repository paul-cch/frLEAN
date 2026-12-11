# Source gaps and edition decisions

[Français](GAPS.fr.md)

## Access and coverage

- The Légifrance consolidated page and the original `jo_pdf.do` endpoint
  returned HTTP 403 to scripted requests from the build machine. The dated
  corpus comes from the pinned DILA LEGI stock for `LEGITEXT000006071194`.
  The Conseil lists 25 revision laws and all 25 appear in the replay. The 24
  dated states include the original, shared dates for laws promulgated
  together and two dates when deferred 2008 wording appears.
  [Légifrance](https://www.legifrance.gouv.fr/loda/id/LEGITEXT000006071194/)
  · [DILA stock](https://echanges.dila.gouv.fr/OPENDATA/LEGI/)
  · [Conseil revision list](https://www.conseil-constitutionnel.fr/rubrique-principale/les-revisions-constitutionnelles)
- A DILA version date identifies its consolidation, which can record new
  wording before the relevant legal commencement. DILA displays the 1993
  Art. 65 and Title X wording on 28 July 1993. Art. 93 conditions its entry
  into force on organic laws. DILA similarly displays the 2008 Art. 61-1
  wording in July 2008, while Art. 46(I) of that revision defers it to
  implementing legislation. Consult the implementing laws for commencement
  dates.
  [Official commencement passages](../data/instruments.json)
- Eight DILA article versions are flagged `MODIFIE_MORT_NE`. They include the
  Treaty establishing a Constitution for Europe text contingent on a treaty
  that never entered into force and superseded Lisbon-era drafts. These
  records remain available with their original XML dates, including the
  placeholder `2222-02-22`. The replay includes the effective versions.
  [Excluded records](../data/never-effective.json)
  · [2005 revision text](https://www.conseil-constitutionnel.fr/les-revisions-constitutionnelles/revisions-constitutionnelles-de-mars-2005)
  · [2008 Lisbon revision text](https://www.conseil-constitutionnel.fr/les-revisions-constitutionnelles/loi-constitutionnelle-n-2008-103-du-4-fevrier-2008)

## The 1958 publication

- The replay starts on 4 October 1958, the date of promulgation. The first
  DILA interval begins on publication, 5 October. A microfilm scan of that
  day's *Journal officiel*, issue 234, shows the Constitution and signatures
  on printed pages 9151–9173. The review used the page images. DILA's raw
  extract and the Sénat's independent transcription remain available.
  [Facsimile, p. 9151](https://archive.org/details/sim_journal-officiel-de-la-republique-francaise_1958-10-05_234/page/n2/mode/1up)
  · [DILA version](../data/versions/1958-10-04.json)
  · [Sénat version](../data/original-senat.json)
- The scan confirms « tels qu'ils ont été définis » in the Préambule and
  « ou la déclaration » in Art. 7. Art. 12 reads « au plus après » and
  « des périodes prévues pour les sessions ordinaires ». Art. 72 has
  « conditions prévues par la loi » and « a la charge ». Art. 88 has
  « peuvent conclure ». The scan also confirms DILA's wording on the disputed
  phrases in Arts. 34, 53 and 65 and the original « menacés » in Art. 16.
  [Readings by printed page](../data/original-jorf.json)
- The 1992 and July 1993 laws renumbered the transitional title. The replay
  keeps the original wording of Arts. 90–92 through those versions, including
  « en fonction », « seront mises en place » and « par ordonnances ayant force
  de loi ». The raw DILA extracts preserve the alternate readings.
  [1992 law](https://www.conseil-constitutionnel.fr/les-revisions-constitutionnelles/loi-constitutionnelle-n-92-554-du-25-juin-1992)
  · [1993 law](https://www.conseil-constitutionnel.fr/les-revisions-constitutionnelles/loi-constitutionnelle-n-93-952-du-27-juillet-1993)

## Edition differences

- A dated diff records changes in DILA's transcription. A revision-law number
  identifies the instrument associated with the consolidation date and the
  affected provision. Some batches include ancillary transcription differences.
  The archived LEGI snapshots retain the source readings. After the facsimile
  corrections, the comparison folds eight typography-only updates.
  [Edition differences](../data/history.json)
- The Conseil current text is the byte-exact endpoint. Eight provisions
  require textual or punctuation adjustments from the normalized DILA final
  version. The title of Title VI is « DES TRAITÉS INTERNATIONAUX » on the
  Conseil's page and « Des traités et accords internationaux » in DILA.
  DILA preserves « menacés » in Art. 16 and explains the spelling in a note.
  The Conseil prints « menacées ». frLEAN removes the DILA note marker from
  the historical article body and records the spelling adjustment separately
  from the 2008 review amendment. [DILA endpoint](../data/versions/2024-03-10.json)
  · [Conseil endpoint](../data/current.json)
  · [Source page](https://www.conseil-constitutionnel.fr/le-bloc-de-constitutionnalite/texte-integral-de-la-constitution-du-4-octobre-1958-en-vigueur)
- The Conseil's bracketed annotation under Art. 88-5 describes an
  applicability rule from Art. 47(III) of revision 2008-724. It is preserved
  in `data/current.json` as an annotation. The reference texts contain the
  published 1789 declaration, 1946 preamble and 2004 environmental charter.
  Additional sources of constitutional doctrine, including the PFRLR named
  in the 1946 preamble, are outside the replay. [2008 revision text](https://www.conseil-constitutionnel.fr/les-revisions-constitutionnelles/loi-constitutionnelle-n-2008-724-du-23-juillet-2008)
  · [Cited texts](../data/references.json)
