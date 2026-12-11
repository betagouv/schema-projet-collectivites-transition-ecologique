"""Contrôles du dépôt, lancés par l'intégration continue (.github/workflows/test.yml).

1. schema.json et diffusion.json respectent JSON Schema (draft 2020-12).
2. Les exemples valides le sont ; chaque exemple invalide échoue, pour la raison attendue. Un
   exemple JSON Lines (.jsonl) est validé ligne par ligne.
3. Les listes de valeurs de reference-data/ concordent avec les enum des schémas.

Lancement, depuis la racine du dépôt : python tests/verifier_depot.py
"""

import csv
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

RACINE = Path(__file__).resolve().parent.parent
EXEMPLES = RACINE / "exemples"

# exemple -> (fichier de schéma, définition visée ; None : la racine seulement)
VALIDES = {
    "projet-avec-financements.json": ("schema.json", "projet"),
    "financement-rattache-a-un-plan.json": ("schema.json", "financementSeul"),
    "envoi.json": ("schema.json", "envoi"),
    "envoi.jsonl": ("schema.json", None),
    "diffusion/projet-nature-inconnue.json": ("diffusion.json", "projet"),
    "projet-avec-modules.json": ("schema.json", "projet"),
    "financement-seul.json": ("schema.json", "financementSeul"),
    "financement-sans-projet.json": ("schema.json", "financementSeul"),
    "diffusion/projet-servi.json": ("diffusion.json", "projet"),
    "diffusion/projet-personne-physique.json": ("diffusion.json", "projet"),
}

# exemple invalide -> (fichier de schéma, définition visée, mot attendu dans l'erreur)
INVALIDES = {
    "invalides/projet-sans-nom.json": ("schema.json", "projet", "nom"),
    "invalides/projet-siren-mal-forme.json": ("schema.json", "projet", "porteurSiren"),
    "invalides/projet-implantation-non-prefixee.json": ("schema.json", "projet", "implantation"),
    "invalides/projet-montant-decimal.json": ("schema.json", "projet", "budgetPrevisionnelHT"),
    "invalides/financement-sans-aide-ni-financeur.json": ("schema.json", "financementSeul", "aideId"),
    "invalides/financement-statut-inconnu.json": ("schema.json", "financementSeul", "statut"),
    "invalides/financement-date-invalide.json": ("schema.json", "financementSeul", "dateStatut"),
    "invalides/financement-montant-attribue-avant-decision.json": (
        "schema.json",
        "financementSeul",
        "montantAttribue",
    ),
    "invalides/financement-orphelin.json": ("schema.json", "financementSeul", "beneficiaireSiren"),
    "invalides/financement-autofinancement-publie.json": ("schema.json", "financementSeul", "origine"),
    "invalides/diffusion-personne-physique-avec-commune.json": ("diffusion.json", "projet", "implantation"),
    "invalides/diffusion-sans-ouverture.json": ("diffusion.json", "projet", "ouverture"),
    "invalides/projet-label-budget-vert-sans-axe.json": ("schema.json", "projet", "code"),
    "invalides/financement-taux-hors-bornes.json": ("schema.json", "financementSeul", "tauxAide"),
    "invalides/envoi-avec-objet-invalide.json": ("schema.json", "envoi", "statut"),
    "invalides/diffusion-nature-inconnue-avec-siret.json": ("diffusion.json", "projet", "porteurSiret"),
    "invalides/diffusion-financement-calcule.json": ("diffusion.json", "projet", "origine"),
    "invalides/diffusion-provenance-sans-apport.json": ("diffusion.json", "projet", "apport"),
}

# liste de valeurs -> [(fichier de schéma, définition, relation)] ; relation : "egal" ou "inclus"
# ("inclus" : les valeurs du schéma sont une partie de la liste, par exemple Calculé n'existe
# qu'en diffusion et bloque n'est jamais servi)
LISTES = {
    "statut-financement.csv": [("schema.json", "statutFinancement", "egal")],
    "forme-aide.csv": [("schema.json", "formeAide", "egal")],
    "finalite.csv": [("schema.json", "finalite", "egal")],
    "phase.csv": [("schema.json", "phase", "egal")],
    "phase-statut.csv": [("schema.json", "phaseStatut", "egal")],
    "origine.csv": [("schema.json", "origine", "inclus"), ("diffusion.json", "origine", "egal")],
    "ouverture.csv": [("diffusion.json", "ouverture", "inclus")],
    "statut-lien.csv": [("schema.json", "statutLien", "egal")],
    "statut-plan.csv": [("schema.json", "statutPlan", "egal")],
    "role-porteur-plan.csv": [("schema.json", "rolePorteurPlan", "egal")],
    "statut-fiche-action.csv": [("schema.json", "statutFiche", "egal")],
    "statut-participation.csv": [("schema.json", "statutParticipation", "egal")],
    "type-plan-financement.csv": [("schema.json", "typePlanFinancement", "egal")],
    "nomenclature-label.csv": [("schema.json", "nomenclatureLabel", "egal")],
    "valeur-budget-vert.csv": [("schema.json", "valeurBudgetVert", "egal")],
    "axe-budget-vert.csv": [("schema.json", "axeBudgetVert", "egal")],
    "base-budget.csv": [("schema.json", "budgetBase", "egal")],
    "etat-engagement.csv": [("schema.json", "etatEngagement", "egal")],
    "motif-cloture.csv": [("schema.json", "motifCloture", "egal")],
    "role-membre-consortium.csv": [("schema.json", "roleMembre", "egal")],
    "nature-projet.csv": [("diffusion.json", "natureObjet", "egal")],
    "type-acteur.csv": [("diffusion.json", "typeActeur", "egal")],
    "type-relation.csv": [("diffusion.json", "typeRelation", "egal")],
    "apport.csv": [("diffusion.json", "apport", "egal")],
    "porteur-protection.csv": [("diffusion.json", "porteurProtection", "egal")],
}

