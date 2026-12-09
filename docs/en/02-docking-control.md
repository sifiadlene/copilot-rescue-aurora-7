# Chapter 2 · Docking control

🇫🇷 [Français](../fr-CA/02-controle-amarrage.md)

**Goal:** use Copilot agent mode to repair a controller and its policy helper together, guided by the repository's custom instructions, so rescue shuttles are sent to safe docks.

## Copilot features

- Agent mode: one request that plans and edits more than one file
- Repository custom instructions in `.github/copilot-instructions.md`
- Reviewing a multi-file diff before you accept it

## Files

| File | Role |
|---|---|
| `station/systems/docking_control.py` | **You edit this.** `assign_docks(ships, docks)`; the contract is in the docstring. |
| `station/systems/docking_policy.py` | **You edit this too.** `can_dock(ship, dock)` answers one policy question. |
| `fixtures/docking.json` | The docking scenario the station runs, with its expected answer. Don't edit it. |
| `missions/02-docking-control/tests/test_docking_control.py` | Self-check tests. Don't edit them. |
| `.github/copilot-instructions.md` | Instructions Copilot reads for every request in this repository |

Keep the function names and return shape as documented: the game and the tests depend on them.

## The contract in short

- Ships are processed by ascending ID. Each one takes the first dock, by ascending ID, that is online, big enough (`capacity >= size`) and still free.
- Each dock holds one ship. A ship with no such dock waits.
- `can_dock` checks only online state and size. The controller remembers which docks are taken.
- Invalid lists, records or fields, and duplicate IDs, raise `ValueError`. `True` is not a size. Inputs are never changed.

## Steps

1. Run the self-check and watch it fail:

   ```bash
   python -m pytest missions/02-docking-control
   ```

2. Open `.github/copilot-instructions.md` and read it. Then ask Copilot Chat:
   - `Which repository custom instructions apply to station/systems/? Summarize them.`

   Notice that Copilot already knows the rules (standard library only, keep public names, don't edit tests).
3. Understand the two files before changing them:
   - `Explain how docking_control.py and docking_policy.py work together.`
4. Switch Copilot Chat to **Agent** mode and ask for the repair:
   - `Make python -m pytest missions/02-docking-control pass by fixing docking_control.py and docking_policy.py. Do not edit tests or fixtures.`
5. Review the proposed changes **file by file** before you keep them:
   - `Show me the diff for both files and explain why each change is needed.`
   - Reject any edit to `missions/`, `fixtures/` or `solutions/`. If the agent touched one, undo it and ask again.
6. Re-run the self-check until it passes.
7. In the game, press **E** at the docking terminal. It turns ONLINE and the docking door opens.

## Expected result

- `python -m pytest missions/02-docking-control` passes.
- Terminal: docking control ONLINE, three ships docked and one waiting.
- The docking door opens and the crew member behind it can be rescued.

## Hints

- An exact fit is allowed; an offline dock never is.
- If the agent changes only one file, ask why the other file still fails its tests.
- `isinstance(True, int)` is `True` in Python. Check for `bool` explicitly.

## Stuck?

- Ask: `/explain why test_each_dock_takes_one_ship_and_the_rest_wait fails`.
- Undo the agent's changes with your editor's source control view, or `git checkout -- station/systems/docking_control.py station/systems/docking_policy.py`, and try a smaller request.
- Compare with `solutions/docking_control.py` and `solutions/docking_policy.py`, or ask your facilitator to run `python -m lab skip-to 3`.

## Discussion

- Did the custom instructions change what the agent proposed? How could you tell?
- Which part of the diff would you have missed without reviewing file by file?
