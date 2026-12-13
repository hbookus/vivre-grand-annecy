#!/usr/bin/env python3
"""
Qualité de l'air : moyennes annuelles mesurées par les stations fixes du territoire.

    python3 air.py territoire.json

Fichier attendu : departement/air_annuel.csv, extrait du jeu « Concentrations moyennes annuelles » de l'observatoire
régional de l'air (pour Auvergne-Rhône-Alpes : https://data-atmoaura.opendata.arcgis.com/, licence ODbL, mention
obligatoire « Source Atmo Auvergne-Rhône-Alpes »). Colonnes : id_com, date_debut, nom_station, typologie, influence,
nom_poll, unite, valeur, validite, validation.

Seules les mesures marquées valides et validées sont gardées. L'année retenue est la plus récente pour laquelle
au moins deux stations du territoire ont une moyenne valide de dioxyde d'azote ; une station sans mesure valide
cette année-là n'est pas affichée. Écrit dans data.json, sous la clé « air ». Rien d'autre n'est modifié.
"""
import collections, csv, json, os, sys

POLLUANTS = {"dioxyde d'azote": "no2", "particules PM10": "pm10", "particules PM2,5": "pm25", "ozone": "o3"}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    chemin = os.path.join(base, cfg.get("site", "site"), "data.json")
    source = os.path.join(base, cfg.get("commun", "departement"), "air_annuel.csv")
    if not os.path.exists(source):
        sys.exit("Fichier absent : " + source + " (voir l'en-tête de ce script). data.json n'est pas modifié.")
    D = json.load(open(chemin, encoding="utf-8"))
    codes = {c["i"] for c in D["communes"]}
    lignes = list(csv.DictReader(open(source, encoding="utf-8-sig", newline="")))
    attendu = {"id_com", "date_debut", "nom_station", "typologie", "influence", "nom_poll", "unite", "valeur", "validite", "validation"}
    if not lignes or not attendu <= set(lignes[0]):
        sys.exit("Colonnes inattendues dans " + source + " : data.json n'est pas modifié.")
    M = collections.defaultdict(dict)   # (année, station) -> {polluant: valeur}
    S = {}
    for x in lignes:
        p = POLLUANTS.get(x["nom_poll"])
        if x["id_com"] not in codes or not p or x["validite"] != "t" or x["validation"] != "t" or x["unite"] != "µg/m³":
            continue
        try: v = float(x["valeur"])
        except ValueError: continue
        M[(int(x["date_debut"][:4]), x["nom_station"])][p] = v
        S[x["nom_station"]] = [x["id_com"], x["typologie"], x["influence"]]
    annees = sorted({a for a, _ in M}, reverse=True)
    annee = next((a for a in annees if sum(1 for (b, s), m in M.items() if b == a and "no2" in m) >= 2), None)
    if not annee:
        sys.exit("Pas assez de mesures valides pour le territoire : data.json n'est pas modifié.")
    st = [{"n": s, "c": S[s][0], "ty": S[s][1], "inf": S[s][2], **{k: v for k, v in sorted(m.items())}}
          for (a, s), m in sorted(M.items(), key=lambda kv: kv[1].get("no2", 0)) if a == annee]
    D["air"] = {"an": annee, "src": "Atmo Auvergne-Rhône-Alpes", "st": st}
    tmp = chemin + ".tmp"
    json.dump(D, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, chemin)
    print("Air", annee, ":")
    for s in st: print("  ", s)
