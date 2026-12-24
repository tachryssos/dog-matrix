# Dog Matrix

Breeds run along the top and left edges; each square inside shows a photo of the mix. `web/` is the Next.js site ; `render.yaml` runs it on Render as a Node web service.

- Run locally: `cd web && npm install && npm run dev`
- Photo pipeline: `breeds.py` → `breed_photos.py` → `thumbs.py`; `harvest_commons.py` → `pairs.py` → `mix_photos.py`; then `build_assets.py` writes `web/public` and `web/data`.
- Hand-reviewed choices live in `build_assets.py` (crops, chosen mixes) and `data/*_overrides.json`.
- `.env` holds the Openverse key and is never committed.
