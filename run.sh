#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

ENVIRONMENT=""

if [[ $# -ge 1 ]]; then
    ENVIRONMENT="$1"
else
    echo "========================================"
    echo " Environment Selection"
    echo "========================================"
    echo "  1) dev  (default)"
    echo "  2) prod"
    read -r -p "Choose [1/2] (default: 1): " choice
    case "$choice" in
        2) ENVIRONMENT="prod" ;;
        ""|1) ENVIRONMENT="dev" ;;
        *)
            echo "❌ Error: Invalid choice. Use 1 for dev or 2 for prod."
            exit 1
            ;;
    esac
fi

if [[ ! "$ENVIRONMENT" =~ ^(dev|prod)$ ]]; then
    echo "❌ Error: Invalid environment '$ENVIRONMENT'. Must be 'dev' or 'prod'."
    exit 1
fi

echo "⏳ Cleaning temporary output..."
rm -rf output/generated_dags output/generated_sql || true

mkdir -p output/Final_Output/bucket

echo "🚀 Running pipeline (env: $ENVIRONMENT)..."
python3 -m src.pipeline.run_pipeline "$ENVIRONMENT"

echo ""
echo "========================================"
echo " Next Steps (Bucket ID Flow)"
echo "========================================"
echo "1) Locate the bucket input CSV created by this run:"
if compgen -G "output/Final_Output/bucket/**/**/*-input.csv" > /dev/null; then
    find output/Final_Output/bucket -name "*-input.csv" -print | sed 's/^/   /'
else
    echo "   output/Final_Output/bucket/wmt-intl-dl-sa-<sensitivity>-$ENVIRONMENT/<env>-<sensitivity>-input.csv"
fi
echo ""
echo "2) Upload that CSV to the portal:"
echo "   https://concord.prod.walmart.com/#/org/gdo/project/dfs-utils/repository"
echo ""
echo "3) Download the result and place it here (named <env>-<sensitivity>-output.csv):"
if compgen -G "output/Final_Output/bucket/**/*-output.csv" > /dev/null; then
    find output/Final_Output/bucket -name "*-output.csv" -print | sed 's/^/   /'
else
    echo "   output/Final_Output/bucket/wmt-intl-dl-sa-<sensitivity>-$ENVIRONMENT/$ENVIRONMENT-<sensitivity>-output.csv"
fi
echo ""
echo "4) Re-run ./run.sh with the same environment to update bucket IDs in:"
echo "   - SQL files"
echo "   - CCM configs"
echo "   - Support handover sheet"

# After run: remove generated_dags and generated_sql, preserve Final_Output with bucket/ccm_config and Parsed_SE15_Files
echo "🧹 Final cleanup..."
rm -rf output/generated_dags output/generated_sql || true

echo "✅ Done. Outputs: Final_Output, ccm_config, Parsed_SE15_Files"
exit 0
