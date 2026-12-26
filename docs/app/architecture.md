# inkbridge: architecture

![The canvas and every agent reach the data only through the API. A background thread sends crops to the reader model. The dashed line is off by default.](architecture.png)

The picture is drawn from `architecture.draw`: change that file, never the picture.

## Components
```mermaid
flowchart TD
    subgraph browser [Browser, web/]
        UI[Canvas shell, Ask panel, home]
        SYNC[Device journal, sender, crop upload]
        DR[Draft store and chunk overlay]
    end
    subgraph server [One API process, server/]
        API[FastAPI routes and WebSocket]
        CV[canvas: chunker, hashes, graph, raster]
        AG[agent: placement, diagrams, ask runner, offers]
        RW[Recognition worker thread]
        XN[xnotes mirror thread, off by default]
        DB[(SQLite and crop PNGs)]
    end
    subgraph agents [Agent side]
        MCP[inkbridge-mcp, stdio]
        SK[inkbridge-export skill and inknote.py]
    end
    UI --> SYNC -->|HTTP| API
    API <-->|WebSocket| DR
    API --> CV --> DB
    API --> AG --> DB
    RW --> DB
    XN -->|create and merge canvases| DB
    XN -.->|read only| XF[(xnotes folder)]
    MCP -->|HTTP only| API
    SK -->|HTTP only| API
    SK --> V[(User's vault)]
    RW -.-> MODEL[Reader model]
    AG -.-> CLI[Headless agent CLI]
```

## Parts
| Part | Does | Where |
|---|---|---|
| Web shell | tools, top bar, touch and pen routing, home | `web/src/app/`, `home/`, `ui/` |
| Sync | scene load, IndexedDB journal, upload, live delta, crops | `web/src/sync/` |
| Drafts, chunks, Ask, offers | overlays on the canvas | `web/src/drafts/`, `chunks/`, `ask/`, `offers/` |
| Fast ink | every pen sample, stroke drawn at once | `web/src/ink/`, `web/patches/` |
| API | the single owner of scenes, readings and the agent queue | `server/src/inkbridge/api/` |
| Canvas logic | pure scene functions | `server/src/inkbridge/canvas/` |
| Agent logic | placement, Mermaid checks, runner, detectors | `server/src/inkbridge/agent/` |
| Storage | one module per table group, numbered SQL migrations | `server/src/inkbridge/db/` |
| Reader | background transcription of chunks | `server/src/inkbridge/recognizer/` |
| xnotes mirror | read-only folder to canvases, off unless `INKBRIDGE_XNOTES_DIR` | `server/src/inkbridge/xnotes/` |
| MCP server | thin HTTP client exposing tools | `server/src/inkbridge/mcp/` |
| Export skill | writes and re-syncs notes | `skills/inkbridge-export/` |
| Eval harness | offline experiments on synthetic fixtures | `eval/` |

## Rules that must hold
| Rule | Enforced by |
|---|---|
| The MCP server never imports the database layer | a boundary test |
| Agents only add. User ink is never edited or deleted by an agent path. Accepting a diagram revision removes only the previous revision's untouched shapes | the op queue in `server/` |
| A draft lives in its op row, not in the scene, until Accept | element save route refuses draft elements |
| The backend never writes the vault and stores no note text | export is a skill |
| Mermaid is converted only in the browser, so a diagram draft needs an open canvas | bounded wait, then the op expires |
| Recognition never blocks drawing | separate thread, idle delay |
| MCP stdout carries protocol frames only | logs go to stderr |
| Content hashes use allow-lists of element fields | `canvas/hashes.py` |
| One API process | a second one would start a second reader |
| The xnotes folder is read only and never extracted | the mirror opens files for reading; a test snapshots names, sizes, mtimes and hashes before and after |
