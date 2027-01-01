# inkbridge: overview

Inkbridge is a handwritten canvas (Excalidraw) that agents can read and answer beside. The server groups ink into chunks (one idea each). MCP agents read the canvas, draw back as drafts the user accepts or rejects, answer questions, and help write notes that trace back to the ink.

## Context
```mermaid
flowchart LR
    U[User: pen on a tablet or a mouse] --> B[Browser app]
    B <--> S[Inkbridge server on the user's computer]
    A[Agent: any MCP client] --> M[inkbridge-mcp] --> S
    A -->|export skill writes notes| V[(User's markdown vault)]
    S -.opt in per canvas.-> R[Reader model: Gemini or Claude]
    S -.optional.-> C[Ask runner: headless Claude Code]
```

## What a user gets
| Thing | In short |
|---|---|
| Canvas | pen, highlighter, eraser, shapes, text, autosave, several canvases |
| Chunks | ink grouped by the server, arrows become links, merge and split by hand |
| Drafts | agent text and flowcharts that wait for Accept or Reject |
| Ask | questions on the page, answered by an agent in a side panel |
| Export | a note with one marked block per chunk, re-export rewrites only what changed |

## State
- Feature freeze since 13 Nov 2026. Later fixes are listed in `docs/CHANGELOG.md`.
- Proactive offers are built but off by default (`INKBRIDGE_OFFERS`).
- Machine reading is off until a canvas is listed in `INKBRIDGE_RECOGNIZE_DOCUMENTS`.
- The server has no login. Anyone who can reach its port can read and change canvases, so run it only on a network you trust.

## Start
```bash
make install   # server (uv) and web (npm) dependencies
make serve     # build the web app, serve API and app on port 8000
```
Open `http://localhost:8000/` for the canvases home, or `/?canvas=<id>` for one canvas. Setup detail: [runbook.md](runbook.md) and the repo `README.md`.
