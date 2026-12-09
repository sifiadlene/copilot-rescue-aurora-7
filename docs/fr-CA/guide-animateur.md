# Guide de l'animateur

🇬🇧 [English](../en/facilitator-guide.md)

## Avant la séance

- Demandez aux participants de suivre l'installation du [README](../../README.fr-CA.md) à l'avance et de confirmer que `python run.py` affiche le jeu.
- Vérifiez que chacun dispose d'une licence GitHub Copilot active et est connecté dans son éditeur.
- Lancez `python -m lab status` sur votre poste : les six systèmes (de `reactor_triage` à `evacuation_console`) doivent être **OFFLINE** (hors ligne) au départ.

## Déroulement suggéré

| Segment | Contenu |
|---|---|
| Introduction | L'histoire, les commandes et le lien entre le code et le jeu |
| Tutoriel | Clavardage sur la base de code, `/explain` |
| Chapitre 1 | Complétions en ligne, suggestions de rechange, `/fix`, `/tests`, questions hors sujet |
| Chapitre 2 | Mode agent, modifications multifichiers, instructions personnalisées du dépôt |
| Chapitre 3 | Mode plan, fichiers de requêtes réutilisables, revue des modifications |
| Chapitre 4 | Contexte supplémentaire par le serveur MCP GitHub ou un fichier local, revue de code par Copilot |
| Chapitre 5 | Agent infonuagique Copilot à partir d'un ticket, ou la même consigne en mode agent local |
| Chapitre 6 | Copilot CLI, ou les mêmes demandes dans l'éditeur |
| Retour | Ce à quoi se fier, comment réviser et quoi essayer ensuite |

Les chapitres se débloquent dans l'ordre : le terminal de chaque salle n'ouvre sa porte que si le chapitre précédent est terminé et que le système de la salle est **ONLINE**. La porte de la navette vérifie de nouveau tous les systèmes et ne s'ouvre qu'une fois que le serveur confirme l'enregistrement de l'évacuation.

## Vérification manuelle des fonctionnalités externes

Les chapitres 4 à 6 proposent des voies facultatives qui dépendent de comptes, de politiques et de l'accès réseau. Elles sont **manuelles seulement** : l'intégration continue et les tests automatisés du laboratoire n'exécutent jamais le serveur MCP GitHub, l'agent infonuagique Copilot ni Copilot CLI. Avant la séance, sur un poste semblable à celui des participants :

- [ ] **MCP (chapitre 4, voie A) :** le forfait Copilot et la politique de l'organisation autorisent les serveurs MCP; le serveur MCP GitHub démarre dans l'éditeur et peut lire ce dépôt; les outils d'écriture sont refusés.
- [ ] **Agent infonuagique (chapitre 5, voie A) :** le forfait et la politique autorisent l'agent infonuagique Copilot; les participants ont leur propre duplication ou un dépôt où ils peuvent créer des tickets et des demandes de tirage; ils savent ramener une branche dans leur copie locale.
- [ ] **Copilot CLI (chapitre 6, voie A) :** `copilot` est installé et autorisé; la connexion avec `/login` fonctionne; les participants savent n'accorder leur confiance qu'au dossier du laboratoire, pour la session seulement, et approuver chaque modification une à une.
- [ ] Si un élément échoue, prévoyez la voie B pour ce chapitre. La voie B couvre le même contrat et la même autovérification, sans compte, réseau ni installation.

## Fonctionnement du laboratoire
## Fonctionnement du laboratoire

- Le jeu (`app/static/js`) interroge le serveur Flask à l'adresse `/api/systems/<nom>/status`.
- Le pont (`app/bridge.py`) charge le module du participant depuis `station/systems/`, l'exécute sur les données de `fixtures/` avec une limite de temps et compare le résultat à la réponse attendue.
- Les portes ne s'ouvrent que si le résultat est exact. Une exception ou un dépassement de délai affiche **HORS LIGNE** avec la raison.
- Les modules sont rechargés à chaque vérification : les participants n'ont jamais besoin de redémarrer le serveur.

## Aider un participant bloqué

```bash
python -m lab status        # chacun des six systèmes : ONLINE avec ses valeurs clés, ou OFFLINE avec la raison
python -m lab skip-to 3     # appliquer les solutions de référence des chapitres 1 et 2 (tout chapitre de 0 à 7)
```

- `skip-to N` copie les solutions de référence de tous les chapitres **avant** N. `skip-to 0` ne change rien; `skip-to 7` applique les six systèmes.
- Avant de remplacer un fichier, `skip-to` vérifie que chaque fichier de référence existe. S'il en manque un, rien n'est modifié.
- Les fichiers actuels du participant, y compris les modules d'aide comme `docking_policy.py`, sont sauvegardés dans un nouveau dossier `.lab-backups/<horodatage>-<id>/` à chaque exécution qui remplace des fichiers : une exécution répétée n'écrase jamais une sauvegarde précédente.
- `skip-to` ne touche jamais à la progression du jeu. Pour récupérer du travail, recopiez les fichiers depuis le dossier de sauvegarde.
- Le participant peut cliquer sur **Réinitialiser la progression** dans le jeu; seul l'état du jeu (sauvetages et portes) est réinitialisé, pas son code.
- Si un participant annule la correction d'un système, son terminal repasse **HORS LIGNE**, mais les portes déjà ouvertes le restent.

## Problèmes fréquents

| Symptôme | Solution |
|---|---|
| « Impossible de joindre le serveur de la station » | `python run.py` n'est pas lancé, ou un autre port est utilisé. Vérifiez `LAB_PORT`. |
| Le port 5000 est occupé (AirPlay sur macOS) | `LAB_PORT=5050 python run.py` |
| Un système reste HORS LIGNE après une correction | Lisez la raison au terminal ou dans `python -m lab status`; lancez l'autovérification du chapitre, par exemple `python -m pytest missions/03-thruster-controls -x`. |
| Une porte affiche « Verrouillée. Terminez d'abord … » | Les chapitres se débloquent dans l'ordre. Terminez le chapitre nommé (ou utilisez `skip-to`) et secourez son membre d'équipage. |
| « Évacuation bloquée par : … » | La liste nomme les sauvetages manquants (`crew:`) et les systèmes hors ligne (`system:`). Réglez chacun, puis appuyez de nouveau sur E. |
| « L'évacuation n'a pas été enregistrée » | Le serveur n'a pas confirmé l'enregistrement. Vérifiez que `python run.py` est lancé et appuyez de nouveau sur E; la navette reste scellée tant que ce n'est pas enregistré. |
| Aucune suggestion en ligne | Vérifiez que Copilot est activé pour les fichiers Python et que le participant est connecté. |

## Pistes de discussion

- Quand une réponse de Copilot semblait-elle sûre d'elle tout en étant fausse?
- Quelles vérifications (tests, lecture du code, jeu) ont permis de repérer les problèmes?
- Comment l'utilisation responsable s'applique-t-elle lorsque les suggestions proviennent de modèles de code public?
