# inkbridge: ink to reading

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as API
    participant D as SQLite
    participant W as Reader worker
    participant M as Reader model
    B->>B: stroke goes to the device journal
    B->>A: POST /documents/{id}/elements (device, batch)
    A->>D: merge rows, re-chunk, rebuild arrow links
    A-->>B: seq and any newer elements
    A-->>B: scene.delta to other devices over WebSocket
    B->>A: PUT /regions/{id}/image when idle (browser crop mode)
    W->>D: canvas listed and idle: chunks with no reading for this content hash
    W->>M: crop PNG and a hint about boxes and arrows
    M-->>W: text and LaTeX
    W->>D: save reading, update search index
    W-->>B: chunks.updated
```

- Chunker `v2` is the default. A canvas can be switched with `PATCH /documents/{id}` `{"chunker": "v1"}`.
- Manual merge and split create pinned chunks.
- Moved but unchanged ink keeps its content hash, so it is never read again.
- With `INKBRIDGE_CROP_SOURCE=server` the server renders crops itself and refuses browser uploads.
- A chunk too large to read at a useful scale is marked `read_status: too_large` and never sent.
- Accepted agent ink is its own chunk, read from its own text with no model call.
- Model failures back off. A rate limit, outage or timeout pauses the whole worker. A missing or rejected key stops it until restart.
