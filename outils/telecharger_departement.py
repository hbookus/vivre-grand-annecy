#!/usr/bin/env python3
"""
Télécharge les fichiers « départementaux » et nationaux dont construire.py a besoin.

    python3 telecharger_departement.py territoire.json [--associations]

Tout est en données ouvertes, sans clé. Les fichiers vont dans departement/ et national/
(à côté de territoire.json). Un fichier déjà présent n'est pas retéléchargé : supprimez-le
pour le rafraîchir. Une source injoignable est signalée et sautée : construire.py fera sans
(la rubrique correspondante sera simplement vide).

--associations : télécharge aussi le Répertoire national des associations (≈ 300 Mo).
"""
import re, csv, gzip, io, json, os, sys, time, urllib.parse, urllib.request

CFG = json.load(open(sys.argv[1], encoding="utf-8"))
BASE = os.path.dirname(os.path.abspath(sys.argv[1]))
DEP = CFG["dep"]
DEPD = os.path.join(BASE, CFG.get("commun", "departement")); NAT = os.path.join(BASE, "national")
os.makedirs(DEPD, exist_ok=True); os.makedirs(NAT, exist_ok=True)
U = {k: v for k, v in CFG.get("sources", {}).items() if isinstance(v, str) and v.startswith("http") and "…" not in v}  # adresses renseignées dans territoire.json


def log(*a): print("·", *a, flush=True)


def get(url, essais=4, timeout=300):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "vivre-dans-un-territoire (commun numérique)"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            if i == essais - 1:
                raise
            log("nouvel essai dans", 10 * (i + 1), "s :", e); time.sleep(10 * (i + 1))


def etape(nom, chemin, fn):
    if os.path.exists(chemin):
        log("déjà là :", os.path.relpath(chemin, BASE)); return
    try:
        fn(chemin); log("ok :", os.path.relpath(chemin, BASE))
    except Exception as e:
        log(f"⚠ {nom} non téléchargé ({e}). Voir references/sources.md pour le récupérer à la main.")


def ecrire(chemin, octets):
    open(chemin + ".tmp", "wb").write(octets); os.replace(chemin + ".tmp", chemin)


# 1. Base adresse nationale (recherche d'adresse du site)
etape("Base adresse nationale", os.path.join(DEPD, "adresses.csv.gz"),
      lambda p: ecrire(p, get(U.get("ban", f"https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/adresses-{DEP}.csv.gz"))))

# 2. Demandes de valeurs foncières (prix de vente), trois dernières années complètes
for y in CFG.get("dvf_annees", [time.localtime().tm_year - 3, time.localtime().tm_year - 2, time.localtime().tm_year - 1]):
    etape(f"DVF {y}", os.path.join(DEPD, f"dvf{y}.csv.gz"),
          lambda p, y=y: ecrire(p, get(f"https://files.data.gouv.fr/geo-dvf/latest/csv/{y}/departements/{DEP}.csv.gz")))

# 3. FINESS (établissements de santé et médico-sociaux)
etape("FINESS", os.path.join(DEPD, "finess.json"), lambda p: ecrire(p, get(
    "https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/healthref-france-finess/exports/json?"
    + urllib.parse.urlencode({"where": f'dep_code="{DEP}"'}))))

# 4. Carte scolaire des collèges publics
etape("Carte scolaire", os.path.join(DEPD, "carte_scolaire.json"), lambda p: ecrire(p, get(
    "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-carte-scolaire-colleges-publics/exports/json?"
    + urllib.parse.urlencode({"where": f'code_departement="{DEP.zfill(3)}"'}))))


# 5. Lieux de covoiturage (base nationale, filtrée sur le département)
def bnlc(p):
    url = U.get("bnlc", "https://www.data.gouv.fr/api/1/datasets/r/4fd78dee-e122-4c0d-8bf6-ff55d79f3af1")  # lien permanent data.gouv
    rows = []
    for r in csv.DictReader(io.StringIO(get(url).decode("utf-8-sig"))):
        if not (r.get("insee") or "").zfill(5).startswith(DEP):
            continue
        try:
            rows.append({"insee": r["insee"].zfill(5), "nom_lieu": r.get("nom_lieu"), "type": r.get("type"), "Xlong": float(r["Xlong"]), "Ylat": float(r["Ylat"]),
                         "nbre_pl": int(float(r.get("nbre_pl") or 0)), "ouvert": str(r.get("ouvert", "true")).lower() not in ("false", "0", "non")})
        except (ValueError, KeyError):
            continue
    ecrire(p, json.dumps(rows, ensure_ascii=False).encode())
