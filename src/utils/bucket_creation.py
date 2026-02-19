from pathlib import Path
import pandas as pd
# Template patterns instead of dictionaries
BANNER_CODE_MAP = {
    'Game': 'MDD',
    'Makro': 'MAK', 
    'Builders': 'MSB',
    'Massmart': 'MM'
}

# Service account template
SERVICE_ACCOUNT_TEMPLATE = "svc-dl-sa-afaas-{sensitivity}@wmt-intl-dl-sa-{sensitivity}-{env}.iam.gserviceaccount.com"

# Load type template
LOAD_TYPE_TEMPLATE = "{load_type} load"  # "incremental load", "full load", etc.

# Op company template
OP_COMPANY_TEMPLATE = "SA-{banner_code}"

# File path template
FILE_PATH_TEMPLATE = "{env}-{sensitivity}-input.csv"
    
def get_banner_code(banner):
    """Get banner code, with fallback to first 3 letters."""
    return BANNER_CODE_MAP.get(banner, banner[:3].upper())

def get_op_company_code(banner):
    """Generate op company code using template."""
    banner_code = get_banner_code(banner)
    return OP_COMPANY_TEMPLATE.format(banner_code=banner_code)

def get_refresh_mode(load_type):
    """Generate refresh mode using template."""
    load_type_lower = load_type.lower()
    if load_type_lower.startswith('full'):
        return 'full refresh'
    else:
        return 'incremental load'

def get_service_account(sensitivity, environment, account_type='uploader'):
    """Generate service account using template."""
    env_short = environment[:4]  # 'prod' or 'dev'
    return SERVICE_ACCOUNT_TEMPLATE.format(
        sensitivity=sensitivity,
        env=env_short
    )
    
def get_output_filename(environment, sensitivity):
    """Generate output filename using template."""
    return FILE_PATH_TEMPLATE.format(
        env=environment,
        sensitivity=sensitivity
    )
    
def create_bucket(target_schema_name, target_table_name, banner, 
                  load_type, sensitivity, environment='prod', output_base_dir='output/Final_Output/bucket'):
    """
    Create or append bucket configuration to CSV file using template-based generation.
    Appends rows to existing files to maintain all bucket entries.
    """
    
    # Generate all values using templates
    op_company_code = get_op_company_code(banner)
    refresh_mode = get_refresh_mode(load_type)
    storage_uploader = get_service_account(sensitivity, environment, 'uploader')
    storage_viewer = get_service_account(sensitivity, environment, 'viewer') + ' | gcp-intl-cons-bq-sa-' + sensitivity + '-read'
    output_filename = get_output_filename(environment, sensitivity)
    
    # Prepare bucket row data
    bucket_data = {
        'bucketNameType': 'hash',
        'databaseName': target_schema_name,
        'tableName': target_table_name,
        'opCmpnyCd': op_company_code,
        'refreshMode': refresh_mode,
        'wmt.storage_uploader': storage_uploader,
        'wmt.storage_viewer': storage_viewer,
        'isDevBigLake': 'FALSE',
        'updateSoftDelete': 'DCA Logic'
    }
    
    # Folder name: wmt-intl-dl-sa-{sensitivity}-{environment}
    folder_name = f"wmt-intl-dl-sa-{sensitivity}-{environment}"

    # Create output directory (single level)
    output_dir = Path(output_base_dir) / folder_name
    output_dir.mkdir(parents=True, exist_ok=True)

    # Define output file path
    output_file = output_dir / output_filename

    # Create new row as DataFrame
    df_new = pd.DataFrame([bucket_data])

    # Check if file exists and append or create (idempotent: drop duplicates)
    if output_file.exists():
        # Read existing file and append new row
        df_existing = pd.read_csv(output_file)
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)

        # De-duplicate rows so repeated runs don't create duplicates.
        # Use a reasonable subset of columns that uniquely identify a bucket entry.
        dedupe_subset = ['databaseName', 'tableName', 'opCmpnyCd', 'refreshMode']
        existing_cols = [c for c in dedupe_subset if c in df_combined.columns]
        if existing_cols:
            df_combined = df_combined.drop_duplicates(subset=existing_cols, keep='last')

        # Normalize boolean-like column values for consistency
        if 'isDevBigLake' in df_combined.columns:
            df_combined['isDevBigLake'] = df_combined['isDevBigLake'].astype(str).str.upper().replace({'TRUE': 'True', 'FALSE': 'False'})

        # Ensure resourceBucketType is present without trailing spaces
        if 'resourceBucketType' in df_combined.columns:
            df_combined['resourceBucketType'] = df_combined['resourceBucketType'].fillna('').astype(str).str.strip()


        # Write CSV without trailing newline
        df_combined.to_csv(output_file, index=False, lineterminator='\n')
        # Remove trailing newline
        with open(output_file, 'rb') as f:
            content = f.read()
        with open(output_file, 'wb') as f:
            f.write(content.rstrip(b'\n'))
        action = 'appended'
    else:
        # Create new file
        # Normalize boolean-like column value
        if 'isDevBigLake' in df_new.columns:
            df_new['isDevBigLake'] = df_new['isDevBigLake'].astype(str).str.upper().replace({'TRUE': 'True', 'FALSE': 'False'})

        # Ensure resourceBucketType is present without trailing spaces
        if 'resourceBucketType' in df_new.columns:
            df_new['resourceBucketType'] = df_new['resourceBucketType'].fillna('').astype(str).str.strip()


        # Write CSV without trailing newline
        df_new.to_csv(output_file, index=False, lineterminator='\n')
        # Remove trailing newline
        with open(output_file, 'rb') as f:
            content = f.read()
        with open(output_file, 'wb') as f:
            f.write(content.rstrip(b'\n'))
        action = 'created'

    # Append resourceBucketType header only (no data column)
    try:
        with open(output_file, 'r', encoding='utf-8') as f:
            lines = f.read().splitlines()
        if lines:
            header = lines[0]
            if 'resourceBucketType' not in header.split(','):
                lines[0] = f"{header},resourceBucketType"
                with open(output_file, 'w', encoding='utf-8', newline='') as f:
                    f.write('\n'.join(lines))
    except Exception:
        pass

    return {
        'status': 'success',
        'action': action,
        'file_path': str(output_file),
        'sensitivity': sensitivity,
        'environment': environment,
        'table': target_table_name
    }
    

