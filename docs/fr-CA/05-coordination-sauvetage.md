# Chapitre 5 · Coordination du sauvetage

🇬🇧 [English](../en/05-rescue-coordination.md)

**Objectif :** déléguer une tâche bornée à Copilot à partir d’une consigne de ticket, puis réviser le résultat et relancer vous-même les vérifications avant de l’accepter. Si l’agent infonuagique ne vous est pas offert, utilisez la même consigne en mode agent local.

## Fonctionnalités de Copilot

- Agent infonuagique Copilot travaillant à partir d’un ticket (facultatif, et seulement avec votre autorisation)
- Une consigne de ticket bornée : contrat exact, un seul fichier visé, une commande de vérification et l’interdiction d’affaiblir les tests
- La même consigne en mode agent local quand l’accès infonuagique n’est pas offert

## Fichiers

| Fichier | Rôle |
|---|---|
| `station/systems/rescue_coordination.py` | **Copilot modifie ce fichier; vous le révisez.** `assign_rescues(crew, pods)`; le contrat est dans la docstring. |
| `.github/ISSUE_TEMPLATE/rescue-coordination.md` | La consigne du ticket : contrat, portée, commande de vérification et critères de fin. |
| `fixtures/rescue.json` | Le scénario de sauvetage exécuté par la station, avec sa réponse attendue. Ne le modifiez pas. |
| `missions/05-rescue-coordination/tests/test_rescue_coordination.py` | Tests d’autovérification. Ne les modifiez pas. |

Gardez le nom de la fonction et la forme du résultat tels que documentés : le jeu et les tests en dépendent.

## Le contrat en bref

- L’équipage `{id, priority}` est traité par priorité décroissante, puis par ID croissant. Les capsules sont `{id, seats, online}`.
- Chaque membre prend la première capsule, par ID croissant, qui est en ligne et a une place libre. Chaque affectation utilise une place. Les capsules hors ligne ou sans place ne reçoivent personne.
- Les membres sans place vont dans `unassigned`; c’est un résultat normal. Les deux listes suivent l’ordre de traitement.
- Une entrée invalide et des ID d’équipage ou de capsule en double lèvent `ValueError`. `True` n’est pas un entier. Les ID sont sensibles à la casse et utilisés tels quels. Les entrées ne sont jamais modifiées.

## Étapes

1. Lancez l’autovérification et constatez l’échec :

   ```bash
   python -m pytest missions/05-rescue-coordination
   ```

2. Lisez `.github/ISSUE_TEMPLATE/rescue-coordination.md`. Il énonce le contrat, limite les changements à un fichier, nomme la commande de vérification et interdit d’affaiblir les tests ou de changer les réponses attendues.
3. Choisissez **une** voie.

   ### Voie A : agent infonuagique Copilot à partir d’un ticket (facultatif)

   N’utilisez cette voie que si toutes ces conditions sont réunies. Sinon, prenez la voie B; vous ne perdez rien.

   - Votre forfait Copilot, et la politique de votre organisation ou entreprise s’il y a lieu, autorisent l’agent infonuagique Copilot. Vérifiez **Settings → Copilot** sur GitHub, ou demandez à votre animateur.
   - Vous avez votre **propre bifurcation** (fork) du laboratoire, avec les fichiers de ce chapitre sur sa branche par défaut (le gabarit de ticket et `missions/05-rescue-coordination` doivent s’y trouver).
   - Vous décidez de créer un ticket et de lancer une exécution d’agent dans votre bifurcation. Rien dans ce laboratoire ne le fait pour vous.

   Ensuite :

   1. Dans votre bifurcation sur GitHub, ouvrez **Issues → New issue** et choisissez **Chapter 5 · Rescue coordination brief**. Lisez la consigne, puis créez le ticket.
   2. Assignez le ticket à **Copilot**. Cela lance une exécution de l’agent infonuagique, qui travaille sur une nouvelle branche et ouvre une demande de tirage brouillon dans votre bifurcation.
   3. Quand l’exécution est terminée, révisez la demande de tirage :
      - Seul `station/systems/rescue_coordination.py` doit changer. Demandez des changements, ou fermez la demande de tirage, si un test, une donnée de référence ou un fichier de `solutions/` a changé.
      - Demandez dans la demande de tirage : `Quelles lignes appliquent le départage des priorités?`
   4. Ramenez la branche révisée dans votre copie locale. **Une demande de tirage sur GitHub ne change pas vos fichiers locaux.**

      ```bash
      git fetch origin
      git switch <nom-de-la-branche-de-copilot>
      ```

      Utilisez le nom de branche affiché sur la demande de tirage. Puis relancez l’autovérification localement.
   5. Fusionnez la demande de tirage dans votre bifurcation seulement si vous le décidez, après la réussite des vérifications.

   ### Voie B : la même consigne en mode agent local

   - Ouvrez le clavardage Copilot en mode **Agent** et demandez :
     - `Implémente la consigne de .github/ISSUE_TEMPLATE/rescue-coordination.md. Modifie seulement station/systems/rescue_coordination.py.`
   - C’est une exécution d’agent locale, pas infonuagique : aucun ticket, aucune branche ni demande de tirage n’est créé. Révisez le diff dans votre éditeur exactement comme une demande de tirage.

4. Quelle que soit la voie, révisez avant d’accepter :
   - `git diff` ne montre que des changements à `station/systems/rescue_coordination.py`.
   - `python -m pytest missions/05-rescue-coordination` réussit sur **votre** machine.
5. Dans le jeu, appuyez sur **E** au terminal de sauvetage. Il passe EN LIGNE et la porte de sauvetage s’ouvre.

## Résultat attendu

- `python -m pytest missions/05-rescue-coordination` réussit.
- Terminal : coordination du sauvetage EN LIGNE, `assigned=3, unassigned=2`.
- La porte de sauvetage s’ouvre et le membre d’équipage derrière peut être secouru.

## Indices

- `sorted(crew, key=lambda c: (-c["priority"], c["id"]))` donne l’ordre de traitement.
- Gardez votre propre dictionnaire des places restantes; ne diminuez jamais les `seats` reçus en entrée.
- Si le jeu affiche encore HORS LIGNE après une exécution infonuagique, vérifiez `git status` : vous êtes probablement encore sur votre ancienne branche.

## Bloqué?

- Demandez : `/explain pourquoi test_priority_ties_go_by_ascending_case_sensitive_id échoue`.
- Annulez les changements locaux avec `git checkout -- station/systems/rescue_coordination.py`, ou revenez en arrière avec `git switch -`.
- Comparez avec `solutions/rescue_coordination.py`, ou demandez à votre animateur d’exécuter `python -m lab skip-to 6`.

## Discussion

- Quelles parties de la consigne ont gardé le changement de l’agent petit?
- Qu’avez-vous vérifié avant de faire confiance au résultat de l’agent?
