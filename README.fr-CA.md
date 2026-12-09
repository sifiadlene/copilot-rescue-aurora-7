# Sauvetage Aurora-7 · un laboratoire GitHub Copilot

🇬🇧 [English version](README.md)

Un laboratoire pratique pour apprendre GitHub Copilot au moyen d'un petit jeu de plateforme 2D.
Une station spatiale a perdu son alimentation et son équipage est coincé derrière des portes scellées.
Chaque chapitre est une **vraie mission de code** en Python : complétez-la avec Copilot, et la porte correspondante s'ouvre dans le jeu.

| Ce que vous faites dans le code | Ce qui se passe dans le jeu |
|---|---|
| Corriger `station/systems/reactor_triage.py` avec Copilot | Le diagnostic passe en ligne et nomme l'interrupteur en panne |
| Actionner le bon interrupteur du réacteur | La porte d'alimentation s'ouvre et Malik est secouru |
| Réparer les chapitres 2 à 5 (amarrage, propulseurs, navigation, sauvetage) | La porte de chaque salle s'ouvre et un autre membre d'équipage est secouru |
| Réparer la console d'évacuation (chapitre 6) | La porte de la navette s'ouvre quand tous les systèmes sont en ligne et que l'évacuation est enregistrée |

Le jeu est écrit en JavaScript sur un canevas HTML; le serveur de la station utilise Flask et SQLite.
Tout fonctionne localement : aucun compte ni service infonuagique n'est requis, sauf GitHub Copilot.

## Prérequis

- Python 3.10 ou plus récent
- Un navigateur récent
- VS Code avec GitHub Copilot, l'application GitHub Copilot ou un autre éditeur compatible avec Copilot
- Git

## Installation

**Windows (PowerShell)**

```powershell
git clone https://github.com/sifiadlene/github-copilot-lab.git
cd github-copilot-lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python run.py
```

**macOS / Linux**

```bash
git clone https://github.com/sifiadlene/github-copilot-lab.git
cd github-copilot-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python run.py
```

Ouvrez <http://127.0.0.1:5000>. Choisissez **Français (Canada)** dans la barre d'outils; le jeu mémorise votre choix.

> Le port 5000 est déjà utilisé (fréquent sur macOS)? Lancez `LAB_PORT=5050 python run.py` (ou `$env:LAB_PORT=5050; python run.py` dans PowerShell).

## Comment jouer

| Action | Touches |
|---|---|
| Se déplacer | ← → ou A D |
| Sauter (maintenir pour aller plus haut) | Espace, W ou ↑ |
| Utiliser un interrupteur ou un terminal | E |
| Pause | P ou Échap |
| Retour au point de contrôle | R |

Les étincelles vous ramènent au dernier point de contrôle; rien n'est perdu.
La progression est enregistrée dans `instance/lab.sqlite3`. Utilisez **Réinitialiser la progression** pour recommencer.

Vous préférez ne pas jouer? Suivez le [parcours texte seulement](docs/fr-CA/parcours-texte.md) : il propose les mêmes exercices Copilot sans le jeu.

## Déroulement d'une mission

1. Lisez le panneau de mission à droite : l'histoire, les fonctionnalités de Copilot, les fichiers à ouvrir et les requêtes à essayer.
2. Ouvrez les fichiers dans votre éditeur et travaillez avec Copilot.
3. Enregistrez. Le jeu recharge votre fichier Python à chaque vérification : inutile de redémarrer le serveur.
4. Appuyez sur **E** devant le terminal de la salle, ou cliquez sur **Vérifier les systèmes de la station**.
5. Lancez l'autovérification, par exemple `python -m pytest missions/01-reactor-diagnostics`.

Les chapitres se débloquent dans l'ordre. La dernière porte vérifie de nouveau tous les systèmes et ne s'ouvre qu'une fois l'évacuation enregistrée.

## Chapitres

| # | Chapitre | Fonctionnalités de Copilot | État |
|---|---|---|---|
| 0 | [Tutoriel · Sas](docs/fr-CA/00-tutoriel.md) | Clavardage sur une base de code, `/explain`, commandes à barre oblique | ✅ Disponible |
| 1 | [Diagnostic du réacteur](docs/fr-CA/01-diagnostic-reacteur.md) | Complétions en ligne, suggestions de rechange, `/fix`, `/tests`, questions hors sujet | ✅ Disponible |
| 2 | [Contrôle d'amarrage](docs/fr-CA/02-controle-amarrage.md) | Mode agent, modifications multifichiers, instructions personnalisées | ✅ Disponible |
| 3 | [Commandes des propulseurs](docs/fr-CA/03-commandes-propulseurs.md) | Mode plan, fichiers de requêtes, revue des modifications | ✅ Disponible |
| 4 | [Archives de navigation](docs/fr-CA/04-archives-navigation.md) | Serveurs MCP, revue de code par Copilot | ✅ Disponible |
| 5 | [Coordination du sauvetage](docs/fr-CA/05-coordination-sauvetage.md) | Agent infonuagique Copilot à partir d'un ticket | ✅ Disponible |
| 6 | [Console d'évacuation](docs/fr-CA/06-console-evacuation.md) | Copilot CLI | ✅ Disponible |

## Pour les animateurs

Consultez le [guide de l'animateur](docs/fr-CA/guide-animateur.md). Commandes utiles :

```bash
python -m lab status        # lesquels des six systèmes de la station sont en ligne, et pourquoi pas
python -m lab skip-to 2     # appliquer les solutions des chapitres avant 2 (0 à 7; les fichiers des participants sont sauvegardés)
```

## Structure du projet

```text
app/                Serveur Flask, pont Python–jeu et le jeu (static/js)
station/systems/    Code des participants : les fichiers à réparer avec Copilot
solutions/          Solutions de référence (utilisées par skip-to et l'intégration continue)
missions/           Manifeste, descriptions et tests d'autovérification des missions
fixtures/           Données de scénario utilisées par les systèmes de la station
lab/                Outil en ligne de commande de l'animateur (python -m lab)
tests/              Tests du laboratoire : Python (pytest), moteur (node --test), navigateur (Playwright)
docs/en, docs/fr-CA Guides des participants et de l'animateur
```

## Développer le laboratoire

```bash
python -m pytest                                          # application, pont et outil en ligne de commande
LAB_SYSTEMS_DIR=solutions python -m pytest missions       # missions avec les solutions de référence
node --test "tests/js/*.test.js"                          # physique, niveau et traductions
npm install && npx playwright install chromium && npx playwright test   # tests de bout en bout dans le navigateur
```

## Licence

[MIT](LICENSE)
