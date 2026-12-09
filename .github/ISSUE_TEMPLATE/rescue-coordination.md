---
name: "Chapter 5 · Rescue coordination brief"
about: Delegate the chapter 5 learner module to Copilot (cloud agent or local agent mode) with a bounded scope.
title: "Repair rescue coordination (chapter 5)"
labels: []
assignees: []
---

## Goal

Make `assign_rescues(crew, pods)` in `station/systems/rescue_coordination.py` follow the contract below so that `python -m pytest missions/05-rescue-coordination` passes.

## Contract

`assign_rescues(crew, pods)` returns `{"assignments": [{"crew": str, "pod": str}, ...], "unassigned": [str, ...]}`.

- Crew records are `{"id": str, "priority": int}` with priority >= 0.
- Pods are `{"id": str, "seats": int, "online": bool}` with seats >= 0.
- Process crew by descending `priority`, then ascending `id`.
- Each crew member takes the first pod, by ascending `id`, that is online and still has a free seat. Each assignment uses one seat.
- Offline pods and pods with 0 seats never receive crew. No pod is overfilled.
- Crew without a seat go to `unassigned`; this is a normal result. Empty crew gives two empty lists.
- `assignments` and `unassigned` both follow the processing order.
- IDs are nonempty, case-sensitive strings used exactly as given (no trimming, no case changes).
- Raise `ValueError` when `crew` or `pods` is not a list, a record is not a dict, a required field is missing or has the wrong type, `priority` or `seats` is negative or not an integer (booleans are not integers), `online` is not a bool, or a crew or pod ID is duplicated.
- Extra record fields are ignored. Never modify the inputs.

## Scope

- Edit **only** `station/systems/rescue_coordination.py`. Keep the function name, parameters and return shape.
- Use the Python standard library only (Python 3.10+).
- Do **not** edit, skip, weaken or delete any test, and do not change `fixtures/rescue.json` or any expected answer. Do not touch `solutions/`.

## Done when

- [ ] `python -m pytest missions/05-rescue-coordination` passes.
- [ ] The change is limited to `station/systems/rescue_coordination.py`.
- [ ] The pull request (or local summary) explains each change in one sentence.
