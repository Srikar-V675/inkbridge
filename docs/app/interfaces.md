# inkbridge: interfaces

## Who calls what
```mermaid
flowchart LR
    B[Browser app] -->|HTTP and WS /ws| API[API, port 8000]
    AC[MCP client] -->|stdio| MCP[inkbridge-mcp] -->|HTTP| API
    SK[inknote.py] -->|HTTP| API
    RUN[Ask runner] -->|starts| AG[headless agent] -->|stdio| MCP
    SMOKE[inkbridge-mcp-smoke] -->|stdio| MCP
    MK[make targets] -->|start| API
```

## HTTP
The live list is `/openapi.json` (or `/docs`) on a running server.

| Area | Routes |
|---|---|
| Canvases | `/documents`, `/documents/{id}`, `.../duplicate`, `.../open`, `.../thumbnail` |
| Ink | `.../scene`, `.../elements` |
| Chunks and regions | `.../chunks`, `.../chunks/merge`, `.../chunks/split`, `.../overview`, `.../regions`, `/regions/{id}` with `/png`, `/image`, `/ink`, `/sketch`, `/sketch.png` |
| Graph and search | `.../graph/subgraph`, `path`, `components`, `/search`, `/retrieve` |
| Drafts | `.../ops`, `/ops`, `/ops/{id}` with `/accept`, `/reject`, `/unaccept`, `.../drafts` |
| Ask and tasks | `.../questions`, `/questions/{id}` with `/answer`, `/cancel`, `.../tasks`, `/tasks/{id}/claim`, `/complete` |
| Offers | `.../offers`, `/offers/{id}/tap`, `/dismiss`, `.../focus`, `.../watch` |
| Memory and sync | `.../brief`, `.../changes`, `.../check_sync` |
| Diagrams | `.../diagrams/{id}/markup`, `markup.png` |
| Health | `/health` (also reports crop source, chunker, offers) |
| Debug, only with `INKBRIDGE_DEVICE_LOG=1` | `/debug/device-log`, `/debug/echo` |

## WebSocket `/ws?document=<id>&device=<id>`
| Direction | Frames |
|---|---|
| server to browser | `op.pending`, `op.placed`, `op.updated`, `op.error`, `scene.delta`, `chunks.updated`, `question.update`, `question.delta`, `offer.created`, `offer.updated`, `agent.activity` |
| browser to server | `attention`, `op.measured`, `op.failed` |

## MCP
20 tools and one prompt (`sketch_to_diagram`). Arguments and limits: [`docs/mcp-tools.md`](../mcp-tools.md).

| Group | Tools |
|---|---|
| Read | `read_canvas`, `get_region`, `list_regions`, `search`, `retrieve`, `get_subgraph`, `canvas_components` |
| Change tracking | `what_changed`, `set_canvas_brief`, `check_sync` |
| Draw | `create_canvas`, `write_text`, `draw_diagram`, `edit_diagram`, `get_markup` |
| Questions and tasks | `list_questions`, `answer_question`, `list_tasks`, `claim_task`, `complete_task` |

## Commands
| Command | Does |
|---|---|
| `make install` | install server and web dependencies |
| `make dev-server`, `make dev-web` | reload servers, API on 8000 and Vite on 5173, both open to the local network |
| `make serve` | build the web app and serve it with the API on 8000 |
| `make serve-https` | the same over HTTPS on 4173 with a local certificate authority |
| `make install-skill` | link the export skill into the agent's skills folder |
| `make test`, `make lint` | pytest and web tests, ruff, oxlint and `tsc -b` |
| `uv run inkbridge-mcp` (in `server/`) | the MCP server |
| `uv run inkbridge-mcp-smoke` (in `server/`) | check the MCP server against a running API |
| `inknote.py canvas, crops, new, validate, sync, plan, apply, learn, rules` | export helper |

## Variables
`.env` is read by `make serve` and `make serve-https` only. Template: `.env.example`.

| Variable | Default | Does |
|---|---|---|
| `INKBRIDGE_DATA_DIR`, `INKBRIDGE_DB` | `data/` | where state lives |
| `INKBRIDGE_API_URL` | `http://127.0.0.1:8000` | API used by the MCP client and the dev proxy |
| `INKBRIDGE_DOCUMENT` | `default` | canvas the MCP server uses when none is given |
| `INKBRIDGE_PUBLIC_URL` | `http://localhost:8000` | base of deep links |
| `INKBRIDGE_WEB_DIST` | `web/dist` | built app to serve |
| `INKBRIDGE_CHUNKER` | `v2` | `v1` or `v2`, a canvas setting wins |
| `INKBRIDGE_CHUNK_CONTAINMENT` | off | keep a chunk id when this share of it survives |
| `INKBRIDGE_CROP_SOURCE` | `browser` | `browser` or `server` renders crops |
| `INKBRIDGE_RECOGNIZE_DOCUMENTS` | empty, worker off | canvases that may be sent to the reader |
| `INKBRIDGE_RECOGNIZER` | `gemini` | `gemini` or `claude` |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | none | Gemini reader |
| `INKBRIDGE_RECOGNIZE_IDLE_S` | 5, or 1.5 with `claude` | idle time before reading |
| `INKBRIDGE_RUNNER` | unset | `claude` starts agents for questions |
| `INKBRIDGE_CLAUDE_BIN`, `INKBRIDGE_RUNNER_MCP_CONFIG`, `INKBRIDGE_RUNNER_MCP_NAME`, `INKBRIDGE_RUNNER_VAULT_TOOLS`, `INKBRIDGE_RUNNER_TIMEOUT_S`, `INKBRIDGE_RUNNER_WEB` | see `.env.example` | runner setup |
| `INKBRIDGE_AGENT_DAILY_TASKS` | 30 | runner tasks per day, your questions exempt |
| `INKBRIDGE_OFFERS` | off | proactive offers |
| `INKBRIDGE_QUIET_S`, `INKBRIDGE_OFFER_OPEN_TTL_S` | 3, 60 | offer timing |
| `INKBRIDGE_DEVICE_LOG` | off | measurement routes and log |
| `INKBRIDGE_VAULT` | unset | folder the export skill writes into |
| `INKBRIDGE_XNOTES_DIR` | unset, off | folder of `.xnote` and `.xcanvas` files mirrored read-only into canvases every 5 s (decision 0129) |
