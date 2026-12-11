# Référence technique de frLEAN

[English](REFERENCE.md)

frLEAN modélise la Constitution française de sa promulgation, le 4 octobre 1958, à la consolidation DILA du 10 mars 2024. Le texte en vigueur correspond à l’édition intégrale du Conseil constitutionnel consultée le 10 décembre 2026. [Manifeste](../data/MANIFEST.json)

| Élément | Valeur |
| --- | ---: |
| Lois de révision | 25 |
| Versions datées | 24 |
| Identifiants de dispositions dans l’historique | 140 |
| Dispositions du texte en vigueur | 108 articles, 17 titres et 1 préambule |
| Modifications historiques après normalisation | 370 |
| Mutations historiques rejetées | 2 005 sur 2 005 |
| Mutations d’ajustements d’édition rejetées | 72 sur 72 |
| Version de Lean | `leanprover/lean4:v4.36.0` |

## Corpus et dates

- `data/versions/YYYY-MM-DD.json` contient les articles, le préambule et les intitulés de titres dans l’ordre de chaque consolidation DILA. Chaque entrée porte son identifiant XML DILA. Les dates suivent les consolidations de la DILA. Le texte d’origine est daté de sa promulgation. Plusieurs lois de révision partagent une même date et deux consolidations ultérieures intègrent des dispositions différées.
- `data/current.json` contient le texte en vigueur du Conseil constitutionnel dans l’ordre de publication, y compris les numéros d’articles et les intitulés de titres. La note éditoriale entre crochets sous l’article 88-5 figure dans `annotations`.
- `data/revisions.json` recense les 25 lois du catalogue du Conseil. `data/instruments.json` contient des extraits d’actes officiels. `data/references.json` contient les trois textes auxquels renvoie le préambule, dans l’édition du Conseil.
- `data/original-jorf.json` consigne les lectures vérifiées dans le *Journal officiel* du 5 octobre 1958 et identifie les versions XML DILA qu’elles corrigent. `data/original-senat.json` contient la transcription du Sénat. `data/original-apparatus.json` reprend les visas et signatures de l’édition DILA. `data/never-effective.json` conserve les huit versions que la DILA marque `MODIFIE_MORT_NE`.
- `data/history.json` regroupe les textes normalisés, les séries de modifications exactes et les états de référence par disposition. Les tableaux `typography` et `edition_differences` indiquent les écarts typographiques écartés et les ajustements d’édition conservés. [Répertoire du corpus](../data/)

Pour une date donnée, l’extraction XML choisit les liens d’articles et de sections dont la date de début est atteinte et dont la date de fin est ultérieure. Elle conserve l’ordre du document et écarte les versions que la DILA marque comme jamais entrées en vigueur. Le manifeste enregistre les empreintes du fonds LEGI téléchargé, des pages web, du fac-similé du *Journal officiel* et des extraits JSON. Il désigne le fichier dans l’archive DILA où retrouver les identifiants d’articles. [Extraction des sources](../tools/fetch.py)

## Normalisation et modifications

Les entités HTML deviennent leurs caractères Unicode. Une ligne vide sépare les paragraphes. Les sauts de ligne explicites sont conservés. Les espaces en tête et en fin d’article sont retirés. Dans le document en vigueur, deux octets LF séparent les blocs de titres, les numéros et les corps des articles. Un LF termine le document. Les marqueurs éditoriaux et la note d’applicabilité de l’article 88-5 restent à part. [Extraction du texte](../tools/sources.py)

Avant la comparaison, le parseur applique les corrections vérifiées dans le texte imprimé de 1958. Chaque correction désigne les versions d’article DILA qui portent la même erreur de transcription. Le fragment à remplacer doit apparaître exactement une fois dans chaque version désignée. Les fichiers DILA bruts restent disponibles pour comparaison. [Lectures du texte de 1958](../data/original-jorf.json)

La comparaison historique reconnaît les différences de présentation, dont la casse, les espaces, les guillemets, les apostrophes, les accents sur les capitales et les ligatures. Le parseur propage la graphie la plus récente aux versions équivalentes qui la précèdent. Les changements de mots et de ponctuation significative restent dans l’historique, y compris lorsqu’ils accompagnent un changement de présentation. Les extraits d’origine accompagnent l’historique normalisé. Seize ajustements explicites sur huit dispositions réconcilient le dernier état DILA et l’édition du Conseil. [Normalisation et comparaison](../tools/parse.py)

Chaque remplacement contient une position en octets, les octets à retirer et les octets à insérer. La position part de zéro dans le texte UTF-8 obtenu après les opérations précédentes de la série. Un ajout exige que la disposition soit absente. Une abrogation vérifie l’intégralité du texte à retirer. Les identifiants suivent la numérotation publiée. Un même identifiant comme `a77` peut donc disparaître, puis revenir avec une autre disposition. [Noyau de l’historique](../FrLEAN/Kernel/History.lean)

## Constats et comptage des mots

`data/faults.json` contient les constats dans les deux langues. Une entrée **Lean** cite des extraits vérifiés par le noyau et, le cas échéant, un théorème nommé du modèle. Une entrée **Lecture** (`Read` dans les données) s’appuie sur des citations vérifiées pour établir un constat historique ou juridique. L’audit du corpus contrôle les citations dans les éditions indiquées. L’audit Lean vérifie la présence des théorèmes cités dans la bibliothèque compilée.

