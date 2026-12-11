# Schéma commun des projets des collectivités et de leurs financements

Version 1.0.0, **en consultation** : elle n'est pas encore publiée. Les retours sont attendus avant le 18 décembre 2026, dans l'espace de retours indiqué dans le message d'invitation.

## Ce qu'est ce schéma

Le schéma décrit les projets des collectivités et leurs financements, pour que les plateformes qui les suivent, les instruisent ou les publient puissent les échanger. Il fixe le contrat entre ces plateformes et l'API Projets Collectivités : ce qu'une source envoie, ce que l'API sert, et avec quelles garanties.

Le périmètre est large : tout porteur, toute thématique. La transition écologique est une qualification du projet, pas un critère d'entrée.

La [spécification](specification.md) fait référence. Les fichiers JSON Schema en sont la forme machine.

## Pourquoi une v1

Les projets des collectivités et leurs financements sont dispersés entre de nombreuses plateformes : les outils où les collectivités suivent leurs projets, les démarches et l'instruction des financeurs, les listes publiées par l'État, les agences et l'Europe. Chacune a son format. Répondre à une question simple, « quels projets sur ce territoire, à quel stade, financés par qui ? », demande aujourd'hui de rapprocher ces sources à la main.

La v1 part de ce que les sources produisent réellement et de ce dont leurs utilisateurs ont besoin :

- deux objets seulement, un projet et ses financements ;
- un noyau léger, et des modules pour les besoins plus spécifiques ;
- un financement aligné sur la base des aides ;
- l'origine de chaque valeur, et une API qui n'invente aucune valeur ;
- un accès maîtrisé, ligne par ligne et champ par champ, et la protection des personnes physiques.

Chaque choix est justifié dans la spécification (« Pourquoi »).

## Les deux objets, les profils et les modules

| Couche | Contenu | Spécification | Fichier |
|---|---|---|---|
| Profil d'échange | Ce qu'une source envoie : un **projet**, avec ses financements imbriqués ; ou un **financement** seul, avec la clé de son projet. Les deux formes se valident. | §3 | `schema.json` |
| Modules | Blocs facultatifs du projet ou du financement. | §4 | `schema.json` |
| Profil de diffusion | Ce que l'API sert : un projet consolidé, plus ce que l'API ajoute (`provenances`, `origines`, `ouverture`, porteur calculé, nature, relations). Le bloc `instruction` n'est servi qu'aux services de l'État. | §5 | `diffusion.json` |

Les modules :

| Module | Dans le projet | Dans le financement | Statut |
|---|---|---|---|
| Plans et fiches (§4.2) | `plansTransition`, `fichesAction`, `plans`, `fiches` | `plan`, `fiche` | au contrat |
| Programmes et contrats (§4.3) | `participations` | | au contrat |
| Plan de financement (§4.4) | `plansFinancement`, `besoins` | `planFinancement` | au contrat |
| Labels (§4.5) | `labels` (aussi dans une fiche action) | | au contrat |
| Instruction (§4.6) | `instruction` | `instruction` | facultatif, servi aux seuls services de l'État |
| Consortium (§4.7) | `consortium` | | facultatif |
| Indicateurs (§4.8) | `indicateurs` | | facultatif, gardé en base et non servi ; champs à définir |

Règles communes aux deux profils :

- un champ vide est absent ou `null` ;
- un champ que le schéma ne décrit pas est accepté : une source n'a pas à trier ce qu'elle envoie (§1.2) ;
- les champs obligatoires (*) sont dans `required` ; « l'un des deux » (**), `aideId` ou `financeur`, est une règle `anyOf` ;
- formats : SIREN de 9 chiffres, SIRET de 14 chiffres, codes géographiques préfixés `COM-`, `DEP-` ou `REG-`, dates au format `AAAA-MM-JJ`, montants en euros en nombres entiers ;
- un envoi de plusieurs objets est un tableau JSON, que `schema.json` valide en entier ; le format JSON Lines, un objet par ligne, est aussi accepté, chaque ligne se validant seule (§3).

Quelques règles de la spécification ne s'expriment pas en JSON Schema et ne sont donc pas vérifiées par ces fichiers : un seul plan de financement par provenance, projet et type (§4.4) ; la stabilité des identifiants d'un envoi à l'autre ; le financeur d'une ligne d'autofinancement, qui est le porteur du projet (§3.2) ; la protection d'un bénéficiaire ou d'un membre de consortium personne physique ou de nature inconnue (§5.4) ; l'appartenance d'un code à son référentiel (§3.4).

## Fichiers du dépôt

