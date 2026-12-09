# Parcours texte seulement

🇬🇧 [English](../en/text-route.md)

Suivez ce parcours si vous ne pouvez pas ou ne voulez pas jouer (accessibilité, manque de temps ou poste verrouillé).
Il couvre les mêmes exercices Copilot; le jeu n'est qu'une récompense visuelle.

## Installation

Suivez l'installation décrite dans le [README](../../README.fr-CA.md). Il n'est pas nécessaire de lancer le serveur.

## Tutoriel

Ouvrez le dépôt dans votre éditeur, ouvrez Copilot Chat et lancez les requêtes de l'[étape 3 du tutoriel](00-tutoriel.md#étapes).

## Chapitre 1

1. Suivez les étapes 1 et 3 à 7 du [guide du chapitre 1](01-diagnostic-reacteur.md#étapes).
2. Au lieu d'utiliser le terminal du jeu, vérifiez la station en ligne de commande :

   ```bash
   python -m pytest missions/01-reactor-diagnostics
   python -m lab status
   ```

3. Vous avez terminé lorsque les tests réussissent et que `python -m lab status` affiche `reactor_triage` **ONLINE** (en ligne), avec `restore_switch` égal au sous-système en panne.
