#!/usr/bin/env python3
"""
Accueil des enfants de moins de 3 ans : nombre de places et taux de couverture publiés par la Caf.

    python3 caf.py territoire.json

Lit quatre jeux de data.caf.fr (Licence Ouverte 2.0), sans clé :
  - nbpla_pe_epci, txcouv_pe_epci : l'intercommunalité entière ;
  - nbpla_pe_com, txcouv_pe_com   : les communes de plus de 10 000 habitants seulement (choix de la Caf).
Écrit le résultat dans data.json, sous la clé « caf ». Rien d'autre n'est modifié.
Ces chiffres sont annuels (situation de décembre) : relancer le script une fois par an suffit.
Si la source ne répond pas ou ne renvoie rien pour le territoire, data.json n'est pas touché.
"""
import json, os, sys, urllib.parse, urllib.request

BASE_CAF = "https://data.caf.fr/api/explore/v2.1/catalog/datasets/"


def lire(jeu, champ, codes):
    """Lignes d'un jeu pour une liste de codes (communes ou intercommunalités), année la plus récente d'abord."""
    ou = f"{champ} in (" + ",".join(f"'{c}'" for c in codes) + ")"
    q = urllib.parse.urlencode({"where": ou, "order_by": "annee desc", "limit": 100})
    req = urllib.request.Request(f"{BASE_CAF}{jeu}/records?{q}", headers={"User-Agent": "vivre-dans-un-territoire (commun numérique)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r).get("results") or []


def dernier(lignes, champ):
    """Par code, la ligne de l'année la plus récente."""
    out = {}
    for x in lignes:
        if x.get(champ) and x[champ] not in out:
            out[x[champ]] = x
    return out


def bloc(places, taux, suffixe):
    """Les chiffres gardés pour l'affichage : total, crèches, assistantes maternelles, garde à domicile, école, taux."""
    ent = lambda v: int(round(v)) if isinstance(v, (int, float)) else None
    b = {"an": places.get("annee"), "pl": ent(places.get("tot_offre_" + suffixe)), "cr": ent(places.get("pl_eaje_" + suffixe)),
         "am": ent(places.get("pl_am_ind_" + suffixe)), "dom": ent(places.get("pl_gad_ind_" + suffixe)),
         "pre": ent(places.get("pl_prescol_" + suffixe))}
    if taux and taux.get("annee") == places.get("annee"):
        t = taux.get("txcouv_" + suffixe)
        b["tx"] = round(t, 1) if isinstance(t, (int, float)) else None
    return b


def petite_enfance(sirens, communes):
    pe = dernier(lire("nbpla_pe_epci", "numepci", sirens), "numepci")
    te = dernier(lire("txcouv_pe_epci", "numepci", sirens), "numepci")
    pc = dernier(lire("nbpla_pe_com", "numcom", communes), "numcom")
    tc = dernier(lire("txcouv_pe_com", "numcom", communes), "numcom")
    caf = {"src": "Caf, data.caf.fr", "epci": {s: bloc(pe[s], te.get(s), "epci") for s in sirens if s in pe},
           "com": {c: bloc(pc[c], tc.get(c), "com") for c in communes if c in pc}}
    return caf if caf["epci"] or caf["com"] else None


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    chemin = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), cfg.get("site", "site"), "data.json")
    D = json.load(open(chemin, encoding="utf-8"))
    caf = petite_enfance(list(cfg["epci"]), [c["i"] for c in D["communes"]])
    if not caf:
        sys.exit("La Caf ne renvoie aucune ligne pour ce territoire : data.json n'est pas modifié.")
    D["caf"] = caf
    tmp = chemin + ".tmp"
    json.dump(D, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, chemin)
    print("Caf, moins de 3 ans :", json.dumps(caf, ensure_ascii=False))