| Fichier | Contenu |
|---|---|
| [`specification.md`](specification.md) | La spécification : architecture, vocabulaires, profil d'échange, modules, profil de diffusion, règles de lecture, évolution depuis la v0.2, questions aux partenaires. |
| [`schema.json`](schema.json) | Le profil d'échange en JSON Schema (draft 2020-12) : un projet ou un financement seul, avec les modules. Il contient aussi les définitions partagées (formats, listes de valeurs). |
| [`diffusion.json`](diffusion.json) | Le profil de diffusion en JSON Schema : un projet servi par l'API. Il reprend des définitions de `schema.json`. |
| [`schemas.yml`](schemas.yml) | La déclaration des schémas pour [schema.data.gouv.fr](https://schema.data.gouv.fr). |
| [`reference-data/`](reference-data) | Les listes de valeurs, une par fichier CSV (`code`, `libelle`, `definition`). |
| [`exemples/`](exemples) | Des exemples fictifs : un projet avec ses financements, un projet avec des modules, un financement seul, un financement sans projet, un financement rattaché à un plan, un envoi en tableau JSON (`envoi.json`) et en JSON Lines (`envoi.jsonl`) ; dans `exemples/diffusion/`, trois projets servis, dont une personne physique et un porteur de nature inconnue ; dans `exemples/invalides/`, des exemples qui doivent échouer, pour les tests. |
| [`scripts/valider_jsonl.py`](scripts/valider_jsonl.py) | La validation d'un fichier JSON Lines, ligne par ligne. |
| [`tests/verifier_depot.py`](tests/verifier_depot.py) | Les contrôles du dépôt : schémas, exemples, concordance des listes de valeurs. |
| [`.github/workflows/`](.github/workflows) | L'intégration continue : contrôles du dépôt et cohérence de la version. |
| [`CHANGELOG.md`](CHANGELOG.md) | Les changements d'une version à l'autre. |

Les identifiants, noms, montants et codes géographiques des exemples sont inventés. Les codes de référentiels qui y figurent (`exemple-etat`, `exemple-fonds-vert`…) sont illustratifs.

## Valider des données

Avec [check-jsonschema](https://github.com/python-jsonschema/check-jsonschema) :

```bash
pip install check-jsonschema
# un projet, un financement seul, ou un tableau de ces objets, envoyé par une source
check-jsonschema --schemafile schema.json mon-envoi.json
# un projet servi par l'API
check-jsonschema --schemafile diffusion.json projet-servi.json
```

Un fichier JSON Lines se valide ligne par ligne :

```bash
pip install jsonschema
python scripts/valider_jsonl.py mon-envoi.jsonl
```

`diffusion.json` fait référence à `schema.json` : gardez les deux fichiers dans le même dossier. Tout validateur JSON Schema qui gère le draft 2020-12 convient aussi.

Pour lancer tous les contrôles du dépôt :

```bash
pip install -r requirements.txt
python tests/verifier_depot.py
python .github/workflows/assert_version.py
```

## Listes de valeurs et référentiels

Les listes de valeurs fixées par la spécification sont dans `reference-data/`. Elles concordent avec les `enum` de `schema.json` et de `diffusion.json` ; l'intégration continue le vérifie.

| Fichier | Champ | Spécification |
|---|---|---|
| `statut-financement.csv` | `statut` d'un financement | §3.3 |
| `forme-aide.csv` | `formeAide` | §3.2 |
| `finalite.csv` | `finalite` | §3.2 |
| `phase.csv`, `phase-statut.csv` | `phase`, `phaseStatut` | §3.1 |
| `origine.csv` | `origine` ; `Calculé` n'existe que dans le profil de diffusion | §2 |
| `ouverture.csv` | `ouverture` ; une ligne `bloque` n'est jamais servie | §2, §5.3 |
| `statut-lien.csv` | `statutLien` | §2 |
| `statut-plan.csv`, `role-porteur-plan.csv`, `statut-fiche-action.csv` | plans et fiches action | §4.2 |
| `statut-participation.csv` | `statut` d'une participation | §4.3 |
| `type-plan-financement.csv` | `typePlan` d'un plan de financement | §4.4 |
| `nomenclature-label.csv`, `axe-budget-vert.csv`, `valeur-budget-vert.csv` | `nomenclature`, `code` (axe Budget vert) et `valeur` d'un label | §4.5 |
| `base-budget.csv`, `etat-engagement.csv`, `motif-cloture.csv` | module Instruction | §4.6 |
| `role-membre-consortium.csv` | `role` d'un membre | §4.7 |
| `nature-projet.csv`, `type-acteur.csv`, `type-relation.csv`, `apport.csv`, `porteur-protection.csv` | profil de diffusion | §5.1, §5.4, §3.4 |

Les référentiels tenus par l'API ne sont pas copiés ici (§3.4) : provenances, organismes (financeurs et instructeurs), programmes de financement, catégories juridiques, types de plan, programmes et contrats, nomenclatures de classification. Chacun a sa propre version, indépendante de celle du schéma. Le schéma vérifie la forme de ces codes, pas leur valeur. La spécification prévoit leur publication avec le noyau ; leur adresse sera indiquée ici. Les nomenclatures des thématiques, des sites, des interventions et des leviers sont déjà consultables sur l'API : [thématiques](https://api.collectivites.beta.gouv.fr/referentiel/v1/thematiques), [sites](https://api.collectivites.beta.gouv.fr/referentiel/v1/sites), [interventions](https://api.collectivites.beta.gouv.fr/referentiel/v1/interventions), [leviers](https://api.collectivites.beta.gouv.fr/referentiel/v1/leviers).

## Vocabulaire commun

Les définitions des termes (projet, plan, fiche action, financement…) sont publiées sur le [vocabulaire commun](https://api.collectivites.beta.gouv.fr/ressources/vocabulaire) de l'API Projets Collectivités. La spécification ne les répète pas.

## Consultation

La version 1.0.0 est soumise aux partenaires. Les retours sont attendus avant le 18 décembre 2026, dans l'espace de retours indiqué dans le message d'invitation. Les questions posées aux partenaires sont au §9 de la spécification.

## Versions précédentes

- **0.1.0** (avril 2025), au format Frictionless (`datapackage.json`, tables `projets-territoire` et `collectivites`, référentiels des compétences M57 et des leviers SGPE) : conservée dans le tag [`v0.1.0`](https://github.com/betagouv/schema-projet-collectivites-transition-ecologique/tree/v0.1.0).
- **0.2.0**, proposée en mars 2026 dans la [PR #2](https://github.com/betagouv/schema-projet-collectivites-transition-ecologique/pull/2) (quatre tables : plans de transition, fiches action, projets opérationnels, financements), n'a pas été publiée. La v1 la remplace ; le §8 de la spécification donne la correspondance champ par champ.

## Licence

Les schémas et la documentation sont sous [Licence Ouverte Etalab 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
