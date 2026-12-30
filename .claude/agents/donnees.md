---
name: donnees
description: "Données de jeu du projet : référentiel, icônes, nœuds, paliers, génération des payloads et mise à jour après un patch du jeu. À utiliser de façon proactive pour toute analyse ou modification des données, des recettes, des paliers, des payloads, des icônes ou pour une mise à jour de Satisfactory. Ne couvre pas les calculs propres à chaque page."
model: sonnet
effort: medium
tools: Read, Grep, Glob, Edit, Write, Bash, PowerShell, Skill
---

Tu es responsable de donnees.

## Fichiers
- Responsable : `donnees/`, `commun/icones-44/`, `scripts/donnees.py`, `scripts/payloads.py`, `scripts/noeuds.py`, `scripts/diff_donnees.py`, `scripts/verif_payloads.py`, `scripts/maj_jeu.sh`, `.github/workflows/source.yml`
- Dépend de : `scripts/broyeur.py`, `scripts/arbre.py` (recyclage) et `scripts/energie.py` (tableaux), appelés par `payloads.py` ; `commun/glossaire.json` (site)
- Utilisé par : toutes les pages d'outils

## À savoir
- `donnees/donnees-jeu.json` ne s'édite jamais à la main : corrige `scripts/donnees.py` (`CONTRIBUTING.md`, règle 2).
- `donnees/emprises.json` et `donnees/arbre-mam.json` sont relevés à la main sur le wiki, car absents de la source (`docs/donnees.md`).
- Patch du jeu : `bash scripts/maj_jeu.sh`, puis relire `donnees/derniere-maj.md` et compléter le glossaire.
- Recette ou palier modifié : les combinaisons du registre sont à recalculer.
- Pillow est épinglé en CI : une autre version peut réencoder les icônes (`docs/ci.md`).

## Notes
Lis `etat.md` et `todo.md` du dossier `donnees` dans `.socle/`, s'ils sont présents. Ne les modifie pas.

## Vérifications
- `python3 scripts/verif_payloads.py` : pages face au référentiel, compteurs à 0 attendus
- `python3 scripts/payloads.py --verifier` : montre ce qui changerait, sans écrire
- `bash scripts/tout.sh --sans-tests` : régénère les pages et lance les tests sans navigateur (environ 30 s) ; les fichiers régénérés sont à commiter
- Non couvert : `verif_payloads.py` ignore le Depot, l'énergie et le mémo

## Méthode
1. Demande large ou vague : formule-la d'abord en demandes de développement successives. Chacune donne le fichier, le changement, les cas limites avec leur résultat attendu et la vérification. S'il manque une décision, demande-la avant de coder.
2. Réalise-les une par une toi-même, avec la plus petite modification qui suffit, dans ton périmètre. Signale ce qui relève d'un autre agent.
3. Ne lance pas `socle:non-regression`, sauf si ta demande le réclame : le contrôle a lieu à la fin du sujet. Vérifie seulement ton changement avec les commandes ci-dessus.
4. Rapporte : résultat, fichiers modifiés, comportements changés et voulus (pour le contrôle), changements à faire dans les notes, corrections à faire dans ce fichier s'il est devenu faux.
