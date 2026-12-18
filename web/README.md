# web/ — Pages demo source

In nhtsa the demo source lives INSIDE the crate (`rulite/wasm/demo/{index.html,app.js}`) and release.yml stages it to the site root. Template keeps both: this folder is the staging-friendly copy; if the pack prefers the nhtsa layout, keep demo files in `crates/jobs-rulite/wasm/demo/` and delete this folder — but not both (one source of truth).


This pack keeps the demo in `web/` only (the crate-demo duplicate was dropped — one source of truth). Demo data = `data/<source>/canonical.tsv` until the Q4 WASM measurement lands.

NOTE: GitHub Pages is NOT enabled for this repo yet — there is deliberately no pages.yml workflow in this pack. These files are the demo source, staged by a future pages workflow once the owner enables Pages.