Le décompte retient les mots des dispositions entières qui régissent un événement achevé. Il porte actuellement sur l’article 76. L’article 77 confie encore des fonctions à la loi organique et reprend le tableau électoral de ce scrutin. Le nombre total de mots comprend le préambule et le corps des articles. Les intitulés, numéros d’articles et annotations éditoriales sont écartés. Un mot est un segment délimité par des espaces et qui contient une lettre ou un chiffre. Le graphique attribue chaque mot à la modification qui a écrit le premier octet UTF-8 de ce mot en dernier. Les octets introduits par les ajustements de l’édition du Conseil ont leur propre catégorie. [Décompte des dispositions](../data/spent.json) · [Générateur des graphiques](../tools/readme_assets.py)

## Interface Lean

`import FrLEAN` charge le corpus et ses preuves. Un article se désigne par `a` suivi du numéro, avec un tiret bas à la place du trait d’union. Le préambule se nomme `preamble`. Un titre a un nom tel que `title_XIII`. Les dates sont des entiers naturels au format `YYYYMMDD`.

```lean
import FrLEAN
open FrLEAN

#eval ((a6.on 19621109).join.map Text.words)
#eval ((a76.on 19950805).join.map Text.words)
#check replayEqualsOfficialCurrent
#check Amendment.congress_threshold
#check Citations.abortionFreedom
```

`Provision.on` renvoie `none` si la reconstitution est invalide, `some none` si la disposition est absente et `some (some text)` si elle est présente. Sur la période couverte, la fonction prend la dernière consolidation enregistrée à la date demandée ou avant. `versionOrders` donne l’ordre des dispositions pour chacune des 24 dates. `replayedCurrentBytes` et `officialCurrentBytes` contiennent les octets du document en vigueur. [Point d’entrée de la bibliothèque](../FrLEAN.lean)

## Ce que vérifie le noyau

- `allHistoriesExact` contrôle le texte d’origine et chaque nouvelle rédaction d’un article. Il vérifie dans l’ordre chaque série de modifications datées et rejette toute modification restante. `versionOrdersCoverEveryProvision` vérifie que l’ordre d’une version couvre exactement les articles et titres présents.
- `replayEqualsOfficialCurrent` prouve l’égalité des octets UTF-8 assemblés après application des ajustements d’édition. L’extraction indépendante du texte du Conseil fournit les intitulés, numéros et corps attendus.
- Le test de mutation altère une seule modification à la fois. Pour chaque modification historique, il essaie une suppression, un doublon et une date modifiée. Il essaie aussi une position ou des octets modifiés lorsque l’opération s’y prête. Les ajustements d’édition suivent les mêmes tests, à l’exception de la date.
- `HasQuote.bytes` établit l’égalité exacte d’une citation avec une tranche d’octets. `data/findings.json` fournit les citations. Les théorèmes générés enregistrent les positions et Lean vérifie les octets correspondants. Les modèles de règles encodent explicitement les clauses citées.
- `Audit.lean` contrôle les dépendances transitives des déclarations de frLEAN à des axiomes. Il autorise `propext`, `Classical.choice` et `Quot.sound`. [Audit des axiomes](../Audit.lean)

La preuve porte sur les transcriptions, dates et correspondances enregistrées dans le dépôt. L’authenticité des sources, le choix d’édition, l’extraction et les dates juridiques d’entrée en vigueur relèvent des documents officiels et des vérifications de provenance. [Limites connues](GAPS.fr.md)

## Site statique

`python3 site/build.py` produit le site dans `site/dist`. Le site se sert par HTTP. La racine contient l’interface anglaise et `/fr/` l’interface française. Les deux utilisent le même corpus. Le sélecteur de langue conserve la disposition et la date sélectionnées.

Le navigateur applique dans l’ordre les modifications aux octets UTF-8 d’origine. Pour une date donnée, il choisit la dernière consolidation enregistrée à cette date ou avant. Une option distincte affiche l’édition en vigueur du Conseil constitutionnel. L’historique regroupe les opérations exactes par date et renvoie aux lois de révision. Une adresse relative telle que `?article=a76&date=1998-07-21#reader` ouvre la disposition à la date indiquée.

`node tools/agree.mjs` génère le site, lance la reconstitution Lean et compare les octets UTF-8 produits par le moteur du navigateur pour chaque disposition à chaque date enregistrée. Il vérifie les absences, l’ordre des dispositions et le texte intégral en vigueur. Le déploiement des fichiers statiques utilise le jeton intégré de GitHub Pages. [Moteur JavaScript](../site/engine.js) · [Export Lean](../tools/ReplayExport.lean)

## Régénération

```bash
python3 tools/fetch.py
python3 tools/parse.py
python3 tools/gen_lean.py
python3 tools/readme_assets.py
lake build
bash tools/audit.sh
```

`tools/fetch.py` requiert un accès réseau et GNU tar. Il place le fonds DILA d’environ 1,2 Go dans `.cache/sources/` et extrait du stock les fichiers de la Constitution. L’option `--refresh-web` télécharge de nouveau les pages officielles. `tools/parse.py`, `tools/gen_lean.py` et `tools/readme_assets.py` acceptent `--check` pour comparer leur sortie aux fichiers du dépôt. [Manifeste des sources](../data/MANIFEST.json)
