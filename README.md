# Vivre dans le Grand Annecy : démo non officielle

Démonstration d'un portail d'accueil des nouveaux arrivants et nouveaux salariés du Grand Annecy (34 communes), construite à partir de données publiques par HOCUSBOOKUS. **Elle n'a aucun lien avec la collectivité et n'est pas un service officiel.** Identité neutre : ni logo ni marque.

Le visiteur tape sa future adresse : écoles et collège de secteur, santé, commerces, transports, temps de trajet, balades, sorties, entreprises qui recrutent et prix du logement s'affichent, chacun avec sa source.

Site réalisé avec la skill libre « Vivre dans un territoire » (commun numérique, licence EUPL 1.2).

> **Gestionnaires** : le mode d'emploi complet (suivi de chaque nuit, ce qu'il faut tenir à jour, limites, coûts) est dans [GUIDE-GESTIONNAIRE.md](GUIDE-GESTIONNAIRE.md). Il n'est pas visible sur le site.

## Comment ça marche

- `site/` : le site, uniquement des fichiers fixes (aucun serveur, aucune base de données, aucun service tiers).
- `robot/` : scripts Python (bibliothèque standard seulement) qui relisent chaque nuit les sources ouvertes.
- `.github/workflows/mise-a-jour.yml` : chaque nuit, GitHub lance les scripts, enregistre les données du jour et publie le site sur GitHub Pages. Si une source ne répond pas, la version de la veille est gardée et le bilan de la nuit (`site/etat.json`) l'indique dans le récapitulatif de la nuit (onglet **Actions**).
- `outils/` : configuration du territoire et programme qui construit les données de référence (à relancer une à deux fois par an). Ils ne tournent pas sur GitHub.

## Être prévenu quand des données ne sont plus mises à jour

Chaque nuit, le robot écrit un bilan source par source (mise à jour ou non, pourquoi, que faire), visible dans l'onglet **Actions** du dépôt (récapitulatif de chaque nuit). Si une même source échoue **deux nuits de suite**, il ouvre une fiche « Données non mises à jour » dans l'onglet **Issues**, la tient à jour, puis la ferme seule quand tout est revenu.

Pour recevoir ces fiches par courriel : avoir un compte GitHub (gratuit), puis bouton **Watch** en haut de la page du dépôt → « Custom » → cocher « Issues ». Chaque gestionnaire le fait pour lui-même.

## Corriger une information en attendant la source officielle

Les lieux viennent des sources publiques (Assurance maladie, FINESS, OpenStreetMap…), qui ont parfois des mois de retard sur le terrain. Chaque lieu de la carte a un bouton « Signaler une erreur » qui prépare un e-mail au référent.

Le référent note le changement dans `site/corrections.json` (bouton ✏️ sur GitHub) : action `deplacer` (nouvelle adresse et position) ou `fermer`. Le site applique la correction aussitôt, avec la mention « corrigé par… le… ». Chaque nuit, le robot vérifie si la source a rattrapé son retard ; le bilan de la nuit (onglet **Actions**) indique alors « correction à retirer ». Pensez aussi à prévenir le producteur (une fiche OpenStreetMap se corrige en deux minutes ; pour la santé, le professionnel déclare son changement à l'Assurance maladie et à l'ARS).

## Reprendre le site en autonomie

1. Créer un compte « organisation » GitHub gratuit au nom du porteur, avec deux administrateurs.
2. **Settings → Transfer ownership** sur ce dépôt, vers ce compte : site, robot et historique suivent.
3. Dans le nouveau dépôt : **Settings → Pages** → Source « GitHub Actions » ; **Settings → Secrets and variables → Actions** → ajouter les clés (tableau ci-dessous).
4. Facultatif : adresse à soi (**Settings → Pages → Custom domain**), après avoir ajouté l'enregistrement demandé chez le gestionnaire du nom de domaine.
5. Remplacer l'adresse du référent (`REFERENT_MAIL` dans `site/index.html`) par la boîte e-mail du référent accueil.

Le détail de tous les coûts est dans [GUIDE-GESTIONNAIRE.md](GUIDE-GESTIONNAIRE.md).

## Réglages (une seule fois)

1. **Settings → Pages** : « Source » = **GitHub Actions**.
2. **Settings → Secrets and variables → Actions** :

| Nom | Type | Contenu |
|---|---|---|
| `DATATOURISME_KEY` | Secret | Clé API DATAtourisme |
| `FT_CLIENT_ID` | Secret | Identifiant client de l'application France Travail |
| `FT_CLIENT_SECRET` | Secret | Clé secrète de l'application France Travail |
| `FT_ACTIF` | Variable | `oui` seulement quand `FT_CLIENT_ID` et `FT_CLIENT_SECRET` sont en place ; sans cela le robot ne consulte pas France Travail |
| `FT_OFFRES` | Variable | `oui` seulement quand France Travail aura accordé l'accès à l'API Offres d'emploi |

Les clés ne doivent jamais être écrites dans un fichier du dépôt.

## Mettre à jour à la main

Onglet **Actions** → « Mise à jour des données et publication » → **Run workflow**.

## Une fois par an : accueil des moins de 3 ans (Caf)

Les nombres de places et le taux de couverture viennent de data.caf.fr (Licence Ouverte 2.0). Ils sont annuels : le robot de nuit ne les relit pas. Pour les rafraîchir : `python3 outils/caf.py outils/territoire.json`, puis enregistrer `site/data.json`. La Caf ne publie le détail par commune que pour les communes de plus de 10 000 habitants ; les autres voient le chiffre de l'intercommunalité.

## Une fois par an : lieux de travail (Insee) et baignade (ministère de la Santé)

- `python3 outils/mobilites.py outils/territoire.json` : où travaillent les habitants de chaque commune, d'après le recensement. Fichier à poser dans `outils/departement/` (adresse et format dans l'en-tête du script). Les communes de moins de 200 actifs ne sont pas détaillées.
- `python3 outils/baignade.py outils/territoire.json` : sites de baignade surveillés et classement de la dernière saison. Trois fichiers à poser dans `outils/departement/` (adresses dans l'en-tête du script).

- `python3 outils/petite_enfance.py outils/territoire.json` : nombre de crèches et de relais petite enfance par commune (Insee, base permanente des équipements).
- `python3 outils/air.py outils/territoire.json` : moyennes annuelles des stations de mesure de l'air (Atmo Auvergne-Rhône-Alpes, licence ODbL : la mention « Source Atmo Auvergne-Rhône-Alpes » doit rester affichée).

Ces scripts ne modifient que leur clé dans `site/data.json`. Les fichiers bruts restent hors du dépôt.

## Ce que le porteur tient à jour

Textes d'accueil, anecdotes, référents, dates des rencontres, témoignages. Le détail est dans [GUIDE-GESTIONNAIRE.md](GUIDE-GESTIONNAIRE.md).

## Sources et licences

Données publiques sous Licence Ouverte Etalab 2.0 (Base adresse nationale, IGN, Éducation nationale, Assurance maladie, FINESS, Hub'eau, réseau régional de cars, SNCF, service-public.fr, Arcep, Géorisques, DVF, carte des loyers, ADEME, France Travail, DATAtourisme, RNA) ; OpenStreetMap © contributeurs OpenStreetMap, ODbL ; fond Plan IGN © IGN ; vues 360° Panoramax ; photos Wikimedia Commons (auteurs et licences indiqués sur le site). Bibliothèques Leaflet (BSD-2) et Pannellum (MIT) ; polices Raleway et Open Sans (SIL Open Font License 1.1).
