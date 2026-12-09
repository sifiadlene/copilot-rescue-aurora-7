# Copilot instructions for this repository

This repository is a teaching lab: a 2D browser game (plain JavaScript, HTML canvas) served by Flask, where each chapter's door opens only when a Python module in `station/systems/` returns the correct result.

## Learner code (`station/systems/`)

- Keep the public function names, parameters and return shapes exactly as documented in each module's docstring. The game bridge (`app/bridge.py`) and the mission tests depend on them.
- Prefer small, readable fixes that a workshop participant can review in under a minute. Explain *why* a change is needed.
- Use only the Python standard library. Target Python 3.10+.
- Don't edit `solutions/`, `fixtures/` or mission tests to make a learner module pass.

## Tests

- Python tests use pytest. Mission self-checks live in `missions/<chapter>/tests/` and load the learner module through `missions/_support.py`.
- Lab tests live in `tests/` (pytest), `tests/js/` (`node --test`) and `tests/e2e/` (Playwright).
- Prefer behaviour-focused tests with descriptive names over tests that restate the implementation.

## Game code (`app/static/js/`)

- ES modules, no build step, no frameworks. Keep the engine (`engine/`) free of DOM access so it stays testable with `node --test`.
- All user-facing text goes through `app/static/i18n/en.json` and `fr-CA.json`; add every key to both files.

## Language

- Documentation and UI text exist in English and Canadian French. Use Canadian French conventions (for example « courriel », « clavardage ») in French text.
- Open files with `encoding="utf-8"` explicitly; learners use Windows too.
