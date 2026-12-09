# Guide de l'animateur

🇬🇧 [English](../en/facilitator-guide.md)

## Avant la séance

- Demandez aux participants de suivre l'installation du [README](../../README.fr-CA.md) à l'avance et de confirmer que `python run.py` affiche le jeu.
- Vérifiez que chacun dispose d'une licence GitHub Copilot active et est connecté dans son éditeur.
- Lancez `python -m lab status` sur votre poste : `reactor_triage` doit être **OFFLINE** (hors ligne) au départ.

## Déroulement suggéré (version 1)

| Segment | Contenu |
|---|---|
| Introduction | L'histoire, les commandes et le lien entre le code et le jeu |
| Tutoriel | Clavardage sur la base de code, `/explain` |
| Chapitre 1 | Complétions en ligne, suggestions de rechange, `/fix`, `/tests`, questions hors sujet |
| Retour | Ce à quoi se fier, comment réviser et la suite |

Les chapitres 2 à 6 sont prévus (mode agent, mode plan, MCP, revue de code, agent infonuagique, Copilot CLI) et figurent comme « À venir » dans le jeu.

## Fonctionnement du laboratoire

- Le jeu (`app/static/js`) interroge le serveur Flask à l'adresse `/api/systems/<nom>/status`.
- Le pont (`app/bridge.py`) charge le module du participant depuis `station/systems/`, l'exécute sur les données de `fixtures/` avec une limite de temps et compare le résultat à la réponse attendue.
- Les portes ne s'ouvrent que si le résultat est exact. Une exception ou un dépassement de délai affiche **HORS LIGNE** avec la raison.
- Les modules sont rechargés à chaque vérification : les participants n'ont jamais besoin de redémarrer le serveur.

## Aider un participant bloqué

```bash
python -m lab status        # afficher chaque système et la raison d'une panne
python -m lab skip-to 2     # copier les solutions de référence des chapitres précédant le chapitre 2
```

`skip-to` sauvegarde les fichiers du participant dans `.lab-backups/<horodatage>/` avant de les remplacer : son travail n'est jamais perdu.
Le participant peut aussi cliquer sur **Réinitialiser la progression** dans le jeu; seul l'état du jeu est réinitialisé, pas son code.

## Problèmes fréquents

| Symptôme | Solution |
|---|---|
| « Impossible de joindre le serveur de la station » | `python run.py` n'est pas lancé, ou un autre port est utilisé. Vérifiez `LAB_PORT`. |
| Le port 5000 est occupé (AirPlay sur macOS) | `LAB_PORT=5050 python run.py` |
| Le diagnostic reste HORS LIGNE après une correction | Lisez l'erreur affichée au terminal; lancez `python -m pytest missions/01-reactor-diagnostics -x`. |
| Aucune suggestion en ligne | Vérifiez que Copilot est activé pour les fichiers Python et que le participant est connecté. |

## Pistes de discussion

- Quand une réponse de Copilot semblait-elle sûre d'elle tout en étant fausse?
- Quelles vérifications (tests, lecture du code, jeu) ont permis de repérer les problèmes?
- Comment l'utilisation responsable s'applique-t-elle lorsque les suggestions proviennent de modèles de code public?
