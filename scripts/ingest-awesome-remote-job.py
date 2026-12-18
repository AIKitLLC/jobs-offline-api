#!/usr/bin/env python3
"""Ingest awesome-remote-job: upstream README.md (pinned commit) -> canonical TSV.
Parser is the verified probe parser (proactivity/awesome-remote-job-probe/probe.py,
2026-12-18): deterministic, 0 unparsed in the target sections, 0 duplicate
name/URL. V1 tables: remote_companies (section 'Companies with "remote DNA"'),
remote_job_boards (sections 'Job boards' + 'Job boards aggregators').
Usage: ingest-awesome-remote-job.py [path-to-README.md]
  (default: build/downloads/awesome-remote-job/upstream.md)
Writes data/awesome-remote-job/canonical.tsv — columns:
table, section, ordinal (per-section, 1-based), name, url, description.
Exits 1 if any numbered entry line in a target section fails to parse."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).parent.parent
TARGET = {
    'Companies with "remote DNA"': "remote_companies",
    "Job boards": "remote_job_boards",
    "Job boards aggregators": "remote_job_boards",
}
ENTRY = re.compile(r'^\s*\d+\.\s+\[(?P<name>[^\]]+)\]\(\s*(?P<url>[^)\s]+)\s*\)\s*(?:[-–—]\s*)?(?P<desc>.*)?$')
NUMBERED = re.compile(r'^\s*\d+\.\s+')
def esc(s): return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")
def parse(text):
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
                unparsed.append((lineno, section, line.strip()))
            else:
                tables[TARGET[section]].append({
                    "section": section,
                    "ordinal": len([r for r in tables[TARGET[section]] if r["section"] == section]) + 1,
                    "name": e.group("name").strip(),
                    "url": e.group("url").strip(),
                    "description": (e.group("desc") or "").strip(),
                })
    return tables, unparsed
def main():
    src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/downloads/awesome-remote-job/upstream.md"
    tables, unparsed = parse(src.read_text(encoding="utf-8"))
    if unparsed:
        print(json.dumps({"source": "awesome-remote-job", "unparsed": unparsed}))
        return 1
    lines = []
    for tname in ("remote_companies", "remote_job_boards"):
        for r in tables[tname]:
            lines.append("\t".join(esc(c) for c in
                         [tname, r["section"], str(r["ordinal"]), r["name"], r["url"], r["description"]]) + "\n")
    out = ROOT / "data/awesome-remote-job/canonical.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(lines), encoding="utf-8")
    print(json.dumps({"source": "awesome-remote-job",
                      "remote_companies": len(tables["remote_companies"]),
                      "remote_job_boards": len(tables["remote_job_boards"]),
                      "rows": len(lines), "out": str(out)}))
    return 0
if __name__ == "__main__": sys.exit(main())
