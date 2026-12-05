# Chunks

**What:** ink grouped into ideas; long arrows become links.
**Reach:** Chunks button on a canvas; `GET /documents/{id}/chunks`.
**State:** verified with synthetic ink and server crops. Browser crop upload (`INKBRIDGE_CROP_SOURCE=browser`): unverified: not run.

## Drive
```bash
curl -s $A/documents/$D/chunks | head -c 600; echo
IDS=$(curl -s $A/documents/$D/chunks | $PY -c 'import json,sys;print(" ".join(c["id"] for c in json.load(sys.stdin)["chunks"]))'); set -- $IDS
curl -s -o $IB/overview.png -w '%{http_code} %{content_type}\n' $A/documents/$D/overview
curl -s -o $IB/crop.png -w '%{http_code} %{content_type}\n' $A/regions/$1/png
curl -s "$A/documents/$D/graph/components"; echo
curl -s "$A/documents/$D/graph/subgraph?chunk_id=$1&mermaid=true" | head -c 300; echo
curl -s -X POST $A/documents/$D/chunks/merge -H 'content-type: application/json' -d "{\"chunk_ids\":[\"$1\",\"$2\"]}" > $IB/merge.json; head -c 200 $IB/merge.json; echo
M=$($PY -c "import json;print(json.load(open('$IB/merge.json'))['chunk']['id'])")
curl -s -X POST $A/documents/$D/chunks/split -H 'content-type: application/json' -d "{\"chunk_id\":\"$M\",\"element_ids\":[\"b0\",\"b1\",\"b2\",\"b3\",\"b4\"]}" | head -c 200; echo
```

## Expect
- Two chunks for the seed, one component of size 2.
- Both images `200 image/png`.
- Merge gives one chunk of 10 strokes; split gives two.

## Gotchas
- Merged and split chunks are pinned: new ink beside them starts its own chunk.
- Chunk ids change on merge and split; re-read them.
