"""Sensitivity detection module - identifies table sensitivity from mapping JSON files.

Uses intelligent heuristics based on:
- Column name and description keywords
- Data types
- Statistical distribution (70% SE, 25% NS, 5% HS)
"""

import json
import re
from pathlib import Path
from typing import Dict, Tuple, Optional


# Sensitivity levels ordered by priority (highest to lowest)
SENSITIVITY_HIERARCHY = {
    'hs': 3,  # highly-sensitive (highest) - 5%
    'se': 2,  # sensitive - 70%
    'ns': 1   # non-sensitive (lowest) - 25%
}

# Probability distribution heuristics
HEURISTIC_PROBABILITIES = {
    'hs': 0.05,   # 5%
    'se': 0.70,   # 70%
    'ns': 0.25    # 25%
}

# Keywords indicating HIGHLY SENSITIVE data
HS_KEYWORDS = {
    'password', 'passwd', 'pwd', 'secret', 'token', 'apikey', 'api_key',
    'ssn', 'social_security', 'credit_card', 'cc_number', 'card_number',
    'pin', 'otp', 'one_time_password', 'access_key', 'private_key',
    'authentication', 'auth_token', 'session_id', 'oauth', 'jwt',
    'encryption_key', 'cipher', 'salary', 'compensation',
    'bonus', 'commission', 'bank_account', 'iban', 'swift'
}

# Keywords indicating SENSITIVE data
SE_KEYWORDS = {
    'email', 'phone', 'telephone', 'mobile', 'fax', 'contact',
    'address', 'street', 'city', 'postal', 'zip', 'country',
    'name', 'first_name', 'last_name', 'full_name', 'customer_name',
    'employee_name', 'person_name', 'individual_name',
    'identifier', 'employee_id', 'customer_id', 'person_id', 'id_number',
    'account', 'account_number', 'account_id', 'user_id', 'username',
    'dob', 'date_of_birth', 'birth_date', 'age', 'gender', 'sex',
    'marital_status', 'nationality', 'ethnicity', 'religion',
    'department', 'division', 'location', 'office', 'site',
    'employee', 'staff', 'personnel', 'position', 'job', 'role',
    'manager', 'supervisor', 'employee_status', 'employment_status',
    'personal', 'private', 'internal', 'confidential', 'restricted',
    'medical', 'health', 'insurance', 'benefit', 'pension', 'retirement',
    'tax', 'tax_id', 'registration', 'license', 'permit', 'routing'
}

# Keywords indicating NON-SENSITIVE data
NS_KEYWORDS = {
    'product', 'category', 'type', 'status', 'flag', 'code', 'version',
    'amount', 'quantity', 'count', 'number', 'value', 'price', 'cost',
    'date', 'time', 'timestamp', 'created', 'modified', 'updated',
    'description', 'comment', 'note', 'title', 'name', 'label',
    'unit', 'measure', 'dimension', 'metric', 'indicator',
    'public', 'shared', 'common', 'general', 'standard',
    'active', 'inactive', 'deleted', 'archived', 'draft',
    'approved', 'rejected', 'pending', 'completed', 'in_progress',
    'version', 'revision', 'release', 'build', 'tag',
    'url', 'uri', 'path', 'link', 'reference'
}

# Data types that often indicate sensitivity
SENSITIVE_DATA_TYPES = {
    'string', 'varchar', 'text', 'char', 'nvarchar', 'nchar'
}

# Data types that often indicate non-sensitive data
NONSENSITIVE_DATA_TYPES = {
    'int', 'integer', 'bigint', 'smallint', 'float', 'double',
    'decimal', 'numeric', 'money', 'date', 'time', 'timestamp',
    'boolean', 'bool', 'bit', 'binary'
}


def extract_text_features(text: str) -> set:
    """Extract normalized keywords from text."""
    if not text:
        return set()
    
    # Convert to lowercase and split on non-alphanumeric characters
    text = str(text).lower()
    words = re.findall(r'[a-z0-9_]+', text)
    return set(words)


