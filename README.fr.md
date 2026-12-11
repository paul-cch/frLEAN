<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" width="360" alt="frLEAN">
  </picture>
</p>

<p align="center">
  La Constitution française du 4 octobre 1958 et toutes ses révisions, vérifiées en <a href="https://lean-lang.org">Lean</a>.
</p>

<p align="center">
  <a href="https://paul-cch.github.io/frLEAN/fr/">Consulter la Constitution</a> · <a href="README.md" lang="en">English</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/tiles-fr-dark.svg">
  <img src="assets/tiles-fr-light.svg" width="840" alt="Part du texte dont l’objet est épuisé, lois de révision, versions datées et modifications vérifiées">
</picture>

[![Vérifications automatiques](https://github.com/paul-cch/frLEAN/actions/workflows/ci.yml/badge.svg)](https://github.com/paul-cch/frLEAN/actions/workflows/ci.yml)

## Ce que révèle le texte

### La Constitution prévoit encore un vote qui a déjà eu lieu

L’article 76 appelle la population de la Nouvelle-Calédonie à se prononcer sur l’accord de Nouméa « avant le 31 décembre 1998 ». Il fixe toujours les conditions d’électorat et d’organisation du scrutin. Le Conseil constitutionnel indique que le vote a eu lieu le 8 novembre 1998 et que l’accord a été approuvé. **Lecture** · [Article 76](FrLEAN/Cases/Transitional.lean) · [Décision n° 99-410 DC](https://www.conseil-constitutionnel.fr/decision/1999/99410DC.htm)

L’article 77 reprend le tableau électoral établi pour ce scrutin afin de définir le corps électoral des assemblées de Nouvelle-Calédonie. Le décompte porte sur la consultation achevée que régit l’article 76. **Lean** pour le libellé · [Titre XIII](data/current.json)

<!-- spent-summary:start -->
**0,77 % du texte en vigueur** (83 mots sur 10 787) relèvent de dispositions dont l’objet est épuisé.
<!-- spent-summary:end -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/text-fr-dark.svg">
  <img src="assets/text-fr-light.svg" width="840" alt="Part du texte dont l’objet est épuisé et répartition des mots en vigueur par période de révision">
</picture>

### Les procédures comportent des exceptions et des limites

- **La révision de 1962 est passée par l’article 11.** L’article 89 exige un vote des deux assemblées en termes identiques. Le décret de 1962 invoque l’article 11 et la révision inscrit à l’article 6 l’élection présidentielle au suffrage universel direct. Lean vérifie le décret et le changement de rédaction. Un nouvel usage de cette procédure soulève une question juridique distincte. **Lecture** · [Modèle de révision](FrLEAN/Model/Amendment.lean)
- **L’examen des pouvoirs exceptionnels peut se poursuivre après 60 jours.** L’article 16 permet une saisine après 30 jours et prévoit un examen de plein droit à 60 jours, puis au-delà. Le Conseil vérifie si les conditions demeurent réunies et rend un avis public. **Lean** · [Pouvoirs exceptionnels](FrLEAN/Cases/Emergency.lean)
- **La limite du 49.3 par session dépend du type de texte.** L’article distingue les projets de loi de finances et de financement de la sécurité sociale. Il permet ensuite d’y recourir pour « un autre projet ou une proposition de loi par session ». **Lean** · [Responsabilité du Gouvernement](FrLEAN/Cases/Confidence.lean)
- **La vacance de la présidence suspend certaines procédures.** L’article 7 suspend l’application des articles 49, 50 et 89 pendant la vacance. Il exclut aussi le référendum et la dissolution des pouvoirs exercés par intérim. **Lean** · [Présidence](FrLEAN/Cases/Presidency.lean)
- **La durée du mandat a diminué avant que les mandats consécutifs soient limités.** L’élection au suffrage universel direct a conservé le septennat en 1962. La révision de 2000 a instauré le quinquennat. La révision de 2008 a limité à deux le nombre de mandats consécutifs. **Lean** · [Présidence](FrLEAN/Cases/Presidency.lean)
- **Un même numéro d’article a servi à deux dispositions.** L’article 77 relevait du titre sur la Communauté. Abrogé en 1995, il a reparu en 1998 pour la Nouvelle-Calédonie. L’article premier a perdu sa mention de la Communauté en 1995. **Lean** · [Dispositions transitoires](FrLEAN/Cases/Transitional.lean)

**Lean** signale une citation ou une propriété du modèle vérifiée par le noyau. **Lecture** signale un constat historique ou juridique étayé par des citations vérifiées. Le catalogue est plus restreint que celui de chiLEAN. Le projet est destiné à la recherche et à l’enseignement. Il ne fournit aucun conseil juridique. [Tous les constats et leurs sources](https://paul-cch.github.io/frLEAN/fr/#findings)

## Comment ça marche

Les versions datées de la DILA fournissent l’historique. Des lectures vérifiées dans le *Journal officiel* corrigent le texte de départ. Le parseur traduit chaque modification en opération exacte sur les octets UTF-8. Lean vérifie les versions intermédiaires et prouve que le résultat correspond octet pour octet au texte en vigueur du Conseil constitutionnel. Des tests de mutation vérifient que le noyau rejette des modifications altérées. [Référence technique](docs/REFERENCE.fr.md)

## Utiliser le projet

[Consulter la Constitution en ligne](https://paul-cch.github.io/frLEAN/fr/).

Installez elan et Python. La comparaison entre Lean et JavaScript requiert aussi Node.

```bash
lake build
bash tools/audit.sh
node tools/agree.mjs
```

La commande de comparaison génère le site et vérifie que JavaScript et Lean produisent le même texte à chaque date enregistrée. Pour générer et servir le site en local, exécutez les commandes suivantes.

```bash
python3 site/build.py
python3 -m http.server --directory site/dist
```

Ouvrez [l’édition française en local](http://localhost:8000/fr/). La compilation et l’audit fonctionnent hors ligne une fois la version de Lean indiquée dans `lean-toolchain` installée. [Manifeste des sources](data/MANIFEST.json)

## Origine du projet

frLEAN reprend la conception et des parties du noyau de [chiLEAN / LeanCarta](https://github.com/maria-rcks/chiLEAN), lui-même inspiré de [leanvidhan](https://github.com/Kuberwastaken/leanvidhan). Le corpus reprend les textes officiels et documente les écarts entre éditions ainsi que les entrées en vigueur différées. [Limites des sources](docs/GAPS.fr.md)

## Sources et licences

Le code et les preuves sont sous [licence Apache 2.0](LICENSE). Les textes constitutionnels officiels français relèvent du domaine public. Le corpus s’appuie sur le fonds LEGI de la DILA, le Conseil constitutionnel, le Sénat et le fac-similé du *Journal officiel*. [Attributions et licences des sources](NOTICE)
