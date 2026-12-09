# Chapitre 2 · Contrôle d’amarrage

🇬🇧 [English](../en/02-docking-control.md)

**Objectif :** utiliser le mode agent de Copilot pour réparer ensemble un contrôleur et sa règle d’amarrage, guidé par les instructions personnalisées du dépôt, afin d’envoyer les navettes de sauvetage vers des quais sécuritaires.

## Fonctionnalités de Copilot

- Mode agent : une seule demande qui planifie et modifie plus d’un fichier
- Instructions personnalisées du dépôt dans `.github/copilot-instructions.md`
- Réviser un diff multifichier avant de l’accepter

## Fichiers

| Fichier | Rôle |
|---|---|
| `station/systems/docking_control.py` | **Vous modifiez ce fichier.** `assign_docks(ships, docks)`; le contrat est dans la docstring. |
| `station/systems/docking_policy.py` | **Vous modifiez aussi ce fichier.** `can_dock(ship, dock)` répond à une seule question de règle. |
| `fixtures/docking.json` | Le scénario d’amarrage exécuté par la station, avec sa réponse attendue. Ne le modifiez pas. |
| `missions/02-docking-control/tests/test_docking_control.py` | Tests d’autovérification. Ne les modifiez pas. |
| `.github/copilot-instructions.md` | Instructions que Copilot lit pour chaque demande dans ce dépôt |

Gardez les noms de fonctions et la forme du résultat tels que documentés : le jeu et les tests en dépendent.

## Le contrat en bref

- Les vaisseaux sont traités par ID croissant. Chacun prend le premier quai, par ID croissant, qui est en ligne, assez grand (`capacity >= size`) et encore libre.
- Chaque quai accueille un seul vaisseau. Un vaisseau sans quai possible attend.
- `can_dock` vérifie seulement l’état en ligne et la taille. Le contrôleur retient quels quais sont pris.
- Des listes, enregistrements ou champs invalides, et des ID en double, lèvent `ValueError`. `True` n’est pas une taille. Les entrées ne sont jamais modifiées.

## Étapes

1. Lancez l’autovérification et constatez l’échec :

   ```bash
   python -m pytest missions/02-docking-control
   ```

2. Ouvrez `.github/copilot-instructions.md` et lisez-le. Puis demandez au clavardage Copilot :
   - `Quelles instructions personnalisées du dépôt s’appliquent à station/systems/? Résume-les.`

   Remarquez que Copilot connaît déjà les règles (bibliothèque standard seulement, garder les noms publics, ne pas modifier les tests).
3. Comprenez les deux fichiers avant de les modifier :
   - `Explique comment docking_control.py et docking_policy.py fonctionnent ensemble.`
4. Passez le clavardage Copilot en mode **Agent** et demandez la réparation :
   - `Fais passer python -m pytest missions/02-docking-control en corrigeant docking_control.py et docking_policy.py. Ne modifie ni les tests ni les données de référence.`
5. Révisez les changements proposés **fichier par fichier** avant de les conserver :
   - `Montre-moi le diff des deux fichiers et explique pourquoi chaque changement est nécessaire.`
   - Refusez toute modification dans `missions/`, `fixtures/` ou `solutions/`. Si l’agent en a touché un, annulez et redemandez.
6. Relancez l’autovérification jusqu’à ce qu’elle réussisse.
7. Dans le jeu, appuyez sur **E** au terminal d’amarrage. Il passe EN LIGNE et la porte d’amarrage s’ouvre.

## Résultat attendu

- `python -m pytest missions/02-docking-control` réussit.
- Terminal : contrôle d’amarrage EN LIGNE, trois vaisseaux amarrés et un en attente.
- La porte d’amarrage s’ouvre et le membre d’équipage derrière peut être secouru.

## Indices

- Un ajustement exact est permis; un quai hors ligne ne l’est jamais.
- Si l’agent ne modifie qu’un fichier, demandez pourquoi l’autre fichier échoue encore à ses tests.
- `isinstance(True, int)` vaut `True` en Python. Vérifiez `bool` explicitement.

## Bloqué?

- Demandez : `/explain pourquoi test_each_dock_takes_one_ship_and_the_rest_wait échoue`.
- Annulez les changements de l’agent avec la vue de contrôle de code source de votre éditeur, ou `git checkout -- station/systems/docking_control.py station/systems/docking_policy.py`, puis essayez une demande plus petite.
- Comparez avec `solutions/docking_control.py` et `solutions/docking_policy.py`, ou demandez à votre animateur d’exécuter `python -m lab skip-to 3`.

## Discussion

- Les instructions personnalisées ont-elles changé ce que l’agent a proposé? Comment pouviez-vous le savoir?
- Quelle partie du diff auriez-vous manquée sans réviser fichier par fichier?
