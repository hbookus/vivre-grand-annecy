#!/usr/bin/env python3
"""
Sites de baignade surveillés et qualité de l'eau (ministère de la Santé, données ouvertes).

    python3 baignade.py territoire.json

Fichiers attendus dans departement/, réduits au département :
  - baignade_sites.csv      : sites déclarés pour la saison en cours (« Données de rapportage de la saison
                              balnéaire », https://www.data.gouv.fr/datasets/donnees-de-rapportage-de-la-saison-balneaire-1) ;
  - baignade_classement.csv : classement de la dernière saison terminée (même jeu), codes 1 à 4 ;
  - baignade_qualite.csv    : le même classement en clair (« Qualité des sites de baignade »,
                              https://www.data.gouv.fr/datasets/qualite-des-sites-de-baignade-1).
Le classement n'est gardé que si le code et le libellé concordent (1 = Excellent, 2 = Bon, 3 = Suffisant,
4 = Insuffisant) ; sinon le site est affiché sans classement. Un site qui n'est plus déclaré pour la saison
en cours est écarté.

Écrit dans data.json, sous la clé « baig » : une ligne par site, [nom, latitude, longitude, code commune,
classement, saison du classement]. Rien d'autre n'est modifié.
"""
import csv, json, os, re, sys

CODES = {"1": "Excellent", "2": "Bon", "3": "Suffisant", "4": "Insuffisant"}
ID = "Code unique d'identification du site de baignade"


def lire(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))


def nom_lisible(brut, commune):
    """« SEVRIER  LES CHOSEAUX_CLOS BERTHET » → « Les Choseaux, Clos Berthet » ; « DUINGT  MUNICIPALE » → « Baignade municipale »."""
    site = re.split(r"\s{2,}", brut.strip(), maxsplit=1)[-1].replace("_", ", ")
    site = re.sub(r"\s+", " ", site).title()
    return "Baignade municipale" if site.lower() == "municipale" else site


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    chemin = os.path.join(base, cfg.get("site", "site"), "data.json")
    dep = os.path.join(base, cfg.get("commun", "departement"))
    f = {k: os.path.join(dep, f"baignade_{k}.csv") for k in ("sites", "classement", "qualite")}
    if not os.path.exists(f["sites"]):
        sys.exit("Fichier absent : " + f["sites"] + " (voir l'en-tête de ce script). data.json n'est pas modifié.")
    D = json.load(open(chemin, encoding="utf-8"))
    communes = {c["i"]: c["n"] for c in D["communes"]}
    classement = {x[ID]: x for x in lire(f["classement"])} if os.path.exists(f["classement"]) else {}
    clair = {re.sub(r"\s+", " ", x["nom_site"]).strip(): x["qualite"] for x in lire(f["qualite"])} if os.path.exists(f["qualite"]) else {}
    out, ecarts = [], []
    for x in lire(f["sites"]):
        c = x["Code INSEE de la commune"]
        if c not in communes:
            continue
        brut = re.sub(r"\s+", " ", x["Nom du site de baignade"]).strip()
        k = classement.get(x[ID]) or {}
        code, lib = CODES.get(k.get("Classement", "")), clair.get(brut)
        if code and lib and code != lib:
            ecarts.append(brut); code = None
        qualite = code if (code and (lib is None or lib == code)) else ""
        out.append([nom_lisible(x["Nom du site de baignade"], communes[c]), round(float(x["Latitude (ETRS 89)"]), 5),
                    round(float(x["Longitude (ETRS 89)"]), 5), c, qualite, int(k["Saison balnéaire"]) if qualite else None])
    if not out:
        sys.exit("Aucun site de baignade dans les communes du territoire : data.json n'est pas modifié.")
    D["baig"] = sorted(out, key=lambda b: (communes[b[3]], b[0]))
    tmp = chemin + ".tmp"
    json.dump(D, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, chemin)
    print(f"Baignade : {len(out)} sites." + (f" Classements écartés (code et libellé discordants) : {ecarts}" if ecarts else ""))
    for b in D["baig"]:
        print("  ", communes[b[3]], "|", b[0], "|", b[4], b[5])
