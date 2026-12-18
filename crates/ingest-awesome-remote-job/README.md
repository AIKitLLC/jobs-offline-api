# ingest-awesome-remote-job

Per-source ingest module (plan SS3 `crates/ingest-<source>`). In nhtsa this role is NOT a crate: it is a script in `scripts/` producing `data/<source>/canonical.tsv` + the snapshot manifest. KEEP THAT FORM by default (language consistency); this folder exists only if a source genuinely needs Rust ingest. Default: the real code is `scripts/ingest-awesome-remote-job.py` (deterministic README parser, verified by the 2026-12-18 probe) and this folder documents the deviation.
