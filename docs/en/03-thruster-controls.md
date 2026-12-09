# Chapter 3 · Thruster controls

🇫🇷 [Français](../fr-CA/03-commandes-propulseurs.md)

**Goal:** have Copilot propose a plan first, approve it explicitly, and only then let it edit. A reusable prompt file holds the request so everyone in the workshop runs the same one.

## Copilot features

- Plan before you edit: review and approve an approach before any change
- Reusable prompt files in `.github/prompts/*.prompt.md`
- Reviewing a proposed diff before you accept it

## Files

| File | Role |
|---|---|
| `station/systems/thruster_controls.py` | **You edit this.** `plan_burn(target, thrusters)`; the contract is in the docstring. |
| `.github/prompts/plan-thrusters.prompt.md` | The reusable prompt: plan, wait for approval, edit one file, run the self-check. |
| `fixtures/thrusters.json` | The burn scenario the station runs, with its expected answer. Don't edit it. |
| `missions/03-thruster-controls/tests/test_thruster_controls.py` | Self-check tests. Don't edit them. |

Keep the function name and return shape as documented: the game and the tests depend on them.

## The contract in short

- `target` is an integer from -40 to 40. Up to four thrusters, each with a unique `id`, a non-zero `delta` from -10 to 10, a positive integer `fuel` cost per pulse, and `max_pulses` from 0 to 6.
- Find pulse counts whose deltas add up exactly to `target` with the least total fuel.
- Fuel ties: list counts in ascending thruster-ID order and pick the lexicographically smallest tuple.
- `pulses` lists only positive counts, by ascending ID. Target 0 gives `[]`, fuel 0. No exact plan gives `[]`, `None`, `None`.
- Invalid input raises `ValueError`. `True` is not a number. Inputs are never changed.

## Steps

1. Run the self-check and watch it fail:

   ```bash
   python -m pytest missions/03-thruster-controls
   ```

2. Open `.github/prompts/plan-thrusters.prompt.md` and read it. It asks Copilot for a numbered plan and tells it to **wait for your approval** before editing anything.
3. Run the prompt file in Copilot Chat (Agent mode):
   - In VS Code, type `/plan-thrusters` in the chat box and send it.
   - If your editor doesn't list prompt files, copy the text below the `---` header of the prompt file and paste it into Chat.
4. Read the plan. Challenge it before approving:
   - `Why is choosing the cheapest thruster first not always optimal here?`
   - `Explain how your plan breaks fuel ties.`
   - If anything is unclear or wrong, ask for a revised plan. Reply `approved` only when you agree with it.
5. Review the proposed diff before keeping it:
   - Only `station/systems/thruster_controls.py` should change. Reject edits anywhere else.
   - Ask Copilot to explain any line you don't understand.
6. Re-run the self-check until it passes.
7. In the game, press **E** at the thruster terminal. It turns ONLINE and the thruster door opens.

## Expected result

- `python -m pytest missions/03-thruster-controls` passes.
- Terminal: thruster controls ONLINE, `fuel=15, achieved=21`.
- The thruster door opens and the crew member behind it can be rescued.

## Hints

- Four thrusters with at most six pulses each make at most 7 × 7 × 7 × 7 = 2401 combinations. Trying them all is fine.
- Walk combinations in lexicographic order and keep a plan only if it is strictly cheaper; ties then resolve themselves.
- Sort thrusters by ID with plain string ordering: `"B"` comes before `"a"`.

## Stuck?

- Ask: `/explain why test_fuel_ties_pick_the_smallest_counts_in_case_sensitive_id_order fails`.
- Undo the changes with your editor's source control view, or `git checkout -- station/systems/thruster_controls.py`, and run the prompt file again.
- Compare with `solutions/thruster_controls.py`, or ask your facilitator to run `python -m lab skip-to 4`.

## Discussion

- What did you change in the plan before approving it?
- When is a saved prompt file better than typing the request again?
