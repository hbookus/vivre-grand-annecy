#!/usr/bin/env python3
"""
Photos libres pour le site : Wikimedia Commons (photos à plat) et Panoramax (vues 360°).

  Chercher des photos Commons (paysage, largeur ≥ 1600 px, licence et auteur relevés) :
    python3 photos.py commons "Château de Châteauneuf-sur-Loire" [--n 8]
  Télécharger une photo Commons choisie, en WebP pour le site :
    python3 photos.py commons-prendre "File:Nom exact.jpg" site/img/chateau.webp [--largeur 1600]

  Chercher des vues 360° Panoramax autour d'un point (planche-contact dans photos-candidats/) :
    python3 photos.py panoramax nom_arret 47.95 2.29 [--rayon 0.004]
  Télécharger une vue 360° choisie (panorama + affiche à plat vers l'azimut voulu) :
    python3 photos.py panoramax-prendre <id> site/img/v-nom [--yaw -20]

Chaque recherche écrit un fichier JSON avec la licence et l'auteur : ils doivent apparaître
sur le site (crédits de la visite et des photos). Les photos de personnes reconnaissables,
les logos et les œuvres protégées sont à écarter.
"""
import io, json, math, os, re, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "vivre-dans-un-territoire/1.0 (commun numérique ; photos libres)"}
OUT = "photos-candidats"


def get(u, essais=5):
    for i in range(essais):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e:
            if i == essais - 1:
                raise
            time.sleep(4 * (i + 1))  # Commons limite les requêtes trop rapprochées


def opt(nom, defaut):
    return type(defaut)(sys.argv[sys.argv.index(nom) + 1]) if nom in sys.argv else defaut


def commons(q, n):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6,
        "gsrlimit": n * 2, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1600})
    d = json.loads(get(u))
    out = []
    for p in sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = p["imageinfo"][0]; m = ii["extmetadata"]
        if ii["width"] < 1600 or ii["width"] < ii["height"] * 1.2:
            continue  # trop petite, ou pas en paysage
        out.append({"titre": p["title"], "licence": m.get("LicenseShortName", {}).get("value", ""),
                    "auteur": re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip(),
                    "page": ii.get("descriptionurl"), "apercu": ii.get("thumburl")})
        if len(out) >= n:
            break
    return out


