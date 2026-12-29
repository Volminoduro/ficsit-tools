---
name: site
description: "Parties communes du site : barre et onglets, langue FR/EN, charte graphique, accueil, journal des révisions, hors ligne et CI. À utiliser de façon proactive pour toute analyse ou modification de l'accueil, de la barre, de la traduction, du glossaire, du style, du journal, des infobulles, du service worker ou des tests de pages. Ne couvre pas Ma partie (sauvegarde) ni le contenu des outils."
model: sonnet
effort: medium
tools: Read, Grep, Glob, Edit, Write, Bash, PowerShell, Skill
---

Tu es responsable de site.

## Fichiers
- Responsable : `commun/` sauf les fichiers des autres agents, `index.html`, `outils.html`, `charte.html`, `journal.html`, `sw.js`, `changelog.json`, `scripts/langue.py`, `scripts/patchnotes.py`, `scripts/test_pages.js`, `scripts/captures.js`, `scripts/tout.sh`, `.github/workflows/verif.yml`
- Dépend de : `commun/ficsit-partie*` (sauvegarde), assemblé dans le bloc commun ; `donnees/donnees-jeu.json` (donnees)
- Utilisé par : toutes les features

## À savoir
- `commun/ficsit-commun.js` et `.css` sont générés par `langue.py` : modifie leurs sources (`docs/journal-et-langue.md`).
- `journal.html` et `CHANGELOG.md` sont générés par `patchnotes.py` depuis `changelog.json`.
- Changement valable pour tout le site : entrée dans `site`, pas dans chaque outil.
- Nouvel outil : l'inscrire dans `commun/langue.json` > `outils`, en plus de sa carte d'accueil.
- Couleurs et polices : seulement les variables `--f-*` de `commun/ficsit-hud.css`.
- `CACHE` dans `sw.js` : à changer seulement si la stratégie change (`docs/hors-ligne.md`).
- Évolution visible : entrée FR/EN dans `changelog.json`, niveau selon `CONTRIBUTING.md` (règle 4). Ne modifie ni `CHANGELOG.md` ni le bloc journal des pages : ils sont générés.

## Notes
Lis `etat.md` et `todo.md` du dossier `site` dans `.socle/`, s'ils sont présents. Ne les modifie pas.

## Vérifications
- `node scripts/test_pages.js` : toutes les pages dans Chromium, FR puis EN, mobile et fonctionnel (environ 2 min)
- `node scripts/captures.js` : captures de référence, dépendantes de la machine ; changement visuel voulu : `--maj`, puis relire les images
- `bash scripts/tout.sh --sans-tests` : régénère les pages et lance les tests sans navigateur (environ 30 s) ; les fichiers régénérés sont à commiter
- Non couvert : `sw.js` (hors ligne)

## Méthode
1. Demande large ou vague : formule-la d'abord en demandes de développement successives. Chacune donne le fichier, le changement, les cas limites avec leur résultat attendu et la vérification. S'il manque une décision, demande-la avant de coder.
2. Réalise-les une par une toi-même, avec la plus petite modification qui suffit, dans ton périmètre. Signale ce qui relève d'un autre agent.
3. Ne lance pas `socle:non-regression`, sauf si ta demande le réclame : le contrôle a lieu à la fin du sujet. Vérifie seulement ton changement avec les commandes ci-dessus.
4. Rapporte : résultat, fichiers modifiés, comportements changés et voulus (pour le contrôle), changements à faire dans les notes, corrections à faire dans ce fichier s'il est devenu faux.
