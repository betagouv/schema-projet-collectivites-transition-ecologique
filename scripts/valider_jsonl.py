"""Valide un fichier JSON Lines contre le profil d'échange (schema.json).

Chaque ligne est un objet, un projet ou un financement seul, et se valide seule (§3).

Usage, depuis la racine du dépôt : python scripts/valider_jsonl.py envoi.jsonl
"""

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA = Path(__file__).resolve().parent.parent / "schema.json"


def feuilles(erreur):
    """Les erreurs les plus précises, y compris dans les branches anyOf / allOf."""
    if not erreur.context:
        yield erreur
    for sous in erreur.context or []:
        yield from feuilles(sous)


def main(chemin: str) -> int:
    with open(SCHEMA, encoding="utf-8") as f:
        validateur = Draft202012Validator(json.load(f), format_checker=Draft202012Validator.FORMAT_CHECKER)
    erreurs = 0
    with open(chemin, encoding="utf-8") as f:
        for n, ligne in enumerate(f, 1):
            if not ligne.strip():
                continue
            try:
                objet = json.loads(ligne)
            except json.JSONDecodeError as e:
                print(f"ligne {n} : JSON invalide ({e.msg})")
                erreurs += 1
                continue
            if isinstance(objet, list):
                print(f"ligne {n} : une ligne contient un seul objet, pas un tableau")
                erreurs += 1
                continue
            trouvees = [f for e in validateur.iter_errors(objet) for f in feuilles(e)]
            if trouvees:
                profonde = max(trouvees, key=lambda e: len(e.absolute_path))
                print(f"ligne {n} : {profonde.json_path} {profonde.message}")
                erreurs += 1
    print("ok" if not erreurs else f"{erreurs} ligne(s) invalide(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
