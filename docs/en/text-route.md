# Text-only route

🇫🇷 [Français](../fr-CA/parcours-texte.md)

Use this route if you can't or don't want to play the game (accessibility, time, or a locked-down machine).
It covers the same Copilot exercises; the game is only a visual reward.

## Setup

Follow the setup in the [README](../../README.md). You don't need to start the server.

Each chapter has the same shape: read the chapter guide, make the change with Copilot, then check it yourself from the command line instead of the in-game terminal.
`python -m lab status` shows all six systems; a system you haven't reached yet is expected to be **OFFLINE**.

## Tutorial

Open the repository in your editor, open Copilot Chat, and run the prompts from the [tutorial guide](00-tutorial.md#steps), step 3.

## Chapter 1

1. Follow steps 1 and 3 to 7 of the [Chapter 1 guide](01-reactor-diagnostics.md#steps).
2. Instead of using the in-game terminal, check the station from the command line:

   ```bash
   python -m pytest missions/01-reactor-diagnostics
   python -m lab status
   ```

3. You're done when the tests pass and `python -m lab status` shows `reactor_triage` as **online**, with `restore_switch` set to the faulty subsystem.

## Chapter 2

- **Before you start:** Chapter 1 complete (or `python -m lab skip-to 2`).
- **Do:** follow the [Chapter 2 guide](02-docking-control.md#steps). Agent mode with the repository custom instructions; the request edits `docking_control.py` and `docking_policy.py` together.
- **Hints:** see [Hints](02-docking-control.md#hints). Review the multi-file diff file by file before you accept it.
- **Check yourself:**

  ```bash
  python -m pytest missions/02-docking-control
  python -m lab status
  ```

- **Expected:** the tests pass and `python -m lab status` shows `ONLINE  docking_control docked=3, waiting=1`.
- **Recover:** undo with `git checkout -- station/systems/docking_control.py station/systems/docking_policy.py`, compare with `solutions/`, or ask your facilitator to run `python -m lab skip-to 3` (your files are backed up first).

## Chapter 3

- **Before you start:** Chapter 2 complete (or `python -m lab skip-to 3`).
- **Do:** follow the [Chapter 3 guide](03-thruster-controls.md#steps). Run `.github/prompts/plan-thrusters.prompt.md`; approve the numbered plan before any edit.
- **Hints:** see [Hints](03-thruster-controls.md#hints). Ask Copilot to explain any line you don't understand.
- **Check yourself:**

  ```bash
  python -m pytest missions/03-thruster-controls
  python -m lab status
  ```

- **Expected:** the tests pass and `python -m lab status` shows `ONLINE  thruster_controls fuel=15, achieved=21`.
- **Recover:** undo with `git checkout -- station/systems/thruster_controls.py`, compare with `solutions/`, or ask your facilitator to run `python -m lab skip-to 4` (your files are backed up first).

## Chapter 4

- **Before you start:** Chapter 3 complete (or `python -m lab skip-to 4`).
- **Do:** follow the [Chapter 4 guide](04-navigation-archive.md#steps). Give Copilot the archive as context, then ask for the repair and a review against the docstring contract.
- **Hints:** see [Hints](04-navigation-archive.md#hints). Check each review finding against the contract and the tests before acting on it.
- **Local alternative:** Route B (`#file:fixtures/navigation.json`) needs no account or network. If Copilot review isn't available, review `git diff station/systems/navigation_archive.py` with the checklist.
- **Check yourself:**

  ```bash
  python -m pytest missions/04-navigation-archive
  python -m lab status
  ```

- **Expected:** the tests pass and `python -m lab status` shows `ONLINE  navigation_archive route=hangar -> galley -> bridge, cost=6`.
- **Recover:** undo with `git checkout -- station/systems/navigation_archive.py`, compare with `solutions/`, or ask your facilitator to run `python -m lab skip-to 5` (your files are backed up first).

## Chapter 5

- **Before you start:** Chapter 4 complete (or `python -m lab skip-to 5`).
- **Do:** follow the [Chapter 5 guide](05-rescue-coordination.md#steps). Delegate the issue brief, then review the result and rerun the self-check yourself.
- **Hints:** see [Hints](05-rescue-coordination.md#hints). Remember that crew without a seat go to `unassigned`; that's a normal result.
- **Local alternative:** Route B gives the same brief to local agent mode: no issue, branch or pull request is created.
- **Check yourself:**

  ```bash
  python -m pytest missions/05-rescue-coordination
  python -m lab status
  ```

- **Expected:** the tests pass and `python -m lab status` shows `ONLINE  rescue_coordination assigned=3, unassigned=2`.
- **Recover:** undo with `git checkout -- station/systems/rescue_coordination.py`, compare with `solutions/`, or ask your facilitator to run `python -m lab skip-to 6` (your files are backed up first).

## Chapter 6

- **Before you start:** Chapter 5 complete (or `python -m lab skip-to 6`).
- **Do:** follow the [Chapter 6 guide](06-evacuation-console.md#steps). Keep each request scoped to `evacuation_console.py`, and approve each edit individually.
- **Hints:** see [Hints](06-evacuation-console.md#hints). Run the self-check yourself before you accept the change.
- **Local alternative:** Route B uses the same scoped requests in your editor, with no CLI install or sign-in.
- **Check yourself:**

  ```bash
  python -m pytest missions/06-evacuation-console
  python -m lab status
  ```

- **Expected:** the tests pass and `python -m lab status` shows `ONLINE  evacuation_console scenarios=2, blockers=4`.
- **Recover:** undo with `git checkout -- station/systems/evacuation_console.py`, compare with `solutions/`, or ask your facilitator to run `python -m lab skip-to 7` (your files are backed up first).

## Finish

When all six systems are **ONLINE** in `python -m lab status`, the station is ready to evacuate. In the game, the shuttle door opens only after every system passes a fresh check and the evacuation is saved.
