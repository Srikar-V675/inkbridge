# Tablet input, HTTPS, device log

**What:** pen only drawing with finger pan and pinch, full pen samples over HTTPS, optional timing log.
**Reach:** `make serve-https`; `INKBRIDGE_DEVICE_LOG=1` with `?devicelog=1`.
**State:** unverified: needs a real tablet; `serve-https` writes certificates into the data folder and was not run. Device log routes answer 404 with the flag off (verified); on: unverified: not run.

## Drive
```bash
curl -s -o /dev/null -w '%{http_code}\n' -X POST $A/debug/echo -H 'content-type: application/json' -d '{}'
```

## Expect
- `404` without the flag.
