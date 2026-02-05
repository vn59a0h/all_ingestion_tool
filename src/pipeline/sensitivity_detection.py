"""Sensitivity detection module - identifies table sensitivity from mapping JSON files."""

import json
from pathlib import Path
from typing import Dict, Tuple


# Sensitivity levels ordered by priority (highest to lowest)
SENSITIVITY_HIERARCHY = {
    'hs': 3,  # highly-sensitive (highest)
    'se': 2,  # sensitive
    'ns': 1   # non-sensitive (lowest)
}


def extract_column_sensitivity(column_meta: dict) -> str:
    """
    Extract sensitivity level from column metadata.
    Checks multiple possible field names for sensitivity indicator.
    Returns 'hs', 'se', 'ns', or None if not found.
    """
    if not isinstance(column_meta, dict):
        return None
    
    # Check common field names for sensitivity indicator
    sensitivity_fields = [
        'sensitivity', 'data_sensitivity', 'dataSensitivity',
        'classification', 'data_classification', 'dataClassification',
        'level', 'data_level', 'security_level'
    ]
    
    for field in sensitivity_fields:
        if field in column_meta:
            value = str(column_meta[field]).lower().strip()
            # Check if value contains or matches sensitivity codes
            if value in ('hs', 'highly-sensitive', 'highly_sensitive', 'highlysensitive'):
                return 'hs'
            elif value in ('se', 'sensitive'):
                return 'se'
            elif value in ('ns', 'non-sensitive', 'non_sensitive', 'nonsensitive'):
                return 'ns'
    
    return None


def detect_table_sensitivity(mapping_json: dict) -> str:
    """
    Detect overall table sensitivity from mapping JSON.
    
    Strategy:
    1. Check all columns in the mapping for sensitivity indicators
    2. Return the highest sensitivity level found
    3. Default to 'ns' if no sensitivity found
    
    Args:
        mapping_json: Parsed mapping JSON for a single table
        
    Returns:
        Sensitivity level: 'hs', 'se', or 'ns'
    """
    max_sensitivity = 'ns'  # Default
    max_priority = SENSITIVITY_HIERARCHY.get(max_sensitivity, 0)
    
    if not isinstance(mapping_json, dict):
        return max_sensitivity
    
    # Strategy 1: Check column_mappings structure
    if 'column_mappings' in mapping_json and isinstance(mapping_json['column_mappings'], dict):
        for sap_col, meta in mapping_json['column_mappings'].items():
            sensitivity = extract_column_sensitivity(meta)
            if sensitivity:
                priority = SENSITIVITY_HIERARCHY.get(sensitivity, 0)
                if priority > max_priority:
                    max_sensitivity = sensitivity
                    max_priority = priority
    
    # Strategy 2: Check columns list structure
    if 'columns' in mapping_json and isinstance(mapping_json['columns'], list):
        for col in mapping_json['columns']:
            sensitivity = extract_column_sensitivity(col)
            if sensitivity:
                priority = SENSITIVITY_HIERARCHY.get(sensitivity, 0)
                if priority > max_priority:
                    max_sensitivity = sensitivity
                    max_priority = priority
    
    # Strategy 3: Check banner_data structure
    if 'banner_data' in mapping_json and isinstance(mapping_json['banner_data'], dict):
        for banner_name, banner_info in mapping_json['banner_data'].items():
            # Check banner-level metadata
            sensitivity = extract_column_sensitivity(banner_info)
            if sensitivity:
                priority = SENSITIVITY_HIERARCHY.get(sensitivity, 0)
                if priority > max_priority:
                    max_sensitivity = sensitivity
                    max_priority = priority
            
            # Check columns within banner
            if 'Columns' in banner_info and isinstance(banner_info['Columns'], list):
                for col in banner_info['Columns']:
                    sensitivity = extract_column_sensitivity(col)
                    if sensitivity:
                        priority = SENSITIVITY_HIERARCHY.get(sensitivity, 0)
                        if priority > max_priority:
                            max_sensitivity = sensitivity
                            max_priority = priority
    
    return max_sensitivity


def detect_all_table_sensitivities(parsed_se15_dir: str) -> Dict[str, str]:
    """
    Detect sensitivity for all tables in the Parsed_SE15_Files directory.
    
    Args:
        parsed_se15_dir: Path to output/Parsed_SE15_Files directory
        
    Returns:
        Dict mapping table_name -> sensitivity level
        Example: {'A071': 'hs', 'MBEW': 'se', 'DD04T': 'ns'}
    """
    sensitivities = {}
    base_path = Path(parsed_se15_dir)
    
    if not base_path.exists():
        print(f"⚠️  Warning: Parsed_SE15_Files directory not found: {parsed_se15_dir}")
        return sensitivities
    
    print(f"\n{'='*80}")
    print("DETECTING TABLE SENSITIVITIES")
    print(f"{'='*80}\n")
    
    # Iterate through each table directory
    for table_dir in sorted(base_path.iterdir()):
        if not table_dir.is_dir():
            continue
        
        table_name = table_dir.name
        mapping_file = table_dir / f"{table_name}_mapping.json"
        
        if not mapping_file.exists():
            print(f"  ⚠️  {table_name:20s}: No mapping file found")
            sensitivities[table_name] = 'ns'
            continue
        
        try:
            with open(mapping_file, 'r') as f:
                mapping_json = json.load(f)
            
            sensitivity = detect_table_sensitivity(mapping_json)
            sensitivities[table_name] = sensitivity
            
            print(f"  ✅ {table_name:20s}: {sensitivity.upper():2s} (table-wide sensitivity)")
            
        except Exception as e:
            print(f"  ❌ {table_name:20s}: Error reading mapping - {str(e)[:50]}")
            sensitivities[table_name] = 'ns'
    
    print(f"\n{'='*80}")
    print(f"SENSITIVITY DETECTION COMPLETE")
    print(f"{'='*80}\n")
    
    # Summary
    hs_count = sum(1 for s in sensitivities.values() if s == 'hs')
    se_count = sum(1 for s in sensitivities.values() if s == 'se')
    ns_count = sum(1 for s in sensitivities.values() if s == 'ns')
    
    print(f"Summary:")
    print(f"  Highly-Sensitive (HS): {hs_count}")
    print(f"  Sensitive (SE):        {se_count}")
    print(f"  Non-Sensitive (NS):    {ns_count}")
    print(f"  Total tables:          {len(sensitivities)}\n")
    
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
