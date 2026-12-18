# Jobs as offline snapshots
Status: first pack PR — repo created 2026-12-18 on Tony's GO; unpublished (no release /
Pages / live HTTP yet, so no AFTER score is claimed).

## WHY
Jobs/careers reference data (remote-first employers, job boards, and the sources that
follow in later PRs) is lookup-shaped, tiny, and needed inside other programs and
agents — the ideal offline/WASM shape proven by nhtsa-edge-api.

## WHAT
This PR: 1 source, 2 flat tables, 321 rows, 49,712 B canonical TSV vs 67,391 B
upstream. Compressed columns (.ccol) are the program's standard format, but for this
tiny source the .ccol build is deliberately the release step (Q4 re-measurement
first) — this PR ships the proven canonical TSV + manifests. Upstream stays the
source of truth; snapshots are rebuildable. Per-table WHY/WHAT/HOW:
`docs/awesome-remote-job.md` (human) + `catalog.json` (machine, rulite-mcp shape).

## HOW
See README quickstart. Build = one ingest script per source; proof = `python3 scripts/verify-proof.py`.

## MCP
Namespace `jobs.awesome-remote-job.*`, search/execute meta-tools over `catalog.json`.
Registration status: manifest-only until the rulite-mcp external-snapshot loader lands
in AIKitLLC/rul-sqlite (Q3) — stated honestly everywhere.

## Limits and blockers
- Q3 rulite-mcp loader (rul-sqlite side) blocks MCP Registry submission for every pack.
- Q4 tiny-source snapshot/WASM cost unmeasured — gates the .ccol release step for this pack.
- Org Actions setting (dev-reference-offline-api #16) blocks the update workflow's
  self-created PRs org-wide; monthly update runs push a data branch that can be PR'd
  manually until the owner enables it.
- Remaining awesome-remote-job sections (198 entries: Articles & Posts, Tools,
  Interviewing, Housing, …) are later PRs, one section group per PR scope — see the
  backlog list in the README.
