# Text-only route

🇫🇷 [Français](../fr-CA/parcours-texte.md)

Use this route if you can't or don't want to play the game (accessibility, time, or a locked-down machine).
It covers the same Copilot exercises; the game is only a visual reward.

## Setup

Follow the setup in the [README](../../README.md). You don't need to start the server.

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
