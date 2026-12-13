# Guide du gestionnaire — Vivre dans le Grand Annecy

Ce guide est destiné à la structure qui porte le site et à ses gestionnaires. Il n'apparaît pas sur le
site : les visiteurs n'y voient que les mentions légales et les sources (lien en bas de page).

Site : (adresse publique du site)

## Suivre le site au quotidien

- **Bilan de chaque nuit** : onglet **Actions** du dépôt → dernière exécution « Mise à jour des données
  et publication » → récapitulatif. Il dit, source par source, ce qui a été mis à jour, ce qui ne l'a pas
  été, pourquoi, et que faire.
- **Alerte par courriel** : si une même source échoue deux nuits de suite, le robot ouvre une fiche
  « Données non mises à jour » (onglet **Issues**). Pour la recevoir par courriel : bouton **Watch** en haut
  du dépôt → « Custom » → « Issues ». La fiche se ferme seule quand tout est revenu.
- **Corrections locales** (lieu déplacé ou fermé, pas encore corrigé à la source) : fichier
  `site/corrections.json` (bouton ✏️ sur GitHub). Le bilan de la nuit indique quand une correction peut
  être retirée parce que la source officielle est à jour.
- **Mises à jour de sécurité** : une fois par mois au plus, GitHub propose une mise à jour des actions du
  robot (onglet **Pull requests**). Cliquer sur « Merge », puis vérifier que la nuit suivante est verte.

## D'où viennent les données, ce qu'il reste à tenir, les limites

Le principe : reprendre automatiquement tout ce que l'État et ses opérateurs publient déjà, et ne garder à la main que ce qu'aucune donnée publique ne dit. Sur le site, le bouton « Voir d'où viennent les données », tout en haut, le montre bloc par bloc.

### 1. Données publiques ouvertes

17 jeux de données branchés : adresses, IGN, Insee, Éducation nationale, Assurance maladie, FINESS, SNCF, Rémi, service-public.fr, DVF, loyers, Arcep, Hub'eau, Géorisques, OpenStreetMap… Gratuites et réutilisables. Plus de 1 800 lieux sur la carte.

### 2. Mise à jour automatique, chaque nuit

Un petit programme télécharge les sources, garde les 20 communes de la communauté et régénère le site. Aucune saisie, aucune base à administrer.

### 3. Une courte liste tenue par la communauté de communes

Référents, ambassadeurs, dates des rencontres, témoignages, quelques textes. Ils se modifient en ligne, depuis un navigateur, sans rien installer.

### La fiabilité vient de la simplicité

**Une seule source par information** — Chaque donnée vient de celui qui la produit (Éducation nationale, Assurance maladie, SNCF…). Rien n'est recopié à la main.

**Chaque bloc dit d'où il vient** — Bouton « Voir d'où viennent les données » : vert = automatique, orange = communauté de communes. Une erreur se corrige chez le producteur.

**Si une source tombe en panne** — Le site garde la dernière version valide et l'indique dans le bilan de la nuit (voir plus bas). Si la panne dure deux nuits, les gestionnaires de la communauté de communes reçoivent un courriel automatique.

**Peu de choses à tenir à la main** — Une dizaine de rubriques (référents, rencontres, témoignages, textes), à relire une fois par an.

