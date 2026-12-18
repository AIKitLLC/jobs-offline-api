# awesome-remote-job — WHY / WHAT / HOW

## WHY (system)
The remote-work ecosystem's canonical directory — companies with remote DNA and the
boards that list remote jobs — exists only as a 67,391 B Markdown README. Every
consumer re-scrapes it with a slightly different parser. An exact, proven offline copy
ends that: canonical TSV is **49,712 B** (gzip-9 **15,383 B**, brotli-11 **12,912 B**)
vs **67,391 B** upstream, the proof gate regenerates it byte-identical and exact-equal
against a fresh parse of the pinned upstream, and the data is **CC0** — no attribution
or share-alike conditions on redistribution.

## The flow the tables serve
```
name ──► remote_companies.name (exact) ──► careers/jobs URL + description
name ──► remote_job_boards.name (exact) ──► board URL + description
keyword ──► scan name/description ──► candidate companies / boards
```

## Tables (upstream commit d7c1d773841358f72212c4c1a123adff6af56c78, fetched 2026-12-18)
| Table | Rows | WHY (role) |
|---|---:|---|
| `remote_companies` | 232 | Companies with "remote DNA" — the employer directory |
| `remote_job_boards` | 89 | Job boards (74) + aggregators (15) — the listing-source directory |

## Per-table WHY / WHAT / HOW
### `remote_companies`
- **WHY:** single entry point for "who hires remote" lookups.
- **WHAT:** source = upstream `README.md` (https://raw.githubusercontent.com/lukasz-madon/awesome-remote-job/master/README.md, sha256 `53cb059d…b26c`); rows = 232;
  columns: `section` (text: upstream section name), `ordinal` (text: 1-based position within the section), `name` (text: row key, unique), `url` (text: careers/jobs page for 113/232 rows; 230 distinct hosts), `description` (text: upstream one-liner, empty for 16 rows).
- **HOW:** exact-key lookup by name, or text scan over name+description · CLI: `jobs-rulite lookup-company GitLab` · MCP: `rulite.execute {"op": "lookup_company", "arguments": {"name": "GitLab"}}` (namespace `jobs.awesome-remote-job.*`)
- **Caveats:** upstream-curated; inclusion and URLs are upstream's editorial call, preserved verbatim.

### `remote_job_boards`
- **WHY:** single entry point for "where remote jobs are listed" lookups.
- **WHAT:** source = same upstream README; rows = 89 (74 *Job boards* + 15 *Job boards aggregators*);
  columns: same shape as `remote_companies`; `section` distinguishes boards from aggregators; 86 distinct hosts; description empty for 14 rows.
- **HOW:** exact-key lookup by name, or filter `section` for aggregators only · CLI: `jobs-rulite lookup-job-board "We Work Remotely"` · MCP: `rulite.execute {"op": "lookup_job_board", "arguments": {"name": "We Work Remotely"}}` (namespace `jobs.awesome-remote-job.*`)
- **Caveats:** board scope claims are upstream's descriptions, preserved verbatim, not independently verified.

## Worked example (all three surfaces agree)
Search `we work remotely` → operation `lookup_job_board` → CLI `jobs-rulite lookup-job-board "We Work Remotely"` → `https://weworkremotely.com` (section `Job boards`).

## Honest limits
- No rulite .ccol snapshot measured yet for this source (template Q4 — tiny-source WASM/open cost must be re-measured first).
- MCP is catalog/manifest-ready only until the rulite-mcp external-snapshot loader lands (template Q3).
- 16 of the upstream README's 519 numbered entries sit in sections whose entry grammar deviates (missing `-` separator, stray space in a URL) — the deterministic parser handles all of them in the two built tables (0 unparsed); the same handling is recorded for the backlog sections in the README.
