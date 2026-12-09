# Facilitator guide

🇫🇷 [Français](../fr-CA/guide-animateur.md)

## Before the session

- Ask participants to complete the setup in the [README](../../README.md) beforehand and confirm that `python run.py` shows the game.
- Confirm everyone has a working GitHub Copilot licence and is signed in to their editor.
- Run `python -m lab status` on your own machine: all six systems (`reactor_triage` to `evacuation_console`) should be **OFFLINE** at the start.

## Suggested agenda

| Segment | Content |
|---|---|
| Introduction | The story, the controls, and how the code ↔ game link works |
| Tutorial | Chat about the codebase, `/explain` |
| Chapter 1 | Inline completions, alternatives, `/fix`, `/tests`, out-of-scope questions |
| Chapter 2 | Agent mode, multi-file edits, repository custom instructions |
| Chapter 3 | Plan mode, reusable prompt files, reviewing changes |
| Chapter 4 | Extra context through the GitHub MCP server or a local file, Copilot code review |
| Chapter 5 | Copilot cloud agent from an issue, or the same brief in local agent mode |
| Chapter 6 | Copilot CLI, or the same requests in the editor |
| Debrief | What to trust, how to review, and what to try next |

Chapters unlock in order: each room's terminal opens its door only when the previous chapter is complete and the room's system is **ONLINE**. The final shuttle door checks every system again and opens only after the server confirms the evacuation is saved.

## Manual preflight for external features

Chapters 4 to 6 offer optional routes that depend on accounts, policies and network access. They are **manual only**: CI and the lab's automated tests never run the GitHub MCP server, Copilot cloud agent or Copilot CLI. Before the session, on a machine like the participants':

- [ ] **MCP (chapter 4, route A):** the Copilot plan and organization policy allow MCP servers; the GitHub MCP server starts in the editor and can read this repository; write tools are declined.
- [ ] **Cloud agent (chapter 5, route A):** the plan and policy allow Copilot cloud agent; participants have their own fork or a repository where they may create issues and pull requests; they know how to bring a branch into their local checkout.
- [ ] **Copilot CLI (chapter 6, route A):** `copilot` is installed and allowed; sign-in with `/login` works; participants know to trust only the lab folder for the session and to approve each edit individually.
- [ ] If any item fails, plan to use route B for that chapter. Route B covers the same contract and self-check with no account, network or install.

## How the lab works
## How the lab works

- The game (`app/static/js`) asks the Flask server for `/api/systems/<name>/status`.
- The bridge (`app/bridge.py`) loads the learner's module from `station/systems/`, runs it against `fixtures/` with a time limit, and compares the result with the expected answer.
- Doors open only when the result is correct. Exceptions or timeouts show **OFFLINE** with the reason.
- Modules are reloaded on every check, so learners never need to restart the server.

## Helping someone who's stuck

```bash
python -m lab status        # each of the six systems, ONLINE with its key values or OFFLINE with the reason
python -m lab skip-to 3     # apply reference solutions for chapters 1 and 2 (any chapter 0-7)
```

- `skip-to N` copies the reference solutions for every chapter **before** N. `skip-to 0` changes nothing; `skip-to 7` applies all six systems.
- Before any file is replaced, `skip-to` checks that every reference file exists. If one is missing, nothing is changed.
- The learner's current files, including helpers such as `docking_policy.py`, are backed up to a new `.lab-backups/<timestamp>-<id>/` folder on every run that replaces files, so repeated runs never overwrite an earlier backup.
- `skip-to` never touches game progress. To restore work, copy the files back from the backup folder.
- Learners can click **Reset progress** in the game; this resets only the game state (rescues and doors), not their code.
- A learner who reverts a fixed system will see its terminal go **OFFLINE** again, but doors already opened stay open.

## Common issues

| Symptom | Fix |
|---|---|
| "Could not reach the station server" | `python run.py` isn't running, or a different port is in use. Check `LAB_PORT`. |
| Port 5000 is busy (macOS AirPlay) | `LAB_PORT=5050 python run.py` |
| A system stays OFFLINE after a fix | Read the reason on the terminal or in `python -m lab status`; run that chapter's self-check, for example `python -m pytest missions/03-thruster-controls -x`. |
| A door says "Locked. Finish … first" | Chapters unlock in order. Complete the named chapter (or use `skip-to`) and rescue its crew member. |
| "Evacuation blocked by: …" | The list names missing rescues (`crew:`) and offline systems (`system:`). Fix each one, then press E again. |
| "The evacuation record was not saved" | The server didn't confirm the save. Check that `python run.py` is running and press E again; the shuttle stays sealed until it's saved. |
| No inline suggestions | Check that Copilot is enabled for Python files and that the participant is signed in. |

## Discussion prompts

- When did Copilot's answer sound confident but turn out to be wrong?
- Which checks (tests, reading code, running the game) caught problems?
- How does responsible use apply when suggestions come from public code patterns?
