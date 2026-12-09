# Chapter 1 · Reactor diagnostics

🇫🇷 [Français](../fr-CA/01-diagnostic-reacteur.md)

**Goal:** use Copilot to understand and test the log-triage module, then use its diagnosis to restore reactor power.

## Copilot features

- Inline completions, and cycling through alternative suggestions
- Copilot Chat slash commands: `/explain`, `/fix`, `/tests`
- Fixing a bug guided by failing tests
- Seeing how Copilot handles a question outside software development

## Files

| File | Role |
|---|---|
| `station/systems/reactor_triage.py` | The working diagnostics module. Its contract is in the docstring. |
| `fixtures/reactor.log` | The log the station runs your code against |
| `missions/01-reactor-diagnostics/tests/test_reactor_triage.py` | Self-check tests |

Keep the function names and return shape as documented: the game and the tests depend on them.

## Steps

1. Run the self-check. It should pass on a fresh checkout:

   ```bash
   python -m pytest missions/01-reactor-diagnostics
   ```

2. Ask Copilot to explain the code:
   - `/explain station/systems/reactor_triage.py`
   - `How does triage() handle mixed-case levels, and how does it break a tie between subsystems?`
3. In the game, press **E** at the diagnostics terminal, then **E** at the switch it names. The power door opens. Walk through and rescue Malik.

### Optional debugging practice

In a disposable copy, remove the `.upper()` call in `parse_line()` and rerun the self-check to see which cases fail. Use `/fix` or an inline completion to restore case-insensitive parsing, then verify the tests pass again. Use `/tests` to propose a case for an indented comment, or ask an off-topic question and compare Copilot's response.

## Expected result

- `python -m pytest missions/01-reactor-diagnostics` passes.
- Terminal: *Diagnostics ONLINE. Fault located: …*
- Only the named switch opens the power door; the other two say they're not the fault.

## Stuck?

If diagnostics show **OFFLINE**, run `python -m lab status` for details. Compare local edits with `solutions/reactor_triage.py`, or ask your facilitator to run `python -m lab skip-to 2` to restore the module.

## Discussion

- Which suggestions did you reject, and why?
- Did `/fix` change more than you asked? How did the tests help you decide?
