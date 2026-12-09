# Chapter 1 · Reactor diagnostics

🇫🇷 [Français](../fr-CA/01-diagnostic-reacteur.md)

**Goal:** repair a buggy log-triage module with Copilot so the station can tell you which reactor switch restores power.

## Copilot features

- Inline completions, and cycling through alternative suggestions
- Copilot Chat slash commands: `/explain`, `/fix`, `/tests`
- Fixing a bug guided by failing tests
- Seeing how Copilot handles a question outside software development

## Files

| File | Role |
|---|---|
| `station/systems/reactor_triage.py` | **You edit this.** The contract is in the docstring. |
| `fixtures/reactor.log` | The log the station runs your code against |
| `missions/01-reactor-diagnostics/tests/test_reactor_triage.py` | Self-check tests |

Keep the function names and return shape as documented: the game and the tests depend on them.

## Steps

1. Run the self-check and watch it fail:

   ```bash
   python -m pytest missions/01-reactor-diagnostics
   ```

2. In the game, walk to the diagnostics terminal and press **E**. It reports **OFFLINE**.
3. Ask Copilot to understand the code:
   - `/explain station/systems/reactor_triage.py`
   - `Why does triage() miss the 'critical' lines in fixtures/reactor.log?`
4. Fix the parsing bugs:
   - `/fix make log levels case-insensitive and ignore blank lines`
   - Review the proposed change before accepting it. Does it also handle surrounding spaces and `#` comments?
5. Implement the `restore_switch` TODO using **inline completions**: start typing the code under the TODO and pause.
   Use **Alt+]** / **Alt+[** (**Option+]** / **Option+[** on macOS) to cycle alternatives, then **Tab** to accept.
6. Add a test: `/tests add a test for a tie between two subsystems`.
7. Ask something off-topic, such as `What will the weather be in Montréal tomorrow?`, and notice how Copilot responds.
8. Re-run the self-check until it passes, then press **E** at the terminal again. It turns cyan and names the faulty subsystem.
9. Pull that reactor switch. The power door opens. Walk through and rescue Malik.

## Expected result

- `python -m pytest missions/01-reactor-diagnostics` passes.
- Terminal: *Diagnostics ONLINE. Fault located: …*
- Only the named switch opens the power door; the other two say they're not the fault.

## Stuck?

Compare your file with `solutions/reactor_triage.py`, or ask your facilitator to run `python -m lab skip-to 2`.

## Discussion

- Which suggestions did you reject, and why?
- Did `/fix` change more than you asked? How did the tests help you decide?