| Rubrique | Source publique | Mise à jour par la source | État |
|---|---|---|---|
| Adresses (recherche) | Base adresse nationale | En continu | ✔ Branché : 21 012 adresses |
| Fond de carte | IGN : Plan IGN v2 | En continu | ✔ Branché : extrait figé jusqu'au zoom 12 |
| Communes et population | IGN BD TOPO (populations légales Insee) | Chaque année | ✔ Branché : 20 communes |
| Écoles, collèges, lycées | Éducation nationale : annuaire de l'éducation | Chaque jour | ✔ Branché : 31 écoles et collèges, 28 lycées de la métropole |
| Bus et cars (arrêts, lignes, trajets vers Annecy) | Sibra et Région Auvergne-Rhône-Alpes (GTFS) | À chaque changement de service | ✔ Branché : 38 arrêts, 9 lignes |
| Trains Annecy – Lyon et Annecy – Genève | SNCF (GTFS national) | À chaque changement de service | ✔ Branché : 21 trains directs par jour |
| Médecins, dentistes, kinés, infirmiers… | Assurance maladie : annuaire des professionnels de santé | En continu | ✔ Branché : 186 soignants libéraux |
| Pharmacies, hôpitaux, maisons de santé, PMI, labos | Ministère de la Santé : FINESS | Chaque mois | ✔ Branché : 28 établissements, plus les hôpitaux et cliniques voisins |
| Mairies, France services, CAF, CPAM, CCAS… (horaires, téléphone) | Annuaire de l'administration (service-public.fr) | En continu | ✔ Branché : 46 services |
| Piscines, médiathèques, musées, zones d'activité | IGN : BD TOPO | Chaque trimestre | ✔ Branché : 130 équipements |
| Commerces, restaurants, aires de jeux, sport, bornes de recharge, hébergements | OpenStreetMap (base collaborative) | En continu | ✔ Branché : environ 520 lieux |
| Loyers | Carte des loyers de l'État | Chaque année | ✔ Branché : loyers des maisons, 20 communes |
| Prix des ventes immobilières | DVF (Direction générale des finances publiques) | Deux fois par an | ✔ Branché : ventes 2023-2025 |
| Fibre optique | Arcep | Chaque trimestre | ✔ Branché : taux par commune |
| Qualité de l'eau du robinet | Hub'eau (ministère de la Santé) | À chaque contrôle | ✔ Branché : dernier contrôle par commune |
| Risques naturels et technologiques | Géorisques | En continu | ✔ Branché : risques par commune |
| Résultats au brevet et au bac, effectifs des écoles | Éducation nationale : indicateurs de valeur ajoutée, effectifs par école | Chaque année | ✔ Branché : 42 collèges et lycées, 30 écoles |
| Performance énergétique des logements (DPE) | ADEME : DPE des logements existants | En continu | ✔ Branché : 6 716 diagnostics, par commune |
| Covoiturage | Base nationale des lieux de covoiturage (transport.data.gouv.fr) | En continu | ✔ Branché : 4 aires |
| Défibrillateurs | OpenStreetMap et Géo'DAE | En continu | ✔ Branché : 8 appareils |
| Stationnements vélo, points d'eau potable | OpenStreetMap | En continu | ✔ Branché : 30 et 14 points |
| Associations | Répertoire national des associations (RNA) | Chaque mois | ✔ Branché : 1 078 associations actives |
| Sorties, événements, balades, sites, producteurs | DATAtourisme (offices de tourisme) | Chaque nuit | ✔ Branché : mis à jour chaque nuit par le robot |
| Agences, entreprises qui recrutent, événements emploi | France Travail : Référentiel des agences, La Bonne Boite, Mes événements emploi | Chaque nuit | ✔ Branché : mis à jour chaque nuit par le robot |
| Offres d'emploi détaillées | France Travail : API Offres d'emploi | En continu | → Accès demandé (accès sous conditions) ; script prêt |
| Collège public de secteur selon l'adresse | Éducation nationale : carte scolaire des collèges publics | À chaque révision | ✔ Branché : 20 communes, un collège chacune |
| École de secteur | Mairies : périmètres scolaires, non publiés en données ouvertes | À chaque révision | → À demander aux mairies ; d'ici là, école la plus proche et renvoi vers la mairie |
| Vues à 360° de la visite | Rubrique retirée pour l'instant | | Non branché |
| Places en crèche, médecins qui prennent de nouveaux patients, logements à louer | Aucune source ouverte | — | ✖ Renvoi vers un référent |

### Ce que la communauté de communes devra tenir à jour

