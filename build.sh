#!/usr/bin/env bash
# ./build.sh, or ./build.sh --no-fonts for a zip that can be shared
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$DIR/../pearmochy.mochyymodule.zip"
PARTS=(manifest.json shaders images)
if [ "${1:-}" = "--no-fonts" ]; then
  mkdir -p "$DIR/dist"
  OUT="$DIR/dist/pearmochy.mochyymodule.zip"
elif [ -d "$DIR/module/fonts" ]; then
  PARTS+=(fonts)
fi

python3 "$DIR/make_art.py"
rm -f "$OUT"
(
  cd "$DIR/module"
  zip -r -q "$OUT" "${PARTS[@]}" -x '*.DS_Store'
)
echo "Built $OUT ($(du -h "$OUT" | awk '{print $1}'))"
