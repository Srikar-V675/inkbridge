# Tests, lint, types

**What:** what CI runs.
**Reach:** `make test`, `make lint`.
**State:** verified by running the underlying tools from the installed environment (not through `make`, which may sync dependencies). `npm run build`: unverified: not run.

## Drive
```bash
(cd server && env -i HOME=$IB/home PATH="$PATH" .venv/bin/pytest -q -p no:cacheprovider | tail -4)
(cd server && .venv/bin/ruff check --no-cache . && .venv/bin/ruff format --no-cache --check .)
(cd web && npm test 2>&1 | tail -8 && npm run lint 2>&1 | tail -3 && npx --no-install tsc -b && echo types ok)
```

## Expect
- About 1544 server tests and 651 web tests pass; ruff and `tsc` clean; oxlint shows warnings, no errors.

## Gotchas
- The server suite is flaky under a full run: seen once with 2 errors in `test_scene_merge.py`, once with 1 failure in `test_ws.py::test_list_sweep_pushes_op_updated_expired`. Both files pass alone.
