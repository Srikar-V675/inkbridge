# inkbridge: commands and workflow

Reference. Every command in detail, and how work is done in this repo.

## Commands

```bash
make install          # uv sync (server) + npm install (web)
make dev-server       # FastAPI on :8000 (reload)
make dev-web          # Vite on :5173, --host so the tablet can reach it
make serve            # build web, then API + built app on :8000 (tablet: http://<laptop>:8000/?canvas=default)
make serve-https      # same over HTTPS on :4173 for the tablet (every pen sample needs a secure context; INK-181)
make install-skill    # symlink skills/inkbridge-export into ~/.claude/skills (every Claude session)
make test             # server pytest
make lint             # ruff + oxlint + tsc -b
```

- Write/pan lag harness (INK-174, decision [0073](../decisions/0073-write-pan-lag.md)): `cd web && npm run perf` (`scripts/perf/bisect.mjs`, headless Chromium under CPU throttle against a perf build from `scripts/perf/vite.perf.config.ts`, stock Excalidraw page `perf/stock.tsx`); `--guard` fails when the app is over 20% + 2 ms of stock. Not part of CI; `playwright-core` is not a dependency (the script header says how to install it for a run).
- Single server test: `cd server && uv run pytest tests/test_health.py::test_health`
- Web: `npm test` runs framework-free logic tests with Node's built-in runner (`web/tests/`, no extra dependency); other checks are `npm run lint`, `npx tsc -b`, `npm run build` (run in `web/`). The dev server proxies `/documents`, `/ops`, `/regions`, `/search`, `/health` and `/ws` to the API (`INKBRIDGE_API_URL`, default `http://127.0.0.1:8000`) because the API sends no CORS headers; the canvas is selected with `?canvas=<id>`.
- Daily use is single-origin (INK-100, decision [0057](../decisions/0057-single-origin-serve.md)): `make serve` (`KEEPALIVE=65` default) serves `web/dist` from the API on :8000 (`/assets` immutable, `/` no-cache, `/favicon.svg`, no SPA catch-all; `inkbridge/api/web.py`), so the tablet needs no Vite proxy. The Vite dev server on :5173 is for development only. Register the MCP server once with `claude mcp add --scope user inkbridge -- uv run --directory <repo>/server inkbridge-mcp`.
- Add dependencies only when a ticket needs them: `cd server && uv add <pkg>` or `cd web && npm install <pkg>`.
- GitHub (`.github/workflows/check.yml`) runs `./check`: the same lint, tests and build. Keep it green before pushing.

## Workflow

- One ticket per branch and PR: `feat|fix|chore|docs/INK-xxx-slug`. Never commit to `main` for feature work; `main` is protected from force-push.
- Commit messages: imperative subject, optional `INK-xxx:` prefix. **Never add Co-Authored-By or any attribution line**, in commits or PR bodies.
- Commit identity for this repo is `srikarvuchiha@gmail.com` (repo-local config); do not change it.
- Non-obvious decisions get a numbered note in `docs/decisions/` ([0004](../decisions/0004-chunks-replace-manual-regions.md) chunks, [0005](../decisions/0005-content-hash.md) content hash, [0006](../decisions/0006-gemini-limits.md) Gemini limits, [0007](../decisions/0007-ask-runner.md) Ask runner, [0008](../decisions/0008-autosave-conflict-merge.md) autosave conflict merge; 0009 to 0130 are listed in `docs/decisions/` (0043 and 0082 are unused); 0007 was reserved for the INK-046 spike, which was waived, and now holds the runner decision); tool changes update `docs/mcp-tools.md`; keep `docs/app/`, `docs/mcp-tools.md` and (once it exists) `docs/vault-note-format.md` in step with the code.
- Tickets live in the owner's tracker. `docs/tickets/` holds old copies, is untracked on purpose: never `git add -A` or `git add docs`; add paths explicitly.
