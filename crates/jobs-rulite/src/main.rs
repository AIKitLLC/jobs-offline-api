//! jobs-rulite CLI — build and query pack snapshots (nhtsa-rulite contract, PR #69):
//!   jobs-rulite build --source <awesome-remote-job> --assets <dir> --out <dir>
//!   jobs-rulite lookup-company <name> [--snapshot <dir>]
//!   jobs-rulite lookup-job-board <name> [--snapshot <dir>]
//!   jobs-rulite catalog [--search <query>]   (no snapshot needed; reads catalog.json)
//! Every command prints ONE JSON object; errors are {"error": msg} + exit 1; usage exit 2.
//! Snapshot dir defaults to $JOBS_RULITE_SNAPSHOT or ./snapshot.
//! STATUS: skeleton — operations are wired when the .ccol snapshot build lands (Q4 gate);
//! until then scripts/verify-proof.py + the web demo answer from the canonical TSV.
fn main() { eprintln!("skeleton — see header: catalog/build wiring lands with the .ccol snapshot build (Q4)"); std::process::exit(2); }
