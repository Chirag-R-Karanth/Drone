#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
if [[ $# -lt 1 ]]; then echo "Usage: $0 CASE_DIR [prepare.py options]" >&2; exit 2; fi
case_dir="$(realpath -m "$1")";shift
python3 "$here/prepare.py" "$case_dir" "$@"
cd "$case_dir"
surfaceCheck constant/triSurface/drone.stl > log.surfaceCheck 2>&1
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
checkMesh -allTopology -allGeometry > log.checkMesh.extended 2>&1
checkMesh > log.checkMesh 2>&1
grep -q 'Mesh OK' log.checkMesh || { echo "Mesh check failed: $case_dir/log.checkMesh" >&2; exit 3; }
simpleFoam -noFunctionObjects > log.simpleFoam 2>&1
grep -q '^End' log.simpleFoam || { echo "Solver did not report normal end" >&2; exit 4; }
touch case.foam
python3 "$here/postprocess.py" "$case_dir" --out "$case_dir/analysis"
