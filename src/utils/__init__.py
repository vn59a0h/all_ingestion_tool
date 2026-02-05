"""
SAP Table Processing Utilities

This package provides utilities for parsing SAP SE15 files, generating
abbreviated target names using NLP, creating table/column mappings, and
generating CCM configuration files.
"""

# Parsing utilities
from .parse_se15_files import parse_sap_table_to_json

# Abbreviation and name generation
from .abbreviation import (
    generate_smart_abbreviation,
    generate_target_name,
    initialize_nlp_tools,
    update_abbreviations_dictionary
)

# Mapping generation
from .mapping import (
    determine_best_description,
    generate_table_mappings
)

# CCM configuration generation
from .ccm_generator import (
    get_banner_prefix,
    generate_ccm_configs,
    ccm_enrich
)

# Bucket creation
from .bucket_creation import (
    create_bucket,
    get_banner_code,
    get_op_company_code,
    get_refresh_mode,
    get_service_account,
    get_output_filename
)

__all__ = [
    # Parsing
    'parse_sap_table_to_json',
    
    # Abbreviation
    'generate_smart_abbreviation',
    'generate_target_name',
    'initialize_nlp_tools',
    'update_abbreviations_dictionary',
    
    # Mapping
    'determine_best_description',
    'generate_table_mappings',
    
    # CCM
    'get_banner_prefix',
    'generate_ccm_configs',
    
    'ccm_enrich',
    
    # Bucket
    'create_bucket',
    'get_banner_code',
    'get_op_company_code',
    'get_refresh_mode',
    'get_service_account',
    'get_output_filename',
    
    
]

