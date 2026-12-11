# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Inkbridge is a handwritten canvas (Excalidraw) wired into a markdown vault. In the v3 design the server groups ink into addressable **chunks**, and MCP agents read the whole canvas, write vault notes that trace back to the ink, answer questions, and draw back as drafts the user accepts or rejects. Much of this is still planned; the architecture bullets below say which parts are built.

**Status: feature freeze (13 Nov 2026).** What is built or pending is in `docs/build-state.md`. Proactive offers are built but OFF by default (`INKBRIDGE_OFFERS`, INK-206, decision [0121](docs/decisions/0121-offers-off-by-default.md)); the product is the canvas-to-vault loop, staleness, Ask, drafts and the MCP interface. Not part of the freeze: the demo video and the real-page evals (E1, E4, E5). Story, status and future scope are in [README.md](README.md); version history in [docs/CHANGELOG.md](docs/CHANGELOG.md).

Spec of record: **spec v3 (final, 23 Oct 2026)** https://claude.ai/artifact/FkyFV1UySxqfC9oFEYb1P1. How it works (schema, hashes, chunker, API, flows): **technical reference v3** https://claude.ai/artifact/1uMmVHEyuvb2uS5Dgutaqy. `docs/project-doc.html` is the v1 draft, kept as history only. Work is planned as numbered tickets (`INK-xxx`) in `docs/tickets/`, which is local and gitignored; read `docs/tickets/README.md` before starting a task. Build by 27 Oct 2026, submit 28 Oct.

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

- Write/pan lag harness (INK-174, decision [0073](docs/decisions/0073-write-pan-lag.md)): `cd web && npm run perf` (`scripts/perf/bisect.mjs`, headless Chromium under CPU throttle against a perf build from `scripts/perf/vite.perf.config.ts`, stock Excalidraw page `perf/stock.tsx`); `--guard` fails when the app is over 20% + 2 ms of stock. Not part of CI; `playwright-core` is not a dependency (the script header says how to install it for a run).
- Single server test: `cd server && uv run pytest tests/test_health.py::test_health`
- Web: `npm test` runs framework-free logic tests with Node's built-in runner (`web/tests/`, no extra dependency); other checks are `npm run lint`, `npx tsc -b`, `npm run build` (run in `web/`). The dev server proxies `/documents`, `/ops`, `/regions`, `/search`, `/health` and `/ws` to the API (`INKBRIDGE_API_URL`, default `http://127.0.0.1:8000`) because the API sends no CORS headers; the canvas is selected with `?canvas=<id>`.
- Daily use is single-origin (INK-100, decision [0057](docs/decisions/0057-single-origin-serve.md)): `make serve` (`KEEPALIVE=65` default) serves `web/dist` from the API on :8000 (`/assets` immutable, `/` no-cache, `/favicon.svg`, no SPA catch-all; `inkbridge/api/web.py`), so the tablet needs no Vite proxy. The Vite dev server on :5173 is for development only. Register the MCP server once with `claude mcp add --scope user inkbridge -- uv run --directory <repo>/server inkbridge-mcp`.
- Add dependencies only when a ticket needs them: `cd server && uv add <pkg>` or `cd web && npm install <pkg>`.
- CI (`.github/workflows/ci.yml`) runs the same lint, test and build; keep `make lint test` green before pushing.

## Architecture

Three processes, one owner of state:

```
tablet browser (web/, Excalidraw)  <-- HTTP + WebSocket -->  server/ API (FastAPI + SQLite)
                                                                   ^ HTTP only
                                                  MCP server (server/.../mcp, stdio) <-- Claude Desktop / Code
```

Code layout (INK-108; one area per folder, files kept small so tickets touch few files):

- `server/src/inkbridge/`: `api/` (FastAPI routes), `db/` (SQLite, one module per table group), `agent/`, `canvas/`, `recognizer/`, `mcp/`.
- `web/src/`: `app/` (shell, touch, tool cards), `home/` (canvases home), `ui/` (primitives).

Read before you change something:

