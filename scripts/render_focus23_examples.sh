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
for name in focus-23-ll-intro focus-23-ll-free-flow; do
    "$PYTHON" -c 'from farfield.cli import main; raise SystemExit(main())' \
      describe "presets/$name.yaml" --duration 1:00 > "$OUT/$name-describe.txt"
    "$PYTHON" -c 'from farfield.cli import main; raise SystemExit(main())' \
      render "presets/$name.yaml" --duration 1:00 --seed 90210 --fade 2 \
      -o "$OUT/$name-60s.wav"
    if command -v ffmpeg >/dev/null 2>&1; then
        ffmpeg -nostdin -hide_banner -loglevel error -y \
          -i "$OUT/$name-60s.wav" -c:a libmp3lame -b:a 320k \
          -write_xing 0 "$OUT/$name-60s-320cbr.mp3"
    fi
done
printf 'Private preview files: %s\n' "$OUT"
