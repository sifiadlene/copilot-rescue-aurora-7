# Tutoriel · Sas

🇬🇧 [English](../en/00-tutorial.md)

**Objectif :** vous familiariser avec les commandes du jeu et apprendre à interroger Copilot sur une base de code inconnue.
Aucune modification de code n'est requise dans ce chapitre.

## Fonctionnalités de Copilot

- Ouvrir un projet dans VS Code ou dans l'application GitHub Copilot
- Copilot Chat : poser des questions sur l'ensemble de la base de code
- Les commandes à barre oblique comme `/explain` (tapez `/` dans la zone de clavardage pour les afficher)

## Étapes

1. Lancez le laboratoire (`python run.py`) et ouvrez <http://127.0.0.1:5000>.
2. Ouvrez le dépôt dans votre éditeur, puis ouvrez Copilot Chat.
3. Essayez ces requêtes :
   - `Explique la structure de ce jeu. Quels fichiers dessinent le jeu et lesquels sont en Python?`
   - `/explain comment stepBody gère le saut et le temps de grâce` (avec `app/static/js/engine/physics.js` ouvert)
   - `Que fait le pont dans app/bridge.py?`
4. Comparez les réponses de Copilot avec le code. Mentionne-t-il que le pont exécute votre module Python et que le jeu n'ouvre les portes que si le module répond correctement?
5. Dans le jeu : sautez par-dessus la marche et l’unique tuile d’étincelles, puis passez sous la plateforme. Du côté droit, maintenez la **barre d’espace** et la **flèche gauche** pour monter dessus. Appuyez sur **E** près de l’interrupteur, traversez le sas et rejoignez Inès.

## Résultat attendu

La porte du sas s'ouvre et Inès est secourue. Le panneau de mission passe au chapitre 1.

## Discussion

- Comment Copilot connaissait-il des fichiers que vous n'aviez pas ouverts?
- Qu'avez-vous vérifié dans le code pour faire confiance (ou non) à sa réponse?