| Before you | Read |
|---|---|
| work in a folder, or on regions, hashes, recognition, the vault loop, Ask AI or write-back | `docs/agent-architecture.md` |
| ask what is already built or pending | `docs/build-state.md` |

- A new module goes in the folder for its area; tests patch a name in the module that uses it, not in the package `__init__`.

- **The API is the single owner** of scenes, regions, recognitions and the agent write queue. The MCP server is a thin HTTP client and must never import `inkbridge.db`; a boundary test enforces it.

## UI design system

[`DESIGN.md`](DESIGN.md) is the source of truth for colours, type, layout and components (format: google-labs-code `design.md`, YAML tokens plus rationale; derived from the approved v4 mockups). Read it before any web UI work and change it in the same PR as any visual change. Rules that must not be broken: **lime `#D4F23A` is the agent and only the agent** (never the user's ink, selection or decoration); alarm `#B3261E` is only for ink at risk and failures; user pen colours are charcoal, blue `#2F55B8`, brick `#A63D2A`; every touch target is 44 px or larger; no hard-coded hex in components, use the tokens in `web/src/styles/tokens.css` (generated from the DESIGN.md front matter with `cd web && npm run tokens`; a test fails when the file drifts, INK-160, decision [0064](docs/decisions/0064-design-tokens-and-ui-primitives.md)). Excalidraw's own toolbar and menus stay hidden (by CSS in `web/src/app/shell.css`, decision [0066](docs/decisions/0066-app-shell.md)).

Built on it: the primitives in `web/src/ui/` (`Button`, `IconButton`, `Chip`, `Badge`, `Panel`, `Card`, `Toast`, `StatusDot`; build screens from these, and view them at `/?kit=1` in the Vite dev server only); the shell in `web/src/app/` (`Shell` slots: title, status, chunks, overlays, Ask) with the z-order paper 0, canvas 1, rail and zoom 5, properties card 6, overlays 6, top bar 7, shapes picker in the tool card 7, Ask panel 8 (the card comes later in the DOM than the overlays so it sits above chunk chips); and the canvases home in `web/src/home/`. Tablet density (INK-170, decision [0074](docs/decisions/0074-tablet-density.md)): the rail is capped to `100dvh` and scrolls, the zoom pill is 36 px with 44 px hit areas, and under 1300 px wide or on a coarse pointer the type and gaps shrink (the top bar stays 64 px). Paper dots use the `paper-dot` token (`#D9D1C0`, 1 px radius, one per 36 scene units), not `dot`, which Home card borders keep. `web/tests/designRules.test.ts` enforces no hex outside `tokens.css` (the `LEGACY` list holds `app/App.tsx` only and can only shrink), 44 px buttons (`Chip` is the one 36 px target) and lime only in `Chip`/`Badge`.

## Invariants that are easy to break

These describe the target design. Items marked *(planned)* are not built yet, and some unmarked ones guard paths that do not exist yet (they apply as soon as that path is written); see `docs/tickets/README.md` and `git log` for what has merged. Do not assume code exists for them.

- **User ink is never edited or deleted by an agent path** *(enforced by the op queue, INK-041, `tests/test_ops_api.py`)*. Agent ops only add new elements. Enforce in `server/` (reject payloads referencing existing element ids, and ack ids not issued for the op: they must carry its `id_prefix`); a test must fail if the check is removed. The client is not a trusted enforcement point.
- **Hashes use allow-lists.** `stroke_hash`: `id,type,x,y,width,height,angle,points,pressures,isDeleted`. `content_hash`: `type,width,height,angle,points,pressures,text,fontSize,fontFamily` plus `x,y` as offsets from the bbox origin rounded to 0.001 px; no `id`, deleted elements dropped. Never hash `version`, `versionNonce`, `updated`, `seed`, `customData`, or the cache is invalidated by every render.
- **Drafts are not content, and they are not in the scene** *(v4 change, approved: INK-114, INK-115, decision 0086)*: a draft is the `agent_ops` row (its elements are in the op) until Accept; the web client keeps drafts out of scene saves, the device journal and the live delta, and `POST /documents/{id}/elements` refuses draft-flagged elements and new `<op_id>:` ids (the legacy `PUT /scene` still runs with `strict=False`). Accept is one server transaction. Elements with `customData.draft` that still arrive are skipped by the chunker, recognizer and export. Once accepted, an op's elements (id prefix `<op_id>:`) form their own chunk with an `agent` reading and never go to Gemini (INK-078, decision [0044](docs/decisions/0044-accepted-agent-chunks.md)).
- **The backend never writes the vault** *(planned: export skill INK-037)* and stores no note text. Notes carry their own provenance (ids, content hashes, reading hashes); text outside marker blocks is never touched on re-export.
- **MCP stdio**: stdout carries protocol frames only; log to stderr. The package directory is named `mcp`, so never run scripts from inside it (it shadows the SDK).
- **Mermaid conversion only runs in the browser** (`@excalidraw/mermaid-to-excalidraw`), so `draw_diagram` completes through a client acknowledgement (bounded wait, then the op expires); flowcharts only, enforced by the API (`inkbridge/agent/mermaid.py`) *(built: INK-044)*.
- **Do not generate handwriting strokes.** Agents write text boxes, shapes, arrows and Mermaid diagrams.
- **Pressure is real**: freedraw elements carry `pressures` with `simulatePressure=false`; preserve both through load, save and restore (`restoreElements` before `initialData`).
- **Recognition must never block drawing**: it runs after an idle delay, in the background *(worker planned: INK-014)*.
- **Gemini free tier trains on content.** Send only test and eval pages, never personal notes; real notes are read by Claude. The key lives in `GEMINI_API_KEY` (env, never committed, never logged). The recognition worker only reads canvases listed in `INKBRIDGE_RECOGNIZE_DOCUMENTS`; keep personal canvases out of it.
- **No Obsidian plugin, no drawing inside the vault, no cross-canvas links** (decision of 22 Oct): Obsidian instances synced by Syncthing would conflict; the backend is the single owner of canvas state.
- **Dev-only helpers stay dev-only**: the Vite `/__log` endpoint writes `web/dev.log` and must not exist in a production build.
- LAN HTTP is not a secure context; features requiring one need a different approach, not a workaround.
- Config. Built: `INKBRIDGE_DATA_DIR`, `INKBRIDGE_DB`, `INKBRIDGE_API_URL` (MCP client and web dev proxy), `INKBRIDGE_DOCUMENT`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `INKBRIDGE_RECOGNIZE_DOCUMENTS` (canvases the recognition worker may send to Gemini; unset = off), `INKBRIDGE_RECOGNIZE_IDLE_S` (see `.env.example`). `INKBRIDGE_PUBLIC_URL` (deep-link base, default `http://localhost:8000`, the served origin; set a `.local` LAN name for the tablet; INK-033, INK-105). `INKBRIDGE_VAULT` (vault folder for the export skill; the skill asks if unset, INK-037). `INKBRIDGE_CHUNK_CONTAINMENT` (containment chunk-id matching, a fraction like 0.6; off by default, INK-072, decision [0029](docs/decisions/0029-containment-matching.md)). `INKBRIDGE_RUNNER` (optional Ask runner, `claude`; unset = pull path only), `INKBRIDGE_CLAUDE_BIN`, `INKBRIDGE_RUNNER_MCP_CONFIG`, `INKBRIDGE_RUNNER_MCP_NAME`, `INKBRIDGE_RUNNER_VAULT_TOOLS`, `INKBRIDGE_RUNNER_TIMEOUT_S`, `INKBRIDGE_RUNNER_WEB` (`0` keeps the runner off the web; default on, question mode only; INK-187, decision 0126) (INK-048, decision 0007; `INKBRIDGE_RUNNER_VAULT_TOOLS` are full names like `mcp__vault__obsidian_search`, INK-103). `INKBRIDGE_WEB_DIST` (built web app the API serves; default `web/dist` when it holds `index.html`; read at import, INK-100). `INKBRIDGE_CROP_SOURCE` (`browser` default, or `server`; who renders chunk crops, an invalid value warns and means `browser`, read at call time; INK-120, decision [0065](docs/decisions/0065-server-raster.md)). `INKBRIDGE_CHUNKER` (`v1` default, or `v2`; a canvas's own `chunker` setting wins; invalid value warns and means `v1`, read at call time; INK-122, decision 0081). `INKBRIDGE_OFFERS` (`1` turns the proactive offers on; default off; read at call time; INK-206, decision 0121). `INKBRIDGE_RECOGNIZER` (`gemini` default, or `claude`, the Haiku persistent reader that does not train on content; INK-185). `INKBRIDGE_OFFER_OPEN_TTL_S` (seconds an open offer may sit unseen, default 60; INK-205). `INKBRIDGE_QUIET_S` (seconds after the last pen stroke before an offer may appear, default 3; read at call time; INK-130, decision [0089](docs/decisions/0089-offers-gate-budget-mute.md)). `INKBRIDGE_AGENT_DAILY_TASKS` (runner tasks per 24 h, default 30, 0 = none; questions you ask are exempt; INK-133, decision [0095](docs/decisions/0095-agent-tasks.md)). `INKBRIDGE_DEVICE_LOG` (`1` mounts `/debug/device-log` and `/debug/echo` and writes `data/logs/device.jsonl`; absent otherwise, INK-102). `INKBRIDGE_XNOTES_DIR` (folder of `.xnote` and `.xcanvas` files mirrored read-only into canvases every 5 s; unset = off and nothing reads the folder; keep it outside the data directory; INK-182, decision 0129).

## Workflow

- One ticket per branch and PR: `feat|fix|chore|docs/INK-xxx-slug`. Never commit to `main` for feature work; `main` is protected from force-push.
- Commit messages: imperative subject, optional `INK-xxx:` prefix. **Never add Co-Authored-By or any attribution line**, in commits or PR bodies.
- Commit identity for this repo is `srikarvuchiha@gmail.com` (repo-local config); do not change it.
- Non-obvious decisions get a numbered note in `docs/decisions/` ([0004](docs/decisions/0004-chunks-replace-manual-regions.md) chunks, [0005](docs/decisions/0005-content-hash.md) content hash, [0006](docs/decisions/0006-gemini-limits.md) Gemini limits, [0007](docs/decisions/0007-ask-runner.md) Ask runner, [0008](docs/decisions/0008-autosave-conflict-merge.md) autosave conflict merge; 0009 to 0130 are listed in `docs/decisions/` (0043 and 0082 are unused); 0007 was reserved for the INK-046 spike, which was waived, and now holds the runner decision); tool changes update `docs/mcp-tools.md`; keep this file, `docs/mcp-tools.md` and (once it exists) `docs/vault-note-format.md` in step with the code.
- `docs/tickets/` is untracked on purpose: never `git add -A` or `git add docs`; add paths explicitly.
- Cut order when short on time: networkx stretch, E2/E3, the stroke arm of E1, embedded source previews (keep links), Keep on canvas, Accept/Reject (keep Accept all), manual merge/split, then the Ask panel and runner (keep the pull path). Never cut the canvas-to-note path, the stale check, the README or the demo video.

## Tracking rules

- Before moving a ticket to done: update the `docs/app/` pages the change touched and the feature file in `.claude/skills/verify-*/features/`. Skip only what the repo does not have.
- Every choice is a new file `docs/decisions/NNNN-short-title.md` (problem, decision, why), with a row in `docs/app/decisions.md` when that index exists. Skills that write ADRs use `docs/decisions/`, not `docs/adr/`.
- Every `docs/app/` page except the index and the decisions list carries a Mermaid diagram that fits it: context map (overview), components (architecture), ER (data models), sequence (flows), flowchart of callers (interfaces), decision tree (runbook).
- Repeat jobs live in `docs/playbooks/`. Read the matching playbook before doing the job, and improve it after.
