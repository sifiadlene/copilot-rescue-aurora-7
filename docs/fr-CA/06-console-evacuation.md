# Chapitre 6 · Console d’évacuation

🇬🇧 [English](../en/06-evacuation-console.md)

**Objectif :** utiliser Copilot CLI dans votre terminal pour réparer la vérification de préparation à l’évacuation. Faites confiance à ce dépôt seulement, gardez chaque demande bien délimitée et examinez chaque autorisation que Copilot demande. Vous pouvez aussi faire ce chapitre dans votre éditeur, sans installer la CLI et sans vous connecter.

## Fonctionnalités Copilot

- Copilot CLI (`copilot`) : connexion, confiance envers le dépôt, demandes de modification et de test délimitées
- Demandes d’autorisation d’outils : approuver une action à la fois et lire ce que fait chaque commande
- Lancer vous-même les vérifications locales avant d’accepter une modification

## Fichiers

| Fichier | Rôle |
|---|---|
| `station/systems/evacuation_console.py` | **Vous le corrigez (avec Copilot).** `evaluate_evacuation(systems, rescued, required_crew)`; le contrat est dans la docstring. |
| `fixtures/evacuation.json` | Deux scénarios de la station, un bloqué et un prêt, chacun avec son rapport attendu. Ne le modifiez pas. |
| `missions/06-evacuation-console/tests/test_evacuation_console.py` | Tests d’autovérification. Ne les modifiez pas. |

Gardez le nom de la fonction et la forme du résultat tels que documentés : le jeu et les tests en dépendent.

## Le contrat en bref

- `systems` associe n’importe quel sous-ensemble de `reactor_triage`, `docking_control`, `thruster_controls`, `navigation_archive` et `rescue_coordination` à `True` ou `False`. Chaque système absent ou à `False` est un bloqueur `system:<id>`.
- Chaque ID de `required_crew` absent de `rescued` est un bloqueur `crew:<id>`. Les membres secourus en trop ne posent aucun problème.
- `blockers` contient **tous** les bloqueurs, triés avec un simple `sorted()`. `ready` vaut `True` exactement quand `blockers` est vide.
- Une clé de système inconnue ou une valeur non booléenne lève `ValueError`. C’est aussi le cas pour des listes d’équipage qui ne sont pas des listes, et pour des ID vides, non textuels ou en double. Les ID respectent la casse et sont utilisés tels quels. Les entrées ne sont jamais modifiées.

La station exécute les deux scénarios : une fonction qui répond toujours « prêt » (ou toujours « bloqué ») reste HORS LIGNE.

## Étapes

1. Lancez l’autovérification et constatez l’échec :

   ```bash
   python -m pytest missions/06-evacuation-console
   ```

2. Choisissez **une** voie.

   ### Voie A : Copilot CLI (facultative)

   Prenez cette voie seulement si Copilot CLI vous est déjà accessible : elle est installée, votre forfait Copilot (et la politique de votre organisation, s’il y a lieu) la permet, et vous pouvez vous connecter. L’installer est votre choix; consultez [GitHub Docs : Utilisation de GitHub Copilot CLI](https://docs.github.com/fr/copilot/how-tos/copilot-cli/use-copilot-cli/overview). Le laboratoire ne l’installe jamais et ne vous connecte jamais. La CLI est la commande autonome `copilot`, pas l’ancienne extension `gh copilot`, qui est retirée.

   1. Dans un terminal à la **racine de ce dépôt**, lancez-la :

      ```bash
      copilot
      ```

   2. **Confiance envers le dépôt.** Copilot demande si vous faites confiance aux fichiers de ce dossier. Vérifiez le chemin affiché. S’il s’agit de votre copie du laboratoire, choisissez **Yes** : la confiance vaut pour cette session seulement. Ne choisissez pas l’option qui mémorise le dossier pour les sessions futures. Ne faites jamais confiance à votre dossier personnel ni à un dossier inconnu.
   3. **Connexion.** Si Copilot indique que vous n’êtes pas connecté, tapez `/login` et suivez les étapes dans le navigateur avec votre compte GitHub. Ne collez jamais de jeton dans le clavardage.
   4. **Posez d’abord une question délimitée.** Rien n’est encore modifié :

      ```text
      Explique le contrat de la docstring de @station/systems/evacuation_console.py et liste ce que le code actuel fait mal. Ne modifie aucun fichier.
      ```

   5. **Demandez une modification délimitée :**

      ```text
      Corrige evaluate_evacuation dans station/systems/evacuation_console.py pour qu’elle respecte sa docstring. Modifie seulement ce fichier. Ne change pas les tests, les fixtures ni solutions/.
      ```

      Quand Copilot demande l’autorisation de modifier un fichier, lisez le nom du fichier et la modification proposée. Choisissez **Yes** (cette action seulement) pour les modifications de `station/systems/evacuation_console.py`. N’enregistrez pas l’approbation pour la session ou le dossier. Pour tout le reste, choisissez **No, and tell Copilot what to do differently** et dites quoi faire autrement.
   6. **Demandez une exécution de tests délimitée :**

      ```text
      Exécute python -m pytest missions/06-evacuation-console et résume les échecs.
      ```

      Lisez la commande exacte dans la demande d’autorisation avant de l’approuver. N’utilisez pas d’options qui approuvent tous les outils ou tous les chemins d’un coup. Ce laboratoire n’en a jamais besoin.
   7. Tapez `/exit` quand vous avez terminé.

   ### Voie B : dans votre éditeur (sans CLI)

   - Ouvrez le clavardage Copilot dans votre éditeur et donnez-lui les mêmes demandes délimitées qu’aux étapes 4 à 6 de la voie A, ou réparez la fonction vous-même à partir de la docstring.
   - Il ne s’agit pas d’une utilisation de Copilot CLI, et vous n’avez besoin d’aucune installation ni connexion. Vous apprenez le même contrat et les mêmes habitudes de révision.

3. Quelle que soit la voie, révisez avant d’accepter :
   - `git diff` montre des changements dans `station/systems/evacuation_console.py` seulement.
   - `python -m pytest missions/06-evacuation-console` réussit quand **vous** le lancez.
4. Dans le jeu, appuyez sur **E** devant la console d’évacuation. Elle passe EN LIGNE.

## Résultat attendu

- `python -m pytest missions/06-evacuation-console` réussit.
- `python -m lab status` affiche `ONLINE  evacuation_console scenarios=2, blockers=4`.
- La console d’évacuation est EN LIGNE dans le jeu.

## Indices

- Parcourez les cinq ID de systèmes connus, pas les clés reçues : un système absent est aussi un bloqueur.
- Construisez une seule liste de bloqueurs pour les systèmes et l’équipage, puis triez-la une fois à la fin.
- Validez d’abord : vérifiez chaque clé et valeur de `systems` et chaque ID d’équipage avant de calculer les bloqueurs.
- Transformez `rescued` en ensemble pour les recherches, mais ne modifiez jamais les listes reçues.

## Bloqué?

- Demandez à Copilot : `Quel test de missions/06-evacuation-console échoue en premier, et pourquoi?`
- Annulez vos changements locaux avec `git checkout -- station/systems/evacuation_console.py`.
- Comparez avec `solutions/evacuation_console.py`, ou demandez à votre animateur d’exécuter `python -m lab skip-to 7`.

## Discussion

- Quelles demandes d’autorisation avez-vous approuvées, et pourquoi chacune était-elle sûre?
- Qu’est-ce qui changerait si vous faisiez confiance à un dossier entier, ou si vous approuviez tous les outils d’un coup?
