---
mode: agent
description: Plan, then (after approval) repair the chapter 3 thruster controls.
---

You are helping a workshop participant repair `station/systems/thruster_controls.py`.

Follow these steps in order:

1. Read the docstring contract in [thruster_controls.py](../../station/systems/thruster_controls.py) and the self-check in [test_thruster_controls.py](../../missions/03-thruster-controls/tests/test_thruster_controls.py).
2. **Do not edit any file yet.** Reply with a short numbered plan:
   - how inputs are validated (types, bounds, duplicate IDs, booleans are not integers),
   - how you search every bounded combination of pulse counts (at most 7**4 = 2401) in ascending thruster-ID order,
   - how you keep the cheapest plan and break fuel ties with the lexicographically smallest count tuple,
   - what is returned for target 0 and for an unreachable target.
3. Stop and ask me to approve the plan. Wait for an explicit "approved" before changing anything. If I ask for changes, revise the plan and ask again.
4. After approval, edit **only** `station/systems/thruster_controls.py`. Use the Python standard library only and keep the function name and return shape. Do not edit `missions/`, `fixtures/`, or `solutions/`.
5. Run `python -m pytest missions/03-thruster-controls` and summarize the result. Explain each change in the diff in one sentence so I can review it.