etape("Lieux de covoiturage", os.path.join(DEPD, "bnlc.json"), bnlc)


# 6. Carte des loyers (national : sert aussi au comparateur « ici ou là-bas »)
def loyers(p):
    url = U.get("loyers", "https://www.data.gouv.fr/api/1/datasets/r/55b34088-0964-415f-9df7-d87dd98a09be")  # édition 2025, appartements
    brut = get(url)
    try:
        txt = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        txt = brut.decode("cp1252")   # fichiers Excel français ; jamais cp1250 (donnerait « Vallčres »)
    if len(re.findall(r"[čęřěůĺ]", txt)) > 20:   # noms français mal décodés : on refuse plutôt que publier
        sys.exit("· ⚠ loyers : accents mal décodés (ex. « č » au lieu de « è »), fichier non écrit")
    sep = ";" if txt.split("\n", 1)[0].count(";") > txt.split("\n", 1)[0].count(",") else ","
    out = []
    for r in csv.DictReader(io.StringIO(txt), delimiter=sep):
        try:
            out.append([r["INSEE_C"], r["LIBGEO"], r["DEP"], round(float(r["loypredm2"].replace(",", ".")), 1)])
        except (KeyError, ValueError):
            continue
    if len(out) < 30000:
        raise ValueError(f"seulement {len(out)} communes lues : vérifier l'adresse du fichier")
    ecrire(p, json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode())
etape("Carte des loyers", os.path.join(NAT, "loyers_fr.json"), loyers)

# 7. Éligibilité à la fibre (ARCEP) : facultatif, adresse à renseigner (voir references/sources.md)
if U.get("arcep"):
    etape("Fibre (ARCEP)", os.path.join(DEPD, "arcep_techno.csv"), lambda p: ecrire(p, get(U["arcep"])))
else:
    log("Fibre (ARCEP) : adresse non renseignée dans territoire.json > sources.arcep (facultatif)")

# 8. Horaires des cars et des trains (GTFS) : adresses à renseigner (transport.data.gouv.fr)
for cle, nom in (("gtfs", "cars"), ("gtfs_trains", "trains")):
    if U.get(cle):
        etape(f"GTFS {nom}", os.path.join(DEPD, f"gtfs_{nom}.zip"), lambda p, c=cle: ecrire(p, get(U[c])))
    else:
        log(f"GTFS {nom} : adresse non renseignée dans territoire.json > sources.{cle} (voir references/sources.md)")

# 9. Associations (facultatif, lourd)
if "--associations" in sys.argv:
    etape("Associations (RNA)", os.path.join(NAT, "waldec.parquet"),
          lambda p: ecrire(p, get(U.get("rna", "https://data-pipeline-open.s3.sbg.io.cloud.ovh.net/rna/waldec.parquet"), timeout=1800)))
    # La nomenclature nationale des associations n'est publiée en données ouvertes que par Orléans Métropole
    # (fiche data.gouv.fr « Répertoire national des associations - Nomenclature WALDEC »). Elle est la même
    # pour toute la France : un seul téléchargement, puis le fichier gardé dans national/ est réutilisé.
    etape("Nomenclature des associations", os.path.join(NAT, "nomenclature_waldec.json"), lambda p: ecrire(p, get(
        U.get("rna_nomenclature", "https://data.orleans-metropole.fr/api/explore/v2.1/catalog/datasets/rna-associations-nomenclature-waldec/exports/json"))))
else:
    log("Associations : ajouter --associations pour télécharger le répertoire national (≈ 300 Mo)")

log("Terminé. Étape suivante : python3 construire.py territoire.json")
