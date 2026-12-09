# Facilitator guide

🇫🇷 [Français](../fr-CA/guide-animateur.md)

## Before the session

- Ask participants to complete the setup in the [README](../../README.md) beforehand and confirm that `python run.py` shows the game.
- Confirm everyone has a working GitHub Copilot licence and is signed in to their editor.
- Run `python -m lab status` on your own machine: `reactor_triage` should be **offline** at the start.

## Suggested agenda (Release 1)

| Segment | Content |
|---|---|
| Introduction | The story, the controls, and how the code ↔ game link works |
| Tutorial | Chat about the codebase, `/explain` |
| Chapter 1 | Inline completions, alternatives, `/fix`, `/tests`, out-of-scope questions |
| Debrief | What to trust, how to review, and what's next |

Chapters 2 to 6 are planned (agent mode, plan mode, MCP, code review, cloud agent, Copilot CLI) and are listed as "Coming next" in the game.

## How the lab works

- The game (`app/static/js`) asks the Flask server for `/api/systems/<name>/status`.
- The bridge (`app/bridge.py`) loads the learner's module from `station/systems/`, runs it against `fixtures/` with a time limit, and compares the result with the expected answer.
- Doors open only when the result is correct. Exceptions or timeouts show **OFFLINE** with the reason.
- Modules are reloaded on every check, so learners never need to restart the server.

## Helping someone who's stuck

```bash
python -m lab status        # show each system and why it's offline
python -m lab skip-to 2     # copy reference solutions for chapters before 2
```

`skip-to` backs up the learner's files to `.lab-backups/<timestamp>/` before replacing them, so their work is never lost.
Learners can also click **Reset progress** in the game; this only resets the game state, not their code.

## Common issues

| Symptom | Fix |
|---|---|
| "Could not reach the station server" | `python run.py` isn't running, or a different port is in use. Check `LAB_PORT`. |
| Port 5000 is busy (macOS AirPlay) | `LAB_PORT=5050 python run.py` |
| Diagnostics stay OFFLINE after a fix | Check the error shown on the terminal; run `python -m pytest missions/01-reactor-diagnostics -x`. |
| No inline suggestions | Check that Copilot is enabled for Python files and that the participant is signed in. |

## Discussion prompts

- When did Copilot's answer sound confident but turn out to be wrong?
- Which checks (tests, reading code, running the game) caught problems?
- How does responsible use apply when suggestions come from public code patterns?
