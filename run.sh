#!/usr/bin/env bash
set -euo pipefail

# run.sh - wrapper to run the modular pipeline in this repo.
# - cleans generated_dags and generated_sql folders
# - runs the pipeline orchestrator
# - preserves Final_Output (with bucket, ccm_config), and Parsed_SE15_Files

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "[run.sh] Cleaning intermediate output (generated_dags, generated_sql)..."
rm -rf output/generated_dags output/generated_sql || true

# Ensure Final_Output structure exists
mkdir -p output/Final_Output/bucket

echo "[run.sh] Running pipeline orchestrator..."
python3 -m src.pipeline.run_pipeline

# After run: remove generated_dags and generated_sql, preserve Final_Output with bucket/ccm_config and Parsed_SE15_Files
echo "[run.sh] Pruning generated_dags and generated_sql folders..."
rm -rf output/generated_dags output/generated_sql || true

echo "[run.sh] Done. Final structure: Final_Output (with bucket/), ccm_config, Parsed_SE15_Files"
exit 0