def analyze_column_sensitivity(column_name: str, description: str, data_type: str) -> str:
    """
    Intelligently analyze column to determine sensitivity using heuristics.
    
    Strategy:
    1. Extract keywords from column name and description
    2. Check against HS, SE, NS keyword dictionaries
    3. Factor in data type
    4. Return highest sensitivity found, default to SE (70% probability)
    
    Args:
        column_name: SAP column name
        description: Column description/text
        data_type: Column data type
        
    Returns:
        Sensitivity level: 'hs', 'se', or 'ns'
    """
    # Extract features
    name_features = extract_text_features(column_name)
    desc_features = extract_text_features(description)
    all_features = name_features | desc_features
    
    # Normalize data type
    dtype = str(data_type).lower() if data_type else ''
    
    # Check for HIGHLY SENSITIVE matches
    hs_matches = len(all_features & HS_KEYWORDS)
    if hs_matches > 0:
        return 'hs'
    
    # Check for SENSITIVE matches
    se_matches = len(all_features & SE_KEYWORDS)
    if se_matches > 0:
        return 'se'
    
    # Check for NON-SENSITIVE matches
    ns_matches = len(all_features & NS_KEYWORDS)
    if ns_matches > 0:
        return 'ns'
    
    # Data type heuristics
    if any(dt in dtype for dt in SENSITIVE_DATA_TYPES):
        # String types are often sensitive unless proven otherwise
        return 'se'
    
    if any(dt in dtype for dt in NONSENSITIVE_DATA_TYPES):
        # Numeric/date types are usually non-sensitive
        return 'ns'
    
    # Default: weighted by probability distribution
    # If no keywords found, use 70% probability for SE
    return 'se'


def analyze_column_sensitivity_with_reason(
    column_name: str,
    description: str,
    data_type: str
) -> Tuple[str, str]:
    """
    Analyze column sensitivity and return a short reason for the decision.
    """
    name_features = extract_text_features(column_name)
    desc_features = extract_text_features(description)
    all_features = name_features | desc_features

    dtype = str(data_type).lower() if data_type else ''

    hs_matches = sorted(all_features & HS_KEYWORDS)
    if hs_matches:
        return 'hs', f"hs keyword match: {', '.join(hs_matches)}"

    se_matches = sorted(all_features & SE_KEYWORDS)
    if se_matches:
        return 'se', f"se keyword match: {', '.join(se_matches)}"

    ns_matches = sorted(all_features & NS_KEYWORDS)
    if ns_matches:
        return 'ns', f"ns keyword match: {', '.join(ns_matches)}"

    if any(dt in dtype for dt in SENSITIVE_DATA_TYPES):
        return 'se', f"data type heuristic: {dtype or 'string'}"

    if any(dt in dtype for dt in NONSENSITIVE_DATA_TYPES):
        return 'ns', f"data type heuristic: {dtype or 'numeric'}"

    return 'se', "default: se"


def extract_column_sensitivity(column_meta: dict) -> str:
    """
    Extract sensitivity level from column metadata using intelligent heuristics.
    
    Analyzes:
    - Column name
    - Description/label
    - Data type
    
    Returns 'hs', 'se', 'ns', or None if insufficient data.
    """
    if not isinstance(column_meta, dict):
        return None
    
    # Extract common field names for analysis
    name_candidates = ['name', 'field', 'column', 'column_name', 'field_name']
    desc_candidates = ['description', 'desc', 'label', 'comment', 'note', 'documentation']
    type_candidates = ['type', 'data_type', 'datatype', 'dtype', 'field_type']
    
    column_name = ''
    description = ''
    data_type = ''
    
    # Try to extract column name
    for key in name_candidates:
        if key in column_meta:
            column_name = str(column_meta[key])
            break
    
    # Try to extract description
    for key in desc_candidates:
        if key in column_meta:
            description = str(column_meta[key])
            break
    
    # Try to extract data type
    for key in type_candidates:
        if key in column_meta:
            data_type = str(column_meta[key])
            break
    
    # If we have at least column name or description, analyze it
    if column_name or description:
        return analyze_column_sensitivity(column_name, description, data_type)
    
    return None


def extract_column_sensitivity_with_reason(column_meta: dict) -> Tuple[Optional[str], Optional[str]]:
    """
    Extract sensitivity and reason from column metadata.
    """
    if not isinstance(column_meta, dict):
        return None, None

    name_candidates = ['name', 'field', 'column', 'column_name', 'field_name']
    desc_candidates = ['description', 'desc', 'label', 'comment', 'note', 'documentation']
    type_candidates = ['type', 'data_type', 'datatype', 'dtype', 'field_type']

    column_name = ''
    description = ''
    data_type = ''

    for key in name_candidates:
        if key in column_meta:
            column_name = str(column_meta[key])
            break

    for key in desc_candidates:
        if key in column_meta:
            description = str(column_meta[key])
            break

    for key in type_candidates:
        if key in column_meta:
            data_type = str(column_meta[key])
            break

    if column_name or description:
        return analyze_column_sensitivity_with_reason(column_name, description, data_type)

    return None, None


