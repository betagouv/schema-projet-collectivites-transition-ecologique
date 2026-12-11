"""Vérifie la version du schéma.

- Chaque schéma déclaré dans schemas.yml porte une clé `version` au format X.Y.Z, la même partout.
- Aucune autre chaîne du schéma ne cite une version différente.
- Le CHANGELOG a une entrée pour cette version.
- Sur un tag, le tag vaut `v` suivi de cette version.
"""

import json
import os
import re

import yaml

MOTIF = r"v?\d+\.\d+\.\d+"


def check(obj, version, parents=""):
    """Parcourt le schéma et relève les chaînes qui citent une autre version."""
    errors = []
    if isinstance(obj, str):
        for found in re.findall(MOTIF, obj):
            if found.lstrip("v") != version:
                errors.append((parents, found))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            errors += check(item, version, parents=f"{parents}[{idx}]")
    elif isinstance(obj, dict):
        for key, value in obj.items():
            errors += check(value, version, parents=f"{parents}.{key}" if parents else key)
    return errors


with open("schemas.yml", encoding="utf-8") as f:
    conf = yaml.safe_load(f)

versions = {}
for entry in conf["schemas"]:
    with open(entry["path"], encoding="utf-8") as f:
        schema = json.load(f)
    version = schema.get("version")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise Exception(f"{entry['path']} : clé version absente ou mal formée ({version!r})")
    errors = check(schema, version)
    if errors:
        message = f"{entry['path']} : version {version} attendue, mais :"
        for path, found in errors:
            message += f"\n- {path} cite la version {found}"
        raise Exception(message)
    versions[entry["path"]] = version

if len(set(versions.values())) != 1:
    raise Exception(f"Les schémas n'ont pas la même version : {versions}")
version = next(iter(versions.values()))

with open("CHANGELOG.md", encoding="utf-8") as f:
    changelog = f.read()
if not re.search(rf"^## {re.escape(version)}\b", changelog, flags=re.M):
    raise Exception(f"CHANGELOG.md : pas d'entrée « ## {version} »")

ref = os.environ.get("GITHUB_REF", "")
if ref.startswith("refs/tags/") and ref != f"refs/tags/v{version}":
    raise Exception(f"Le tag {ref.removeprefix('refs/tags/')} ne correspond pas à la version {version}")

print(f"Version {version} cohérente : {', '.join(versions)}, CHANGELOG.md")
