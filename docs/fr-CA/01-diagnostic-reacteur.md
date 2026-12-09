# Chapitre 1 · Diagnostic du réacteur

🇬🇧 [English](../en/01-reactor-diagnostics.md)

**Objectif :** comprendre et tester le module d’analyse des journaux avec Copilot, puis utiliser son diagnostic pour rétablir le courant.

## Fonctionnalités de Copilot

- Complétions en ligne et navigation parmi les suggestions de rechange
- Commandes à barre oblique de Copilot Chat : `/explain`, `/fix`, `/tests`
- Corriger un bogue à l'aide de tests qui échouent
- Observer comment Copilot traite une question hors du développement logiciel

## Fichiers

| Fichier | Rôle |
|---|---|
| `station/systems/reactor_triage.py` | Le module de diagnostic fonctionnel. Son contrat est décrit dans la docstring. |
| `fixtures/reactor.log` | Le journal sur lequel la station exécute votre code |
| `missions/01-reactor-diagnostics/tests/test_reactor_triage.py` | Tests d'autovérification |

Conservez les noms de fonctions et la forme du résultat tels que documentés : le jeu et les tests en dépendent.

## Étapes

1. Lancez l’autovérification. Elle doit réussir sur une copie fraîche du dépôt :

   ```bash
   python -m pytest missions/01-reactor-diagnostics
   ```

2. Demandez à Copilot de vous expliquer le code :
   - `/explain station/systems/reactor_triage.py`
   - `Comment triage() traite-t-elle les niveaux de journal sans tenir compte de la casse et départage-t-elle les sous-systèmes?`
3. Dans le jeu, appuyez sur **E** devant le terminal de diagnostic, puis sur **E** devant l’interrupteur indiqué. La porte d’alimentation s’ouvre. Traversez-la et secourez Malik.

### Exercice de débogage facultatif

Dans une copie de travail temporaire, retirez l’appel à `.upper()` dans `parse_line()` et relancez l’autovérification pour voir quels cas échouent. Utilisez `/fix` ou une complétion en ligne pour rétablir l’analyse sans égard à la casse, puis vérifiez que les tests réussissent de nouveau. Utilisez `/tests` pour proposer un test pour un commentaire précédé d’espaces, ou posez une question hors sujet et comparez la réponse de Copilot.

## Résultat attendu

- `python -m pytest missions/01-reactor-diagnostics` réussit.
- Terminal : *Diagnostic EN LIGNE. Panne localisée : …*
- Seul l'interrupteur nommé ouvre la porte d'alimentation; les deux autres indiquent qu'ils ne sont pas en panne.

## Vous êtes bloqué?

Si le diagnostic affiche **HORS LIGNE**, lancez `python -m lab status` pour obtenir des détails. Comparez vos modifications à `solutions/reactor_triage.py`, ou demandez à votre animateur de lancer `python -m lab skip-to 2` pour rétablir le module.

## Discussion

- Quelles suggestions avez-vous refusées, et pourquoi?
- `/fix` a-t-il modifié plus que ce que vous demandiez? Comment les tests vous ont-ils aidé à décider?
