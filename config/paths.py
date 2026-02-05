"""Path configuration for the data pipeline."""

from pathlib import Path

# Global environment variable
_ENVIRONMENT = 'dev'  # Default environment

def set_environment(env: str):
    """Set the global environment (dev or prod)."""
    global _ENVIRONMENT
    if env not in ('dev', 'prod'):
        raise ValueError(f"Invalid environment: {env}. Must be 'dev' or 'prod'.")
    _ENVIRONMENT = env

def get_environment() -> str:
    """Get the current environment."""
    return _ENVIRONMENT

# Base directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'
OUTPUT_DIR = BASE_DIR / 'output'
INPUT_DIR = BASE_DIR / 'user_input'
SRC_DIR = BASE_DIR / 'src'
CONFIG_DIR = BASE_DIR / 'config'

# Input paths
INGESTION_CSV_PATH = INPUT_DIR / 'Table Ingestion.csv'
SE15_FILES_DIR = INPUT_DIR / 'SE15_Files'
WORD_ABBREVIATIONS_PATH = DATA_DIR / 'word_abbreviations.json'

# Template paths
DAG_TEMPLATE_PATH = DATA_DIR / 'templates' / 'incremental_load_dag_template.py'
SQL_TEMPLATE_PATH = DATA_DIR / 'templates' / 'sql_file_template.sql'

# Output paths
PARSED_SE15_DIR = OUTPUT_DIR / 'Parsed_SE15_Files'
CCM_CONFIG_DIR = OUTPUT_DIR / 'ccm_config'
GENERATED_DAGS_DIR = OUTPUT_DIR / 'generated_dags'
GENERATED_SQL_DIR = OUTPUT_DIR / 'generated_sql'
FINAL_OUTPUT_DIR = OUTPUT_DIR / 'Final_Output'
BUCKET_DIR = FINAL_OUTPUT_DIR / 'bucket'

# Utility module paths
UTILS_DIR = SRC_DIR / 'utils'
PIPELINE_DIR = SRC_DIR / 'pipeline'


class Paths:
    """Container for all path definitions."""
    
    def __init__(self):
        self.base_dir = BASE_DIR
        self.data_dir = DATA_DIR
        self.output_dir = OUTPUT_DIR
        self.input_dir = INPUT_DIR
        self.src_dir = SRC_DIR
        
        # Input
        self.ingestion_csv = INGESTION_CSV_PATH
        self.se15_files = SE15_FILES_DIR
        self.word_abbreviations = WORD_ABBREVIATIONS_PATH
        
        # Templates
        self.dag_template = DAG_TEMPLATE_PATH
        self.sql_template = SQL_TEMPLATE_PATH
        
        # Output (environment-aware)
        self.parsed_se15 = PARSED_SE15_DIR
        self.ccm_config = CCM_CONFIG_DIR
        self.generated_dags = GENERATED_DAGS_DIR
        self.generated_sql = GENERATED_SQL_DIR
        self.final_output = FINAL_OUTPUT_DIR
        self.bucket = BUCKET_DIR
        self.environment = get_environment()
    
    def create_output_dirs(self):
        """Create all necessary output directories."""
        for path in [self.parsed_se15, self.ccm_config, self.generated_dags, 
                     self.generated_sql, self.final_output, self.bucket]:
            path.mkdir(parents=True, exist_ok=True)
    
    def __repr__(self):
        return f"Paths(base={self.base_dir}, env={self.environment})"


def get_paths() -> Paths:
    """Get the global Paths instance."""
    return Paths()


# Export singleton instance
PATHS = get_paths()
