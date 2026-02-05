"""Global configuration settings for the data pipeline."""

# Banner to Company Code Mapping
BANNER_CODE_MAP = {
    'Game': 'MDD',
    'Makro': 'MAK',
    'Builders': 'MSB',
    'Massmart': 'MM'
}

# Environment Configuration
ENVIRONMENT = {
    'DEV': {'schedule': None, 'prefix': 'dev'},
    'PROD': {'schedule': 'from_dataframe', 'prefix': 'prod'}
}

# Data Type Mapping
DATA_TYPES = {
    'CHAR': 'string',
    'NUMC': 'string',
    'DEC': 'string',
    'DATE': 'date',
    'TIME': 'string',
    'CLNT': 'string',
    'DEFAULT': 'string'
}

# Load Type Abbreviations
LOAD_TYPE_ABBREV = {
    'incremental': 'INC',
    'inc': 'INC',
    'full': 'FULL',
    'FULL': 'FULL',
    'INCREMENTAL': 'INC'
}

# Sensitivity Levels
SENSITIVITY_LEVELS = {
    'ns': 'non-sensitive',
    'se': 'sensitive',
    'hs': 'highly-sensitive'
}

# Default Configuration
DEFAULT_CONFIG = {
    'sensitivity': 'ns',
    'schema_name': 'sa_mdse_dl_tables',
    'load_type': 'incremental',
    'bucket_id': None
}

# Pipeline Settings
PIPELINE_SETTINGS = {
    'max_workers': 4,
    'batch_size': 100,
    'timeout': 300,
    'retry_attempts': 3,
    'encoding': 'utf-8'
}

# Hudi Meta Columns (Fixed)
HUDI_META_COLUMNS = [
    '_hoodie_commit_time',
    '_hoodie_commit_seqno',
    '_hoodie_record_key',
    '_hoodie_partition_path',
    '_hoodie_file_name'
]

# Hudi Meta Columns Definition
HUDI_COLUMNS_DEFINITION = [
    "`_hoodie_commit_time` string COMMENT 'Hudi Meta Column',",
    "`_hoodie_commit_seqno` string COMMENT 'Hudi Meta Column',",
    "`_hoodie_record_key` string COMMENT 'Hudi Meta Column',",
    "`_hoodie_partition_path` string COMMENT 'Hudi Meta Column',",
    "`_hoodie_file_name` string COMMENT 'Hudi Meta Column',"
]
