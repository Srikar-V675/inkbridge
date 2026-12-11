# inkbridge: data models

All server state is one SQLite file (WAL) plus folders beside it, under `INKBRIDGE_DATA_DIR` (default `data/` in the repo, gitignored).

```mermaid
erDiagram
    documents ||--o| scenes : "version head"
    documents ||--o{ scene_elements : "ink, one row each"
    documents ||--o{ regions : "chunks and manual regions"
    regions ||--o{ recognitions : "readings per content hash"
    documents ||--o{ links : "between regions"
    documents ||--o{ agent_ops : "drafts"
    documents ||--o{ diagrams : ""
    diagrams ||--o{ agent_ops : "versions"
    documents ||--o{ questions : ""
    questions ||--o{ questions : "follow up"
    documents ||--o{ agent_tasks : ""
    questions ||--o| agent_tasks : ""
    documents ||--o{ offers : ""
    offers ||--o| agent_tasks : ""
    documents ||--o| canvas_memory : "brief, last seen"
    documents ||--o{ watches : "exported chunks to watch"
    documents {
        string id
        string title
        string chunker
        int pinned
        string archived_at
    }
    scene_elements {
        string id
        int seq
        int version
        int nonce
        int is_deleted
        string json
    }
    regions {
        string id
        string element_ids_json
        string content_hash
        string stroke_hash
        int png_stale
        string successor_of
        int pinned
        string status
    }
    recognitions {
        string region_id
        string content_hash
        string source
        string text_hash
    }
    agent_ops {
        string id
        string type
        string status
        string elements_json
        string result_json
    }
```

| Store | Holds | Note |
|---|---|---|
| `documents`, `scenes` | canvases and their version head | `scenes.elements_json` is retired |
| `scene_elements` | one row per Excalidraw element | merge: higher version wins, tie goes to the lower nonce, nothing is deleted by omission |
| `regions`, `links` | chunks (`created_by='auto'`), arrows between them | ids stay stable across saves, `successor_of` after split or merge |
| `recognitions` | cache of readings | source precedence: user, agent, gemini. A Claude reader result is also stored as `gemini`, the `model` column tells them apart |
| `region_fts`, `answer_fts` | full text search over readings and answered questions | vault text is never indexed |
| `agent_ops`, `diagrams` | drafts and versioned diagrams | |
| `questions`, `agent_tasks`, `offers` | Ask and agent work queue | |
| `canvas_memory`, `watches` | canvas brief, change cursor, watched note chunks | |
| `crops/`, `thumbs/` | chunk PNGs, home thumbnails | rebuilt from ink |
| `xnotes-mirror.json` | file name to canvas id, size and mtime of each mirrored xnotes file | not rebuilt: losing it makes a new canvas for each file (decision 0129) |
| `logs/`, `tls/` | device log (flag), local certificate authority | `tls/` holds private keys |
| Browser IndexedDB | journal of unsent element versions | ink survives a reload or a dead network |
| Notes in the vault | marker blocks per chunk, ids and hashes in frontmatter | format: `docs/vault-note-format.md` |

## Three hashes
| Hash | Of | Drives |
|---|---|---|
| `stroke_hash` | exact ink | stale crops |
| `content_hash` | shape of the ink, ignores ids and position | reading cache, search, note provenance |
| `text_hash` | the normalised reading | `check_sync` early cutoff |

## Op states
```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> delivered: a browser got it
    pending --> placed: measured and placed
    delivered --> placed: measured and placed
    pending --> expired: 24 h
    delivered --> expired: 24 h
    pending --> failed
    delivered --> failed
    placed --> accepted
    placed --> rejected
    accepted --> placed: unaccept within 60 s
```

Browser only, not server state: the key `inkbridge-tool` in localStorage keeps the last drawing tool, ink colour, stroke width and opacity for each device (INK-189, `web/src/lib/toolMemory.ts`). Clearing the key resets them.
