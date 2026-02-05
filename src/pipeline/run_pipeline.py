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
from src.pipeline.sensitivity_detection import detect_all_table_sensitivities, get_table_sensitivity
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

        # Step 2.5: Generate table mappings from parsed SE15 data
        print("\n" + "="*80)
        print("GENERATING TABLE MAPPINGS FROM SE15 DATA")
        print("="*80)
        
        from src.utils.abbreviation import initialize_nlp_tools, update_abbreviations_dictionary
        from src.utils.mapping import generate_table_mappings
        import json
        
        # Initialize NLP tools
        nlp_context = initialize_nlp_tools(str(PATHS.word_abbreviations))
        
        mapping_file_paths = {}
        PATHS.parsed_se15.mkdir(parents=True, exist_ok=True)
        
        for table_name, banner_dict in sorted(table_data.items()):
            print(f"\nProcessing table: {table_name}")
            
            # Generate mapping
            mapping_result = generate_table_mappings(
                table_name,
                banner_dict,
                nlp_context['abbreviations'],
                nlp_context['stemmer'],
                nlp_context['lemmatizer'],
                nlp_context['combined_stopwords'],
                nlp_context['missing_words']
            )
            
            # Save mapping file
            table_dir = PATHS.parsed_se15 / table_name
            table_dir.mkdir(parents=True, exist_ok=True)
            mapping_file = table_dir / f"{table_name}_mapping.json"
            
            with open(mapping_file, 'w') as f:
                json.dump(mapping_result, f, indent=4, ensure_ascii=False)
            
            # Store path for all banners in this table
            for banner_name in banner_dict.keys():
                mapping_file_paths[(table_name, banner_name)] = str(mapping_file)
            
            print(f"  ✅ Mapping saved: {mapping_file}")
        
        summary['mapping_files'] = len(mapping_file_paths)

        # Step 2.6: Detect table sensitivities from mapping files
        table_sensitivities = detect_all_table_sensitivities(str(PATHS.parsed_se15))
        summary['sensitivities_detected'] = len(table_sensitivities)
        print("\n" + "="*80)
        print("GENERATING CCM CONFIGURATIONS (using src.utils.ccm_generator)")
        print("="*80)
        generate_ccm_configs(mapping_dir=str(PATHS.parsed_se15), output_dir=str(PATHS.ccm_config))

        # Load CCM configs into memory and annotate df
        df = extract_ccm_to_dataframe(df, ccm_base_dir=str(PATHS.ccm_config))

        # Step 3.5: Enrich CCM with load_type from ingestion dataframe
        print("\n" + "="*80)
        print("ENRICHING CCM CONFIGURATIONS")
        print("="*80)
        
        from src.utils.ccm_generator import ccm_enrich
        
        unique_tables = sorted(df['SAP Table Name'].unique().tolist())
        user_config_template = {
            'schema_name': 'sa_mdse_dl_tables',
            'bucket_id': None
        }
        
        for table in unique_tables:
            load_types = df.loc[df['SAP Table Name'] == table, 'Load Type'].dropna().unique().tolist()
            if load_types:
                raw_lt = str(load_types[0]).strip().lower()
                if raw_lt.startswith('inc'):
                    load_type = 'incremental'
                elif raw_lt.startswith('full'):
                    load_type = 'full'
                else:
                    load_type = raw_lt
            else:
                load_type = 'incremental'
            
            # Get sensitivity from detection (defaults to 'ns' if not found)
            sensitivity = get_table_sensitivity(table, table_sensitivities)
            
            user_config = user_config_template.copy()
            user_config['load_type'] = load_type
            user_config['sensitivity'] = sensitivity
            
            print(f"  Enriching {table} (load_type={load_type}, sensitivity={sensitivity})")
            ccm_enrich(table, str(PATHS.ccm_config), user_config)
        
        print("  ✅ CCM enrichment complete")

        # Re-extract CCM data after enrichment
        df = extract_ccm_to_dataframe(df, ccm_base_dir=str(PATHS.ccm_config))

        # Step 4: Create bucket entries
        print("\n" + "="*80)
        print("CREATING BUCKET ENTRIES")
        print("="*80)
        
        from src.utils.bucket_creation import create_bucket
        
        bucket_results = {}
        for idx, row in df.iterrows():
            sap_table = row['SAP Table Name']
            banner = row['Banner']
            
            try:
                target_schema_name = row['dlSchemaName'] if pd.notna(row.get('dlSchemaName')) else 'sa_mdse_dl_tables'
                target_table_name = row['dlTableName'] if pd.notna(row.get('dlTableName')) else f"mdd_{sap_table.lower()}"
                load_type = row['tableLoadType'] if pd.notna(row.get('tableLoadType')) else 'incremental'
                
                # Use detected sensitivity from mapping files
                sensitivity = get_table_sensitivity(sap_table, table_sensitivities)
                environment = 'prod'
                
                if isinstance(load_type, str):
                    load_type = load_type.capitalize()
                
                result = create_bucket(
                    target_schema_name=target_schema_name,
                    target_table_name=target_table_name,
                    banner=banner,
                    load_type=load_type,
                    sensitivity=sensitivity,
                    environment=environment,
                    output_base_dir=str(PATHS.bucket)
                )
                
                if result['status'] == 'success':
                    bucket_results[(sap_table, banner)] = 'Created ✅'
                    print(f"  ✅ {sap_table} - {banner}: {result.get('action', 'Created')}")
                else:
                    bucket_results[(sap_table, banner)] = f"Failed ❌: {result.get('message', 'Unknown')}"
                    print(f"  ❌ {sap_table} - {banner}: {result.get('message', 'Unknown')}")
            except Exception as e:
                bucket_results[(sap_table, banner)] = f"Error ❌: {str(e)[:50]}"
                print(f"  ❌ {sap_table} - {banner}: {str(e)[:100]}")
        
        summary['buckets_created'] = sum(1 for v in bucket_results.values() if 'Created' in v)
        print(f"\n✅ Bucket creation complete: {summary['buckets_created']}/{len(bucket_results)}")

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
