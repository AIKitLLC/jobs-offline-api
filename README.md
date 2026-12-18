# Jobs — offline data at the edge

**321 entries across 1 source · canonical TSV 49,712 B (awesome-remote-job) ·
gzip-9 canonical: 15,383 B · brotli-11 canonical: 12,912 B ·
proof: canonical regen byte-identical, 0 diff · exact-equal vs upstream parse 321/321 rows (0 unparsed, 0 duplicates) ·
rulite compressed snapshot: not measured yet — the canonical TSV is the proven artifact in this PR (see Honest limits)**

## WHY
Remote-job discovery data — which companies hire remote-first, and which boards list
remote jobs — lives as prose in a GitHub README that every job tool, agent and job
seeker would otherwise have to scrape and re-parse. This pack turns the CC0-licensed
awesome-remote-job list into an offline, in-browser (WASM) data API: fetch the snapshot
once as a static asset, then every lookup runs locally — no API call, no per-query
latency, no data leaving the device. The pattern is proven by AIKitLLC/nhtsa-edge-api
(rulite snapshot 31,630,023 live bytes vs 143,330,807 B of JSON assets; regen 5,345/5,345
files byte-identical).

## WHAT
One snapshot per source; each source is an isolated module: own snapshot dir, own version tag
`<source>@<version>`, own MCP namespace `jobs.<source>.*`, own file in `LICENSES/`.
The upstream bulk download stays the source of truth; snapshots are rebuildable artifacts.

| Source | Upstream version | Entries | Upstream bytes | Canonical TSV bytes | gzip-9 canonical | Cadence | License |
|---|---:|---:|---:|---:|---:|---|---|
| awesome-remote-job | commit d7c1d773841358f72212c4c1a123adff6af56c78 | 321 (232 companies + 89 job boards) | 67,391 | 49,712 | 15,383 | monthly | CC0-1.0 |

Tables in this source: `remote_companies` (232 rows, upstream section *Companies with
"remote DNA"*) and `remote_job_boards` (89 rows = *Job boards* 74 + *Job boards
aggregators* 15).

### Backlog — upstream sections recorded, not yet built
The upstream README carries 519 numbered entries in 19 sections; v1 builds the two
tables above (321 entries). The remaining 198 entries are catalogued here as backlog,
one future module slice per section group, same proof gate:
Articles & Posts 65 · Tools 51 · Interviewing 14 · Housing 14 · Others 9 ·
Newsletters 7 · Communities 6 · Relocation Incentives 6 · Books 5 · Law & Finance 5 ·
Podcasts 5 · Events 3 · Videos 3 · Conferences 2 · Q&A 2 · Humor 1.

## HOW
```sh
./scripts/fetch-source.sh awesome-remote-job   # official upstream only (see sources/*/source.yaml)
python3 scripts/verify-proof.py awesome-remote-job --upstream-dir build/downloads   # PROOF GATE vs upstream — must print 0 diff
python3 scripts/verify-proof.py                # PROOF GATE — canonical regen, must print 0 diff
./scripts/bench.sh                             # measured sizes (JSON out) that fill the header above
cargo run --release --manifest-path crates/jobs-rulite/Cargo.toml -- catalog --search "job board"
```
Channels: GitHub Release · npm `@aikitstudio/jobs-offline-api` · MCP (see `packages/mcp/server.json`).
GitHub Pages demo is **not** enabled for this pack yet (no Pages publishing until a
separate owner decision); the demo source lives in `web/`.

Per-source WHY/WHAT/HOW: `docs/awesome-remote-job.md` · Machine catalog: `catalog.json`.

## Honest limits
- The rulite (.ccol) snapshot build is not yet run for this source: at 49,712 B
  canonical, the NHTSA snapshot-open cost pattern (3.2 s / ~222 MB RSS, rul-sqlite #111)
  must be re-measured before assuming the compressed-store + web-subset approach pays off
  on tiny sources (template open question Q4). This PR therefore ships the *proven
  canonical TSV* + manifests; the .ccol build is the release step, gated on that
  measurement.
- MCP registration is manifest-only until the rulite-mcp external-snapshot loader lands
  in AIKitLLC/rul-sqlite (template open question Q3) — the catalog in this repo already
  uses the rulite-mcp catalog-entry shape, so registration needs no rework here.
- Auto-update self-serve PRs are blocked org-wide: the reusable update workflow is
  included (monthly cadence), but its final `gh pr create` step needs the AIKitLLC
  Actions setting "Allow GitHub Actions to create and approve pull requests", which is
  currently off (dev-reference-offline-api issue #16). Until the org owner enables it,
  update runs stop after pushing the data branch; the branch can be PR'd manually.
- Entries are upstream-curated and preserved verbatim (including 16 company rows and
  14 board rows with no description — empty means upstream declares nothing). A listed
  careers URL is not a guarantee of a current opening.
