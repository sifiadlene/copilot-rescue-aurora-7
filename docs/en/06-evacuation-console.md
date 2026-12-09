# Chapter 6 · Evacuation console

🇫🇷 [Français](../fr-CA/06-console-evacuation.md)

**Goal:** use Copilot CLI in your terminal to repair the evacuation readiness check. Trust only this repository, keep each request scoped, and review every permission Copilot asks for. You can also complete the chapter in your editor, with no CLI install and no sign-in.

## Copilot features

- Copilot CLI (`copilot`): sign-in, repository trust, scoped edit and test requests
- Tool permission prompts: approve one action at a time and read what each command does
- Running local checks yourself before you accept a change

## Files

| File | Role |
|---|---|
| `station/systems/evacuation_console.py` | **You fix this (with Copilot).** `evaluate_evacuation(systems, rescued, required_crew)`; the contract is in the docstring. |
| `fixtures/evacuation.json` | Two station scenarios, one blocked and one ready, each with its expected report. Don't edit it. |
| `missions/06-evacuation-console/tests/test_evacuation_console.py` | Self-check tests. Don't edit them. |

Keep the function name and return shape as documented: the game and the tests depend on them.

## The contract in short

- `systems` maps any subset of `reactor_triage`, `docking_control`, `thruster_controls`, `navigation_archive` and `rescue_coordination` to `True` or `False`. Each system that is missing or `False` is a blocker `system:<id>`.
- Each ID in `required_crew` that is not in `rescued` is a blocker `crew:<id>`. Extra rescued crew are harmless.
- `blockers` holds **every** blocker, sorted with plain `sorted()`. `ready` is `True` exactly when `blockers` is empty.
- An unknown system key or a non-bool value raises `ValueError`. So do crew inputs that aren't lists, and crew IDs that are empty, not strings or duplicated. IDs are case-sensitive and used as given. Inputs are never changed.

The station runs both scenarios, so a function that always answers "ready" (or always "blocked") stays OFFLINE.

## Steps

1. Run the self-check and watch it fail:

   ```bash
   python -m pytest missions/06-evacuation-console
   ```

2. Choose **one** route.

   ### Route A: Copilot CLI (optional)

   Use this route only if Copilot CLI is already available to you: it's installed, your Copilot plan (and your organization's policy, if you have one) allows it, and you can sign in. Installing it is your choice; see [GitHub Docs: Using GitHub Copilot CLI](https://docs.github.com/copilot/how-tos/copilot-cli/use-copilot-cli/overview). The lab never installs it or signs you in. The CLI is the standalone `copilot` command, not the retired `gh copilot` extension.

   1. In a terminal at the **root of this repository**, start it:

      ```bash
      copilot
      ```

   2. **Repository trust.** Copilot asks whether you trust the files in this folder. Check the path it shows. If it's your lab checkout, choose **Yes**: that trusts it for this session only. Don't choose the option that remembers the folder for future sessions. Never trust your home folder or a folder you don't know.
   3. **Sign in.** If Copilot says you aren't signed in, type `/login` and follow the browser steps for your GitHub account. Don't paste tokens into the chat.
   4. **Ask a scoped question first.** Nothing is changed yet:

      ```text
      Explain the contract in the docstring of @station/systems/evacuation_console.py and list what the current code gets wrong. Don't change any files.
      ```

   5. **Ask for a scoped edit:**

      ```text
      Fix evaluate_evacuation in station/systems/evacuation_console.py so it follows its docstring. Edit only that file. Don't change tests, fixtures or solutions/.
      ```

      When Copilot asks for permission to edit a file, read the file name and the proposed change. Choose **Yes** (this action only) for edits to `station/systems/evacuation_console.py`. Don't save the approval for the session or the folder. For anything else, choose **No, and tell Copilot what to do differently**.
   6. **Ask for a scoped test run:**

      ```text
      Run python -m pytest missions/06-evacuation-console and summarize any failures.
      ```

      Read the exact command in the permission prompt before you approve it. Don't use options that approve every tool or every path at once. This lab never needs them.
   7. Type `/exit` when you're done.

   ### Route B: in your editor (no CLI needed)

   - Open Copilot Chat in your editor and give it the same scoped requests from steps 4 to 6 of route A, or repair the function yourself from the docstring.
   - This isn't a Copilot CLI run, and you don't need an install or sign-in. You learn the same contract and the same review habits.

3. Whatever route you took, review before you accept:
   - `git diff` shows changes to `station/systems/evacuation_console.py` only.
   - `python -m pytest missions/06-evacuation-console` passes when **you** run it.
4. In the game, press **E** at the evacuation console. It turns ONLINE.

## Expected result

- `python -m pytest missions/06-evacuation-console` passes.
- `python -m lab status` shows `ONLINE  evacuation_console scenarios=2, blockers=4`.
- The evacuation console reports ONLINE in the game.

## Hints

- Loop over the five known system IDs, not over the keys you received: a missing system is a blocker too.
- Build one list of blockers for systems and crew, then sort it once at the end.
- Validate first: check every key and value of `systems` and every crew ID before you compute any blockers.
- Turn `rescued` into a set for lookups, but never change the lists you received.

## Stuck?

- Ask Copilot: `Which test in missions/06-evacuation-console fails first, and why?`
- Undo local changes with `git checkout -- station/systems/evacuation_console.py`.
- Compare with `solutions/evacuation_console.py`, or ask your facilitator to run `python -m lab skip-to 7`.

## Discussion

- Which permission prompts did you approve, and why was each one safe?
- What would change if you trusted a whole folder, or approved every tool at once?
