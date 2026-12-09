# Tutorial · Airlock

🇫🇷 [Français](../fr-CA/00-tutoriel.md)

**Goal:** get comfortable with the game controls and with asking Copilot about an unfamiliar codebase.
No code changes are needed in this chapter.

## Copilot features

- Opening a project in VS Code or the GitHub Copilot app
- Copilot Chat: asking questions about the whole codebase
- Slash commands such as `/explain` (type `/` in the chat box to list them)

## Steps

1. Start the lab (`python run.py`) and open <http://127.0.0.1:5000>.
2. Open the repository in your editor and open Copilot Chat.
3. Try these prompts:
   - `Explain how this game is structured. Which files draw the game and which files are Python?`
   - `/explain how stepBody handles jumping and coyote time` (with `app/static/js/engine/physics.js` open)
   - `What does the bridge in app/bridge.py do?`
4. Check Copilot's answers against the code. Does it mention that the bridge runs your Python module and that the game only opens doors when the module answers correctly?
5. In the game: jump over the step and the single spark tile, then walk under the platform. From its right side, hold **Space** and **Left** to jump onto it. Press **E** near the switch, walk through the airlock, and reach Inès.

## Expected result

The airlock door slides open and Inès is rescued. The mission panel moves to Chapter 1.

## Discussion

- How did Copilot know about files you hadn't opened?
- What did you check in the code to trust (or not trust) its answer?
