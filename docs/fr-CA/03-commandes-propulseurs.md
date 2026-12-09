# Chapitre 3 · Commandes des propulseurs

🇬🇧 [English](../en/03-thruster-controls.md)

**Objectif :** demander d’abord un plan à Copilot, l’approuver explicitement, et seulement ensuite le laisser modifier le code. Un fichier de requête réutilisable contient la demande pour que tout le monde dans l’atelier lance la même.

## Fonctionnalités de Copilot

- Planifier avant de modifier : réviser et approuver une approche avant tout changement
- Fichiers de requête réutilisables dans `.github/prompts/*.prompt.md`
- Réviser un diff proposé avant de l’accepter

## Fichiers

| Fichier | Rôle |
|---|---|
| `station/systems/thruster_controls.py` | **Vous modifiez ce fichier.** `plan_burn(target, thrusters)`; le contrat est dans la docstring. |
| `.github/prompts/plan-thrusters.prompt.md` | La requête réutilisable : planifier, attendre l’approbation, modifier un fichier, lancer l’autovérification. |
| `fixtures/thrusters.json` | Le scénario de poussée exécuté par la station, avec sa réponse attendue. Ne le modifiez pas. |
| `missions/03-thruster-controls/tests/test_thruster_controls.py` | Tests d’autovérification. Ne les modifiez pas. |

Gardez le nom de la fonction et la forme du résultat tels que documentés : le jeu et les tests en dépendent.

## Le contrat en bref

- `target` est un entier de -40 à 40. Au plus quatre propulseurs, chacun avec un `id` unique, un `delta` non nul de -10 à 10, un coût `fuel` entier positif par impulsion et `max_pulses` de 0 à 6.
- Trouvez les nombres d’impulsions dont les deltas totalisent exactement `target` avec le moins de carburant.
- Égalités de carburant : placez les nombres en ordre croissant d’ID de propulseur et choisissez le tuple lexicographiquement le plus petit.
- `pulses` ne liste que les nombres positifs, par ID croissant. La cible 0 donne `[]`, carburant 0. Sans plan exact : `[]`, `None`, `None`.
- Une entrée invalide lève `ValueError`. `True` n’est pas un nombre. Les entrées ne sont jamais modifiées.

## Étapes

1. Lancez l’autovérification et constatez l’échec :

   ```bash
   python -m pytest missions/03-thruster-controls
   ```

2. Ouvrez `.github/prompts/plan-thrusters.prompt.md` et lisez-le. Il demande à Copilot un plan numéroté et lui dit d’**attendre votre approbation** avant de modifier quoi que ce soit.
3. Lancez le fichier de requête dans le clavardage Copilot (mode Agent) :
   - Dans VS Code, tapez `/plan-thrusters` dans la zone de clavardage et envoyez.
   - Si votre éditeur n’affiche pas les fichiers de requête, copiez le texte sous l’en-tête `---` du fichier et collez-le dans le clavardage.
4. Lisez le plan. Remettez-le en question avant de l’approuver :
   - `Pourquoi choisir d’abord le propulseur le moins cher n’est-il pas toujours optimal ici?`
   - `Explique comment ton plan départage les égalités de carburant.`
   - Si quelque chose est flou ou faux, demandez un plan révisé. Répondez `approuvé` seulement si vous êtes d’accord.
5. Révisez le diff proposé avant de le conserver :
   - Seul `station/systems/thruster_controls.py` doit changer. Refusez toute modification ailleurs.
   - Demandez à Copilot d’expliquer toute ligne que vous ne comprenez pas.
6. Relancez l’autovérification jusqu’à ce qu’elle réussisse.
7. Dans le jeu, appuyez sur **E** au terminal des propulseurs. Il passe EN LIGNE et la porte des propulseurs s’ouvre.

## Résultat attendu

- `python -m pytest missions/03-thruster-controls` réussit.
- Terminal : commandes des propulseurs EN LIGNE, `fuel=15, achieved=21`.
- La porte des propulseurs s’ouvre et le membre d’équipage derrière peut être secouru.

## Indices

- Quatre propulseurs avec au plus six impulsions chacun donnent au plus 7 × 7 × 7 × 7 = 2401 combinaisons. Les essayer toutes convient.
- Parcourez les combinaisons en ordre lexicographique et ne gardez un plan que s’il est strictement moins cher; les égalités se règlent alors d’elles-mêmes.
- Triez les propulseurs par ID avec l’ordre normal des chaînes : `"B"` vient avant `"a"`.

## Bloqué?

- Demandez : `/explain pourquoi test_fuel_ties_pick_the_smallest_counts_in_case_sensitive_id_order échoue`.
- Annulez les changements avec la vue de contrôle de code source de votre éditeur, ou `git checkout -- station/systems/thruster_controls.py`, puis relancez le fichier de requête.
- Comparez avec `solutions/thruster_controls.py`, ou demandez à votre animateur d’exécuter `python -m lab skip-to 4`.

## Discussion

- Qu’avez-vous changé dans le plan avant de l’approuver?
- Quand un fichier de requête enregistré est-il préférable à retaper la demande?
