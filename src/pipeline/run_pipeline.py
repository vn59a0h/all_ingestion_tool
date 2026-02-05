"""Orchestrator script to run the pipeline using modular functions.

Usage:
    python -m src.pipeline.run_pipeline

This script mirrors the previous `main.ipynb` flow but uses modular functions
from `src.pipeline` and `src.utils`.
"""

import sys
from pathlib import Path
import traceback

import pandas as pd

from config.paths import PATHS
from src.pipeline.data_loading import (
    load_ingestion_data,
    check_se15_files,
    filter_missing_se15,
    discover_se15_files,
)
from src.pipeline.se15_processing import parse_se15_files
from src.pipeline.ccm_enrichment import extract_ccm_to_dataframe, load_ccm_configs
from src.pipeline.column_generation import populate_column_names
from src.pipeline.dag_generation import generate_dag_files
from src.pipeline.sql_generation import generate_sql_files
from src.pipeline.output_organization import organize_output_files

# Utilities from existing src.utils
from src.utils.ccm_generator import generate_ccm_configs


def run():
    PATHS.create_output_dirs()
    summary = {}

    try:
        # Step 1: Load ingestion CSV
        df = load_ingestion_data(str(PATHS.ingestion_csv))
        summary['ingestion_rows'] = len(df)

        # Step 1.1: Check SE15 files
        df = check_se15_files(df, se15_base_dir=str(PATHS.se15_files))

        # Step 1.2: Filter missing SE15
        df = filter_missing_se15(df)
        summary['rows_with_se15'] = len(df)

        # Step 2: Parse SE15 files and build in-memory table_data
        table_data, parse_results = parse_se15_files(str(PATHS.se15_files))
        summary['parsed_tables'] = len(parse_results)

        # Step 3: Generate CCM configs (existing util)
        print("\nGENERATING CCM CONFIGURATIONS (using src.utils.ccm_generator)")
        generate_ccm_configs(mapping_dir=str(PATHS.parsed_se15), output_dir=str(PATHS.ccm_config))

        # Load CCM configs into memory and annotate df
        df = extract_ccm_to_dataframe(df, ccm_base_dir=str(PATHS.ccm_config))

        # Step 4: Create bucket entries using existing utility (kept in notebooks previously)
        # Note: bucket creation is handled by src.utils.bucket_creation.create_bucket inside notebooks.
        # For now, we keep bucket creation out of this orchestrator; it can be called from notebook if desired.

        # Step 5: Populate operational columns
        df = populate_column_names(df)

        # Step 6: Generate DAG files
        dag_results = generate_dag_files(df, template_path=str(PATHS.dag_template), output_dir=str(PATHS.generated_dags))
        summary['dags_generated'] = sum(1 for v in dag_results.values() if 'Created' in v)

        # Step 7: Generate SQL files
        sql_results = generate_sql_files(df, template_path=str(PATHS.sql_template), output_dir=str(PATHS.generated_sql))
        summary['sql_generated'] = sum(1 for v in sql_results.values() if 'Created' in v)

        # Step 8: Organize outputs into Final_Output hierarchy
        org_results = organize_output_files(df, final_base=str(PATHS.final_output))
        summary['organized'] = sum(1 for v in org_results.values() if 'Organized' in v)

        print("\n\nPIPELINE SUMMARY:")
        for k, v in summary.items():
            print(f"  - {k}: {v}")

        print("\nPipeline finished successfully.")
        return 0

    except Exception as e:
        print("\nPipeline failed with exception:")
        traceback.print_exc()
        return 2


if __name__ == '__main__':
    sys.exit(run())
