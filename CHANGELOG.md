# Changelog

## 1.0.0 (en consultation, non publiée)

Version soumise aux partenaires ; les retours sont attendus avant le 18 décembre 2026. Elle remplace la version 0.1.0 publiée sur ce dépôt, et la version 0.2.0 proposée dans la PR #2, qui n'a pas été publiée. Ces changements sont cassants.

### Format

- Passage de Frictionless (Table Schema et Data Package) à JSON Schema, draft 2020-12 : `schema.json` (profil d'échange) et `diffusion.json` (profil de diffusion), déclarés dans `schemas.yml`.
- La spécification, `specification.md`, fait référence ; les fichiers JSON Schema en sont la forme machine.
- Un envoi de plusieurs objets est un tableau JSON ; le format JSON Lines, un objet par ligne, est aussi accepté.
- Retrait de `datapackage.json`, `projets-territoire/` et `collectivites/`.

### Modèle

- Deux objets : le projet et le financement. Un financement s'envoie dans son projet, ou seul avec la clé de son projet.
- La table des collectivités disparaît. Le porteur est identifié par son SIRET, son SIREN ou son RNA ; la collectivité dont le projet relève, par `collectiviteResponsableSiren`.
- Le lieu du projet est dans `implantation`, en codes préfixés `COM-`, `DEP-` ou `REG-`, jamais au siège du porteur.
- Le financement est aligné sur la base des aides : `aideId`, `financeur`, `instructeur`, `programme`, `formeAide`, `finalite`, et un statut commun en sept valeurs qui garde le libellé d'origine.
- Les montants sont en euros ; les coûts sont hors taxes et leur nom finit par `HT`.
- Les besoins plus spécifiques sont des modules : plans et fiches, programmes et contrats, plan de financement, labels, instruction, consortium, indicateurs.
- Le profil de diffusion décrit ce que l'API ajoute : provenances et leur apport, origines, ouverture de chaque ligne, bloc `instruction` réservé aux services de l'État, protection des personnes physiques et des porteurs de nature inconnue (`porteurProtection`), projets déduits d'un financement.
- Le §8 de la spécification donne la correspondance avec la v0.2, champ par champ.

### Listes de valeurs

- `reference-data/` contient les listes de valeurs de la v1, une par fichier CSV (`code`, `libelle`, `definition`).
- Les référentiels des compétences M57 et des leviers SGPE de la v0.1 sont retirés : ils relèvent des nomenclatures de classification tenues par l'API (§3.4 de la spécification). Ils restent disponibles dans le tag `v0.1.0`.

### Contrôles

- L'intégration continue vérifie les schémas, les exemples valides et invalides, la concordance des listes de valeurs avec les schémas, et la cohérence de la version.

## 0.1.0 (2025-04-28)

- Version initiale du schéma pour les projets et les collectivités
- Structure organisée avec des dossiers dédiés pour chaque entité (projets et collectivités)
- Fichiers CSV d'exemple pour les deux entités
- Intégration des référentiels comme ressources dans le data package
  - Référentiel des compétences des collectivités M57 (CSV et JSON)
  - Référentiel des leviers SGPE de la transition écologique (CSV)
- Schémas configurés pour utiliser les référentiels avec foreign keys appropriées
- Documentation complète de la structure et de l'utilisation
