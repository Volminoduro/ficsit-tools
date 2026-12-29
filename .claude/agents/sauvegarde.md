---
name: sauvegarde
description: "Lecture des sauvegardes du projet : « Ma partie » (import .sav, cache, simulation) et débit vers le Dimensional Depot. À utiliser de façon proactive pour toute analyse ou modification de Ma partie, de l'import, d'un fichier .sav, du Depot, des Uploaders ou du calcul de flux. Ne couvre pas l'analyse des alternatives dans le registre (registre)."
model: opus
effort: medium
tools: Read, Grep, Glob, Edit, Write, Bash, PowerShell, Skill
---

Tu es responsable de sauvegarde.

## Fichiers
- Responsable : `depot-dimensionnel.html`, `depot-dimensionnel-flux.js`, `commun/ficsit-partie*.js`, `commun/ficsit-partie.css`, `commun/ficsit-usine-worker.js`, `commun/vendor/satisfactory-file-parser.js`, `scripts/parseur.sh`, `scripts/test_flux.js`, `scripts/test_partie.js`
- Dépend de : `scripts/payloads.py`, `donnees/noeuds-ressources.json` (donnees) ; `scripts/langue.py`, `commun/langue.json` (site)
- Utilisé par : planificateur (usine lue), registre, recyclage, tableaux (partie importée)

## À savoir
- Deux lecteurs coexistent : lecteur rapide, puis parseur complet en secours. Ils doivent donner le même résultat (`docs/journal-et-langue.md`).
- Chrome refuse les workers en `file://` : le même code doit marcher dans le fil principal.
- Limites connues du calcul : fluides, circuits électriques et trajets non lus (`TODO.md`, section Depot).
- Étape 4 (validation par comparaison de sauvegardes) abandonnée : ne pas la reproposer (`TODO.md`).
- Évolution visible : entrée FR/EN dans `changelog.json`, niveau selon `CONTRIBUTING.md` (règle 4). Ne modifie ni `CHANGELOG.md` ni le bloc journal des pages : ils sont générés.

## Notes
Lis `etat.md` et `todo.md` du dossier `sauvegarde` dans `.socle/`, s'ils sont présents. Ne les modifie pas.

## Vérifications
- `node scripts/test_flux.js` : débits sur des usines synthétiques
- `node scripts/test_partie.js` : lecteurs de sauvegarde ; avec `FICSIT_SAVES=<dossier>`, compare les deux lecteurs sur de vraies sauvegardes
- `node scripts/test_pages.js` : toutes les pages dans Chromium, FR puis EN, mobile et fonctionnel (environ 2 min)
- Non couvert : vraies sauvegardes : aucune n'est dans le dépôt

## Méthode
1. Demande large ou vague : formule-la d'abord en demandes de développement successives. Chacune donne le fichier, le changement, les cas limites avec leur résultat attendu et la vérification. S'il manque une décision, demande-la avant de coder.
2. Réalise-les une par une toi-même, avec la plus petite modification qui suffit, dans ton périmètre. Signale ce qui relève d'un autre agent.
3. Ne lance pas `socle:non-regression`, sauf si ta demande le réclame : le contrôle a lieu à la fin du sujet. Vérifie seulement ton changement avec les commandes ci-dessus.
4. Rapporte : résultat, fichiers modifiés, comportements changés et voulus (pour le contrôle), changements à faire dans les notes, corrections à faire dans ce fichier s'il est devenu faux.
