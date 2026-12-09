# Chapter 5 · Rescue coordination

🇫🇷 [Français](../fr-CA/05-coordination-sauvetage.md)

**Goal:** delegate a bounded task to Copilot from an issue brief, then review the result and rerun the checks yourself before you accept it. If you can't use the cloud agent, use the same brief in local agent mode.

## Copilot features

- Copilot cloud agent working from an issue (optional, and only with your authorization)
- A bounded issue brief: exact contract, one file in scope, a check command, and rules against weakening tests
- The same brief in local agent mode when cloud access isn't available

## Files

| File | Role |
|---|---|
| `station/systems/rescue_coordination.py` | **Copilot edits this; you review it.** `assign_rescues(crew, pods)`; the contract is in the docstring. |
| `.github/ISSUE_TEMPLATE/rescue-coordination.md` | The issue brief: contract, scope, check command and done criteria. |
| `fixtures/rescue.json` | The rescue scenario the station runs, with its expected answer. Don't edit it. |
| `missions/05-rescue-coordination/tests/test_rescue_coordination.py` | Self-check tests. Don't edit them. |

Keep the function name and return shape as documented: the game and the tests depend on them.

## The contract in short

- Crew `{id, priority}` are processed by descending priority, then ascending ID. Pods are `{id, seats, online}`.
- Each crew member takes the first pod, by ascending ID, that is online and has a free seat. Each assignment uses one seat. Offline and zero-seat pods get nobody.
- Crew without a seat go to `unassigned`; that's a normal result. Both lists follow the processing order.
- Invalid input and duplicate crew or pod IDs raise `ValueError`. `True` is not an integer. IDs are case-sensitive and used as given. Inputs are never changed.

## Steps

1. Run the self-check and watch it fail:

   ```bash
   python -m pytest missions/05-rescue-coordination
   ```

2. Read `.github/ISSUE_TEMPLATE/rescue-coordination.md`. It states the contract, limits changes to one file, names the check command, and forbids weakening tests or changing expected answers.
3. Choose **one** route.

   ### Route A: Copilot cloud agent from an issue (optional)

   Use this route only if all of these are true. Otherwise use route B; you lose nothing.

   - Your Copilot plan, and your organization or enterprise policy if you have one, allow Copilot cloud agent. Check **Settings → Copilot** on GitHub, or ask your facilitator.
   - You have your **own fork** of this lab, with this chapter's files on its default branch (the issue template and `missions/05-rescue-coordination` must be there).
   - You decide to create an issue and start an agent run in your fork. Nothing in this lab does that for you.

   Then:

   1. In your fork on GitHub, open **Issues → New issue** and pick **Chapter 5 · Rescue coordination brief**. Read the brief, then create the issue.
   2. Assign the issue to **Copilot**. This starts a cloud agent run, which works on a new branch and opens a draft pull request in your fork.
   3. When the run finishes, review the pull request:
      - Only `station/systems/rescue_coordination.py` should change. Ask for changes, or close the pull request, if any test, fixture or `solutions/` file changed.
      - Ask in the pull request: `Which lines implement the priority tie-break?`
   4. Bring the reviewed branch into your local checkout. **A pull request on GitHub does not change your local files.**

      ```bash
      git fetch origin
      git switch <copilot-branch-name>
      ```

      Use the branch name shown on the pull request. Then rerun the self-check locally.
   5. Merge the pull request in your fork only if you choose to, after the checks pass.

   ### Route B: the same brief in local agent mode

   - Open Copilot Chat in **Agent** mode and ask:
     - `Implement the brief in .github/ISSUE_TEMPLATE/rescue-coordination.md. Edit only station/systems/rescue_coordination.py.`
   - This is a local agent run, not a cloud run: no issue, branch or pull request is created. Review the diff in your editor exactly as you would review a pull request.

4. Whatever route you took, review before you accept:
   - `git diff` shows changes to `station/systems/rescue_coordination.py` only.
   - `python -m pytest missions/05-rescue-coordination` passes on **your** machine.
5. In the game, press **E** at the rescue terminal. It turns ONLINE and the rescue door opens.

## Expected result

- `python -m pytest missions/05-rescue-coordination` passes.
- Terminal: rescue coordination ONLINE, `assigned=3, unassigned=2`.
- The rescue door opens and the crew member behind it can be rescued.

## Hints

- `sorted(crew, key=lambda c: (-c["priority"], c["id"]))` gives the processing order.
- Keep your own dictionary of remaining seats; never decrease the caller's `seats`.
- If the game still shows OFFLINE after a cloud run, check `git status`: you are probably still on your old branch.

## Stuck?

- Ask: `/explain why test_priority_ties_go_by_ascending_case_sensitive_id fails`.
- Undo local changes with `git checkout -- station/systems/rescue_coordination.py`, or switch back with `git switch -`.
- Compare with `solutions/rescue_coordination.py`, or ask your facilitator to run `python -m lab skip-to 6`.

## Discussion

- Which parts of the brief kept the agent's change small?
- What did you check before you trusted the agent's result?
