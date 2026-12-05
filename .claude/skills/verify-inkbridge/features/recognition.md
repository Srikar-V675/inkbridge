# Recognition

**What:** a background thread reads chunk crops with Gemini or Claude.
**Reach:** list a canvas in `INKBRIDGE_RECOGNIZE_DOCUMENTS` before the server starts.
**State:** unverified: needs a real model call; not run. Server tests cover the worker.

## Drive
```bash
```

## Expect
- `chunks.updated` over the WebSocket, then `text` and `source` on the chunk.

## Gotchas
- Gemini's free tier may train on what it receives: synthetic pages only.
- Without a key or CLI the server starts without the worker and logs why.
