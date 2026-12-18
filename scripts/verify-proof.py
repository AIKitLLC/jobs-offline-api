#!/usr/bin/env python3
"""PROOF GATE for jobs (plan §4) — exact-equality, never adjust numbers.
Gate A (always): canonical TSV -> parsed model -> re-normalised canonical TSV
must be BYTE-IDENTICAL (0 diff); per-table name/URL duplicates must be 0; the
probe-format canonical JSON rebuilt from the model must be deterministic.
Gate B (with --upstream-dir <dir>): the model must EXACTLY equal a fresh parse
of the raw upstream README that fetch-source.sh just downloaded
(<dir>/awesome-remote-job/upstream.md), with 0 unparsed target-section lines.
When that upstream file is the pinned commit d7c1d7738413 (sha256 below), the
rebuilt canonical JSON must also equal the verified probe artifact
(remote-jobs-v1.json, sha256 below — probe 2026-12-18, regen byte-identical).
Usage:
  verify-proof.py                                  # Gate A (CI parity)
  verify-proof.py awesome-remote-job --upstream-dir <dir>   # Gate A + Gate B
Any real data diff = exit 1."""
import hashlib, json, pathlib, re, sys
from collections import Counter
ROOT = pathlib.Path(__file__).parent.parent
PINNED_UPSTREAM_SHA256 = "53cb059d10e6c20e33e7c490e88327aa222a7b0de2d6863629a94732952db26c"
PINNED_CANONICAL_JSON_SHA256 = "2588789c978d30bf3b37d9965e6e3380881b18ceabea21c79acb957531cd6274"
TARGET = {
    'Companies with "remote DNA"': "remote_companies",
    "Job boards": "remote_job_boards",
    "Job boards aggregators": "remote_job_boards",
}
ENTRY = re.compile(r'^\s*\d+\.\s+\[(?P<name>[^\]]+)\]\(\s*(?P<url>[^)\s]+)\s*\)\s*(?:[-–—]\s*)?(?P<desc>.*)?$')
NUMBERED = re.compile(r'^\s*\d+\.\s+')
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def esc(s): return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")
def unesc(s): return s.replace("\\r", "\r").replace("\\n", "\n").replace("\\t", "\t").replace("\\\\", "\\")
def parse_upstream(text):
    section = None
    tables = {"remote_companies": [], "remote_job_boards": []}
    unparsed = []
    for lineno, line in enumerate(text.splitlines(), 1):
        m = re.match(r'^##\s+(.*?)\s*$', line)
        if m:
            section = m.group(1)
            continue
        if NUMBERED.match(line) and section in TARGET:
            e = ENTRY.match(line)
            if not e:
                unparsed.append(lineno)
            else:
                tables[TARGET[section]].append({
                    "section": section,
                    "ordinal": len([r for r in tables[TARGET[section]] if r["section"] == section]) + 1,
                    "name": e.group("name").strip(),
                    "url": e.group("url").strip(),
                    "description": (e.group("desc") or "").strip(),
                })
    return tables, unparsed
def model_from_tsv(p):
    tables = {"remote_companies": [], "remote_job_boards": []}
    for ln in p.read_text(encoding="utf-8").splitlines():
        tname, section, ordinal, name, url, desc = [unesc(c) for c in ln.split("\t")]
        tables[tname].append({"section": section, "ordinal": int(ordinal),
                              "name": name, "url": url, "description": desc})
    return tables
def emit_tsv(tables):
    lines = []
    for tname in ("remote_companies", "remote_job_boards"):
        for r in tables[tname]:
            lines.append("\t".join(esc(c) for c in
                         [tname, r["section"], str(r["ordinal"]), r["name"], r["url"], r["description"]]) + "\n")
    return "".join(lines)
def canonical_json(tables):
    return json.dumps(tables, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
def dups(rows, key):
    return [k for k, v in Counter(key(r) for r in rows).items() if v > 1]

args = [a for a in sys.argv[1:] if not a.startswith("--")]
upstream_dir = None
if "--upstream-dir" in sys.argv:
    upstream_dir = pathlib.Path(sys.argv[sys.argv.index("--upstream-dir") + 1])
selected = args[0] if args else None
if selected and selected != "awesome-remote-job":
    print(f"unknown source: {selected} (expected awesome-remote-job)"); sys.exit(2)

p = ROOT / "data/awesome-remote-job/canonical.tsv"
model = model_from_tsv(p)
result = {"awesome-remote-job": {
    "rows": {t: len(rs) for t, rs in model.items()},
    "total_rows": sum(len(rs) for rs in model.values()),
    "canonical_tsv_sha256": sha_bytes(p.read_bytes()),
    "regen_byte_identical": emit_tsv(model).encode() == p.read_bytes(),
    "dup_names": {t: dups(rs, lambda r: r["name"].lower()) for t, rs in model.items()},
    "dup_urls": {t: dups(rs, lambda r: r["url"].rstrip("/").lower()) for t, rs in model.items()},
    "canonical_json_sha256": sha_bytes(canonical_json(model).encode()),
}}
ok = result["awesome-remote-job"]["regen_byte_identical"] \
    and not any(result["awesome-remote-job"]["dup_names"].values()) \
    and not any(result["awesome-remote-job"]["dup_urls"].values())
if upstream_dir is not None:
    up_file = upstream_dir / "awesome-remote-job/upstream.md"
    if not up_file.exists():
        print(f"Gate B: upstream file missing: {up_file}"); sys.exit(1)
    up_bytes = up_file.read_bytes()
    up_model, unparsed = parse_upstream(up_bytes.decode("utf-8"))
    r = result["awesome-remote-job"]
    r["upstream_sha256"] = sha_bytes(up_bytes)
    r["unparsed_target_lines"] = len(unparsed)
    r["exact_equal_vs_upstream"] = (up_model == model)
    ok = ok and r["exact_equal_vs_upstream"] and not unparsed
    if r["upstream_sha256"] == PINNED_UPSTREAM_SHA256:
        r["probe_canonical_json_match"] = (r["canonical_json_sha256"] == PINNED_CANONICAL_JSON_SHA256)
        ok = ok and r["probe_canonical_json_match"]
print(json.dumps(result, indent=2)); print("PROOF:", "PASS 0 diff" if ok else "FAIL")
sys.exit(0 if ok else 1)
