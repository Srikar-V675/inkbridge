# inkbridge: decisions

Index only. One file per decision in `docs/decisions/`. The date is the day the file entered git.
A new choice gets the next number there and a row here.

| No | Date | Choice |
|---|---|---|
| [0001](../decisions/0001-repo-structure.md) | 2026-10-16 | Repo structure |
| [0002](../decisions/0002-scene-storage-as-received.md) | 2026-10-21 | Scenes are stored as received (value-identical) |
| [0003](../decisions/0003-agent-output-limits.md) | 2026-10-21 | Limits on what agents receive |
| [0004](../decisions/0004-chunks-replace-manual-regions.md) | 2026-10-23 | Chunks replace manual regions as the default unit |
| [0005](../decisions/0005-content-hash.md) | 2026-10-23 | Three hashes, three jobs |
| [0006](../decisions/0006-gemini-limits.md) | 2026-10-23 | Gemini recognizer and its limits |
| [0007](../decisions/0007-ask-runner.md) | 2026-11-04 | Ask runner (INK-048) |
| [0008](../decisions/0008-autosave-conflict-merge.md) | 2026-10-26 | A save conflict merges instead of reloading |
| [0009](../decisions/0009-agent-ops-queue.md) | 2026-10-26 | Agent ops queue: what "only adds" means on the server |
| [0010](../decisions/0010-api-limits-and-migration-lock.md) | 2026-10-26 | Request body caps and the migration lock |
| [0011](../decisions/0011-chunk-identity.md) | 2026-10-26 | Chunk identity, orphaning and change detection |
| [0012](../decisions/0012-ws-push-and-drafts.md) | 2026-10-26 | WebSocket push and draft rendering |
| [0013](../decisions/0013-arrow-links.md) | 2026-10-26 | Arrow merge, links and connector attachment |
| [0014](../decisions/0014-deep-link-and-overlay.md) | 2026-10-26 | Chunk deep link and chunk overlay |
| [0015](../decisions/0015-chunk-crop-sync.md) |  | Crop sync for chunks (browser renders, server checks the scene version) |
| [0016](../decisions/0016-chunks-api.md) | 2026-10-26 | Chunks API, deep links and the overview |
| [0017](../decisions/0017-recognition-worker.md) |  | Recognition worker, opt-in canvases, cache and backoff |
| [0018](../decisions/0018-read-canvas-limits.md) | 2026-10-26 | read_canvas response limits |
| [0019](../decisions/0019-write-text-and-new-canvas.md) | 2026-10-26 | write_text returns at once; a new canvas shows its first drafts |
| [0020](../decisions/0020-check-sync.md) | 2026-10-26 | check_sync statuses, successors and the bounded wait |
| [0021](../decisions/0021-vault-export-skill.md) | 2026-10-26 | Vault export skill: agent writes the words, a helper keeps the note byte-safe |
| [0022](../decisions/0022-vault-loop-e2e-and-chunker-settings.md) | 2026-10-26 | Vault loop end to end, chunker settings, vault location |
| [0023](../decisions/0023-draw-diagram-wait.md) |  | draw_diagram waits by polling, expires on give-up, and refuses non-flowcharts |
| [0024](../decisions/0024-manual-chunk-override.md) |  | Manual chunk merge and split are pinned chunks |
| [0025](../decisions/0025-sketch-two-pass.md) |  | Two-pass sketch reading: heuristics, server-drawn markers, an MCP prompt |
| [0026](../decisions/0026-accept-reject-order.md) | 2026-11-01 | Accept, Reject and Accept all ordering |
| [0027](../decisions/0027-scene-save-cost-and-successor-fk.md) | 2026-11-02 | successor_of foreign key (and scene save cost) |
| [0028](../decisions/0028-orphan-chunk-retention.md) | 2026-11-02 | orphaned chunks are kept (no deletion, no pool bound) |
| [0029](../decisions/0029-containment-matching.md) | 2026-11-02 | containment matching for chunk ids (flag, off by default) |
| [0030](../decisions/0030-save-latency-verdict.md) | 2026-11-02 | Save latency verdict and timing logs (INK-067) |
| [0031](../decisions/0031-excalidraw-pen-feel-patch.md) | 2026-11-02 | Patch Excalidraw freedraw constants for pen feel |
| [0032](../decisions/0032-write-text-scale.md) | 2026-11-02 | write_text and draw_diagram scale to the handwriting (INK-066) |
| [0033](../decisions/0033-eval-harness.md) | 2026-11-02 | Eval harness and dataset format |
| [0034](../decisions/0034-eval-input-representation.md) | 2026-11-02 | Eval input representation (E1, INK-051) |
| [0035](../decisions/0035-questions-pull-path.md) | 2026-11-02 | Questions API and the pull path (INK-047) |
| [0036](../decisions/0036-delta-scene-saves.md) | 2026-11-04 | Delta scene saves (INK-075) |
| [0037](../decisions/0037-chunk-selection-tap-target.md) |  | Chunk selection by tapping the label chip |
| [0038](../decisions/0038-merge-ties-by-version-nonce.md) | 2026-11-04 | Conflict merge breaks version ties by versionNonce (INK-090) |
| [0039](../decisions/0039-chunk-scale-and-id-stability.md) | 2026-11-04 | chunk scale cap, local scale, id churn and anchor successors (INK-081) |
| [0040](../decisions/0040-save-idempotency-key.md) | 2026-11-04 | Idempotent scene saves (INK-083) |
| [0041](../decisions/0041-overlay-refresh.md) | 2026-11-04 | Chunk overlay refreshes on one coalesced signal |
| [0042](../decisions/0042-orphaned-chunk-refusal.md) | 2026-11-04 | Orphaned chunks are followed or refused, never read as current (INK-084) |
| [0044](../decisions/0044-accepted-agent-chunks.md) | 2026-11-04 | Accepted agent ink is its own chunk, read from its own text |
| [0045](../decisions/0045-agent-text-scale.md) | 2026-11-04 | Agent text scale: one ink_scale, no 64 clamp |
| [0046](../decisions/0046-ask-panel.md) | 2026-11-04 | Ask AI side panel (INK-049) |
| [0047](../decisions/0047-draft-placement-packing.md) | 2026-11-04 | Draft placement packing and chunker clearance (INK-077) |
| [0048](../decisions/0048-orphan-gc.md) | 2026-11-04 | Orphaned chunks are collected on scene save |
| [0049](../decisions/0049-op-ttl.md) | 2026-11-04 | Pending and delivered agent ops expire after 24 h |
| [0050](../decisions/0050-overview-bands.md) | 2026-11-04 | The overview is drawn in reading-order bands, labels sized to the output |
| [0051](../decisions/0051-sketch-relative-thresholds.md) | 2026-11-04 | sketch thresholds are relative to the ink |
| [0052](../decisions/0052-large-chunk-crop-budget.md) | 2026-11-04 | Crop and recognition budget for large chunks (INK-096) |
| [0053](../decisions/0053-real-scale-fixture.md) | 2026-11-04 | Real-scale canvas fixture, generated and synthetic (INK-095) |
| [0054](../decisions/0054-pan-to-draft.md) | 2026-11-04 | Bring a new agent draft into view (INK-076) |
| [0055](../decisions/0055-canvas-load.md) | 2026-11-04 | Canvas load: gzip, verbatim JSON, deferred startup (INK-080) |
| [0056](../decisions/0056-networkx-subgraph.md) | 2026-11-05 | networkx subgraph over chunks and arrow links (INK-060) |
| [0057](../decisions/0057-single-origin-serve.md) | 2026-11-06 | Serve the built web app from the API on one port (INK-100) |
| [0058](../decisions/0058-render-throttle-local-fonts-pen-mode.md) | 2026-11-06 | Render throttle, local fonts, pen mode |
| [0059](../decisions/0059-measurement-instrumentation.md) | 2026-11-06 | Measurement instrumentation: save phases, device log, echo probe (INK-102) |
| [0060](../decisions/0060-runner-vault-tools-and-errors.md) | 2026-11-06 | Ask runner: vault tool names, visible failures, Gemini 503 (INK-103) |
| [0061](../decisions/0061-ask-followup-focus-and-push.md) | 2026-11-06 | A follow-up inherits its thread's focus, and Ask updates by push |
| [0062](../decisions/0062-deep-links-and-skill-install.md) | 2026-11-06 | Deep links on the served origin, and the export skill installed for every session (INK-105) |
| [0063](../decisions/0063-skill-vault-alignment.md) | 2026-11-06 | The export skill follows the vault's own rules (INK-106) |
| [0064](../decisions/0064-design-tokens-and-ui-primitives.md) | 2026-11-06 | Design tokens and UI primitives |
| [0065](../decisions/0065-server-raster.md) | 2026-11-06 | Server-side raster for chunk crops and thumbnails (INK-120) |
| [0066](../decisions/0066-app-shell.md) | 2026-11-06 | App shell |
| [0067](../decisions/0067-ask-panel-port.md) | 2026-11-06 | Ask panel port |
| [0068](../decisions/0068-port-drafts-chunks-status.md) | 2026-11-06 | Port drafts, chunk overlay and save status to the app shell |
| [0069](../decisions/0069-canvases-home.md) | 2026-11-06 | Canvases home and instant switching |
| [0070](../decisions/0070-thumbnail-render.md) | 2026-11-06 | Canvas thumbnails that look right (INK-171) |
| [0071](../decisions/0071-navigation-routes-and-canvas-open.md) | 2026-11-06 | Navigation routes and a quicker canvas open |
| [0072](../decisions/0072-finger-pan-pen-draw.md) | 2026-11-06 | One finger pans, the pen draws (INK-173) |
| [0073](../decisions/0073-write-pan-lag.md) | 2026-11-06 | Writing and panning lag: bisect, offenders and fixes (INK-174) |
| [0074](../decisions/0074-tablet-density.md) | 2026-11-06 | Tablet density |
| [0075](../decisions/0075-properties-panel.md) | 2026-11-06 | Shapes flyout and properties card |
| [0076](../decisions/0076-pen-latency-fast-ink.md) | 2026-11-07 | Pen latency: every pen sample, fast ink, HTTPS on the LAN |
| [0077](../decisions/0077-scene-element-rows.md) | 2026-11-07 | Scene element rows: migration 0008 and live-only load (INK-110) |
| [0078](../decisions/0078-stroke-kinds.md) | 2026-11-07 | Stroke kinds classifier |
| [0079](../decisions/0079-retrieve-keyword.md) | 2026-11-07 | Retrieve across canvases, keyword first (INK-136) |
| [0080](../decisions/0080-per-element-merge.md) | 2026-11-07 | Saves merge element by element (INK-111, closes INK-090) |
| [0081](../decisions/0081-chunker-v2.md) | 2026-11-07 | Chunker v2, line-aware clusters and connectors as links |
| [0083](../decisions/0083-ui-scale.md) | 2026-11-07 | UI size for the shell |
| [0084](../decisions/0084-thumbnail-centre-chunk.md) | 2026-11-07 | Home thumbnails show the centre chunk (INK-179) |
| [0085](../decisions/0085-finger-draws-toggle.md) | 2026-11-07 | Finger draws toggle: pressed look and penMode reconcile (INK-180) |
| [0086](../decisions/0086-drafts-live-in-the-op.md) | 2026-11-07 | Drafts live in the op row, not in the scene (INK-114) |
| [0087](../decisions/0087-live-scene-delta.md) | 2026-11-07 | Live scene delta (INK-112) |
| [0088](../decisions/0088-device-journal.md) | 2026-11-07 | Device journal and quiet sync status (INK-113) |
| [0089](../decisions/0089-offers-gate-budget-mute.md) | 2026-11-07 | Offers: attention gate, budget and mute (INK-130) |
| [0090](../decisions/0090-drafts-client.md) | 2026-11-08 | Drafts client (INK-115) |
| [0091](../decisions/0091-detectors.md) | 2026-11-08 | Detectors that create offers without a model (INK-132) |
| [0092](../decisions/0092-read-canvas-groups.md) | 2026-11-08 | read_canvas shows link detail and groups of connected chunks |
| [0093](../decisions/0093-canvas-brief-what-changed.md) | 2026-11-08 | Canvas brief and what_changed (INK-135) |
| [0094](../decisions/0094-placement-search-and-text-size.md) | 2026-11-08 | Placement search and text sized from line height (INK-116) |
| [0095](../decisions/0095-agent-tasks.md) | 2026-11-08 | Agent tasks: one queue, modes, two paths (INK-133) |
| [0096](../decisions/0096-ask-panel-threads.md) | 2026-11-08 | Ask panel threads and answers on the canvas (INK-134) |
| [0097](../decisions/0097-offers-client.md) | 2026-11-08 | Offers in the canvas (INK-131) |
| [0098](../decisions/0098-unified-tool-card.md) | 2026-11-08 | One card per tool |
| [0099](../decisions/0099-streaming-answers.md) | 2026-11-08 | Stream the agent's answer into the Ask panel (INK-176) |
| [0100](../decisions/0100-diagram-objects.md) | 2026-11-08 | Diagram objects and revisions (INK-140) |
| [0102](../decisions/0102-markup-as-instruction.md) | 2026-11-08 | Mark-up as instruction (INK-141) |
| [0103](../decisions/0103-skill-learning-loop.md) | 2026-11-08 | The export skill learns from the user's edits (INK-142) |
| [0104](../decisions/0104-claude-reader.md) | 2026-11-10 | Claude Haiku reader on the subscription (INK-185) |
| [0105](../decisions/0105-to-note-offer-once-per-canvas.md) | 2026-11-10 | the "Turn this into a note" offer fires once per canvas |
| [0106](../decisions/0106-chunker-default-and-shape-proximity.md) | 2026-11-10 | Chunker default stays v1; v2 shapes join by arrow or overlap |
| [0107](../decisions/0107-offers-audit.md) | 2026-11-10 | Offers audit (INK-184) |
| [0108](../decisions/0108-explicit-canvas-in-agent-tools.md) | 2026-11-10 | Wrong-canvas errors name the canvas; agent tools echo it (INK-191) |
| [0109](../decisions/0109-serve-env-and-runner-config.md) | 2026-11-10 | Serve targets load `.env`; the runner's MCP config follows the served origin |
| [0110](../decisions/0110-chunker-v2-default-bigger-chunks.md) | 2026-11-10 | Chunker v2 stops shattering handwriting and becomes the default |
| [0111](../decisions/0111-reader-latency.md) | 2026-11-10 | Reader latency |
| [0112](../decisions/0112-offer-noise.md) | 2026-11-10 | Offer noise (INK-197) |
| [0113](../decisions/0113-ai-working-dot.md) | 2026-11-10 | The working dot shows when the agent is busy on a canvas |
| [0114](../decisions/0114-offer-on-finished-writing.md) | 2026-11-10 | Offers on finished writing only (INK-199) |
| [0115](../decisions/0115-accept-on-the-draft.md) | 2026-11-10 | Accept and reject each draft where it sits |
| [0116](../decisions/0116-draft-answers-in-place.md) | 2026-11-10 | Drafts answer in place (INK-201) |
| [0117](../decisions/0117-offers-from-latest-ink.md) | 2026-11-11 | Offers from the latest ink (INK-202) |
| [0118](../decisions/0118-arrows-by-smoothness.md) | 2026-11-11 | Long smooth strokes are arrows; everything else clusters by stroke size |
| [0119](../decisions/0119-latest-ink-newest-cluster.md) | 2026-11-11 | Latest ink reads only the newest cluster (INK-204) |
| [0120](../decisions/0120-open-offer-expiry.md) | 2026-11-11 | Open offers expire after 60 s and newer ink replaces them |
| [0121](../decisions/0121-offers-off-by-default.md) | 2026-11-13 | Proactive offers are off by default |
| [0122](../decisions/0122-agent-knows-it-is-in-a-canvas.md) | 2026-11-13 | The agent knows it is inside a canvas |
| [0123](../decisions/0123-reader-gets-diagram-structure.md) | 2026-11-13 | The reader gets the boxes and arrows the server found |
| [0124](../decisions/0124-split-oversized-chunks.md) | 2026-11-13 | Chunks over the reading limit are cut at their widest gaps |
| [0125](../decisions/0125-export-skill-vault-style.md) | 2026-11-13 | The export skill writes like the user's vault |
| [0126](../decisions/0126-runner-web-search.md) | 2026-11-14 | The Ask runner may search the web, and teaches beyond the page |
| [0127](../decisions/0127-chunk-colour-and-time.md) | 2026-11-14 | A next line in another pen, written later, is not the same chunk |
| [0128](../decisions/0128-export-written-note.md) | 2026-11-14 | An export is a written note on top of the source ink |
| [0129](../decisions/0129-xnotes-folder-mirror.md) | 2026-12-11 | A folder of xnotes files is mirrored read-only into canvases (proposed) |
| [0130](../decisions/0130-saving-status-timing.md) | 2026-12-11 | "Saving" shows only for a save slower than 1 s, and stays at least 800 ms (revises the quiet bar of 0068) |
| [0131](../decisions/0131-offer-timers-keep-db-and-stop.md) | 2026-12-11 | An offer timer keeps the database it was armed for, and stops at app shutdown |
