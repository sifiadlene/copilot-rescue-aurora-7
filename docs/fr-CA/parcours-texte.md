# Parcours texte seulement

🇬🇧 [English](../en/text-route.md)

Suivez ce parcours si vous ne pouvez pas ou ne voulez pas jouer (accessibilité, manque de temps ou poste verrouillé).
Il couvre les mêmes exercices Copilot; le jeu n'est qu'une récompense visuelle.

## Installation

Suivez l'installation décrite dans le [README](../../README.fr-CA.md). Il n'est pas nécessaire de lancer le serveur.

Chaque chapitre suit le même modèle : lisez le guide du chapitre, faites la modification avec Copilot, puis vérifiez-la vous-même en ligne de commande plutôt qu'au terminal du jeu.
`python -m lab status` affiche les six systèmes; un système que vous n'avez pas encore atteint est normalement **OFFLINE** (hors ligne).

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

## Chapitre 2

- **Avant de commencer :** Chapitre 1 terminé (ou `python -m lab skip-to 2`).
- **À faire :** suivez le [guide du chapitre 2](02-controle-amarrage.md#étapes). Mode agent avec les instructions personnalisées du dépôt; la demande modifie `docking_control.py` et `docking_policy.py` ensemble.
- **Indices :** consultez [Indices](02-controle-amarrage.md#indices). Révisez le diff multifichier fichier par fichier avant de l'accepter.
- **Vérifiez vous-même :**

  ```bash
  python -m pytest missions/02-docking-control
  python -m lab status
  ```

- **Résultat attendu :** les tests réussissent et `python -m lab status` affiche `ONLINE  docking_control docked=3, waiting=1`.
- **Récupération :** annulez avec `git checkout -- station/systems/docking_control.py station/systems/docking_policy.py`, comparez avec `solutions/`, ou demandez à l'animateur de lancer `python -m lab skip-to 3` (vos fichiers sont d'abord sauvegardés).

## Chapitre 3

- **Avant de commencer :** Chapitre 2 terminé (ou `python -m lab skip-to 3`).
- **À faire :** suivez le [guide du chapitre 3](03-commandes-propulseurs.md#étapes). Lancez `.github/prompts/plan-thrusters.prompt.md`; approuvez le plan numéroté avant toute modification.
- **Indices :** consultez [Indices](03-commandes-propulseurs.md#indices). Demandez à Copilot d'expliquer toute ligne que vous ne comprenez pas.
- **Vérifiez vous-même :**

  ```bash
  python -m pytest missions/03-thruster-controls
  python -m lab status
  ```

- **Résultat attendu :** les tests réussissent et `python -m lab status` affiche `ONLINE  thruster_controls fuel=15, achieved=21`.
- **Récupération :** annulez avec `git checkout -- station/systems/thruster_controls.py`, comparez avec `solutions/`, ou demandez à l'animateur de lancer `python -m lab skip-to 4` (vos fichiers sont d'abord sauvegardés).

## Chapitre 4

- **Avant de commencer :** Chapitre 3 terminé (ou `python -m lab skip-to 4`).
- **À faire :** suivez le [guide du chapitre 4](04-archives-navigation.md#étapes). Donnez les archives à Copilot comme contexte, puis demandez la correction et une revue selon le contrat de la docstring.
- **Indices :** consultez [Indices](04-archives-navigation.md#indices). Vérifiez chaque constat de la revue par rapport au contrat et aux tests avant d'agir.
- **Solution locale :** La voie B (`#file:fixtures/navigation.json`) ne demande ni compte ni réseau. Si la revue Copilot n'est pas offerte, révisez `git diff station/systems/navigation_archive.py` avec la liste de vérification.
- **Vérifiez vous-même :**

  ```bash
  python -m pytest missions/04-navigation-archive
  python -m lab status
  ```

- **Résultat attendu :** les tests réussissent et `python -m lab status` affiche `ONLINE  navigation_archive route=hangar -> galley -> bridge, cost=6`.
- **Récupération :** annulez avec `git checkout -- station/systems/navigation_archive.py`, comparez avec `solutions/`, ou demandez à l'animateur de lancer `python -m lab skip-to 5` (vos fichiers sont d'abord sauvegardés).

## Chapitre 5

- **Avant de commencer :** Chapitre 4 terminé (ou `python -m lab skip-to 5`).
- **À faire :** suivez le [guide du chapitre 5](05-coordination-sauvetage.md#étapes). Déléguez la consigne du ticket, puis révisez le résultat et relancez vous-même l'autovérification.
- **Indices :** consultez [Indices](05-coordination-sauvetage.md#indices). L'équipage sans place va dans `unassigned`; c'est un résultat normal.
- **Solution locale :** La voie B donne la même consigne au mode agent local : aucun ticket, aucune branche ni demande de tirage n'est créé.
- **Vérifiez vous-même :**

  ```bash
  python -m pytest missions/05-rescue-coordination
  python -m lab status
  ```

- **Résultat attendu :** les tests réussissent et `python -m lab status` affiche `ONLINE  rescue_coordination assigned=3, unassigned=2`.
- **Récupération :** annulez avec `git checkout -- station/systems/rescue_coordination.py`, comparez avec `solutions/`, ou demandez à l'animateur de lancer `python -m lab skip-to 6` (vos fichiers sont d'abord sauvegardés).

## Chapitre 6

- **Avant de commencer :** Chapitre 5 terminé (ou `python -m lab skip-to 6`).
- **À faire :** suivez le [guide du chapitre 6](06-console-evacuation.md#étapes). Limitez chaque demande à `evacuation_console.py` et approuvez chaque modification une à une.
- **Indices :** consultez [Indices](06-console-evacuation.md#indices). Lancez vous-même l'autovérification avant d'accepter la modification.
- **Solution locale :** La voie B reprend les mêmes demandes ciblées dans votre éditeur, sans installer ni connecter la CLI.
- **Vérifiez vous-même :**

  ```bash
  python -m pytest missions/06-evacuation-console
  python -m lab status
  ```

- **Résultat attendu :** les tests réussissent et `python -m lab status` affiche `ONLINE  evacuation_console scenarios=2, blockers=4`.
- **Récupération :** annulez avec `git checkout -- station/systems/evacuation_console.py`, comparez avec `solutions/`, ou demandez à l'animateur de lancer `python -m lab skip-to 7` (vos fichiers sont d'abord sauvegardés).

## Fin

Quand les six systèmes sont **ONLINE** dans `python -m lab status`, la station est prête pour l'évacuation. Dans le jeu, la porte de la navette ne s'ouvre qu'après une nouvelle vérification réussie de chaque système et l'enregistrement de l'évacuation.
