# Aurora-7 Rescue · a GitHub Copilot lab

🇫🇷 [Version française (Canada)](README.fr-CA.md)

A hands-on lab that teaches GitHub Copilot through a small 2D platform game.
A space station has lost power and its crew is trapped behind sealed doors.
Each chapter is a **real coding mission** in Python. Use Copilot to complete it, and the matching door opens in the game.

| What you do in code | What happens in the game |
|---|---|
| Fix `station/systems/reactor_triage.py` with Copilot | Diagnostics come online and name the faulty switch |
| Pull the right reactor switch | The power door opens and Malik is rescued |
| Repair chapters 2 to 5 (docking, thrusters, navigation, rescue) | Each room's door opens and another crew member is rescued |
| Repair the evacuation console (chapter 6) | The shuttle door opens once every system is online and the evacuation is saved |

The game is plain JavaScript on an HTML canvas, and the station server is Flask with SQLite.
Everything runs locally and needs no account or cloud service other than GitHub Copilot itself.

## What you need

- Python 3.10 or later
- A modern browser
- VS Code with GitHub Copilot, the GitHub Copilot app, or another Copilot-enabled editor
- Git

## Set up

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

Open <http://127.0.0.1:5000>. Choose **English** or **Français (Canada)** in the toolbar; the game remembers your choice.

> Port 5000 already in use (common on macOS)? Run `LAB_PORT=5050 python run.py` (or `$env:LAB_PORT=5050; python run.py` in PowerShell).

## How to play

| Action | Keys |
|---|---|
| Move | ← → or A D |
| Jump (hold for higher) | Space, W or ↑ |
| Use a switch or terminal | E |
| Pause | P or Esc |
| Back to checkpoint | R |

Sparks send you back to the last checkpoint; nothing is lost.
Progress is saved in `instance/lab.sqlite3`. Use **Reset progress** to start over.

If you prefer not to play, follow the [text-only route](docs/en/text-route.md): it covers the same Copilot exercises without the game.

## Mission flow

1. Read the mission panel on the right: the story, the Copilot features, the files to open and prompts to try.
2. Open the files in your editor and work with Copilot.
3. Save. The game reloads your Python file on every check, so there's no need to restart the server.
4. Press **E** at the room's terminal, or click **Check station systems**.
5. Run the self-check, for example `python -m pytest missions/01-reactor-diagnostics`.

Chapters unlock in order. The final door checks every system again and opens only after the evacuation is saved.

## Chapters

| # | Chapter | Copilot features | Status |
|---|---|---|---|
| 0 | [Tutorial · Airlock](docs/en/00-tutorial.md) | Chat about a codebase, `/explain`, slash commands | ✅ Available |
| 1 | [Reactor diagnostics](docs/en/01-reactor-diagnostics.md) | Inline completions, alternatives, `/fix`, `/tests`, out-of-scope questions | ✅ Available |
| 2 | [Docking control](docs/en/02-docking-control.md) | Agent mode, multi-file edits, custom instructions | ✅ Available |
| 3 | [Thruster controls](docs/en/03-thruster-controls.md) | Plan mode, prompt files, reviewing changes | ✅ Available |
| 4 | [Navigation archive](docs/en/04-navigation-archive.md) | MCP servers, Copilot code review | ✅ Available |
| 5 | [Rescue coordination](docs/en/05-rescue-coordination.md) | Copilot cloud agent from an issue | ✅ Available |
| 6 | [Evacuation console](docs/en/06-evacuation-console.md) | Copilot CLI | ✅ Available |

## For facilitators

See the [facilitator guide](docs/en/facilitator-guide.md). Useful commands:

```bash
python -m lab status        # which of the six station systems are online, and why not
python -m lab skip-to 2     # apply reference solutions for chapters before 2 (0-7; learner files are backed up)
```

## Project layout

```text
app/                Flask server, the Python–game bridge, and the game (static/js)
station/systems/    Learner code: the files you repair with Copilot
solutions/          Reference solutions (used by skip-to and CI)
missions/           Mission manifest, briefs and self-check tests
fixtures/           Scenario data the station systems run against
lab/                Facilitator CLI (python -m lab)
tests/              Lab tests: Python (pytest), engine (node --test), browser (Playwright)
docs/en, docs/fr-CA Learner and facilitator guides
```

## Developing the lab

```bash
python -m pytest                                          # app, bridge and CLI
LAB_SYSTEMS_DIR=solutions python -m pytest missions       # missions against reference solutions
node --test "tests/js/*.test.js"                          # physics, level and translations
npm install && npx playwright install chromium && npx playwright test   # browser end-to-end
```

## License

[MIT](LICENSE)
