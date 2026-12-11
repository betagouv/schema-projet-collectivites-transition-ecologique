# Schéma commun des projets des collectivités, v1

Spécification du schéma commun des projets des collectivités et de leurs financements. Cette version est soumise aux partenaires : les retours sont attendus avant le 18 décembre 2026. Elle remplace la v0.2 (voir §8).

Le vocabulaire commun (définition des termes : projet, plan, fiche action, financement…) est publié sur [api.collectivites.beta.gouv.fr/ressources/vocabulaire](https://api.collectivites.beta.gouv.fr/ressources/vocabulaire). Ce document ne le répète pas ; il fixe les champs, les listes de valeurs et les règles.

Chaque choix est suivi de sa justification (« Pourquoi »).

## 1. Architecture et principes

### 1.1 Les couches

| Couche | Pour qui | Contenu | Où c'est écrit |
|---|---|---|---|
| Dictionnaire | tous | définitions, vocabulaires, référentiels | §2 et §3.4 |
| Profil d'échange (le noyau) | les producteurs : MEC, ADEME, agences de l'eau, financeurs | un projet, un financement | §3 |
| Modules | ceux qui en ont l'usage | labels, plans et fiches, programmes et contrats, plan de financement (au contrat) ; instruction, consortium, indicateurs, opérations filles (facultatifs) | §4 |
| Profil de diffusion | les consommateurs : Turgot, SGPE, TeT, MEC | le noyau, plus ce que l'API ajoute | §5 |
| Modèle de la base | l'équipe de l'API | tout le reste | §7 |

Pourquoi : un producteur ne doit connaître que deux objets, le projet et le financement. L'API sert déjà un projet avec ses financements à l'intérieur, et JSON Schema accepte cette imbrication : il n'y a pas de raison d'imposer des tables séparées. Un format machine en JSON Schema exprime en outre les règles entre champs ; l'OpenAPI 3.1 de l'API le reprend tel quel.

### 1.2 Trois règles de tri

1. **Un champ entre dans le profil d'échange seulement si une source le produit.** Une valeur calculée par l'API (nature, labels, type d'acteur, rapprochement) va dans le profil de diffusion ou reste interne. Pourquoi : un champ obligatoire que seule l'API peut remplir ne peut pas être demandé à un partenaire.
2. **Un module entre dans le contrat quand un producteur et un usage sont identifiés.** Avant, sa donnée peut être reçue ; elle est alors gardée dans la base. Un usage qui se déclare plus tard déclenche la publication du module, et l'API sert alors aussi ce qui est déjà en base. Pourquoi : le contrat ne s'alourdit pas de modules sans utilisateur, et aucune donnée n'est perdue en attendant.
3. **Rien n'est perdu** : ce qui sort du contrat reste dans la base et dans l'ETL (§7). Pourquoi : une source qui envoie plus que le contrat n'a pas à trier ; un usage futur retrouve la donnée.

### 1.3 Principes

- **Un champ, un sens.** Jamais un champ dont le sens dépend d'un autre (montants, références, dates). Pourquoi : un consommateur ne doit pas deviner l'interprétation d'une valeur.
- **Montants en euros ; l'unité fiscale est dans le nom du champ.** Les coûts, budgets et assiettes sont hors taxes et leur nom finit par `HT` (`budgetPrevisionnelHT`, `assietteEligibleHT`, `montantDepensesHT`). Les montants d'aide (`montantDemande`, `montantAttribue`, `montantPaye`) ne portent pas de TVA et n'ont pas de suffixe. Pourquoi : toutes les sources vérifiées fournissent des montants hors taxes (DUN, API Fonds vert, MEC, listes publiées, TeT). Si une source apporte un coût TTC, un champ suffixé `TTC` s'ajoute (évolution mineure) ; on ne convertit jamais vers HT. Les quantités qui ne sont pas des euros (ETP) n'entrent pas dans les champs de montant. Les montants en francs Pacifique sont convertis en euros à l'ingestion, à la parité légale (1 000 XPF = 8,38 €) ; le montant d'origine reste dans la source ; il n'y a pas de champ devise.
- **Le périmètre est large, la couverture est déclarée.** Tout porteur, toute thématique : la transition écologique est une qualification, pas un critère d'entrée. Chaque provenance déclare ce qu'elle couvre (§3.4, §6). Pourquoi : une absence ne veut rien dire tant qu'on ne sait pas ce que la source couvre.
- **Toute valeur qui n'est pas publiée telle quelle par la source dit son origine** (§2). Pourquoi : un consommateur doit distinguer ce que dit la source de ce que l'API déduit.
- **L'API n'invente pas de valeur.** Elle complète des valeurs depuis des référentiels (SIRENE, géographie) et déduit des objets, par exemple un projet depuis un financement, en le disant (`Calculé`) ; elle ne produit pas une valeur qu'aucune source ni aucun référentiel ne donne (pas de date ni de paiement tirés d'un autre champ). Une valeur inconnue reste vide. Exception : la phase d'un projet peut être déduite du détail de ses financements (`Étude` ou `Opération`, origine `Calculé`), sans jamais remplacer une phase plus avancée donnée par la source. Elle n'est jamais déduite du statut d'un dossier de financement : un dossier refusé ou classé sans suite ne dit rien de l'avancement du projet. Pourquoi : le détail des financements (une étude payée, des travaux engagés) est un fait ; le statut d'un dossier est une décision administrative.
- **Un financement peut être envoyé dans son projet ou à part**, avec la clé du projet ; les deux formes se valident. Pourquoi : certaines sources ne connaissent aucun projet.

## 2. Vocabulaires du dictionnaire

- **`origine`** : `Déclaré` (saisi par le porteur : MEC, formulaire de demande), `Instruit` (établi par un service instructeur : annotations de la DUN, décision), `Publié` (publié par le financeur ou l'autorité : open data, API d'un financeur). `Calculé` (déduit par l'API : rapprochement, correspondance, classification) n'existe que dans le profil de diffusion. Pourquoi : quatre valeurs suffisent à dire qui répond de la donnée ; `Calculé` est réservé à l'API parce qu'aucun producteur ne le produit.
- **`confiance`** : nombre de 0 à 1, porté seulement par les valeurs d'un classifieur : la nature du projet (`natureObjetConfiance`), les labels (`confiance` d'une classification) et le motif de clôture (`motifClotureConfiance`). Toute autre valeur `Calculé` porte sa provenance et son origine, sans confiance. Pourquoi : un classifieur donne une probabilité ; un calcul déterministe (un type d'acteur lu dans SIRENE) n'en a pas.
- **`statutLien`** (tout lien proposé par rapprochement) : `Proposé`, `Confirmé`, `Infirmé`. Un lien déclaré par une source est `Confirmé` d'emblée. Pourquoi : un lien déduit doit pouvoir être validé ou rejeté sans disparaître.
- **`ouverture`** (chaque ligne de chaque ressource) : `ouvert` (publiable en open data), `public_sans_licence` (public mais sans licence de réutilisation), `interne` (réservé aux services de l'État habilités), `bloque` (servi à personne). Voir §5.3.
- **`statut` d'un financement** : `Envisagé`, `Déposé`, `En instruction`, `Obtenu`, `Refusé`, `Abandonné`, `Annulé`. Définitions, correspondances par source et règle « sans suite » au §3.3.
- **Rôles des organismes d'une aide**, alignés sur le schéma des aides : le **financeur** apporte les fonds (pour un fonds européen géré en région, l'Union européenne) ; l'**instructeur** instruit le dossier et décide (la région pour ce fonds européen, l'ADEME pour une aide France 2030 qu'elle opère) ; le **bénéficiaire** reçoit l'aide. Pourquoi : les deux schémas partagent les mêmes rôles pour que les référentiels soient communs.
- **« Porteur »** désigne toujours le porteur du projet. Dans la base des aides, le « porteur d'une aide » est l'organisme qui la gère : ici, c'est le financeur ou l'instructeur.
- **Programme de financement** (France 2030, Fonds vert, DETR, FEDER…) : l'enveloppe dont relève l'aide. À ne pas confondre avec les **programmes d'accompagnement et contrats** (CRTE, PVD, ACV, Villages d'avenir), qui relèvent du module Programmes et contrats (§4.3).

## 3. Profil d'échange (le noyau)

Le noyau définit les deux objets qu'une source peut envoyer : des projets, des financements, ou les deux. Un projet sans financement, au stade idée par exemple, est un envoi complet. Un envoi de plusieurs objets est un tableau JSON dont chaque élément est un projet ou un financement seul ; le format JSON Lines, un objet par ligne, est aussi accepté. Pourquoi : un tableau se valide en entier avec le schéma ; JSON Lines convient aux gros volumes, chaque ligne se validant seule. Les champs marqués * sont obligatoires ; pour deux champs marqués **, l'un des deux au moins est obligatoire.

### 3.1 Projet

Un projet est une opération concrète, portée et localisée, quelle que soit sa phase et qu'il soit financé ou non. L'élaboration d'un plan (un PCAET par exemple) est un projet. Pourquoi : le financement est un jalon de la vie d'un projet, pas la condition de son existence ; sinon les projets en idée ou en étude, que les partenaires suivent, seraient exclus.

**Diagnostic et projet.** Un diagnostic qui a son propre plan de financement est une entrée à part, reliée au projet qu'il prépare par la relation `prepare` (§5.1). Sans plan de financement dédié, le diagnostic est une étape du projet et reste dans son entrée. Quand une source suit un même objet de l'idée au diagnostic puis à l'opérationnel (MEC), l'ETL peut devoir le découper en deux entrées. Un diagnostic et le projet qu'il prépare ne sont jamais fusionnés au rapprochement ; le coût complet d'une opération se calcule à la lecture, sur la chaîne `prepare`. Pourquoi : un diagnostic financé séparément a son propre budget et son propre calendrier ; les fusionner fausserait les totaux et les phases.

| Champ | Type | Définition | Pourquoi |
|---|---|---|---|
| `provenance`* | code | référentiel des provenances (§3.4) | avec `idSource`, la clé que toute source connaît |
| `idSource`* | texte | identifiant du projet dans la source, stable d'un envoi à l'autre | sans stabilité, l'API ne reconnaît plus la donnée déjà reçue |
| `numeroProjet` | texte | numéro d'immatriculation attribué par le registre, quand il existe | une source qui le connaît peut l'envoyer ; sinon l'API l'attribue |
| `nom`* | texte | intitulé | le minimum pour identifier un projet |
| `description` | texte | | |
| `porteurSiret` | texte | SIRET du porteur | rattache le projet à son porteur et à SIRENE |
| `porteurSiren` | texte | SIREN du porteur, quel que soit son type ; donné par la source quand elle n'a que lui | certaines sources n'ont pas le SIRET ; c'est la clé de regroupement par porteur |
| `porteurRna` | texte | numéro RNA d'une association sans SIRET | les associations sans SIRET n'ont pas d'autre identifiant |
| `implantation` | liste de codes | lieux où le projet est physiquement situé, au niveau le plus fin connu, en codes géographiques préfixés comme dans la base des aides : `COM-` (commune), `DEP-` (département), `REG-` (région). Jamais le siège du porteur. Vide si le lieu est inconnu | un seul champ couvre un lieu connu seulement à la région ; le siège du porteur n'est pas le lieu du projet |
| `localisations` | liste | lieux précis, quand la source les connaît : une liste de points, chacun avec `adresse`, `banId`, `rnbId` (bâtiment), `uai` (établissement scolaire), `latitude`, `longitude`, `origine`. L'ETL complète un point quand le lieu se déduit sans doute possible du nom du projet (origine `Calculé`). Jamais servie pour un porteur personne physique ni de nature inconnue (§5.4) | un usage est nommé (zonages, Natura 2000) ; MEC en fournit déjà |
| `phase` | liste | `Idée`, `Étude`, `Opération` ; vide si la source ne la donne pas. `Étude` est la phase où le projet est étudié, pas une étude d'ingénierie de faisabilité ni un diagnostic à part. Peut être déduite du détail des financements (§1.3) | trois phases sont celles que les sources distinguent ; la valeur vide évite d'inventer |
| `phaseStatut` | liste | `En cours`, `En retard`, `En pause`, `Bloqué`, `Abandonné`, `Terminé` | valeurs déjà servies par l'API ; `À venir` n'apporte rien à une phase vide |
| `dateDebutPrevue`, `dateFinPrevue`, `dateDebutReelle`, `dateFinReelle` | date | dates prévues et effectives | prévu et réel sont deux informations ; un champ, un sens |
| `budgetPrevisionnelHT` | entier | coût prévisionnel en € HT | voir §1.3 |
| `collectiviteResponsableSiren` | texte | la collectivité, ou le groupement de collectivités, dont le projet relève. C'est la collectivité que la source désigne comme responsable (par exemple, celle qui déclare et suit le projet dans son outil) ; à défaut, le porteur s'il est une collectivité ; sinon rien. Elle n'est jamais déduite du lieu du projet, qui est dans `implantation`. Elle n'est jamais servie pour une personne physique ni pour un porteur de nature inconnue (§5.4) | le porteur dit qui fait le projet, `implantation` dit où, et la collectivité responsable dit de quelle action publique il relève. C'est la clé des vues « les projets de ma collectivité ». Un projet porté par une association et suivi par sa commune relève de cette commune |

18 champs, dont 3 obligatoires.

### 3.2 Financement

**Grain.** Une ligne est une aide d'un financeur à un bénéficiaire pour un dossier. Les montants sont cumulés à la date du statut. Un avenant modifie la ligne ; une nouvelle décision du financeur est une autre ligne ; un dossier qui sollicite deux dotations donne deux lignes avec la même `referenceDossier`. Pourquoi : une ligne par décision permet de compter, de rapprocher et de dater chaque aide sans ambiguïté.

**Rattachement.** Un financement est la trace d'un objet, que l'ETL rattache dès qu'il le peut :
- un projet, y compris l'élaboration d'un plan ;
- un plan ou une fiche action (module Plans et fiches, §4.2) : un poste financé qui sert un SAGE, un PAPI ou un contrat territorial ;
- pour une aide de fonctionnement ou de moyens humains, son bénéficiaire. L'ETL en dérive en plus un rattachement probable (un chargé de mission pour mettre à jour un PCAET se rattache à ce plan), écrit dans une table interne et non servi.

À l'échange, la clé du projet est facultative : une source qui ne connaît pas de projet n'en invente pas. Un financement est toujours rattaché : à un projet (il est imbriqué dans son projet, ou il en porte la clé dans `projet`), à un plan ou à une fiche action (`plan`, `fiche`), ou à son bénéficiaire (`beneficiaireSiren` ou `beneficiaireSiret`) ; il n'est jamais orphelin. Pourquoi : beaucoup d'aides (fonctionnement, moyens humains, dispositifs) ne correspondent à aucun projet ; leur imposer un projet créerait des projets fictifs.

| Champ | Type | Définition | Pourquoi |
|---|---|---|---|
| `provenance`*, `idSource`* | code, texte | clé de la ligne dans sa source | même clé que le projet |
| `projet` | texte | `idSource` du projet dans la même provenance, ou `numeroProjet` ; vide si la source ne connaît pas de projet | voir « Rattachement » |
| `financeur`** | code | organisme qui apporte les fonds, dans le référentiel des organismes (§3.4) : État (et son ministère quand il est connu), Union européenne, région, département, agence de l'eau… Obligatoire quand `aideId` est vide | le financeur affiché est l'origine de l'argent |
| `instructeur` | code | organisme qui instruit et décide, s'il diffère du financeur (même référentiel) | distingue qui paye de qui décide (région et FEDER, ADEME et France 2030) |
| `programme` | code | programme de financement dont relève l'aide (France 2030, Fonds vert, DETR, DSIL, FNADT, FEDER…), référentiel des programmes (§3.4) | un programme national se décline en lignes locales ; le regroupement par programme est la lecture la plus demandée |
| `aideId`** | texte | identifiant de l'aide dans la base des aides, au niveau où l'on dépose (« DETR Côte-d'Or », un appel à projets France 2030). Il ne change pas d'une année à l'autre ; l'année se lit dans `anneeProgrammation` ou `dateDepot`. À donner dès que la source le connaît : l'API complète alors le financeur, l'instructeur, le programme et la forme de l'aide depuis la base. Sinon, l'ETL cherche la bonne aide et remplit `aideId`, origine `Calculé` | un identifiant commun avec la base des aides évite de ressaisir les attributs de l'aide |
| `dispositif` | texte | mesure, appel ou ligne de programme, tel que la source le nomme | garde le libellé d'origine, que l'identifiant ne porte pas |
| `formeAide` | liste | ce que l'aide apporte, aligné sur la base des aides : `Subvention`, `Dotation`, `Avance remboursable`, `Prêt`, `Garantie`, `Ingénierie`, et pour les lignes d'un plan de financement `Autofinancement`, `Emprunt`, `Mécénat` ; `Autre` | les valeurs de la base des aides, plus celles d'un plan de financement |
| `finalite` | liste | ce que l'aide finance : `Investissement`, `Étude`, `Fonctionnement`, `Moyens humains`, `Aide à des tiers`, `Médiation`, `Non déterminée`. `Médiation` : sensibilisation, accueil du public, communication | dit ce que finance une aide sans projet ; `Aide à des tiers` couvre les rares aides à une politique générale |
| `statut`*, `statutSource`, `dateStatut`* | liste, texte, date | statut (§3.3), libellé d'origine, date à laquelle il a été constaté | le libellé d'origine permet de contrôler la correspondance ; la date dit la fraîcheur |
| `montantDemande`, `montantAttribue`, `montantPaye` | entier | sollicité ; décision favorable (vide tant que la ligne n'est pas `Obtenu`, reste rempli si la ligne passe ensuite à `Annulé`) ; cumul versé (vide si la source ne donne aucun versement) | trois étapes d'une aide, jamais déduites l'une de l'autre |
| `dateDepot`, `dateDecision` | date | `dateDecision` : date de la décision (accord ou refus) ; vide si la source ne donne qu'une année | l'année est dans `anneeProgrammation` |
| `anneeProgrammation` | entier | millésime ou exercice, quand la source ne donne que lui | une année n'est pas une date |
| `referenceDossier`, `numeroEngagementJuridique` | texte | numéro de dossier ; numéro d'engagement juridique Chorus | clés de rapprochement avec les sources publiées |
| `beneficiaireSiret`, `beneficiaireSiren` | texte | bénéficiaire de l'aide, s'il diffère du porteur du projet ou s'il n'y a pas de projet ; le SIREN est la clé de rattachement d'un financement sans projet | |
| `origine`* | liste | `Déclaré`, `Instruit`, `Publié` | décide des règles d'addition (§6) |

24 champs, dont 5 obligatoires (*), plus `aideId` ou `financeur` (**) : au moins l'un des deux. Pourquoi : on donne l'aide quand on la connaît, le financeur en dernier recours ; les lignes que l'ETL ne réconcilie pas avec une aide de la base (aides privées, sources qui ne connaissent pas l'aide) montrent ce qui manque.

**Règles**
- **Autofinancement et emprunt** : `financeur` est le porteur du projet, `origine` est `Déclaré`, `statut` est `Envisagé` ou `Obtenu` seulement ; ces lignes ne sont jamais comptées dans les aides publiques. Pourquoi : elles complètent un plan de financement sans être de l'argent public.
- **Ligne déclarée « sollicitée ou obtenue »** (DUN) : `Déposé` par défaut, détail dans `statutSource`. Pourquoi : le doute profite à la prudence ; on ne déclare pas obtenue une aide qui ne l'est peut-être pas.
- **Affichage** : on affiche le programme quand il est connu, sinon le financeur ; jamais l'instructeur à la place du financeur. Pourquoi : le financeur affiché est l'origine de l'argent.

### 3.3 Statut d'un financement

| Valeur | Sens |
|---|---|
| `Envisagé` | inscrit à un plan de financement, aucun dossier déposé connu |
| `Déposé` | dossier déposé, pas encore pris en instruction |
| `En instruction` | dossier en cours d'examen |
| `Obtenu` | décision favorable |
| `Refusé` | décision défavorable |
| `Abandonné` | clos sans décision sur le fond, seulement quand la source donne explicitement un état d'abandon (aucune source vérifiée ne le donne aujourd'hui). Un retrait ou un doublon dans une source sans état d'abandon reste `Refusé`, le motif va dans `motifCloture` (§4.6) |
| `Annulé` | obtenu puis annulé, déchu ou retiré |

Regroupements de lecture : **en attente** = `Déposé` + `En instruction` ; **acquis** = `Obtenu` ; **clos sans aide** = `Refusé`, `Abandonné`, `Annulé`. Le versement ne fait pas partie du statut : il est dans `montantPaye` et, pour les services de l'État, dans `etatEngagement` (§4.6). Pourquoi : un statut dit où en est la décision ; un versement est un autre fait.

Correspondances par source (`statutSource` garde le libellé d'origine) :

| `statut` | Démarche numérique (DUN, Fonds vert par DS) | API Fonds vert | MEC | Listes publiées (DGCL, agences, régions, Europe) |
|---|---|---|---|---|
| `Envisagé` | | | `Envisagé` | |
| `Déposé` | `en_construction` | `En construction` | `Demandé` | |
| `En instruction` | `en_instruction` | `En instruction` | | |
| `Obtenu` | `accepte` | `Accepté` | `Obtenu` | toutes les lignes (`statutSource` = « liste de décisions ») |
| `Refusé` | `refuse`, `sans_suite` | `Refusé`, `Classé sans suite` | `Non Obtenu` | |
| `Abandonné` | | | | |
| `Annulé` | `sans_suite` après `accepte` (historique des traitements) | | | annulations publiées (offices de l'eau) |

Les correspondances de l'API Fonds vert (classé sans suite) et de MEC (non obtenu) sont à confirmer avec leurs producteurs.

**« Sans suite » devient `Refusé`.** Le sens de « classé sans suite » n'est documenté ni par la démarche numérique ni par les financeurs. Dans les motivations des dossiers de la DUN, la frontière entre « sans suite » et « refusé » dépend surtout de la préfecture : des dossiers « non retenus faute de crédits » figurent dans les deux états, et le retrait par le porteur est rare. L'état de la démarche ne porte donc pas de sens stable : les deux deviennent `Refusé`, `statutSource` garde l'état d'origine. Exception déterministe : un dossier accepté puis classé sans suite devient `Annulé`. La nuance (non retenu, inéligible, retrait…) va dans `motifCloture` (module Instruction, §4.6), jamais dans le statut. Pour le Fonds vert, dont l'API n'expose pas de motivation, la même règle s'applique. Pourquoi : un statut qui change de sens selon la préfecture fausse les comparaisons entre territoires ; deux valeurs seulement, `Refusé` et `Annulé`, sont stables.

**Phase.** La phase d'un projet n'est jamais déduite d'un statut de financement (§1.3). Sources de phase : MEC (`Déclaré`) ; Fonds vert, `statut_realisation_projet` et dates d'exécution (`Publié`, phase `Opération`) ; case « commencement d'exécution » de la DUN (`Déclaré`, phase `Opération` si commencée). Statuts de TeT : `Réalisé` devient `Terminé`, `À venir` laisse `phaseStatut` vide.

### 3.4 Référentiels publiés avec le noyau

Chaque référentiel a sa version, indépendante de celle du schéma, et sa table de correspondance vers la version précédente (ancien code, nouveau code, nature du changement : renommé, fusionné, scindé, retiré, nouveau). Le schéma ne fige aucune valeur de référentiel : changer de version n'est pas un changement de schéma, mais c'est un changement de valeurs pour les consommateurs, annoncé à l'avance comme un changement cassant. Pourquoi : un référentiel évolue plus vite qu'un schéma ; versionner séparément évite de publier un schéma pour chaque code.

Les listes de valeurs écrites dans ce document (statut, forme de l'aide, finalité, phase, nature du projet, et les autres listes des sections précédentes) ne sont pas des référentiels : ce sont des vocabulaires du schéma, fermés, qui ne changent qu'avec une nouvelle version du schéma (§8). Pourquoi : les consommateurs comptent et filtrent sur ces valeurs ; en changer est un changement de schéma, annoncé comme tel.

| Référentiel | Contenu | Pourquoi |
|---|---|---|
| Provenances | code, libellé, producteur. Liste fermée : une source n'envoie que des codes de cette liste | une clé n'a de sens que si les codes sont connus |
| Organismes | financeurs et instructeurs : SIREN, libellé, catégorie (État et opérateurs, collectivités, Europe, autres) ; partagé avec la base des aides. Codes génériques par catégorie quand la source ne donne que la catégorie (« conseil départemental, non précisé ») | un référentiel commun avec la base des aides |
| Programmes de financement | France 2030, Fonds vert, DETR, DSIL, FNADT, FEDER, FSE+, FEADER… ; alignés sur les aides de niveau « programme » de la base des aides (la DETR y est un programme national, décliné par département) | |
| Catégories juridiques | code SIRENE, libellé, type d'acteur : `Commune`, `EPCI`, `Syndicat`, `Département`, `Région`, `Autre collectivité`, `Établissement public local` (codes 731x à 737x hors EPCI et syndicats, 4140, 4150), `Autre acteur public`, `SEM ou SPL`, `Association`, `Entreprise`, `Personne physique`, `Autre`. Regroupement de lecture « collectivités » : les sept premiers | le type d'acteur est lu dans SIRENE par l'API, pas demandé aux sources |
| Types de plan | PCAET, plan d'adaptation, projet de territoire, plan d'électrification, CRTE, TEN, ABC… | un plan fusionné porte plusieurs types |
| Programmes et contrats | CRTE, PVD, ACV, Villages d'avenir, ORT, COP, OPAH, contrat de ruralité, CPER… | |
| Nomenclatures de classification | thématiques, sites, interventions, leviers de la planification écologique (SGPE), compétences M57, axes du budget vert | utilisées par le module Labels (§4.5) |

La **date de dernière collecte** et la **couverture déclarée** d'une source (segment : porteurs, thématiques ou dispositifs, territoires, années ; niveau `Exhaustif`, `Partiel`, `Non visé`) décrivent une source et changent sans nouvelle version du référentiel : l'API les sert avec la liste des provenances. La couverture est aujourd'hui un texte à lire, pas un format exploitable par un programme. Pourquoi : ces informations changent à chaque collecte ; les mettre dans le référentiel obligerait à le republier. L'**ouverture par défaut** d'une source est écrite dans sa convention de partage (§5.3).

## 4. Modules

### 4.1 Vue d'ensemble

Un module au contrat est servi par défaut, dans un bloc à part, dès que sa donnée existe et que l'utilisateur a le droit de la lire ; il ne se demande pas. Les modules facultatifs entrent dans le contrat quand un producteur et un usage sont identifiés (§1.2).

| Module | Contenu | Producteur | Consommateur | Statut |
|---|---|---|---|---|
| Plans et fiches | plans de transition, fiches action (sous-actions, statut, budgets), lien fiche-plan, porteurs de plan ; rattachement d'un financement à un plan | TeT (lu par nous), PCAET publiés | TeT, MEC | au contrat |
| Programmes et contrats | participations (CRTE, PVD, ACV, Villages d'avenir, ORT…) | MEC, ANCT | MEC, suivi des CRTE | au contrat |
| Plan de financement | plans de financement et leurs lignes déclarées ; `besoins` | MEC (à venir), DUN (cofinancements), Fonds vert | SGPE (« prêts à financer »), MEC | au contrat |
| Labels | codes déclarés par la source et labels calculés par l'API | MEC, DUN, Fonds vert, ADEME (déclarés) ; l'API (calculés) | tous ; l'ADEME pour son référentiel | au contrat |
| Instruction | détails de l'instruction réservés à l'État (§4.6) | DUN, Fonds vert, agences de l'eau | services de l'État | facultatif |
| Consortium | membres d'un projet porté à plusieurs | France 2030 | à confirmer (SGPE, §9) | facultatif |
| Indicateurs | référentiel, valeurs par projet et par territoire | Fonds vert (extrants estimés), TeT | aucun nommé | gardés en base, non servis |
| Opérations filles | aide mère, aides filles, bénéficiaire final (conventions de gestion déléguée) | ADEME | ADEME, tableaux de bord | à concevoir avec l'ADEME |

Pourquoi ces choix. Plans et fiches, Programmes et contrats : TeT et MEC ont besoin de partager plans et fiches, et le suivi des CRTE en dépend ; les usages sont certains. Plan de financement : le SGPE en tire les projets « prêts à financer » et MEC le produit. Labels : les labels existent dans plusieurs référentiels, chacun versionné à part, ce qui exclut le noyau. Instruction : peu de champs sont réservés à l'État, et ils ne servent qu'à lui. Consortium, indicateurs, opérations filles : un producteur existe mais aucun usage n'est encore confirmé ; les indicateurs demandent d'être faits bien ou pas du tout.

### 4.2 Plans et fiches

Les objets sont imbriqués dans le projet, avec la clé `provenance` et `idSource` de la source. Le territoire d'un plan (`territoire`) est exprimé en codes préfixés, comme `implantation`.

| Objet | Champs |
|---|---|
| plan | `provenance`*, `idSource`*, `nom`*, `type` (liste de codes du référentiel des types de plan ; un plan fusionné en porte plusieurs), `statut` (`En élaboration`, `Adopté`, `En révision`, `Clos`), `periodeDebut`, `periodeFin` (dates ; une période connue seulement en années n'est pas complétée au 1er janvier), `dateApprobation`, `millesime`, `porteurs` (SIREN et rôle `Porteur` ou `Co-porteur`), `territoire` (codes préfixés), `description`, `documentUrl` |
| fiche action | `provenance`*, `idSource`*, `plans`* (clés des plans), `parent` (sous-action), `nom`*, `description`, `objectifs`, `typeAction` (tel que la source le nomme), `statut` (`À venir`, `En cours`, `Réalisé`, `En pause`, `Abandonné`, `À discuter`), `budgetPrevisionnelHT`, `budgetRealiseHT` (lignes en euros seulement ; les lignes en ETP ne sont pas reprises) |
| liens | dans le projet : `plans`, `fiches` (clé, `statutLien`, `origine`) ; dans le financement : `plan` (clé du plan) ou `fiche` (clé de la fiche action) qu'une aide sert quand elle ne finance pas un projet |

Pourquoi. Un projet de territoire, comme un PCAET, est un plan ; ses fiches action disent ce que la collectivité veut faire, un projet les réalise. Les listes de valeurs de statut sont celles de TeT, pour éviter une table de conversion. `parent` existe parce qu'une part notable des fiches de TeT sont des sous-actions. Le lien entre un projet et une fiche ou un plan porte un `statutLien` parce que l'API peut le proposer ; un lien déclaré par une source est `Confirmé` d'emblée. Le financement a deux champs, `plan` et `fiche`, comme les liens du projet : dans une même source, un plan et une fiche peuvent avoir le même identifiant. Les bornes de la période d'un plan sont des dates, comme TeT les donne ; une année n'est pas une date (§3.2).

### 4.3 Programmes et contrats

| Objet | Champs |
|---|---|
| participation (dans le projet) | `programme`* (référentiel des programmes et contrats), `millesime`, `vague`, `codeProgramme` (identifiant dans le programme), `statut` (`Candidat`, `Retenu`, `Accompagné`, `Sorti`), `origine` |

Pourquoi : un projet peut être inscrit à plusieurs programmes, avec un millésime, une vague de sélection et un statut propres ; une liste de participations les décrit sans champ par programme.

### 4.4 Plan de financement

| Objet | Champs |
|---|---|
| plan (dans le projet) | `provenance`*, `idSource`*, `typePlan`* (`Intention` : plan prévisionnel ; `Bilan` : plan réalisé), `dateEtablissement`, `montantDepensesHT` (base de dépenses couverte) |
| lignes | dans le financement : `planFinancement` (clé du plan de la ligne) ; dans le projet : `besoins` (besoins déclarés dans MEC, dont « Aide financière ») |

Règle : **un seul plan par provenance, projet et type.** Une nouvelle version du plan dans la source remplace la précédente, avec sa `dateEtablissement` ; l'historique des versions reste dans la source. Un plan `Bilan` ne remplace jamais un plan `Intention`. L'identifiant du plan et celui de ses lignes ne dépendent pas de la version (même ligne, même identifiant). Pourquoi : le reste à financer se calcule sur le plan d'intention le plus récent ; deux plans du même type le rendraient ambigu, et des identifiants stables permettent de désigner une ligne d'une version à l'autre.

### 4.5 Labels

À l'échange, les codes choisis dans la source (compétences et leviers de MEC, objectifs environnementaux de la DUN, nomenclature de l'ADEME), origine `Déclaré`. En diffusion, servis par défaut : ces codes déclarés et les labels calculés par l'API dans son référentiel (thématiques, leviers, budget vert), chacun avec son origine ; sur demande, les mêmes labels dans le référentiel d'un consommateur (nomenclature de l'ADEME, secteurs d'industrie, M57…), dérivés par une table de passage établie et tenue par l'équipe de l'API, publiée et versionnée.

Chaque label est une ligne : objet classé (projet ou fiche action), `nomenclature` (`Thématique`, `Site`, `Intervention`, `Levier SGPE`, `Compétence M57`, `Budget vert`, `Objectif environnemental`, `Transition écologique`), `code` (dans la version en vigueur du référentiel), `valeur` (pour `Budget vert` : `Favorable`, `Neutre`, `Défavorable`, `Non coté` sur l'axe `code` (atténuation, adaptation, eau, économie circulaire, pollutions, biodiversité) ; vide ailleurs), `origine`, `confiance` (si `Calculé`), `methode` (version de la méthode de calcul). Ajouter une nomenclature est une évolution mineure ; à chaque nouvelle version d'un référentiel, l'API réécrit les lignes avec la table de correspondance (§3.4). Les zonages déclarés (FRR, QPV, ABF…) sont gardés en base sans être servis.

Pourquoi. Une seule classification, dans le référentiel de l'API, puis des dérivations vers chaque taxonomie : un consommateur demande les labels dans la sienne sans que chaque source ait à connaître toutes les nomenclatures. Les tables de passage sont tenues par l'équipe de l'API pour qu'elles restent cohérentes entre consommateurs. Les labels sont un module et non le noyau parce qu'ils existent dans plusieurs référentiels, chacun versionné à part. La confiance existe ici parce que le label est une valeur de classifieur.

### 4.6 Instruction

Le module Instruction regroupe les détails de l'instruction que seuls les services de l'État reçoivent. Il est servi comme un objet `instruction`, dans le projet et dans le financement, présent seulement pour les services de l'État et absent pour les autres appelants (§5.3). Il est facultatif : il n'est pas au contrat. Plusieurs champs n'ont pas encore de source (payeur, taux, base du budget) ; ils sont décrits pour que les sources qui les détiennent sachent comment les envoyer.

| Objet | Champ | Définition |
|---|---|---|
| projet | `budgetBase` | base sur laquelle le budget prévisionnel est exprimé : `Coût du projet`, `Dépenses éligibles`, `Dépenses d'un dossier` |
| projet | `maitreOuvrageDelegueSiret` | SIRET du maître d'ouvrage délégué, distinct du porteur |
| financement | `payeur` | organisme qui paie, quand il diffère de l'instructeur |
| financement | `etatEngagement` | état de l'engagement dans Chorus à la dernière année que donne la source : `En cours`, `Soldé`, `Clos`, `Sans paiement`, `Inconnu` ; vide si la source ne le donne pas |
| financement | `referenceDecision`, `referenceAutre` | référence de la décision (délibération, séance, rapport) ; autre référence donnée par la source |
| financement | `motifCloture`, `motifClotureConfiance` | motif d'une clôture sans aide (`Refusé`, `Abandonné`, `Annulé`) : `Non retenu` (crédits insuffisants, non programmé), `Inéligible`, `Retrait du porteur`, `Doublon`, `Incomplet`, `Travaux commencés`, `Autre financement`, `Inconnu`. Origine `Instruit` quand la source donne le motif ; `Calculé`, avec `motifClotureConfiance` de 0 à 1, quand l'API le déduit des motivations ; vide sinon. Ne modifie jamais `statut` |
| financement | `assietteEligibleHT`, `tauxAide`, `rangPriorite` | dépenses retenues en € HT ; taux de l'aide, en pourcentage de 0 à 100 ; rang de priorité donné par la préfecture |

Pourquoi. Ces champs servent l'instruction et le suivi par l'État ; les diffuser à tous exposerait des appréciations internes (rang de priorité, motif de clôture) sans utilité pour les autres consommateurs. Les regrouper en un bloc évite de gérer un niveau d'accès champ par champ : l'appelant reçoit le bloc ou ne le reçoit pas. Le motif de clôture est séparé du statut parce que le statut doit rester stable d'une source à l'autre (§3.3). Le taux est un pourcentage parce que les décisions l'écrivent ainsi.

### 4.7 Consortium

Les membres d'un projet porté à plusieurs, autres que le porteur, qu'ils reçoivent une aide ou non (consortium France 2030 : jusqu'à 25 membres). Le porteur reste sur le projet. Un membre qui reçoit une aide est aussi le bénéficiaire de sa ligne de financement.

| Champ | Définition |
|---|---|
| `siren`* (sauf RNA), `siret`, `rna` | identité du membre |
| `role`* | `Co-porteur` (partage la maîtrise d'ouvrage), `Partenaire` (membre d'un consortium) |
| `origine`* | |

Pourquoi : un consortium ne tient pas dans les champs du porteur ; une liste de membres garde le porteur unique et décrit les autres.

### 4.8 Indicateurs et opérations filles

Les **indicateurs** (référentiel, valeurs par projet, valeurs par territoire, lien fiche-indicateur) sont gardés en base et ne sont pas servis. Pourquoi : aucun consommateur n'est nommé, et un indicateur mal défini est pire que pas d'indicateur. Une valeur mesurée sur un territoire n'est jamais répartie entre projets ; le lien d'un projet à un indicateur de territoire passe par la fiche action. Les **opérations filles** (aide mère, aides filles, bénéficiaire final dans les conventions de gestion déléguée) sont à concevoir avec l'ADEME, qui en est le producteur.

## 5. Profil de diffusion (ce que l'API sert)

### 5.1 Ce que l'API sert

L'API sert un projet consolidé, en JSON imbriqué ; c'est le seul contrat de lecture. Pourquoi : un contrat unique évite que deux formes divergent ; un export à plat éventuel s'en déduit. Chaque module est un bloc à part dans le projet ou le financement. L'API sert :

- les champs du noyau et le `numeroProjet` ;
- `provenances[]` : la clé (`provenance`, `idSource`) de chaque source qui a apporté le projet, sur chaque objet servi, et ce que la source apporte (`apport` : `Projet`, `Fiche action`, `Plan`, `Financement`, `Marché` ; un marché public est une trace de dépense, jamais un projet ni un financement). Pourquoi : un partenaire vérifie que c'est bien sa donnée, ou que son projet a été rapproché d'un autre ; `apport` permet de reconnaître un projet déduit (§6) ;
- `ouverture` sur chaque ligne (§5.3) ;
- `origines` sur chaque objet servi (§5.2) ;
- le porteur calculé : catégorie juridique, type d'acteur, nom (sauf personne physique, §5.4) ;
- `porteurProtection` : `Personne physique` ou `Nature inconnue` quand la ligne est servie réduite (§5.4), vide sinon (absent ou null, comme tout champ vide). Pourquoi : un champ vide peut venir de la source ou de la protection, et le consommateur doit savoir lequel ;
- la collectivité responsable (`collectiviteResponsableSiren`, définie au §3.1) : celle que la source désigne, à défaut le porteur s'il est une collectivité, sinon rien ; jamais déduite du lieu du projet ni servie pour une personne physique ou un porteur de nature inconnue (§5.4) ;
- la nature du projet : `Projet`, `Diagnostic` ou `Médiation`, calculée par un classifieur, origine `Calculé`, avec sa `natureObjetConfiance`. Elle complète la `finalite` des aides : tous les projets ne sont pas liés à une aide, et une aide et un projet peuvent avoir `Médiation` sans être liés ;
- les labels (§4.5) et les rattachements aux plans et aux fiches, avec leur statut (`Proposé`, `Confirmé`, `Infirmé`) ;
- les relations entre projets (`relations`) : type (`partie_de`, `succede_a`, `voisin_de`, `prepare`), numéro du projet lié, statut du lien ; établies par le registre, servies parce qu'elles sont utiles en lecture (projets liés dans MEC) ;
- `financements[]` : chaque financement est servi dans un projet ;
- les projets déduits : chaque financement qui ne se rattache à aucun projet connu donne un projet déduit, qui le contient. Ce que l'API en déduit porte l'origine `Calculé` dans `origines`, et le projet se reconnaît à ses provenances, qui ont toutes l'`apport` `Financement` (§6). Pourquoi : un financement sans projet compte dans un total ; le projet déduit le rend visible, en le disant, et le consommateur peut l'exclure d'un décompte.

### 5.2 `origines`

Pour chaque champ dont la valeur a été choisie entre plusieurs sources ou calculée, `origines` indique la provenance retenue et l'`origine` (`Déclaré`, `Instruit`, `Publié`, `Calculé`). Une valeur `Calculé` n'y porte que sa provenance et son origine : la confiance n'est portée que par les valeurs d'un classifieur (§2). Un champ absent de `origines` vient tel quel de la seule provenance de l'objet. Exemple :

```json
"origines": { "budgetPrevisionnelHT": { "provenance": "mec", "origine": "Déclaré" } }
```

Pourquoi : un seul bloc dit, champ par champ, d'où vient une valeur, sans doubler chaque champ d'un champ suffixé. Il n'existe pas dans le profil d'échange : l'origine d'une donnée envoyée découle de sa provenance ; seule la ligne de financement garde son `origine`.

### 5.3 Accès

**Deux niveaux qui se combinent.** Une valeur est servie à un appelant si la ligne lui est ouverte et si le niveau du champ le permet.
- **Ligne** : `ouverture` (§2), fixée à l'ingestion par provenance, puis ajustée par règle. `ouvert` et `public_sans_licence` sont lisibles par tous ; `interne` par les services de l'État habilités ; `bloque` par personne.
- **Champ** : chaque champ servi a un niveau, **public** ou **État**. L'API applique une liste blanche : seul un champ inscrit dans la liste, avec son niveau, est servi ; un champ que l'ETL publie sans qu'il y figure ne l'est jamais.
  - **public** : les champs du noyau, les modules au contrat et ce que l'API ajoute (§5.1), sur les lignes `ouvert` ou `public_sans_licence` ;
  - **État** : tout le niveau public, plus le module Instruction (§4.6) et les lignes d'ouverture `interne`.

Pourquoi : peu de champs sont réservés ; deux niveaux suffisent et se vérifient facilement, alors qu'un niveau par champ et par appelant se contrôle mal. La liste blanche garantit qu'un nouveau champ ajouté à l'ETL ne sort pas par oubli.

**Règles par source.** Chaque source fixe ses règles de diffusion, discutées avec son détenteur et écrites dans une convention de partage de données. Elles peuvent être plus fines que les niveaux d'`ouverture`, par exemple une diffusion réservée aux services de l'État d'une région pour les projets de cette région : `ouverture` est le niveau de base, la règle de la source s'y ajoute et porte sur ce que dit déjà la ligne (provenance, implantation, statut, programme). Pourquoi : le détenteur d'une donnée est seul à pouvoir dire ce qu'il autorise ; le schéma ne peut pas le prescrire.

**Règles par ligne déjà posées**
- Les dossiers de la DUN `Refusé` de la campagne en cours, y compris les dossiers classés sans suite (§3.3), ne sont pas servis (demande de la DGCL). La source DUN est `interne`.
- Les lignes `Déclaré` d'un plan de financement d'une collectivité sont `interne` tant que le droit de les servir n'est pas écrit.

**Jamais servis.** Les données personnelles des agents et des demandeurs, les champs libres des instructeurs, les commentaires libres saisis par un tiers.

### 5.4 Personnes physiques et natures inconnues

Tous les bénéficiaires sont dans le périmètre ; la protection s'applique à la dernière étape, dans la couche de lecture (read-model), sur une règle écrite une fois. Pourquoi : si chaque source devait l'appliquer, une seule omission suffirait à diffuser une donnée personnelle.

- **Est une personne physique** : un porteur, un bénéficiaire d'une aide ou un membre d'un consortium dont la catégorie juridique est de niveau 1 (personnes physiques : 1000 entrepreneur individuel, 1100 artisan-commerçant…) ou de niveau 2 (groupements de droit privé sans personnalité morale : 2110 indivision, 2310 groupement de fait entre personnes physiques…), c'est-à-dire un code à quatre chiffres qui commence par 1 ou 2 ; ou une personne que la source désigne comme telle sans catégorie (civilité dans l'intitulé, catégorie publiée « Particulier », bourse, projet dont tous les bénéficiaires sont des entrepreneurs individuels). Le type d'acteur d'un groupement de niveau 2 reste `Autre`, sa ligne est anonymisée quand même.
- **Un porteur personne physique est servi comme une ligne anonyme**, marquée `porteurProtection` = `Personne physique` : `nom` = « Aide à une personne physique » (origine `Calculé`), pas de `description`, ni `porteurSiret` ni `porteurSiren`, ni `localisations`, pas de `collectiviteResponsableSiren`, et pour `implantation` le département seulement (`DEP-`), jamais la commune. Aucune participation à un programme territorial, c'est-à-dire qui désigne une commune ou un territoire plus fin que le département (Petites villes de demain, Action cœur de ville, Villages d'avenir, ORT, OPAH, CRTE…) ; les programmes nationaux (Fonds vert, France 2030…) et les labels thématiques restent. Restent aussi : montants, dates ou année, `financeur`, `programme`, `dispositif`, forme de l'aide. Quand la clé d'une source porte un SIRET ou un nom, `idSource` est servi sous la forme d'un identifiant opaque, stable d'un envoi à l'autre.
- **Un porteur de nature inconnue** : un SIRET (14 chiffres) ou un SIREN (9 chiffres) bien formé qu'aucun référentiel ne confirme comme personne morale (ni catégorie juridique connue, ni SIREN d'une collectivité) et qui n'est pas une personne physique avérée : un entrepreneur individuel peut s'y cacher. La marque est posée par l'ETL, source par source, selon une règle commune et ce que la source sait de ses bénéficiaires ; la couche de lecture n'en déduit rien. Un SIREN ou un SIRET qui commence par 1 ou 2 n'est jamais de nature inconnue (numérotation INSEE du secteur public : une convention, non une preuve de la catégorie). Une personne physique n'est jamais aussi de nature inconnue. **Il est servi par son département seulement**, marqué `porteurProtection` = `Nature inconnue` : sa ligne garde son intitulé tel que publié, mais ni `porteurSiret`, ni `porteurSiren`, ni `collectiviteResponsableSiren`, ni commune (communes de `implantation`, `localisations`), ni programme territorial.
- **Un bénéficiaire d'une aide ou un membre d'un consortium** personne physique ou de nature inconnue : ni son SIRET ni son SIREN ne sont servis (`beneficiaireSiret` et `beneficiaireSiren` d'un financement ; `siret` et `siren` d'un membre).
- Les valeurs de remplacement (intitulé neutre, département à la place des communes) portent l'origine `Calculé` dans `origines`.

Pourquoi : un niveau 1 ou 2 couvre tous les cas où le porteur est un individu ou un groupement d'individus, pas seulement l'entrepreneur individuel ; le département seul empêche de retrouver une personne à partir d'une commune ; l'identifiant opaque garde la stabilité sans exposer un SIRET ou un nom ; un bénéficiaire ou un membre d'un consortium s'identifie comme un porteur, la protection ne dépend donc pas de son rôle.

## 6. Règles de lecture

- **Une absence ne s'interprète que sur un segment déclaré `Exhaustif`** dans la couverture de la source. Pourquoi : « aucune aide trouvée » ne prouve l'absence d'aide que si la source couvre ce porteur, ce dispositif, ce territoire et cette année.
- **Année d'une aide** : année de `dateDecision`, à défaut `anneeProgrammation`.
- **Totaux d'aides publiques** : lignes `Obtenu`, hors `Autofinancement`, `Emprunt` et `Mécénat`.
- **Reste à financer** (calculé à la lecture, pas stocké) : `montantDepensesHT` du plan de financement de référence moins ses lignes `Envisagé`, `Déposé`, `En instruction`, `Obtenu`. Le plan de référence est le plan `Intention` le plus récent. Jamais calculé en additionnant des lignes déclarées et publiées sans rapprochement.
- **Lignes déclarées et lignes publiées ne s'additionnent pas.** Une ligne publiée remplace la ligne déclarée quand on sait les relier (même financeur et même `referenceDossier`) ; sinon les deux restent, chacune avec son `origine`.
- **Deux sources publiées de la même aide ne s'additionnent pas non plus** (par exemple France 2030 et l'open data de l'ADEME). Une seule ligne, rapprochée par bénéficiaire et montant ; chaque source garde sa trace. Si les montants diffèrent, la ligne garde celui de l'organisme qui a pris la décision (l'instructeur), et la trace de chaque source garde le sien.
- **Projets d'un territoire** : par `implantation`, jamais par le siège du porteur. **Projets d'une collectivité** : ceux qu'elle porte (`porteurSiren`) ou qu'elle suit (`collectiviteResponsableSiren`).
- **Décompte de projets** : une ligne de source qui totalise plusieurs dossiers (par exemple le renouvellement forestier d'une direction régionale) n'est pas un projet et n'entre pas dans un décompte.
- **Projet connu par ses seuls financements** : un projet dont toutes les provenances ont `apport` = `Financement` n'est connu que par ses financements ; c'est un projet déduit (§5.1). Il se repère par le champ `apport` de ses provenances ; un consommateur peut l'exclure d'un décompte.

Pourquoi : ces règles évitent les trois erreurs de lecture les plus courantes : compter deux fois une même aide, additionner du déclaré et du publié, conclure d'une absence qu'il n'y a pas d'aide.

## 7. Ce qui reste hors du contrat

Le modèle de la base garde tout ce que le schéma ne publie pas, pour ne rien perdre (§1.2) :

- identifiant interne et clés entre objets ;
- traces complètes : type et identifiant de l'objet, rapprochement, date de collecte, montant selon chaque source ;
- classifications complètes, avec origine, confiance et méthode ;
- nature de l'objet, en dix classes qui aiguillent chaque entrée dans l'ETL (projet, diagnostic, intention, moyens, dispositif, médiation, fonctionnement…) ; seule la nature du projet à trois valeurs est servie. Pourquoi : les dix classes servent à router les entrées ; un consommateur n'a besoin que de savoir s'il s'agit d'un projet, d'un diagnostic ou d'une médiation ;
- table de rattachement probable d'une aide de fonctionnement ou de moyens humains (projet, plan, fiche action), alimentée sans arbitrage et sans création de projet ;
- zonages, indicateurs, et cases déclarées de la DUN qui n'ont pas de champ (« travaux », « acquisitions immobilières », « recettes », « artificialisation ») ;
- historique des statuts.

Retirés faute de source : coût réalisé et sa date, priorisation déclarée dans MEC.

## 8. Évolution depuis la v0.2

La v0.2 comprend quatre tables (plans de transition, fiches action, financements, projets opérationnels). La v1 en change la forme (un projet avec ses financements à l'intérieur, des modules) et le contenu :

| Changement | Consommateurs concernés |
|---|---|
| `statut` d'un financement : nouvelles valeurs (§3.3) ; `Prévisionnel` (MEC) devient `Envisagé` ; `Prévisionnel` (import Fonds vert) et `Demandé` sont refaits depuis l'API Fonds vert ; `Payé` devient `Obtenu`, avec `montantPaye` rempli seulement si la source donne un versement | Turgot, export SGPE, TeT |
| `source` devient `financeur`, adossé à un référentiel ; `instructeur` et `programme` sont ajoutés | Turgot, SGPE |
| `dateAttribution` devient `dateDecision`, vide quand seule l'année est connue ; l'agrégat annuel lit `anneeProgrammation` | Turgot |
| `referenceExterne` est remplacé par `referenceDossier`, `numeroEngagementJuridique` et, dans le module Instruction, `referenceDecision` et `referenceAutre` | SGPE |
| `dateDebut`, `dateFin` deviennent `dateDebutPrevue`, `dateFinPrevue` ; les dates réelles sont ajoutées | tous |
| `territoireCommunes` devient `implantation` (projets, codes préfixés) et `territoire` (plans) : le territoire d'un plan passe en codes préfixés, comme `implantation` | Turgot, TeT |
| `porteurOperationnelSiret` devient `porteurSiret` ; `porteurSiren` est ajouté | tous |
| `budgetPrevisionnel` devient `budgetPrevisionnelHT` | Turgot, TeT |
| `phase` : `Réalisation` devient `Opération` ; les phases déduites d'un statut de dossier sont retirées. `phaseStatut` : `À venir` est retiré | TeT |
| `programmesRattachement`, `planTransitionIds`, `ficheActionIds`, localisations en champs séparés, classifications en liste : remplacés par les modules (plans et fiches, programmes et contrats, labels) et `localisations` | TeT, SGPE |
| `plans_transition.type` devient une liste adossée au référentiel des types de plan ; le statut des fiches action est aligné sur TeT | TeT |
| `collectiviteResponsableSiren` ne porte plus que des collectivités : la collectivité que la source désigne, à défaut le porteur s'il est une collectivité, sinon rien ; `porteurSiren` devient la clé de rattachement au porteur | `/consultation`, Turgot, SGPE |

Ces changements sont cassants. Ils sont annoncés aux consommateurs avant publication.

## 9. Questions aux partenaires

1. MEC, ADEME, agences de l'eau : quels objets pouvez-vous envoyer (projets, lignes de financement, plan de financement), à quelle fréquence, avec quel identifiant stable ?
2. Préférez-vous envoyer un projet avec ses financements imbriqués (JSON) ou des tables séparées (CSV) ? Un dictionnaire commun et deux profils (envoyer, recevoir) : est-ce lisible pour vous ?
3. Turgot, SGPE, ADEME : dans la liste du noyau, quels champs affichez-vous ou agrégez-vous réellement ? Lequel manque ?
4. DGCL, ADEME : vos règles de diffusion portent-elles sur des lignes (statut, région, programme) ou aussi sur des champs ?
5. MEC, TeT : un lien entre un projet et une fiche action ou un plan, le voulez-vous proposé, avec un statut, ou seulement confirmé ? Qui le confirme ?
6. ADEME, SGPE : pour les indicateurs, quel usage, à quelle échéance, au grain du projet ou du territoire ?
7. ADEME : comment représentez-vous les opérations filles (aide mère, aides filles, bénéficiaire final) ?
8. Équipe de la base des aides : le référentiel des organismes, les programmes et l'identifiant d'une aide peuvent-ils être communs aux deux schémas ?
9. Comité du schéma : sur les aides et les programmes, ce schéma vous suffit-il, ou manque-t-il des détails ?
10. ADEME : une partie des fonds de l'État passe par vous, puis parfois par une collectivité ou un syndicat d'énergie qui les redistribue (Fonds chaleur). `financeur` et `instructeur` suffisent-ils à le décrire, ou faut-il un niveau de plus ?
11. SGPE : utilisez-vous les membres d'un consortium (France 2030), et pour quel usage ? Un usage confirmé fait entrer le module Consortium au contrat (§1.2).
