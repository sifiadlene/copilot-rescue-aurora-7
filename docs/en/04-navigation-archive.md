# Chapter 4 · Navigation archive

🇫🇷 [Français](../fr-CA/04-archives-navigation.md)

**Goal:** give Copilot extra context from the station archive, either through the GitHub MCP server or as a local file, then repair the route planner and check Copilot's review findings against the contract and tests.

## Copilot features

- Extra context from the GitHub MCP server, using read-only tools
- Local file context (`#file`) as an equivalent alternative that needs no account or network
- Copilot code review, with each finding checked before you act on it

## Files

| File | Role |
|---|---|
| `station/systems/navigation_archive.py` | **You edit this.** `find_route(edges, start, destination)`; the contract is in the docstring. |
| `fixtures/navigation.json` | The station archive: logs explaining sealed corridors, the corridor map, and the expected answer. Don't edit it. |
| `missions/04-navigation-archive/tests/test_navigation_archive.py` | Self-check tests. Don't edit them. |

Keep the function name and return shape as documented: the game and the tests depend on them.

## The contract in short

- Corridors are one-way `{source, target, cost, open}` records with a positive integer cost. Closed corridors are never used, even when cheaper. Several corridors may join the same two rooms.
- Return the cheapest route. Cost ties go to the lexicographically smallest list of room IDs (plain Python list comparison, case-sensitive).
- `start == destination` gives `[start]`, cost 0. No open route gives `[]`, cost `None`. Cycles must not stop the search.
- Invalid input raises `ValueError`. `True` is not a cost. IDs are not trimmed or lowercased. Inputs are never changed.

## Steps

1. Run the self-check and watch it fail:

   ```bash
   python -m pytest missions/04-navigation-archive
   ```

2. Bring the archive into Copilot's context. Choose **one** route; both give Copilot the same information.

   ### Route A: GitHub MCP server (optional)

   Use this route only if all of these are true. Otherwise use route B; you lose nothing.

   - Your Copilot plan, and your organization or enterprise policy if you have one, allow MCP servers in Copilot. Check **Settings → Copilot** on GitHub, or ask your facilitator.
   - You are comfortable granting the GitHub MCP server read access to your repositories. Nothing in this lab enables it for you: no MCP configuration or credentials are stored in this repository.
   - You have your **own fork** of this lab, with this chapter's files present on its default branch (`fixtures/navigation.json` must exist there).

   Then:

   1. In your editor, add the GitHub MCP server yourself (in VS Code: **MCP: Add Server…** from the Command Palette, then follow the GitHub sign-in and consent prompts). Read what access it requests before you accept.
   2. In Agent mode, open the tools picker and keep only **read-only** GitHub tools enabled for this chapter (for example `get_file_contents`). Turn off tools that create, update, push or comment.
   3. Ask, replacing `<you>` with your GitHub user name:
      - `Using the GitHub MCP server, read fixtures/navigation.json from <you>/github-copilot-lab and summarize the archive logs.`
   4. Approve each tool call only after reading what it will do. If Copilot proposes a write action (an issue, a comment, a push), decline it.

   ### Route B: local archive (no account or network needed)

   - Ask Copilot Chat: `#file:fixtures/navigation.json Summarize which corridors are sealed and why.`
   - If your editor has no `#file` reference, open `fixtures/navigation.json` and paste its `archive` list into Chat.

3. Repair the planner (Agent mode or Chat):
   - `Fix find_route in station/systems/navigation_archive.py so python -m pytest missions/04-navigation-archive passes. Do not edit tests or fixtures.`
4. Ask for a Copilot code review of your change:
   - **In the editor:** select the function and ask `Review my changes to navigation_archive.py against its docstring contract.`, or use your editor's Copilot review command on uncommitted changes if it has one.
   - **On GitHub (optional):** you only publish code if you decide to. If you want a pull request review, push a branch **to your own fork**, open a pull request there, and request **Copilot** as a reviewer.
   - **If Copilot review isn't available to you:** run `git diff station/systems/navigation_archive.py` and review it yourself with the checklist below.
5. Check every finding before you act on it. For each one, ask: does the docstring contract or a test say this? Run the self-check after each change. Ignore suggestions that contradict the contract (for example "ignore case in room IDs" or "treat parallel corridors as duplicates").
6. In the game, press **E** at the navigation terminal. It turns ONLINE and the navigation door opens.

### Review checklist

- Closed corridors are skipped before the search, not after.
- The queue orders by `(cost, path)`, so ties compare room lists.
- A settled room is skipped, so cycles end.
- `bool` is rejected as a cost; inputs are copied, not changed.

## Expected result

- `python -m pytest missions/04-navigation-archive` passes.
- Terminal: navigation ONLINE, `route=hangar -> galley -> bridge, cost=6`.
- The navigation door opens and the crew member behind it can be rescued.

## Hints

- Fewest corridors is not cheapest. Dijkstra's algorithm with `heapq` fits here.
- Put `(cost, path)` tuples in the queue: when costs are equal, Python compares the room lists, which is exactly the tie-break.
- `["S", "T"] < ["S", "a", "T"]` because `"T"` sorts before `"a"`.

## Stuck?

- Ask: `/explain why test_closed_corridors_are_never_used_even_when_cheaper fails`.
- Undo your changes with `git checkout -- station/systems/navigation_archive.py` and try again with route B's context.
- Compare with `solutions/navigation_archive.py`, or ask your facilitator to run `python -m lab skip-to 5`.

## Discussion

- What did the archive context change in Copilot's answer?
- Which review finding did you reject, and which test or contract line proved it wrong?
