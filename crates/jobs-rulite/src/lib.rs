//! jobs-rulite — the Jobs pack as native rulite snapshots.
//! WHY: remote-company and job-board lookups belong inside the program, not behind a
//! live scrape of a README — see docs/jobs.md. WHAT: 1 source in this PR, two tables:
//! remote_companies (232 rows) and remote_job_boards (89 rows), both from
//! awesome-remote-job commit d7c1d773841358f72212c4c1a123adff6af56c78. Per-source
//! `TABLES` below is the single source of truth shared by builder, queries and parity
//! tests (nhtsa lib.rs pattern: tspec!, ColKind::Text = dictionary + f64 codes;
//! empty text = absent upstream value).
//! HOW: build_snapshot(...) writes the compressed store (raw store never used);
//! Snapshot::open(dir) answers lookups.
//! Honest limits: the .ccol build has NOT been run for this tiny source yet — snapshot
//! open cost must be re-measured before the NHTSA web-subset pattern is assumed (Q4);
//! the proven artifact in this PR is the canonical TSV (see snapshots/*/manifest.json).
use rulite_store::{ColKind, Store};
pub struct TableSpec { pub id: u32, pub source: &'static str, pub name: &'static str, pub columns: &'static [(&'static str, ColKind)] }
pub const TABLES: &[TableSpec] = &[
    TableSpec { id: 1, source: "awesome-remote-job", name: "remote_companies", columns: &[
        ("section", ColKind::Text), ("ordinal", ColKind::Text), ("name", ColKind::Text),
        ("url", ColKind::Text), ("description", ColKind::Text)] },
    TableSpec { id: 2, source: "awesome-remote-job", name: "remote_job_boards", columns: &[
        ("section", ColKind::Text), ("ordinal", ColKind::Text), ("name", ColKind::Text),
        ("url", ColKind::Text), ("description", ColKind::Text)] },
];
pub fn live_size(_snapshot_dir: &std::path::Path) -> std::io::Result<u64> { todo!("sum MANIFEST-referenced files only") }
