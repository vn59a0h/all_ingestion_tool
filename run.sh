#!/usr/bin/env bash
set -euo pipefail

# run.sh - wrapper to run the modular pipeline in this repo.
# - cleans intermediate output folders
# - runs the pipeline orchestrator
# - leaves only output/Final_Output with final artifacts

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "[run.sh] Cleaning intermediate output folders (preserve Final_Output)..."
find output -mindepth 1 -maxdepth 1 -not -name 'Final_Output' -print0 | xargs -0 rm -rf || true

# Ensure Final_Output exists
mkdir -p output/Final_Output

echo "[run.sh] Running pipeline orchestrator..."
python3 -m src.pipeline.run_pipeline

# After run: remove any intermediate outputs created during run, keep Final_Output
echo "[run.sh] Pruning output folder to keep only Final_Output..."
find output -mindepth 1 -maxdepth 1 -not -name 'Final_Output' -print0 | xargs -0 rm -rf || true

echo "[run.sh] Done. Final artifacts are under output/Final_Output"
exit 0
