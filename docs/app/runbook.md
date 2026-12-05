# inkbridge: runbook

```mermaid
flowchart TD
    S{What is wrong?}
    S -->|app does not load| H{GET /health answers?}
    H -->|no| H1[start make serve, read its terminal]
    H -->|yes| H2[web/dist missing: make serve builds it]
    S -->|chunks have no text| R{canvas id in INKBRIDGE_RECOGNIZE_DOCUMENTS?}
    R -->|no| R1[expected, reading is opt in]
    R -->|yes| R2{crop source}
    R2 -->|browser| R3[open the canvas and let it idle so crops upload]
    R2 -->|server| R4[read the worker warnings: key, rate limit, backoff]
    S -->|draft never appears| D[open that canvas in a browser, ops expire after 24 h]
    S -->|question stays pending| Q{INKBRIDGE_RUNNER set?}
    Q -->|no| Q1[expected: an MCP client must answer]
    Q -->|yes| Q2[read runner_error in the Ask panel, check the MCP config]
    S -->|tablet ink feels late| T[use make serve-https and trust the local certificate authority]
```

## Run
| Job | Do |
|---|---|
| First setup | `make install`, copy `.env.example` to `.env` if you need settings |
| Daily use | `make serve` |
| Tablet over HTTPS | `make serve-https`, trust `data/tls/inkbridge-ca.crt` on the tablet once. Run `scripts/lan-cert.sh` again after the computer's address changes |
| Register the MCP server | `claude mcp add --scope user inkbridge -- uv run --directory <repo>/server inkbridge-mcp` |
| Before pushing | `make lint test` |

## Try things safely
Point a second API at an empty folder and another port. Do not use `make serve` for this: it loads `.env`, which may turn on model calls.
```bash
cd server
INKBRIDGE_DATA_DIR=/tmp/ib-try INKBRIDGE_CROP_SOURCE=server \
  uv run uvicorn inkbridge.api:app --host 127.0.0.1 --port 8765
```
Run it from a shell with no `INKBRIDGE_*` or `GEMINI_API_KEY` set. `INKBRIDGE_DB`, if set, would override the folder.

## Keep and recover
- State is the data folder. To copy it, stop the server first, or use SQLite's backup command.
- Migrations run when the API starts. Some are one way (per element storage, drafts in ops), so back up before updating.
- Run one API process.
- Keep `data/` out of git. Test fixtures under `server/tests/data/` are added with `git add -f`.
- A private snapshot of a real canvas goes outside the repo (`scripts/snapshot_canvas.py`) and is never listed for recognition.

## Privacy
- The Gemini free tier may train on what it receives. List only test pages for it.
- The server has no login. `make serve` listens on all interfaces.
