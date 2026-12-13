#!/usr/bin/env python3
"""
Où travaillent les habitants : flux domicile-travail du recensement (Insee, « Mobilités professionnelles »).

    python3 mobilites.py territoire.json

Fichier attendu : departement/mobpro_flux_residence.csv, extrait du fichier national de l'Insee
(https://www.insee.fr/fr/statistiques/8998300, base « flux de mobilité, déplacements domicile-lieu de travail »),
réduit aux communes de résidence du département. Colonnes : CODGEO, LIBGEO, DCLT, L_DCLT, NBFLUX_C23_ACTOCC15P.
Les lieux de travail en Suisse ont un code qui commence par « SU ».

Écrit dans data.json, sous la clé « mob », pour chaque commune : le nombre d'actifs occupés et la part de ceux
qui travaillent sur place, dans la commune la plus peuplée du territoire, dans le territoire, en Suisse.
Ce sont des effectifs pondérés : en dessous de 200 actifs, les parts ne sont pas fiables et la commune
n'est pas détaillée (elle reste comptée dans le total du territoire). Rien d'autre n'est modifié.
"""
import csv, json, os, re, sys

SEUIL = 200   # en dessous, l'Insee recommande de ne lire que des ordres de grandeur

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    chemin = os.path.join(base, cfg.get("site", "site"), "data.json")
    source = os.path.join(base, cfg.get("commun", "departement"), "mobpro_flux_residence.csv")
    if not os.path.exists(source):
        sys.exit("Fichier absent : " + source + " (voir l'en-tête de ce script). data.json n'est pas modifié.")
    D = json.load(open(chemin, encoding="utf-8"))
    codes = {c["i"] for c in D["communes"]}
    pole = max(D["communes"], key=lambda c: c.get("p") or 0)["i"]
    lignes = list(csv.DictReader(open(source, encoding="utf-8-sig", newline="")))
    col = next((k for k in lignes[0] if k.startswith("NBFLUX")), None)
    if not col or not {"CODGEO", "DCLT"} <= set(lignes[0]):
        sys.exit("Colonnes inattendues dans " + source + " : data.json n'est pas modifié.")
    annee = (re.search(r"_C(\d\d)_", col) or [None, None])[1]
    T = {c: {"a": 0.0, "sp": 0.0, "po": 0.0, "te": 0.0, "ch": 0.0} for c in codes}
    for x in lignes:
        c = x["CODGEO"]
        if c not in codes:
            continue
        n, d, t = float(x[col]), x["DCLT"], T[c]
        t["a"] += n
        if d == c: t["sp"] += n
        if d == pole: t["po"] += n
        if d in codes: t["te"] += n
        if d.startswith("SU"): t["ch"] += n
    pct = lambda v, tot: int(round(100 * v / tot)) if tot else 0
    tot = {k: sum(t[k] for t in T.values()) for k in ("a", "te", "ch")}
    if tot["a"] < 1:
        sys.exit("Aucun flux pour les communes du territoire : data.json n'est pas modifié.")
    D["mob"] = {"an": 2000 + int(annee) if annee else None, "src": "Insee, mobilités professionnelles", "pole": pole,
                "tout": {"a": int(round(tot["a"])), "te": pct(tot["te"], tot["a"]), "ch": pct(tot["ch"], tot["a"])},
                "com": {c: {"a": int(round(t["a"])), "sp": pct(t["sp"], t["a"]), "po": pct(t["po"], t["a"]),
                            "te": pct(t["te"], t["a"]), "ch": pct(t["ch"], t["a"])}
                        for c, t in sorted(T.items()) if t["a"] >= SEUIL}}
    tmp = chemin + ".tmp"
    json.dump(D, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, chemin)
    print(f"Mobilités : {D['mob']['tout']} ; {len(D['mob']['com'])} communes détaillées sur {len(codes)}.")