erreurs: list[str] = []


def charger(chemin: Path):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def objets(chemin: Path) -> list:
    """Les objets à valider : le contenu d'un fichier JSON, ou chaque ligne d'un fichier JSON Lines."""
    if chemin.suffix == ".jsonl":
        with open(chemin, encoding="utf-8") as f:
            return [json.loads(ligne) for ligne in f if ligne.strip()]
    return [charger(chemin)]


def registre(schemas: dict) -> Registry:
    return Registry().with_resources(
        (nom, Resource.from_contents(contenu)) for nom, contenu in schemas.items()
    )


def validateur(reg: Registry, fichier: str, definition: str | None = None) -> Draft202012Validator:
    cible = f"{fichier}#/$defs/{definition}" if definition else fichier
    return Draft202012Validator(
        {"$ref": cible}, registry=reg, format_checker=Draft202012Validator.FORMAT_CHECKER
    )


def feuilles(erreur):
    """Toutes les erreurs, y compris celles des branches anyOf / allOf."""
    yield erreur
    for sous in erreur.context or []:
        yield from feuilles(sous)


def verifier_schemas() -> dict:
    with open(RACINE / "schemas.yml", encoding="utf-8") as f:
        conf = yaml.safe_load(f)
    for cle in ("title", "description", "homepage", "schemas"):
        if cle not in conf:
            erreurs.append(f"schemas.yml : clé {cle} absente")
    schemas = {}
    for entree in conf["schemas"]:
        contenu = charger(RACINE / entree["path"])
        Draft202012Validator.check_schema(contenu)
        schemas[entree["path"]] = contenu
    if list(schemas)[0] != "schema.json":
        erreurs.append("schemas.yml : schema.json doit être le premier schéma (seul lu par schema.data.gouv.fr)")
    return schemas


def verifier_exemples(reg: Registry) -> None:
    for exemple, (fichier, definition) in VALIDES.items():
        validateurs = [validateur(reg, fichier)]
        if definition:
            validateurs.append(validateur(reg, fichier, definition))
        for n, donnee in enumerate(objets(EXEMPLES / exemple), 1):
            for v in validateurs:
                for e in v.iter_errors(donnee):
                    erreurs.append(f"{exemple} ({n}) devrait être valide : {e.json_path} {e.message}")
    for exemple, (fichier, definition, attendu) in INVALIDES.items():
        donnee = charger(EXEMPLES / exemple)
        if validateur(reg, fichier).is_valid(donnee):
            erreurs.append(f"{exemple} devrait être invalide pour {fichier}")
        trouvees = [f for e in validateur(reg, fichier, definition).iter_errors(donnee) for f in feuilles(e)]
        if not any(attendu in f.json_path or attendu in f.message for f in trouvees):
            erreurs.append(f"{exemple} : aucune erreur ne porte sur {attendu}")
    for chemin in sorted([*EXEMPLES.rglob("*.json"), *EXEMPLES.rglob("*.jsonl")]):
        relatif = chemin.relative_to(EXEMPLES).as_posix()
        if relatif not in VALIDES and relatif not in INVALIDES:
            erreurs.append(f"{relatif} : exemple non déclaré dans tests/verifier_depot.py")


def verifier_listes(schemas: dict) -> None:
    dossier = RACINE / "reference-data"
    for chemin in sorted(dossier.glob("*.csv")):
        if chemin.name not in LISTES:
            erreurs.append(f"reference-data/{chemin.name} : liste non rattachée à un schéma")
    for nom, cibles in LISTES.items():
        with open(dossier / nom, encoding="utf-8", newline="") as f:
            lignes = list(csv.DictReader(f))
        if not lignes or list(lignes[0]) != ["code", "libelle", "definition"]:
            erreurs.append(f"reference-data/{nom} : colonnes attendues code, libelle, definition")
            continue
        codes = [ligne["code"] for ligne in lignes]
        if len(codes) != len(set(codes)):
            erreurs.append(f"reference-data/{nom} : codes en double")
        for fichier, definition, relation in cibles:
            valeurs = [v for v in schemas[fichier]["$defs"][definition]["enum"] if v is not None]
            ok = valeurs == codes if relation == "egal" else set(valeurs) <= set(codes)
            if not ok:
                erreurs.append(f"reference-data/{nom} ne concorde pas avec {fichier}#/$defs/{definition}")


def main() -> int:
    schemas = verifier_schemas()
    reg = registre(schemas)
    verifier_exemples(reg)
    verifier_listes(schemas)
    for e in erreurs:
        print(f"ERREUR {e}")
    if not erreurs:
        print(f"OK : {len(schemas)} schémas, {len(VALIDES)} exemples valides, "
              f"{len(INVALIDES)} exemples invalides, {len(LISTES)} listes de valeurs")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
