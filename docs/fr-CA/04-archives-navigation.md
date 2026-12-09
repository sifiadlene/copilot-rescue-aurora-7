# Chapitre 4 · Archives de navigation

🇬🇧 [English](../en/04-navigation-archive.md)

**Objectif :** donner à Copilot du contexte supplémentaire tiré des archives de la station, par le serveur MCP GitHub ou sous forme de fichier local, puis réparer le planificateur d’itinéraires et vérifier les constats de la revue de Copilot à l’aide du contrat et des tests.

## Fonctionnalités de Copilot

- Contexte supplémentaire du serveur MCP GitHub, avec des outils en lecture seule
- Contexte de fichier local (`#file`), une solution équivalente qui ne demande ni compte ni réseau
- Revue de code Copilot, en vérifiant chaque constat avant d’agir

## Fichiers

| Fichier | Rôle |
|---|---|
| `station/systems/navigation_archive.py` | **Vous modifiez ce fichier.** `find_route(edges, start, destination)`; le contrat est dans la docstring. |
| `fixtures/navigation.json` | Les archives de la station : journaux expliquant les corridors scellés, la carte des corridors et la réponse attendue. Ne le modifiez pas. |
| `missions/04-navigation-archive/tests/test_navigation_archive.py` | Tests d’autovérification. Ne les modifiez pas. |

Gardez le nom de la fonction et la forme du résultat tels que documentés : le jeu et les tests en dépendent.

## Le contrat en bref

- Les corridors sont des enregistrements à sens unique `{source, target, cost, open}` avec un coût entier positif. Un corridor fermé n’est jamais utilisé, même s’il est moins cher. Plusieurs corridors peuvent relier les deux mêmes salles.
- Retournez l’itinéraire le moins cher. Les égalités de coût vont à la liste d’ID de salles lexicographiquement la plus petite (comparaison normale de listes Python, sensible à la casse).
- `start == destination` donne `[start]`, coût 0. Sans itinéraire ouvert : `[]`, coût `None`. Les cycles ne doivent pas bloquer la recherche.
- Une entrée invalide lève `ValueError`. `True` n’est pas un coût. Les ID ne sont ni rognés ni mis en minuscules. Les entrées ne sont jamais modifiées.

## Étapes

1. Lancez l’autovérification et constatez l’échec :

   ```bash
   python -m pytest missions/04-navigation-archive
   ```

2. Ajoutez les archives au contexte de Copilot. Choisissez **une** voie; les deux donnent la même information à Copilot.

   ### Voie A : serveur MCP GitHub (facultatif)

   N’utilisez cette voie que si toutes ces conditions sont réunies. Sinon, prenez la voie B; vous ne perdez rien.

   - Votre forfait Copilot, et la politique de votre organisation ou entreprise s’il y a lieu, autorisent les serveurs MCP dans Copilot. Vérifiez **Settings → Copilot** sur GitHub, ou demandez à votre animateur.
   - Vous acceptez d’accorder au serveur MCP GitHub un accès en lecture à vos dépôts. Rien dans ce laboratoire ne l’active pour vous : aucune configuration MCP ni aucun identifiant n’est stocké dans ce dépôt.
   - Vous avez votre **propre bifurcation** (fork) du laboratoire, avec les fichiers de ce chapitre sur sa branche par défaut (`fixtures/navigation.json` doit s’y trouver).

   Ensuite :

   1. Dans votre éditeur, ajoutez vous-même le serveur MCP GitHub (dans VS Code : **MCP: Add Server…** dans la palette de commandes, puis suivez les invites de connexion et de consentement GitHub). Lisez l’accès demandé avant d’accepter.
   2. En mode Agent, ouvrez le sélecteur d’outils et gardez seulement les outils GitHub **en lecture seule** pour ce chapitre (par exemple `get_file_contents`). Désactivez les outils qui créent, modifient, poussent ou commentent.
   3. Demandez, en remplaçant `<vous>` par votre nom d’utilisateur GitHub :
      - `Avec le serveur MCP GitHub, lis fixtures/navigation.json dans <vous>/github-copilot-lab et résume les journaux d’archives.`
   4. Approuvez chaque appel d’outil seulement après avoir lu ce qu’il fera. Si Copilot propose une écriture (un ticket, un commentaire, une poussée), refusez.

   ### Voie B : archives locales (ni compte ni réseau)

   - Demandez au clavardage Copilot : `#file:fixtures/navigation.json Résume quels corridors sont scellés et pourquoi.`
   - Si votre éditeur n’offre pas de référence `#file`, ouvrez `fixtures/navigation.json` et collez sa liste `archive` dans le clavardage.

3. Réparez le planificateur (mode Agent ou clavardage) :
   - `Corrige find_route dans station/systems/navigation_archive.py pour que python -m pytest missions/04-navigation-archive réussisse. Ne modifie ni les tests ni les données de référence.`
4. Demandez une revue de code Copilot de votre changement :
   - **Dans l’éditeur :** sélectionnez la fonction et demandez `Révise mes changements à navigation_archive.py selon le contrat de sa docstring.`, ou utilisez la commande de revue Copilot de votre éditeur sur les changements non validés si elle existe.
   - **Sur GitHub (facultatif) :** vous ne publiez du code que si vous le décidez. Pour une revue de demande de tirage, poussez une branche **dans votre propre bifurcation**, ouvrez-y une demande de tirage et demandez **Copilot** comme réviseur.
   - **Si la revue Copilot ne vous est pas offerte :** lancez `git diff station/systems/navigation_archive.py` et révisez vous-même avec la liste ci-dessous.
5. Vérifiez chaque constat avant d’agir. Pour chacun, demandez-vous : le contrat de la docstring ou un test le dit-il? Relancez l’autovérification après chaque changement. Ignorez les suggestions qui contredisent le contrat (par exemple « ignorer la casse des ID de salles » ou « traiter les corridors parallèles comme des doublons »).
6. Dans le jeu, appuyez sur **E** au terminal de navigation. Il passe EN LIGNE et la porte de navigation s’ouvre.

### Liste de vérification de la revue

- Les corridors fermés sont écartés avant la recherche, pas après.
- La file est ordonnée par `(cost, path)`, donc les égalités comparent les listes de salles.
- Une salle déjà réglée est ignorée, donc les cycles se terminent.
- `bool` est refusé comme coût; les entrées sont copiées, pas modifiées.

## Résultat attendu

- `python -m pytest missions/04-navigation-archive` réussit.
- Terminal : navigation EN LIGNE, `route=hangar -> galley -> bridge, cost=6`.
- La porte de navigation s’ouvre et le membre d’équipage derrière peut être secouru.

## Indices

- Le moins de corridors n’est pas le moins cher. L’algorithme de Dijkstra avec `heapq` convient ici.
- Mettez des tuples `(cost, path)` dans la file : à coût égal, Python compare les listes de salles, ce qui est exactement le départage.
- `["S", "T"] < ["S", "a", "T"]` parce que `"T"` vient avant `"a"`.

## Bloqué?

- Demandez : `/explain pourquoi test_closed_corridors_are_never_used_even_when_cheaper échoue`.
- Annulez vos changements avec `git checkout -- station/systems/navigation_archive.py` et réessayez avec le contexte de la voie B.
- Comparez avec `solutions/navigation_archive.py`, ou demandez à votre animateur d’exécuter `python -m lab skip-to 5`.

## Discussion

- Qu’est-ce que le contexte des archives a changé dans la réponse de Copilot?
- Quel constat de revue avez-vous rejeté, et quel test ou ligne du contrat a prouvé qu’il était faux?
