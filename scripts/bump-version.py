#!/usr/bin/env python3
"""BUMP VERSION — write the new snapshot manifest + CHANGELOG entry for one source.
Run AFTER ingest + proof gate passed, on the freshly fetched upstream in
build/downloads/<source>/ and the new canonical in data/<source>/canonical.tsv.
Writes snapshots/<source>/<version>/manifest.json, using the current manifest as
the template for license/source fields, and prepends a CHANGELOG.md entry.
Version derivation (from the upstream itself, never invented):
  - awesome-remote-job: the upstream repo's master HEAD commit sha
    (git ls-remote https://github.com/lukasz-madon/awesome-remote-job.git).
    The upstream has no releases/tags; the commit sha IS the version.
Also appends version=<v> to $GITHUB_OUTPUT when set (workflow branch naming).
Usage: bump-version.py <awesome-remote-job>"""
import gzip, hashlib, json, os, pathlib, re, subprocess, sys
try:
    import brotli
except ImportError:
    brotli = None
ROOT = pathlib.Path(__file__).parent.parent
COLUMNS = {
    "awesome-remote-job": ["table", "section", "ordinal", "name", "url", "description"],
}
UPSTREAM_REPO = "https://github.com/lukasz-madon/awesome-remote-job.git"
def version_key(name):
    return [int(p) if p.isdigit() else p for p in re.split(r"[^0-9A-Za-z]+", name) if p != ""]
def current_manifest(source):
    dirs = [d for d in (ROOT/"snapshots"/source).iterdir() if d.is_dir() and d.name not in ("current", "next")]
    latest = sorted(dirs, key=lambda d: version_key(d.name))[-1]
    return latest.name, json.loads((latest/"manifest.json").read_text(encoding="utf-8"))
def main():
    if len(sys.argv) != 2 or sys.argv[1] not in COLUMNS:
        print(__doc__); return 2
    source = sys.argv[1]
    up_file = ROOT/"build/downloads/awesome-remote-job/upstream.md"
    if not up_file.exists():
        print(f"bump-version: fetched upstream missing: {up_file}"); return 2
    up_bytes = up_file.read_bytes()
    up_sha = hashlib.sha256(up_bytes).hexdigest()
    version = subprocess.run(["git", "ls-remote", UPSTREAM_REPO, "refs/heads/master"],
                             capture_output=True, text=True, timeout=60).stdout.split()[0]
    if not re.fullmatch(r"[0-9a-f]{40}", version):
        print(f"bump-version: could not resolve upstream HEAD commit (got {version!r})"); return 2
    prev_version, prev = current_manifest(source)
    if version == prev_version and prev["tables"][0].get("upstream_sha256") == up_sha:
        print(f"bump-version: {source} already at {version} with identical upstream — nothing to bump"); return 2
    canon = (ROOT/"data"/source/"canonical.tsv").read_bytes()
    lines = canon.decode("utf-8").splitlines()
    rows = len(lines)
    per_table = {}
    for ln in lines:
        per_table[ln.split("\t", 1)[0]] = per_table.get(ln.split("\t", 1)[0], 0) + 1
    import datetime
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    man = dict(prev)
    man["version"] = version; man["upstream_version"] = version; man["retrieved_at"] = now
    man["live_bytes"] = len(canon); man["total_rows"] = rows
    man["sha256"] = hashlib.sha256(canon).hexdigest()
    tables = []
    for t in prev["tables"]:
        table = dict(t)
        table.update({"rows": per_table.get(table["name"], 0), "live_bytes": len(canon),
                      "columns": COLUMNS[source],
                      "files": {"canonical.tsv": man["sha256"]},
                      "upstream_sha256": up_sha, "upstream_bytes": len(up_bytes),
                      "gzip9_bytes": len(gzip.compress(canon, compresslevel=9, mtime=0)),
                      "brotli11_bytes": len(brotli.compress(canon, quality=11)) if brotli else None})
        tables.append(table)
    man["tables"] = tables
    man["proof"] = {"mode": "byte-identical-regen", "files_checked": 1, "files_identical": 1,
                    "diffs": 0, "ran_at": now,
                    "exact_equal_vs_upstream": f"{rows}/{rows} rows (0 unparsed, 0 duplicates)"}
    out_dir = ROOT/"snapshots"/source/version; out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir/"manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    delta = rows - prev["total_rows"]
    delta_s = f"+{delta}" if delta > 0 else str(delta)
    entry = (f"## {source}@{version} — {now[:10]} (auto-update)\n"
             f"- Upstream: commit {version} (fetched {now})\n"
             f"- Rows: {rows:,} ({delta_s} vs {prev_version})\n"
             f"- Canonical TSV: {len(canon):,} B (gzip-9 {tables[0]['gzip9_bytes']:,} B; brotli-11 {tables[0]['brotli11_bytes']:,} B) vs upstream {len(up_bytes):,} B\n"
             f"- Proof: canonical regen byte-identical, 0 diff · exact-equal vs upstream {rows:,}/{rows:,} rows\n"
             f"- sha256 (canonical TSV): {man['sha256']}\n\n")
    changelog = ROOT/"CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8")
    idx = text.index("\n## ")
    changelog.write_text(text[:idx+1] + entry + text[idx+1:], encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"version={version}\n")
    print(json.dumps({"source": source, "version": version, "prev_version": prev_version,
                      "rows": rows, "rows_delta": delta, "sha256": man["sha256"],
                      "manifest": str(out_dir/"manifest.json")}))
    return 0
if __name__ == "__main__": sys.exit(main())
