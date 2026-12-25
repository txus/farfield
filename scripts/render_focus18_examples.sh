#!/usr/bin/env bash
# Local listening exports only. No source audio belongs in git.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ -x .venv/bin/python ]]; then
    PYTHON="$ROOT/.venv/bin/python"
elif [[ -x venv/bin/python ]]; then
    PYTHON="$ROOT/venv/bin/python"
else
    PYTHON="${PYTHON:-python3}"
fi
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
OUT="$ROOT/.farfield-work/focus18-preview"
mkdir -p "$OUT"

render() {
    "$PYTHON" -c 'from farfield.cli import main; raise SystemExit(main())'         describe "presets/$1.yaml" --duration 1:00 > "$OUT/$1-description.txt"
    "$PYTHON" -c 'from farfield.cli import main; raise SystemExit(main())'         render "presets/$1.yaml" --duration 1:00 --seed 90210 --fade 2         -o "$OUT/$1-60s.wav"
}
render focus-18-hl-intro
render focus-18-heart-space

if [[ "$#" -eq 2 ]]; then
    "$PYTHON" scripts/focus18_compare.py --source "$1"         --render "$OUT/focus-18-hl-intro-60s.wav" --source-start 10         --render-start 10 --duration 40 --match-rms         --output "$OUT/hl-source-render.json"
    "$PYTHON" scripts/focus18_compare.py --source "$2"         --render "$OUT/focus-18-heart-space-60s.wav" --source-start 10         --render-start 10 --duration 40 --match-rms         --output "$OUT/heart-source-render.json"
elif [[ "$#" -ne 0 ]]; then
    echo "Supply either no arguments, or both private source WAV paths." >&2
    exit 2
fi
echo "Private listening outputs: $OUT"
