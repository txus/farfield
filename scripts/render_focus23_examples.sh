#!/usr/bin/env bash
# Generate local previews from the actual Farfield checkout. Never stage audio.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
if [[ -x .venv/bin/python ]]; then PYTHON="$ROOT/.venv/bin/python"
elif [[ -x venv/bin/python ]]; then PYTHON="$ROOT/venv/bin/python"
else PYTHON="${PYTHON:-python3}"
fi
OUT="$ROOT/.farfield-work/focus23-preview"
mkdir -p "$OUT"
# Keep CI and local listening on the same native render path. All layers
# come from the preset. The historical supplement would double the tones.
farfield_cli() {
    "$PYTHON" -c 'from farfield.cli import main; raise SystemExit(main())' "$@"
}
files=()
render_preview() {
    local name="$1" base="$1-60s$2"
    shift 2
    farfield_cli describe "presets/$name.yaml" --duration 1:00 "$@" > "$OUT/$base-describe.txt"
    farfield_cli render "presets/$name.yaml" --duration 1:00 --seed 90210 --fade 2 \
        --json "$@" -o "$OUT/$base.wav"
    files+=("$base.wav")
    if command -v ffmpeg >/dev/null 2>&1; then
        ffmpeg -nostdin -hide_banner -loglevel error -y \
          -i "$OUT/$base.wav" -c:a libmp3lame -b:a 320k -joint_stereo 0 \
          -write_xing 1 "$OUT/$base-320cbr.mp3"
        files+=("$base-320cbr.mp3")
    fi
}
for name in focus-23-ll-intro focus-23-ll-free-flow; do
    render_preview "$name" ""
    render_preview "$name" "-no-swells" --no-swells
    render_preview "$name" "-less-noise" --bed-trim-db -6
done
# Hash only the files from this invocation, including on macOS.
(cd "$OUT" && "$PYTHON" - "${files[@]}" <<'PY' > SHA256SUMS.txt
import hashlib
import sys
from pathlib import Path

for path in map(Path, sys.argv[1:]):
    print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name, sep="  ")
PY
)
printf 'Generated previews in %s\n' "$OUT"
