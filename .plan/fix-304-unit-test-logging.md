# #304: test_debug_log.py fails when a local config enables the debug log

## Tasks

- [x] Reproduce: `pytest -p no:randomly tests/unit/test_composition_root.py tests/unit/test_debug_log.py` → 4 failed
  (the local overrides of this machine set `rpp_debug_log_enabled: true`).
- [~] Test first: `tests/unit/test_logging_state.py` for a helper that clears the proxy's logging for a test and
  restores it after.
- [ ] `tests/helper/logging_state.py` and an autouse fixture in `tests/unit/conftest.py`.
- [ ] Checks: lint-imports, `pytest -n 4 tests/unit` (with the local overrides in place), smoke.
- [ ] Draft PR.

## Findings

- `configure_logging` (`src/main.py`) puts `rpp-console` and, with the debug log on, `rpp-request-log` (a
  `RequestLogHandler` with the timestamped `LOG_FORMAT`) on the root logger, and sets the category loggers to DEBUG.
  Nothing removes them, so they stay for the rest of the xdist worker. `test_debug_log.py` adds its own
  `RequestLogHandler`, and the leftover one appends timestamped lines to the same request log.
- `import main` composes the app at collection (`test_composition_root.py` and others), so the handlers can be on
  the root logger before any test runs.
- The full run (`pytest -n 4`) shares workers between unit and integration tests. The integration tests compose
  their apps from the configurations with the local overrides (`file_cases.py`, cached per environment).

## Decisions

- Maintainer: restore the logging per test, test-only, no change to `src` (ignoring local overrides would not fix
  the full run, see findings).
- Saving and restoring around a test does not remove the handlers installed at collection. So the fixture also
  removes the proxy's handlers (`CONSOLE_HANDLER`, `REQUEST_LOG_HANDLER`) for the test's duration, and restores the
  root logger's handlers and level, and every logger's level, after it.
- In `tests/unit/conftest.py`, not `tests/conftest.py`: the integration tests keep the logging of their cached
  compositions.

## Open questions

None.
