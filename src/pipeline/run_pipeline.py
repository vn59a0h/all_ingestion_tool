"""Orchestrator script to run the pipeline using modular functions.

Usage:
    python -m src.pipeline.run_pipeline [environment]
    
Arguments:
    environment: 'dev' or 'prod' (default: 'dev')

This script mirrors the previous `main.ipynb` flow but uses modular functions
from `src.pipeline` and `src.utils`.
"""

import sys
from pathlib import Path
import traceback

import pandas as pd

from config.paths import PATHS, set_environment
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
from src.pipeline.schema_validator import get_validator
from src.pipeline.support_handover_generator import generate_support_handover
from src.pipeline.bucket_enrichment import attach_bucket_info, update_ccm_bucket_ids

# Utilities from existing src.utils
from src.utils.ccm_generator import generate_ccm_configs
from src.utils.ccm_to_yml_generator import generate_yml_files, generate_consolidated_yml_by_banner


def run(environment='dev'):
    # Set environment before initializing paths
    set_environment(environment)
    PATHS.create_output_dirs()
    summary = {}
    

    try:
        # Step 1: Load ingestion CSV
        df = load_ingestion_data(str(PATHS.ingestion_csv))
        summary['ingestion_rows'] = len(df)

        # Validate required businessDomainCode
        if 'businessDomainCode' not in df.columns:
            raise ValueError("Missing required column: businessDomainCode")
        missing_domain = df['businessDomainCode'].isna() | (df['businessDomainCode'].astype(str).str.strip() == '')
        if missing_domain.any():
            raise ValueError("Business Domain is required for all rows. Please fill it in Table Ingestion.csv")

        # Step 1.1: Check SE15 files
        df = check_se15_files(df, se15_base_dir=str(PATHS.se15_files))

        # Step 1.2: Filter missing SE15
        df = filter_missing_se15(df)
        summary['rows_with_se15'] = len(df)

        # Step 2: Parse SE15 files and build in-memory table_data
        table_data, parse_results = parse_se15_files(str(PATHS.se15_files))
        summary['parsed_tables'] = len(parse_results)

        # Step 2.5: Generate table mappings from parsed SE15 data
        
        from src.utils.abbreviation import initialize_nlp_tools, update_abbreviations_dictionary
        from src.utils.mapping import generate_table_mappings
        import json
        
        # Initialize NLP tools
        nlp_context = initialize_nlp_tools(str(PATHS.word_abbreviations))
        
        mapping_file_paths = {}
        PATHS.parsed_se15.mkdir(parents=True, exist_ok=True)
        
        for table_name, banner_dict in sorted(table_data.items()):
            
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
            
        
        summary['mapping_files'] = len(mapping_file_paths)

        # Step 2.6: Detect table sensitivities from mapping files
        table_sensitivities = detect_all_table_sensitivities(
            str(PATHS.parsed_se15),
            log_hs_reasons=True
        )
        summary['sensitivities_detected'] = len(table_sensitivities)

        # Override with user-provided Sensitivity from CSV (if present)
        if 'Sensitivity' in df.columns:
            for table in df['SAP Table Name'].unique():
                user_vals = df.loc[df['SAP Table Name'] == table, 'Sensitivity'].dropna()
                user_vals = user_vals[user_vals.astype(str).str.strip() != '']
                if not user_vals.empty:
                    user_sens = str(user_vals.iloc[0]).strip().lower()
                    if user_sens in ('hs', 'se', 'ns'):
                        if table_sensitivities.get(table) != user_sens:
                            print(f"[OVERRIDE] {table}: auto-detected '{table_sensitivities.get(table, 'N/A')}' → user-provided '{user_sens}'")
                        table_sensitivities[table] = user_sens
        generate_ccm_configs(mapping_dir=str(PATHS.parsed_se15), output_dir=str(PATHS.ccm_config))
        
        # Generate YAML files from JSON configs
        yml_results = generate_yml_files(str(PATHS.ccm_config))
        summary['yml_files_generated'] = sum(1 for v in yml_results.values() if '✅' in v)
        
        # Generate consolidated YAML files by banner
        consolidated_results = generate_consolidated_yml_by_banner(str(PATHS.ccm_config))
        summary['consolidated_yml_generated'] = sum(1 for v in consolidated_results.values() if '✅' in v)

        # Load CCM configs into memory and annotate df
        df = extract_ccm_to_dataframe(df, ccm_base_dir=str(PATHS.ccm_config))

        # Step 3.5: Enrich CCM with load_type and schema from ingestion dataframe
        
        from src.utils.ccm_generator import ccm_enrich
        
        # Initialize schema validator
        validator = get_validator(str(Path(PATHS.base_dir) / 'config/schemas.json'))
        
        # Construct dlSchemaName using the validator (maps to ONLY predefined schemas)
        def construct_schema_name(row):
            sap_table = row.get('SAP Table Name')
            domain_code = row.get('businessDomainCode')
            
            # Get sensitivity from table_sensitivities dict
            sensitivity = get_table_sensitivity(sap_table, table_sensitivities)
            
            try:
                # Use validator to get the ONLY valid schema for this combination
                schema_name = validator.get_schema(domain_code, sensitivity)
                return schema_name
            except ValueError as e:
                raise ValueError(
                    f"❌ Cannot map table '{sap_table}' with domain '{domain_code}' "
                    f"and sensitivity '{sensitivity}': {str(e)}"
                )
        
        df['dlSchemaName'] = df.apply(construct_schema_name, axis=1)
        
        unique_tables = sorted(df['SAP Table Name'].unique().tolist())
        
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
            
            # Get schema from constructed dlSchemaName (use first value for this table)
            schemas = df.loc[df['SAP Table Name'] == table, 'dlSchemaName'].dropna().unique().tolist()
            schema_name = schemas[0] if schemas else 'sa_mdse_dl_tables'
            
            # Get sensitivity from detection (defaults to 'ns' if not found)
            sensitivity = get_table_sensitivity(table, table_sensitivities)
            
            # Get source system (defaults to 'ECC' if not found)
            source_systems = df.loc[df['SAP Table Name'] == table, 'sourceSystem'].dropna().unique().tolist()
            source_system = source_systems[0] if source_systems else 'ECC'
            
            user_config = {
                'schema_name': schema_name,
                'load_type': load_type,
                'sensitivity': sensitivity,
                'source_system': source_system,
                'bucket_id': None
            }
            
            ccm_enrich(table, str(PATHS.ccm_config), user_config)
        

        # Re-extract CCM data after enrichment
        df = extract_ccm_to_dataframe(df, ccm_base_dir=str(PATHS.ccm_config))

        # Step 4: Create bucket entries
        
        from src.utils.bucket_creation import create_bucket
        
        bucket_results = {}
        for idx, row in df.iterrows():
            sap_table = row['SAP Table Name']
            banner = row['Banner']
            
            try:
                target_schema_name = row['dlSchemaName']
                target_table_name = row['dlTableName'] if pd.notna(row.get('dlTableName')) else f"mdd_{sap_table.lower()}"
                load_type = row['tableLoadType'] if pd.notna(row.get('tableLoadType')) else 'incremental'
                
                # Use detected sensitivity from mapping files
                sensitivity = get_table_sensitivity(sap_table, table_sensitivities)
                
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
                else:
                    bucket_results[(sap_table, banner)] = f"Failed ❌: {result.get('message', 'Unknown')}"
            except Exception as e:
                bucket_results[(sap_table, banner)] = f"Error ❌: {str(e)[:50]}"
        
        summary['buckets_created'] = sum(1 for v in bucket_results.values() if 'Created' in v)

        # Step 4b: Attach bucket IDs from FinalBucketInfo.csv (if available) and update CCMs
        df = attach_bucket_info(df, search_dir=str(PATHS.bucket), environment=environment)
        bucket_update_results = update_ccm_bucket_ids(df, ccm_base_dir=str(PATHS.ccm_config))
        summary['buckets_mapped'] = sum(1 for v in bucket_update_results.values() if 'Updated' in v)
        
        # Step 4c: Regenerate YAML files from updated JSON configs (with bucket IDs)
        yml_results_updated = generate_yml_files(str(PATHS.ccm_config))
        summary['yml_files_updated'] = sum(1 for v in yml_results_updated.values() if '✅' in v)
        
        # Step 4d: Regenerate consolidated YAML files (with updated bucket IDs)
        consolidated_results_updated = generate_consolidated_yml_by_banner(str(PATHS.ccm_config))
        summary['consolidated_yml_updated'] = sum(1 for v in consolidated_results_updated.values() if '✅' in v)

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

        # Step 9: Generate support handover sheet
        handover_results = generate_support_handover(df, output_dir=str(PATHS.base_dir / 'output/support_handover'))
        summary['support_handover_generated'] = sum(1 for v in handover_results.values() if 'Added' in v)

        return 0

    except Exception:
        traceback.print_exc()
        return 2


if __name__ == '__main__':
    # Get environment from command line argument or use default
    environment = sys.argv[1] if len(sys.argv) > 1 else 'dev'
    
    # Validate environment
    if environment not in ('dev', 'prod'):
        print(f"❌ Error: Invalid environment '{environment}'. Must be 'dev' or 'prod'.")
        sys.exit(1)
    
    sys.exit(run(environment))
