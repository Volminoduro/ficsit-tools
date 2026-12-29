# Features et échanges

| Feature | Fichiers | Dépend de | Utilisée par |
|---|---|---|---|
| planificateur | `planner*` | donnees, sauvegarde, site | aucune |
| registre | `satisfactory_infographie*`, scripts des combinaisons | donnees, sauvegarde, site | planificateur, sauvegarde, recyclage |
| sauvegarde | `depot-dimensionnel*`, `commun/ficsit-partie*`, `commun/ficsit-usine-worker.js` | donnees, site | planificateur, registre, recyclage, tableaux |
| recyclage | `broyeur-excedents.html`, `arbre-production.html`, `scripts/broyeur.py`, `scripts/arbre.py` | donnees, sauvegarde, site | donnees |
| tableaux | `memo-ficsit.html`, `ficsit_horloge.html`, `energie-noeuds.html`, `energie-vehicules.html`, `scripts/energie.py`, `scripts/vehicules.py` | donnees, sauvegarde, site | donnees |
| donnees | `donnees/`, `commun/icones-44/`, `scripts/payloads.py`, `scripts/donnees.py`, `scripts/verif_payloads.py` | recyclage, tableaux, site | toutes |
| site | reste de `commun/`, `index.html`, `outils.html`, `charte.html`, `journal.html`, `sw.js`, `changelog.json`, tests de pages | donnees, sauvegarde | toutes |

Détail des fichiers et des vérifications : `.claude/agents/<feature>.md`.

## Échanges entre threads
Si ta modification touche les fichiers ou le comportement d'une autre feature, ne la modifie pas : signale dans ton rapport au coordinateur la feature, le changement et ce qu'elle doit vérifier. Le coordinateur transmet au thread concerné.
