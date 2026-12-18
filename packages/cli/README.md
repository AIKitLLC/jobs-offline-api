# CLI

The pack CLI is the Rust binary from `crates/jobs-rulite` (nhtsa pattern — there is no separate TS CLI package in nhtsa). Distribution: GitHub Release binary (`jobs-rulite-linux-x86_64`, nhtsa's was 1,219,152 B), GHCR image (`ghcr.io/aikitllc/jobs-rulite`, Dockerfile at crate root), Homebrew tap formula (AIKitLLC/homebrew-tap). This folder exists per plan SS3 `packages/cli/`; in a real pack repo it holds only packaging (Dockerfile/formula), not a second CLI implementation.
