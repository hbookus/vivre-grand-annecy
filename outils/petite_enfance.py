#!/usr/bin/env python3
"""
Crèches et relais petite enfance par commune : comptage tiré de la base permanente des équipements (Insee).

    python3 petite_enfance.py territoire.json

Fichier attendu : departement/bpe_petite_enfance.csv, extrait de la base permanente des équipements
(https://www.data.gouv.fr/datasets/bpe-base-permanente-des-equipements, Licence Ouverte 2.0), réduit au département
et aux types D502 (établissement d'accueil du jeune enfant), D509 (micro-crèche), D504 (relais petite enfance),
D503 (lieu d'accueil enfant-parent). Colonnes : code_commune, code_type.

La base ne donne ni le nom ni la capacité des structures, et leur position est souvent approximative :
seul le nombre par commune est gardé. Écrit dans data.json, sous la clé « pe ». Rien d'autre n'est modifié.
"""
import collections, csv, json, os, sys

TYPES = {"D502": "cr", "D509": "mc", "D504": "rpe", "D503": "laep"}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    chemin = os.path.join(base, cfg.get("site", "site"), "data.json")
    source = os.path.join(base, cfg.get("commun", "departement"), "bpe_petite_enfance.csv")
    if not os.path.exists(source):
        sys.exit("Fichier absent : " + source + " (voir l'en-tête de ce script). data.json n'est pas modifié.")
    D = json.load(open(chemin, encoding="utf-8"))
    codes = {c["i"] for c in D["communes"]}
    lignes = list(csv.DictReader(open(source, encoding="utf-8-sig", newline="")))
    if not lignes or not {"code_commune", "code_type"} <= set(lignes[0]):
        sys.exit("Colonnes inattendues dans " + source + " : data.json n'est pas modifié.")
    com = collections.defaultdict(collections.Counter)
    for x in lignes:
        if x["code_commune"] in codes and x["code_type"] in TYPES:
            com[x["code_commune"]][TYPES[x["code_type"]]] += 1
    if not com:
        sys.exit("Aucune structure dans les communes du territoire : data.json n'est pas modifié.")
    D["pe"] = {"src": "Insee, base permanente des équipements", "com": {c: dict(sorted(v.items())) for c, v in sorted(com.items())}}
    tmp = chemin + ".tmp"
    json.dump(D, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, chemin)
    tot = sum((v for v in com.values()), collections.Counter())
    print(f"Petite enfance : {dict(tot)} dans {len(com)} communes sur {len(codes)}.")
