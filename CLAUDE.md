# Priorité ROA · mémo de reprise (9 déc. 2026)

Appli de Raph (coordinateur des opérations aériennes à MRS) : pourcentage de fêtes travaillées par chaque **ROA** (1er bloc
du tableau de service) et **ordre de priorité** de repos pour Noël / Nouvel An (n°1 = le plus chargé = épargné en premier).
Construite avec Claude (claude.ai, session cloud) du 4 au 7 déc. 2026, reprise ensuite avec Claude Code sur le Mac.

**Travailler avec Raph** : en français, explications courtes, étape par étape, une vérification « ✅ » après chaque action,
une explication très courte de chaque terme technique. Il utilise surtout l'iPhone (appli installée), parfois le Mac.

## En ligne
- PWA hors connexion (GitHub Pages, ce dépôt, branche `main`) : https://planning-equipe-coa.github.io/roulement-roa/
  Push sur `main` = en ligne en ~1 min. Les téléphones voient « Nouvelle version disponible · toucher pour recharger ».
- Copie en artefact claude.ai « Priorité ROA » (slug 7d260841-558c-4eaf-b8f8-2507dbc73b7b) : ne se met à jour que depuis claude.ai.
  L'envoi direct du PDF par mail ne marche que depuis la PWA (le CSP de l'artefact bloque l'appel).

## Fichiers
- `index.html`, `sw.js`, `manifest.webmanifest`, icônes, `jspdf*.js`, `xlsx.mini.min.js` : **fichiers publiés, générés**.
  Ne pas modifier `index.html` à la main.
- `dev/app_template.html` : **la source de l'appli** (HTML + CSS + JS dans un seul fichier, `__DATA__` = emplacement des données).
- `dev/holidays.json` : données ROA, tous les jours du 1er déc. au 7 janv., années 2020 à 2027 (+ `2026p` = ancienne version 2026).
- `dev/scripts/build_pwa.py` : injecte les données + manifest + service worker → écrit `index.html` et `sw.js` à la racine
  (version du cache = empreinte du HTML). Vérifié le 9 déc. : la reconstruction redonne exactement la version en ligne.
- `dev/scripts/parse.py` + `build_data.py` : relisent les plannings Excel → `holidays.json`. `verify.py` : contrôle indépendant
  (0 écart sur 2020–2027 au 6 déc.). Les Excel sont **internes** : à mettre dans `dev/data/` (ignoré par git), jamais commités.