def webp(octets, dest, largeur):
    from PIL import Image
    im = Image.open(io.BytesIO(octets)).convert("RGB")
    if im.width > largeur:
        im = im.resize((largeur, round(im.height * largeur / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    im.save(dest, "WEBP", quality=78, method=6)
    return im.size


def panoramax(nom, lat, lon, r, n=8):
    from PIL import Image, ImageDraw
    d = json.loads(get(f"https://api.panoramax.xyz/api/search?bbox={lon-r},{lat-r},{lon+r},{lat+r}&limit=200"))
    c = []
    for f in d.get("features", []):
        p = f["properties"]
        if (p.get("pers:interior_orientation") or {}).get("field_of_view") != 360:
            continue
        auteur = (f.get("providers") or [{}])[0].get("name", "")
        if "@" in auteur:
            continue  # pas d'adresse e-mail en guise de nom d'auteur
        lo, la = f["geometry"]["coordinates"]
        c.append({"id": f["id"], "distance_m": round(math.hypot((la - lat) * 111, (lo - lon) * 75) * 1000), "lat": la, "lon": lo,
                  "date": p.get("datetime", "")[:10], "licence": p.get("license"), "auteur": auteur, "collection": f.get("collection"),
                  "azimut": p.get("view:azimuth"), "sd": f["assets"]["sd"]["href"], "hd": f["assets"]["hd"]["href"]})
    c.sort(key=lambda x: x["distance_m"]); choix = []; vus = set()
    for x in c:  # un cliché par collection et par tranche de 60 m, pour varier
        k = (x["collection"], x["distance_m"] // 60)
        if k not in vus:
            vus.add(k); choix.append(x)
        if len(choix) >= n:
            break
    os.makedirs(OUT, exist_ok=True)
    json.dump(choix, open(f"{OUT}/{nom}.json", "w"), ensure_ascii=False, indent=1)
    ims = []
    for i, x in enumerate(choix):
        try:
            im = Image.open(io.BytesIO(get(x["sd"]))).convert("RGB"); im.thumbnail((640, 320))
        except Exception:
            continue
        ImageDraw.Draw(im).rectangle((0, 0, 190, 22), fill="black")
        ImageDraw.Draw(im).text((4, 4), f"{i}  {x['distance_m']} m  {x['date']}", fill="white"); ims.append(im)
    if ims:
        planche = Image.new("RGB", (1280, 320 * ((len(ims) + 1) // 2)), "white")
        for i, im in enumerate(ims):
            planche.paste(im, ((i % 2) * 640, (i // 2) * 320))
        planche.save(f"{OUT}/{nom}.jpg", quality=72)
    print(f"{nom} : {len(c)} vues 360°, {len(ims)} retenues → {OUT}/{nom}.jpg et .json")


def perspective(im, yaw, pitch=0, fov=90, W=1200, H=700):
    """Affiche « à plat » extraite d'un panorama équirectangulaire, vers l'azimut yaw (degrés)."""
    import numpy as np
    from PIL import Image
    a = np.asarray(im); h, w, _ = a.shape
    f = (W / 2) / np.tan(np.radians(fov) / 2)
    x, y = np.meshgrid(np.arange(W) - W / 2, np.arange(H) - H / 2)
    d = np.stack([x, -y, np.full_like(x, f, dtype=float)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
    p = np.radians(pitch); d = d @ np.array([[1, 0, 0], [0, np.cos(p), np.sin(p)], [0, -np.sin(p), np.cos(p)]]).T
    lon = np.arctan2(d[..., 0], d[..., 2]) + np.radians(yaw); lat = np.arcsin(np.clip(d[..., 1], -1, 1))
    u = ((lon / (2 * np.pi) + 0.5) % 1) * w; v = (0.5 - lat / np.pi) * h
    return Image.fromarray(a[np.clip(v.astype(int), 0, h - 1), np.clip(u.astype(int), 0, w - 1)])


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "commons":
        r = commons(sys.argv[2], opt("--n", 8))
        os.makedirs(OUT, exist_ok=True)
        f = f"{OUT}/commons-{re.sub('[^a-z0-9]+', '-', sys.argv[2].lower())[:40]}.json"
        json.dump(r, open(f, "w"), ensure_ascii=False, indent=1)
        for x in r:
            print(f"- {x['titre']}  [{x['licence']}, {x['auteur']}]")
        print("→", f)
    elif cmd == "commons-prendre":
        d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
            "action": "query", "format": "json", "titles": sys.argv[2], "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": opt("--largeur", 1600)})))
        ii = next(iter(d["query"]["pages"].values()))["imageinfo"][0]; m = ii["extmetadata"]
        print("taille :", webp(get(ii["thumburl"]), sys.argv[3], opt("--largeur", 1600)))
        print("crédit :", re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip(), "·", m.get("LicenseShortName", {}).get("value", ""))
    elif cmd == "panoramax":
        panoramax(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), opt("--rayon", 0.004))
    elif cmd == "panoramax-prendre":
        from PIL import Image
        d = json.loads(get(f"https://api.panoramax.xyz/api/search?ids={sys.argv[2]}"))
        f = d["features"][0]; im = Image.open(io.BytesIO(get(f["assets"]["hd"]["href"]))).convert("RGB")
        base = sys.argv[3]
        if im.width > 4096:
            im = im.resize((4096, 2048), Image.LANCZOS)
        os.makedirs(os.path.dirname(base) or ".", exist_ok=True)
        im.save(base + "-360.webp", "WEBP", quality=72, method=6)
        perspective(im, opt("--yaw", 0.0)).save(base + ".webp", "WEBP", quality=78, method=6)
        p = f["properties"]
        print("ok :", base + "-360.webp", base + ".webp", "| auteur :", (f.get("providers") or [{}])[0].get("name", ""), "| licence :", p.get("license"))
    else:
        sys.exit(__doc__)
