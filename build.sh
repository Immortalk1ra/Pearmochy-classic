#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$DIR/../pearmochy.mochyymodule.zip"

python3 "$DIR/make_art.py"
rm -f "$OUT"
(
  cd "$DIR/module"
  zip -r -q "$OUT" manifest.json fonts shaders images
)
echo "Built $OUT ($(du -h "$OUT" | awk '{print $1}'))"