- `dev/scripts/imp.js` : même analyse en JavaScript (utilisée par « Importer un planning » dans l'appli ; testée identique sur les 8 fichiers).
- `dev/pwa/sw.js.tpl`, `dev/pwa/manifest.webmanifest`.

## Publier une modification
```
cd ~/Dev/roulement-roa          # ou là où le dépôt est cloné
# modifier dev/app_template.html (ou dev/holidays.json)
python3 dev/scripts/build_pwa.py
# tester : python3 -m http.server 8765  puis http://localhost:8765 (aucune erreur console, onglets OK)
git add -A && git commit -m "…" && git push
```

## Règles de calcul (décisions de Raph)
- **ROA seulement** (premier bloc du tableau). Toujours le **dernier onglet** de chaque fichier Excel (erreur corrigée le 6 déc. :
  Pagnon 2025 était en CA, l'ancien onglet disait J/J/M/M).
- Lecture : un jour = 4 sous-colonnes, la 1re compte ; ligne d'en-tête = suite de numéros de jours contenant 24 et 25 ; bloc lu
  jusqu'à une ligne vide ou « Contrôle ». Noms : « X (Y) » → X ; ligne « 1/2 T » prioritaire à la fusion ; « Sanchez » du bloc ROA
  → « Sanchez B. » ; suffixes 80 %, 32, M1… retirés.
- Codes : vacations M, S, N, J (J compte comme un matin si réglé) ; repos R, RF, RC, RCN, ATT, TN ; congés CA, FE… ;
  **neutres** (ni pour ni contre, exclus du prorata) : maladie, maternité, AT, etc. (`NEUTRE`).
- **Méthode unique `festLoad(r, keys)`** (9 déc. 2026) utilisée par Priorités, Période glissante, suggestions, équité, fiche agent :
  somme des coefficients de **toutes** les vacations tenues les 24, 25, 31/12 et 1er/01 (grille de 12 coefficients `GRID_DEF`,
  matin / soir / nuit, J = matin si réglé), jours neutres retirés et score ramené à une saison complète (prorata), malus
  « doublé » `S.dbl` si Noël ET Nouvel An travaillés. Moyenne des saisons pondérée par la mémoire des années (`S.decay`, 0,85),
  indice = charge / moyenne de l'équipe. Avant le 9 déc., Priorités ne comptait que 8 créneaux et différait de la Période glissante.
- **Congés (CA, FE…) posés sur les fêtes = repos** (non travaillé) : décision confirmée par Raph le 9 déc. 2026 (« ce sont des vacances »). Ne pas les neutraliser.
- Les 8 créneaux (`SLOTS` : 24 soir, 24 nuit, 25 matin, 25 soir, 31 soir, 31 nuit, 1er matin, 1er soir) ne servent plus qu'aux
  statistiques descriptives (onglet Stats, barres de la fiche agent) et aux suggestions d'affectation.
- Période glissante : ranking uniquement sur les vacations des 24/25/31/1 comprises dans la fenêtre, 3 rankings (Noël 24-25,
  Nouvel An 31-1, cumulé avec malus « doublé » si les deux sont faits). Exports limités à ces 4 jours.
- Trame 2027 (projection des années sans planning) : 7 lignes hebdomadaires, ancre lundi 06/12/2027, décalages Belzunce 0,
  Bernardin 1, Souriau 2, Pagnon 3, Rattier 4, Motch 5, Sanchez B. 6. Projections jusqu'à 2035/2040.

## Fonctions en place
Onglets Priorités, Anticiper (suggestion Noël / NA par permutations + projection pluriannuelle), Repos, Semaines, Période
glissante (glisser au doigt, dates, sélecteur d'année y compris futures), Comparer, Imprimer, Réglages. Exports PDF / PNG /
CSV / copie / mail / ICS sur tous les onglets ; **envoi direct du PDF** à l'adresse par défaut via un relais Google Apps Script
(compte Gmail d'équipe ; `MAIL_RELAY` + `MAIL_KEY` dans le template ; quota 40/jour, domaine mrs.aero seulement).
Ajouté le 6 déc. : confirmations (toasts) dans Réglages, cases modifiées en orange, aperçu du classement en direct ;
**import Excel** dans Réglages (reste sur l'appareil, `localStorage fetes_imp`) ; **simulateur d'échange** ; **fiche
« Pourquoi n°X ? »** ; **fiabilité** (points de couleur) ; **souhaits** Noël / Nouvel An (Anticiper, `S.pref`) ; **équité de
l'équipe** (écart en %, réel + projections 2028–2032). État sauvegardé dans `localStorage` (préfixe `fetes_`).

## Où on en est / à suivre
- Raph testait les 6 nouveautés du 6 déc. : attendre ses retours (surtout import Excel et simulateur d'échange).
- Quand le planning de **décembre 2027** (ou 2028) sort : soit Raph l'importe dans l'appli (seulement sur son appareil), soit
  le mettre dans `dev/data/`, ajouter le fichier dans `FILES` de `parse.py`, relancer `build_data.py` + `verify.py` +
  `build_pwa.py`, puis publier pour tout le monde.

## Point du 14 déc. 2026
- Fait : coefficients par défaut = 1 partout (prorata pur), réinitialisation automatique une fois sur chaque téléphone, texte d'aide
  de la grille mis à jour. Publié sur GitHub Pages et sur l'artefact claude.ai.
- iPhone : toucher « Nouvelle version disponible », puis vérifier Réglages → grille à 1 partout, badge « Valeurs par défaut ».
- Malus « doublé » : **0 par défaut** (Raph : « pas de malus de 50 % non plus »), remis à 0 une fois sur chaque appareil
  (`fetes_dblv` = 2) ; le curseur reste dans Réglages. Légende de la Période glissante mise à jour. Publié (GitHub + artefact).
- Mémoire des années : **1 par défaut** (Raph : « calcul simple au prorata des années ») = moyenne simple des saisons, remise à 1
  une fois sur chaque appareil (`fetes_decayv` = 2). Textes (aide, fiche « Pourquoi », légende) adaptés.
- Règle actuelle : **prorata pur** : vacations tenues les 24/25/31/1 (coefficients 1), ramenées à une saison complète si jours neutres,
  moyenne simple sur les saisons de l'agent, indice = moyenne / moyenne de l'équipe. Résultat au 14 déc. (2020–2026) : Belzunce 2,86
  vac./saison, Rattier 2,57, Sanchez B. 2,50, Bernardin 2,00, Motch 1,40, Souriau 1,00, Pagnon 0,71.
- **Partage de l'appli** (demandé le 14 déc.) : carte « Partager l'appli » en tête de Réglages : QR code SVG statique (lien de la PWA,
  vérifié au décodage), « Envoyer le lien » (feuille de partage iOS/Android, `navigator.share`, sinon copie), « Copier le lien »,
  aide « Installer sur l'écran d'accueil » (iPhone Safari / Android Chrome). `shareBind()` appelé par `renderSet`, `APP_URL` existant.
- **Correctif mise à jour (14 déc.)** : Raph voyait le bandeau « Nouvelle version » mais gardait l'ancienne page. Cause : le service
  worker remplissait son cache via le cache HTTP du navigateur (GitHub Pages : `max-age=600`) → ancienne `index.html` sous le nouveau
  nom de cache. Corrigé dans `dev/pwa/sw.js.tpl` : installation avec `cache:'reload'`, relecture en arrière-plan avec `cache:'no-cache'`.
- **Libellé « Veille » renommé** (14 déc., Raph : « pas clair ») : colonne « Soir 24/12 » (créneau `v24` = S le 24/12, réveillon),
  textes FULL / SHORT / aide / notes alignés. Plus aucun « veille » dans l'appli.
- **Période glissante : 7 jours par défaut** (14 déc., Raph : « quand on glisse, il faut 7 jours pas 8 ») : `ws:14, we:20` (15 → 21 déc.)
  au lieu de 15 → 22 ; le glissement garde la longueur (7 j). Boutons 7 / 8 / 14 j conservés.
- **Période glissante : cibler une journée ou un quart** (14 déc., demandé) : bouton « 1 j » (avec 7 / 8 / 14 j) et choix du quart
  `#slQ` Tous · Matin · Soir · Nuit (`S.slQ`, non mémorisé). `festLoad(r, keys, q)` ne compte que ce quart (J = matin), utilisé par
  `slBurdenEv` ; `slBurden` (période sans jour de fête) filtré pareil. Bandeau et exports indiquent « quart ciblé ». Priorités inchangé.
  Vérifié : 24/12 + Soir = même décompte que la colonne « Soir 24/12 » des Pourcentages.

## Point du 16 déc. 2026
- **Roulement fixe depuis 2027, « par le haut »** (décision de Raph) : nouvel onglet `rf` « Roulement » (après Anticiper).
  `rfCompute(endY)` : ordre 2027 = `ranking()` des saisons < 2027 (prorata pur) sur les ROA du planning 2027 ; chaque année le n°1
  passe dernier ; si un planning réel / importé existe pour l'année (`rfMembers`), départs retirés et arrivées ajoutées en dernier
  (alphabétique). Contrôle : rang au prorata cumulé avec la trame (`project` en mode trame) affiché « prorata n », orange si écart ≥ 3.
  Horizon `S.rfEnd` (2036 par défaut, jusqu'à 2040, `fetes_rfEnd`). Exports PDF / image / CSV / copie / envoi direct (`reportRf`).
  Testé : ordre 2027–2036, arrivée + départ simulés en 2029, PDF « Roulement_ROA_2027-2036.pdf ».
- Ordre obtenu : 2027 Belzunce, Rattier, Sanchez B., Bernardin, Motch, Souriau, Pagnon ; puis rotation d'un cran par an (cycle 7 ans).
- iPhone : « Nouvelle version disponible », puis onglet Roulement (faire glisser la barre d'onglets vers la gauche).
- **Plus de prorata cumulé à partir de 2027** (Raph, 16 déc. : « tout le monde est ok pour le roulement par le haut ») :
  contrôle « prorata n » retiré du Roulement ; onglet **Anticiper retiré de la barre** (code `renderRot`/`project` gardé, lien
  `?onglet=rot` → Roulement) ; Priorités renommé « Prorata 2020–2026 · base du roulement » avec lien vers Roulement ; encart Équité
  limité à 2020–2026 (ancienne version `renderEquity_old`) ; méthode (Réglages) : puce « Projection 2028 et au-delà » remplacée par
  « Prorata 2020–2026 » + « Roulement depuis 2027 ». Le prorata ne sert plus qu'à l'ordre de départ 2027.
- **Vocabulaire** (16 déc., Raph : « on a créé une appli de priorité pour poser ses vacances ») : plus de « à épargner » /
  « à solliciter ». 1 = **pose ses congés en premier** ; badges Prioritaire / Milieu / Choisit après ; conseils de la carte agent,
  légendes, exports, PDF, ICS, Roulement alignés ; KPI Pourcentages « A le plus / le moins travaillé les fêtes ».
- **Pourcentages, colonne « Total » clarifiée** (16 déc., Raph : « que tout soit clair d'un coup d'œil ») : en-tête « Nb de fois en
  poste / au repos », cellule = nombre de fois sur les 8 quarts + « en N s. » + moyenne « x/saison » ; texte d'aide réécrit
  (3/7 = 3 saisons sur 7). Rappel : Priorités compte TOUS les quarts des 24/25/31/1 (ex. Belzunce 20), Pourcentages seulement les 8.
- **Passe de clarté sur tous les onglets** (16 déc., Raph : « que tout soit clair quand on jette un œil ») :
  années « réalisé / planifié / théorique » en toutes lettres ; « Version 2026 » → « Planning 2026 utilisé » ; Pourcentages :
  colonne « ROA », titre « Qui a travaillé chaque quart de fête », « J. de l'An » retiré des en-têtes, légende « 7 s. » expliquée,
  KPI « 20 quarts travaillés les 24, 25, 31 et 1er en 7 saisons » ; « créneau » → « quart » dans les textes ; Priorités et Comparer :
  « Indice 1,53 » → « 1,53 × la moyenne », « Rang au prorata 2020–2026 », « Quarts de fête travaillés … en N saisons » ;
  Semaines : poids remis à 1 et « tous les jours au même poids » (`fetes_wv` = 2, `fetes_wv2` = 1, remise unique) + texte réécrit ;
  Période glissante : « Ranking total » (« + doublé » seulement si malus), années futures « prévision selon la trame, sans congés » ;
  **Affichage = ordre du Roulement 2027 / 2028** (`rfCompute`, plus de projection au prorata ni de « créneau suggéré »).
  Testé : 8 onglets sans erreur, exports PDF OK. iPhone : « Nouvelle version disponible », puis parcourir les onglets.
- **Deux roulements séparés : Noël (24/25) et Nouvel An (31/1er)** (16 déc. soir, demandé par Raph) : `rfCompute(endY, fete)` avec
  fete = 'noel' (tri sur `iN`) ou 'na' (tri sur `iA`), égalité départagée par la charge totale (`idx`) puis le nom. Onglet Roulement :
  deux tableaux `#rfT` (Noël) et `#rfT2` (Nouvel An), `rfTable` ; export PDF « Roulement_ROA_Noel_NouvelAn_2027-2036.pdf » (une page
  par fête) ; Affichage : 4 tableaux (Noël / Nouvel An × 2027 / 2028). Ordre 2027 Noël : Belzunce, Rattier, Sanchez B., Motch,
  Bernardin, Souriau, Pagnon (Sanchez B. et Motch à égalité 1,07 sur Noël) ; Nouvel An : Sanchez B., Belzunce, Rattier, Bernardin,
  Pagnon, Motch, Souriau. L'ancien classement global n'est plus affiché.
  iPhone : « Nouvelle version disponible », puis onglet Roulement (deux tableaux).