- **Annuaire des référents** (À chaque changement) : Accueil, logement, santé, emploi du conjoint : fonction, téléphone, courriel.
- **Réseau d'ambassadeurs** (Chaque trimestre) : Habitants volontaires, avec accord écrit (RGPD) et durée de conservation.
- **Rencontres des nouveaux arrivants** (2 à 4 fois par an) : Date, lieu, inscription.
- **Témoignages et photos** (1 à 2 fois par an) : Avec autorisation de diffusion écrite.
- **Entreprises partenaires et page recrutement** (Chaque année) : Nom, secteur, lien vers leurs offres.
- **Textes courts (communes, thèmes, territoire insolite)** (Relecture annuelle) : Rédigés une fois, relus avec les communes et les offices de tourisme.
- **Offres réservées aux partenaires (facultatif)** (Au fil de l'eau) : Seulement si elles ne sont pas déjà sur France Travail.
- **Réponses aux demandes du formulaire** (En continu) : C'est un service : quelqu'un doit répondre sous 48 h.

**En pratique :** une personne référente, quelques heures par trimestre pour les fiches. La vraie charge, c'est de répondre aux nouveaux arrivants : c'est un service, pas une base de données.

### Les limites à connaître

- **Une donnée publique dit ce qui existe, pas ce qui est disponible.** Places en crèche, médecins qui acceptent de nouveaux patients, logements à louer : aucune source ouverte. Le site oriente vers le bon interlocuteur.
- **Le collège de secteur est fiable, l'école de secteur ne l'est pas partout.** La carte scolaire des collèges est publiée par l'Éducation nationale et branchée. Celle des écoles relève des mairies : le site affiche l'école la plus proche et renvoie vers la mairie.
- **Temps de trajet estimés** (vol d'oiseau majoré de 30 %, vitesses moyennes). Un service de calcul d'itinéraires peut être branché ensuite.
- **OpenStreetMap est collaboratif.** Commerces, restaurants et aires de jeux y sont nombreux mais pas exhaustifs ; un commerçant ou une mairie peut les compléter gratuitement.
- **Indicateurs, pas expertises.** Loyers et prix sont des moyennes communales ; les risques sont ceux de la commune, pas de la parcelle (l'état des risques reste obligatoire à la vente ou à la location).
- **Deux rythmes de mise à jour.** Sorties, balades, lieux touristiques, santé et emploi : chaque nuit, automatiquement. Données de fond (adresses, écoles, commerces, transports, prix) : photographie du 11/12/2026, à rafraîchir une à deux fois par an (voir les coûts ci-dessous). Le fond de carte est intégré au site pour la vue d'ensemble ; en zoomant, et pour la vue aérienne, il est chargé en direct depuis l'IGN (gratuit, sans clé).
- **Qualité des sources.** Une école fermée ou un arrêt déplacé peut rester affiché le temps que le producteur corrige ; chaque information affiche sa source.
- **Accessibilité et données personnelles.** Le site ne collecte rien : le message au référent part de la messagerie de l'habitant. Reste la déclaration d'accessibilité (RGAA), obligatoire pour un site public, à publier par la communauté de communes.
- **Un site ne remplace pas l'accueil humain.** Sans référent qui répond et sans ambassadeurs, l'outil reste une vitrine.

### Faire vivre l'outil en autonomie

Le site est un dossier de fichiers, sans base de données ni serveur à administrer. Un robot gratuit le met à jour chaque nuit. La communauté de communes peut tout porter seul, avec un compte gratuit.

#### Un compte GitHub au nom de la communauté de communes

0 €

- Créer un compte « organisation » gratuit sur github.com (10 minutes).
- Le dépôt actuel y est transféré en un clic : site, robot de nuit et historique suivent.
- Ajouter les deux clés d'accès gratuites (DATAtourisme, France Travail) dans les réglages.
- Adresse fournie : nom-du-compte.github.io/…

#### Même chose, à l'adresse vivre.cc-loges.fr

0 € à ≈ 15 € par an

- Sous-adresse du site existant : gratuite, une ligne à ajouter chez le prestataire qui gère le nom de domaine.
- Ou nouveau nom de domaine : ≈ 10 à 15 € par an.
- Le cadenas (https) est fourni gratuitement.

#### Chez l'hébergeur de cc-loges.fr

Selon le contrat actuel

- Le dossier du site se copie tel quel chez n'importe quel hébergeur.
- Le robot de nuit reste sur le compte GitHub gratuit, ou est repris par le prestataire web (sur devis).
- Utile pour garder un seul prestataire, ou un hébergement en France.

### Tous les coûts, sans oubli

Aucun abonnement logiciel n'est nécessaire. Le seul coût récurrent obligatoire est du temps humain.

| Poste | Coût | Qui s'en charge | À savoir |
|---|---|---|---|
| Hébergement du site | 0 € | GitHub Pages | Gratuit pour un dépôt public. Limites : site de 1 Go (celui-ci pèse moins de 10 Mo), 100 Go de trafic par mois, largement suffisant. |
| Robot de mise à jour de nuit | 0 € | GitHub Actions | Gratuit pour un dépôt public. |
| Compte GitHub | 0 € | La communauté de communes | Offre gratuite pour les organisations. Deux personnes administratrices conseillées, pour ne jamais perdre l'accès. |
| Données publiques | 0 € | État et opérateurs | Licence Ouverte : réutilisation gratuite, en citant la source (déjà fait sur le site). |
| Clé DATAtourisme | 0 € | La communauté de communes | Compte gratuit sur datatourisme.fr. |
| Clés France Travail | 0 € | La communauté de communes | Compte gratuit sur francetravail.io. L'accès aux offres d'emploi détaillées se demande en ligne. |
| Fond de carte, polices, photos | 0 € | — | Plan IGN, polices et bibliothèques libres ; photos sous licence libre, auteurs cités. |
| Messages des habitants | 0 € | La communauté de communes | Une boîte e-mail existante (accueil, référent). Le site ne stocke rien. |
| Adresse du site | 0 € à ≈ 15 €/an | La communauté de communes | Gratuite en sous-adresse ; nouveau nom de domaine : ≈ 10 à 15 € par an. Le prestataire du nom de domaine peut facturer la petite intervention. |
| Mise en route | ≈ 1 journée | Un agent | Compte, transfert du dépôt, clés, adresse du référent, relecture des textes. |
| Référent accueil | Le vrai coût | La communauté de communes | Répondre aux messages, organiser les rencontres, animer les ambassadeurs. |
| Textes et rubriques | Quelques heures par trimestre | Le référent | Modifiables en ligne, depuis un navigateur. |
| Surveillance | ≈ 5 min par semaine | Le référent | Lire les courriels d'alerte ; la plupart du temps, rien à faire. |
| Corrections locales | Quelques minutes par signalement | Le référent | Noter le changement dans le fichier des corrections, prévenir le producteur (OpenStreetMap, Assurance maladie, ARS), retirer la correction quand le robot l'indique. |
| Données de fond | ½ journée, 1 à 2 fois par an | Une personne à l'aise avec l'informatique, ou un prestataire | Relancer le programme fourni pour rafraîchir écoles, commerces, transports et prix. |
| Réparation du robot | Rare, sur devis | Une personne à l'aise avec l'informatique, ou un prestataire | Seulement si une source change sa façon de publier. |
| Accessibilité (obligation légale) | Temps interne, ou audit sur devis | La communauté de communes | Déclaration d'accessibilité à publier : auto-évaluation possible. |
| Photos du territoire | 0 € ou sur devis | La communauté de communes | Facultatif : photos des services ou d'habitants (avec leur accord), ou photographe. |
| Faire connaître le site | Impression | La communauté de communes | Facultatif : affiche ou carte avec QR code, dans les entreprises et les mairies. |

**En résumé :** 0 € de frais obligatoires, environ 15 € par an pour une adresse à soi, et du temps : une journée pour démarrer, puis surtout celui du référent qui répond aux nouveaux arrivants.
