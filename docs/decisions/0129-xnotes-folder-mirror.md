# 0129 A folder of xnotes files is mirrored read-only into canvases

Status: proposed (INK-182). The owner was asleep when this was built; every choice marked ASSUMED is one he should confirm or change.

## Problem
The owner writes on a tablet with xnotes, which has no public plugin API and no spec yet. Its autosave writes `.xnote` and `.xcanvas` zip files that Syncthing can copy to the laptop. Inkbridge needs that ink on a canvas so the reader and the agent can read it, without a fork and without any write to the xnotes files.

## Decision
- A background thread in the API reads one configured folder every 5 seconds. It takes only top-level `.xnote` and `.xcanvas` regular files.
- Each file becomes one canvas. The canvas is created through `outline.create_document` and filled through `db.merge_elements`, the same paths the browser and the MCP tools use. Chunks, crops and recognition then follow as for any canvas.
- The reader is `server/src/inkbridge/xnotes/reader.py`. It was written from the format facts in the codec (zip, `manifest.json`, strokes with samples, config and cuts). No code was copied from the xnotes source, so its MIT notice does not apply. Output is Excalidraw `freedraw` elements with stable ids (`xn-` plus a hash of the stroke, not its page offset), and the xnotes fields sit in `customData.xnotes`.
- A re-import tombstones only `xn-` strokes that left the file. Ink the user or an agent added on the canvas is never removed. A web edit with a higher version still wins over the file.
- The mirror is off unless `INKBRIDGE_XNOTES_DIR` is set.
- The state (file name to canvas id, size and mtime) is `xnotes-mirror.json` in the data directory, written with a temp file and `os.replace`.

## Why
- Option B from the research note: the pen stays native, nothing in the folder changes, and the agent gets the ink a few seconds after it is saved.
- Merge already never deletes by omission, so a tombstone pass is the one way to make an erased stroke disappear. Scoping it to `xn-` ids keeps it away from user ink.
- A JSON state file needs no migration and is removed by deleting one file.

## ASSUMED (the owner should confirm)
- The switch is the folder variable alone: unset means off. There is no second flag.
- Polling every 5 seconds, not a filesystem watcher. A file is read only when its mtime is at least 2 seconds old (the sync window), and again only when size or mtime changes.
- A renamed file on the tablet becomes a new canvas. The old canvas stays.
- A canvas deleted in the app is left deleted: the file is marked `gone` and not recreated until the file changes.
- A canvas made from a file is editable in the web app. An edit there is not written back, and a re-import keeps it only where the web edit has a higher version.
- Open browser tabs see the mirrored ink on reload only. No websocket push is sent from the poller.
- A file that fails to read is logged once and not re-parsed until it changes.

## Limits
- Nothing here was checked against a real tablet file. The reader is tested on synthetic files built from the codec's field names; real files may hold fields the codec reads forgivingly and this reader does not.
- Excalidraw `freedraw` extra fields were not checked in the web canvas. The server's own renderer draws the result correctly (thumbnail checked).
- Cuts drop samples past the edge and do not trim the segment to it. Smoothing and pressure curves from xnotes are not applied, so the ink will not look like xnotes ink.
- Sync latency (autosave 1.2 s plus Syncthing) is not measured.
- Not done: write-back, a watcher, and a recursive walk. Each needs its own decision.
