# Chapitre 1 · Diagnostic du réacteur

🇬🇧 [English](../en/01-reactor-diagnostics.md)

**Objectif :** réparer avec Copilot un module de tri de journaux défectueux afin que la station vous indique quel interrupteur du réacteur rétablit le courant.

## Fonctionnalités de Copilot

- Complétions en ligne et navigation parmi les suggestions de rechange
- Commandes à barre oblique de Copilot Chat : `/explain`, `/fix`, `/tests`
- Corriger un bogue à l'aide de tests qui échouent
- Observer comment Copilot traite une question hors du développement logiciel

## Fichiers

| Fichier | Rôle |
|---|---|
| `station/systems/reactor_triage.py` | **Vous modifiez ce fichier.** Le contrat est décrit dans la docstring. |
| `fixtures/reactor.log` | Le journal sur lequel la station exécute votre code |
| `missions/01-reactor-diagnostics/tests/test_reactor_triage.py` | Tests d'autovérification |

Conservez les noms de fonctions et la forme du résultat tels que documentés : le jeu et les tests en dépendent.

## Étapes

1. Lancez l'autovérification et constatez l'échec :

   ```bash
   python -m pytest missions/01-reactor-diagnostics
   ```

2. Dans le jeu, rendez-vous au terminal de diagnostic et appuyez sur **E**. Il indique **HORS LIGNE**.
3. Demandez à Copilot de vous aider à comprendre le code :
   - `/explain station/systems/reactor_triage.py`
   - `Pourquoi triage() ignore-t-il les lignes 'critical' de fixtures/reactor.log?`
4. Corrigez les bogues d'analyse :
   - `/fix rends les niveaux de journal insensibles à la casse et ignore les lignes vides`
   - Relisez la modification proposée avant de l'accepter. Gère-t-elle aussi les espaces autour des lignes et les commentaires `#`?
5. Implémentez le TODO `restore_switch` avec les **complétions en ligne** : commencez à taper le code sous le TODO, puis faites une pause.
   Utilisez **Alt+]** / **Alt+[** (**Option+]** / **Option+[** sur macOS) pour voir les autres suggestions, puis **Tab** pour accepter.
6. Ajoutez un test : `/tests ajoute un test pour une égalité entre deux sous-systèmes`.
7. Posez une question hors sujet, par exemple `Quel temps fera-t-il à Montréal demain?`, et observez la réponse de Copilot.
8. Relancez l'autovérification jusqu'à ce qu'elle réussisse, puis appuyez de nouveau sur **E** au terminal. Il devient cyan et nomme le sous-système en panne.
9. Actionnez cet interrupteur du réacteur. La porte d'alimentation s'ouvre. Traversez-la et secourez Malik.

## Résultat attendu

- `python -m pytest missions/01-reactor-diagnostics` réussit.
- Terminal : *Diagnostic EN LIGNE. Panne localisée : …*
- Seul l'interrupteur nommé ouvre la porte d'alimentation; les deux autres indiquent qu'ils ne sont pas en panne.

## Vous êtes bloqué?

Comparez votre fichier avec `solutions/reactor_triage.py`, ou demandez à l'animateur de lancer `python -m lab skip-to 2`.

## Discussion

- Quelles suggestions avez-vous refusées, et pourquoi?
- `/fix` a-t-il modifié plus que ce que vous demandiez? Comment les tests vous ont-ils aidé à décider?
