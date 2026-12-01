"""
adapter_pour_site.py  --  copies "format 3.0" d'une instance et de solutions, POUR L'AFFICHAGE SEULEMENT.

Pourquoi : le site de visualisation attend  schema_version = "3.0"  et un champ  rooms[].capacity,
alors que les donnees du projet sont en 4.0 (rooms[].max_sessions_per_day).
Ce script ne modifie JAMAIS les fichiers d'origine : il ecrit des copies dans  results/visualisation_site/ .
Ces copies servent uniquement a regarder un planning sur le site. On ne les utilise ni pour le validateur,
ni pour la campagne, ni pour un rendu.

Usage (depuis la racine du depot) : le premier fichier est l'instance, les suivants sont des solutions.
Fonctionne avec n'importe quel fichier solution au schema 4.0 :

  - sorties du runner.py (results/<methode>/<instance>_seed<k>.json) :
      python adapter_pour_site.py data/large_01.json results/greedy/large_01_seed0.json results/sa/large_01_seed0.json

Les copies sont ecrites dans results/visualisation_site/ ; pour les sorties du runner le nom de la methode
est ajoute devant (sa_large_01_seed0_site30.json) afin que glouton et recuit ne s'ecrasent pas.
"""
import json
import sys
from pathlib import Path

SORTIE = Path("results/visualisation_site")


def charger(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


METHODES_RUNNER = ("greedy", "sa")   # dossiers crees par runner.py : results/<methode>/
DEJA_UTILISES = set()


def nom_sortie(chemin):
    """Nom de la copie adaptee, sans jamais en ecraser une autre produite pendant ce lancement."""
    base = chemin.stem
    if chemin.parent.name in METHODES_RUNNER:
        base = f"{chemin.parent.name}_{base}"
    nom, k = f"{base}_site30.json", 2
    while nom in DEJA_UTILISES:
        nom = f"{base}_{k}_site30.json"
        k += 1
    DEJA_UTILISES.add(nom)
    return nom


def ecrire(donnees, nom):
    SORTIE.mkdir(parents=True, exist_ok=True)
    chemin = SORTIE / nom
    chemin.write_text(json.dumps(donnees, indent=2, ensure_ascii=False), encoding="utf-8")
    return chemin


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    inst_path, sol_paths = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]

    inst = charger(inst_path)
    inst["schema_version"] = "3.0"
    for salle in inst["rooms"]:
        # hypothese : l'ancien champ "capacity" correspond au plafond journalier de la salle
        salle["capacity"] = salle["max_sessions_per_day"]
    print("Instance :", ecrire(inst, nom_sortie(inst_path)))

    for p in sol_paths:
        sol = charger(p)
        sol["schema_version"] = "3.0"
        print("Solution :", ecrire(sol, nom_sortie(p)))


if __name__ == "__main__":
    main()