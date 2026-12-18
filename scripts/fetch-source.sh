#!/usr/bin/env bash
# Fetch ONE source's official bulk download + record its checksum (change detector for the update workflow).
# awesome-remote-job: the upstream README.md on the master branch of the upstream repo
# (the list IS the README; there is no separate data file). Version pinning is by
# commit sha — see sources/awesome-remote-job/source.yaml.
set -euo pipefail
SOURCE="${1:?usage: fetch-source.sh <awesome-remote-job>}"
case "$SOURCE" in
  awesome-remote-job) URL="https://raw.githubusercontent.com/lukasz-madon/awesome-remote-job/master/README.md"; OUT="build/downloads/awesome-remote-job/upstream.md" ;;
  *) echo "unknown source: $SOURCE" >&2; exit 2 ;;
esac
mkdir -p "$(dirname "$OUT")"
curl -fL --retry 2 -o "$OUT" "$URL"
sha256sum "$OUT" | tee "${OUT}.sha256"
