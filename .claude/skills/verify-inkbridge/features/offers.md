# Offers

**What:** chips that offer help beside fresh ink.
**Reach:** `INKBRIDGE_OFFERS=1`.
**State:** off state verified. Offers on: unverified: may call a model; not run.

## Drive
```bash
curl -s $A/health; echo
curl -s $A/documents/$D/offers; echo
```

## Expect
- `"offers":false` in health and an empty offer list.

## Gotchas
- The `link` task mode names a `link_chunks` tool that does not exist yet.
- Scan and flush timers are cancelled at app shutdown, and each keeps the database it was armed for (decision 0131, INK-228).