def detect_table_sensitivity_with_reasons(mapping_json: dict) -> Tuple[str, Dict[str, Dict[str, str]]]:
    """
    Detect overall table sensitivity and return per-column reasons.
    """
    sensitivities_found = {
        'hs': {},
        'se': {},
        'ns': {}
    }

    if not isinstance(mapping_json, dict):
        return 'se', sensitivities_found

    def record_reason(col_name: str, sensitivity: Optional[str], reason: Optional[str]) -> None:
        if not sensitivity or sensitivity not in sensitivities_found or not reason:
            return
        if col_name not in sensitivities_found[sensitivity]:
            sensitivities_found[sensitivity][col_name] = reason

    if 'column_mappings' in mapping_json and isinstance(mapping_json['column_mappings'], dict):
        for sap_col, meta in mapping_json['column_mappings'].items():
            sensitivity, reason = extract_column_sensitivity_with_reason(meta)
            record_reason(sap_col, sensitivity, reason)

    if 'columns' in mapping_json and isinstance(mapping_json['columns'], list):
        for col in mapping_json['columns']:
            col_name = col.get('name', col.get('field', str(col)))
            sensitivity, reason = extract_column_sensitivity_with_reason(col)
            record_reason(col_name, sensitivity, reason)

    if 'banner_data' in mapping_json and isinstance(mapping_json['banner_data'], dict):
        for _banner_name, banner_info in mapping_json['banner_data'].items():
            if 'Columns' in banner_info and isinstance(banner_info['Columns'], list):
                for col in banner_info['Columns']:
                    col_name = col.get('name', col.get('field', str(col)))
                    sensitivity, reason = extract_column_sensitivity_with_reason(col)
                    record_reason(col_name, sensitivity, reason)

    if sensitivities_found['hs']:
        return 'hs', sensitivities_found
    if sensitivities_found['se']:
        return 'se', sensitivities_found
    if sensitivities_found['ns']:
        return 'ns', sensitivities_found

    return 'se', sensitivities_found


def detect_table_sensitivity(mapping_json: dict) -> str:
    """
    Detect overall table sensitivity from mapping JSON using intelligent heuristics.
    """
    sensitivity, _ = detect_table_sensitivity_with_reasons(mapping_json)
    return sensitivity


def detect_all_table_sensitivities(parsed_se15_dir: str, log_hs_reasons: bool = False) -> Dict[str, str]:
    """
    Detect sensitivity for all tables in the Parsed_SE15_Files directory.
    
    Uses intelligent heuristics based on:
    - Column names and descriptions (keyword matching)
    - Data types
    - Probability distribution (70% SE, 25% NS, 5% HS)
    
    Args:
        parsed_se15_dir: Path to output/Parsed_SE15_Files directory
        
    Returns:
        Dict mapping table_name -> sensitivity level
        Example: {'A071': 'hs', 'MBEW': 'se', 'DD04T': 'ns'}
    """
    sensitivities = {}
    base_path = Path(parsed_se15_dir)
    
    if not base_path.exists():
        return sensitivities
    
    
    # Iterate through each table directory
    for table_dir in sorted(base_path.iterdir()):
        if not table_dir.is_dir():
            continue
        
        table_name = table_dir.name
        mapping_file = table_dir / f"{table_name}_mapping.json"
        
        if not mapping_file.exists():
            sensitivities[table_name] = 'ns'
            continue
        
        try:
            with open(mapping_file, 'r') as f:
                mapping_json = json.load(f)
            
            sensitivity, reasons = detect_table_sensitivity_with_reasons(mapping_json)
            sensitivities[table_name] = sensitivity
            
            # Get descriptive label
            if log_hs_reasons and sensitivity == 'hs':
                hs_reasons = reasons.get('hs', {})
                items = sorted(hs_reasons.items())
                max_items = 10
                detail_items = items[:max_items]
                details = '; '.join([f"{col}: {reason}" for col, reason in detail_items])
                suffix = '' if len(items) <= max_items else f" (+{len(items) - max_items} more)"
                print(f"[HS] {table_name} -> {details}{suffix}")
            
            
        except Exception as e:
            sensitivities[table_name] = 'se'  # Default to SE on error
    
    
    # Summary statistics
    hs_count = sum(1 for s in sensitivities.values() if s == 'hs')
    se_count = sum(1 for s in sensitivities.values() if s == 'se')
    ns_count = sum(1 for s in sensitivities.values() if s == 'ns')
    total = len(sensitivities)
    
    
    return sensitivities


def get_table_sensitivity(table_name: str, sensitivities_map: Dict[str, str]) -> str:
    """
    Get sensitivity for a specific table from the detection map.
    
    Args:
        table_name: SAP table name
        sensitivities_map: Dict from detect_all_table_sensitivities()
        
    Returns:
        Sensitivity level: 'hs', 'se', or 'ns'
    """
    return sensitivities_map.get(table_name, 'ns')
