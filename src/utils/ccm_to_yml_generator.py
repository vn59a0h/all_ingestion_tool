"""Convert CCM JSON files to YAML format."""

import json
import yaml
import re
from pathlib import Path
from typing import Dict, Any


def json_to_yml_structure(json_data: Dict[str, Any], table_name: str) -> Dict[str, Any]:
    """
    Convert JSON CCM data to YAML structure.
    
    Args:
        json_data: Dictionary loaded from JSON file
        table_name: Name of the table (used as root key)
    
    Returns:
        Dictionary ready to be serialized as YAML
    """
    # Build YAML structure
    yml_structure = {
        table_name: {
            'description': '',
            'resolutionPaths': [
                {'default': '/envProfile/envName'}
            ],
            'properties': {}
        }
    }
    
    # Extract each property and format for YAML
    property_keys = [
        'columnMapping', 'dataSensitivity', 'dlSchemaName', 'dlTableName',
        'icdsTableName', 'keyPreCombine', 'keyPrimaryKey', 'tableLoadType',
        'targetCatalogBucket'
    ]
    
    for prop_key in property_keys:
        if prop_key in json_data:
            prop_value = json_data[prop_key]
            
            # Convert to proper format
            if isinstance(prop_value, dict):
                # For columnMapping, convert dict to JSON string (compact, no spaces)
                default_val = json.dumps(prop_value, separators=(',', ':'))
            else:
                default_val = str(prop_value)
            
            yml_structure[table_name]['properties'][prop_key] = {
                'description': '',
                'type': 'STRING',
                'kind': 'SINGLE',
                'defaultValue': default_val
            }
    
    return yml_structure


def fix_yaml_keys(yaml_content: str) -> str:
    """
    Post-process YAML to remove quotes from keys only.
    Keeps quotes on values.
    """
    lines = yaml_content.split('\n')
    fixed_lines = []
    
    for line in lines:
        # Match quoted keys: "key":
        # Replace with unquoted: key:
        line = re.sub(r'^\s*"([^"]+)":\s*', r'\1: ', line)
        fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)


def generate_yml_files(ccm_base_dir: str):
    """
    Scan CCM config directory for JSON files and generate corresponding YAML files.
    
    Args:
        ccm_base_dir: Base directory containing CCM configs (e.g., output/ccm_config)
    """
    ccm_path = Path(ccm_base_dir)
    
    if not ccm_path.exists():
        print(f"❌ CCM directory not found: {ccm_base_dir}")
        return {}
    
    results = {}
    
    # Find all JSON files recursively
    for json_file in ccm_path.rglob('*.json'):
        try:
            # Read JSON
            with open(json_file, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            
            # Extract table name from JSON or filename
            table_name = json_data.get('tableName') or json_file.stem
            
            # Convert to YAML structure
            yml_structure = json_to_yml_structure(json_data, table_name)
            
            # Create corresponding YAML file
            yml_file = json_file.with_suffix('.yml')
            
            # Dump to string first
            yaml_str = yaml.dump(
                yml_structure,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
                width=1000
            )
            
            # Post-process to remove quotes from keys
            yaml_str = fix_yaml_keys(yaml_str)
            
            # Write to file
            with open(yml_file, 'w', encoding='utf-8') as f:
                f.write(yaml_str)
            
            results[str(json_file)] = f"✅ Created: {yml_file}"
            
        except Exception as e:
            results[str(json_file)] = f"❌ Failed: {str(e)[:100]}"
            # print(f"❌ Failed to process {json_file}: {str(e)}")
    
    return results


def generate_consolidated_yml_by_banner(ccm_base_dir: str) -> Dict[str, str]:
    """
    Generate consolidated YAML files grouped by banner.
    Creates one YAML file per banner containing all tables for that banner.
    
    Args:
        ccm_base_dir: Base directory containing CCM configs (e.g., output/ccm_config)
    
    Returns:
        Dictionary mapping banner to status
    """
    ccm_path = Path(ccm_base_dir)
    
    if not ccm_path.exists():
        print(f"❌ CCM directory not found: {ccm_base_dir}")
        return {}
    
    # Group JSON configs by banner
    banner_tables = {}  # banner -> {table_name -> yml_structure}
    
    for json_file in ccm_path.rglob('*.json'):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            
            banner = json_data.get('Banner', 'Unknown')
            table_name = json_data.get('SAP_Table_Name', json_file.stem)
            
            # Extract table suffix (e.g., "A071" from "Makro-A071.json")
            yml_table_key = f"{table_name}"
            
            if banner not in banner_tables:
                banner_tables[banner] = {}
            
            # Convert to YAML structure for this table
            yml_structure = json_to_yml_structure(json_data, yml_table_key)
            
            # Merge into banner's consolidated structure
            banner_tables[banner][yml_table_key] = yml_structure[yml_table_key]
            
        except Exception as e:
            print(f"⚠️  Skipped {json_file}: {str(e)[:80]}")
    
    # Write consolidated YAML files for each banner
    results = {}
    for banner, tables_dict in banner_tables.items():
        try:
            # Create consolidated structure (tables directly without banner wrapper)
            consolidated_yml = {}
            for table_key, table_structure in sorted(tables_dict.items()):
                consolidated_yml[table_key] = table_structure
            
            # Write to file at ccm_base_dir
            output_file = ccm_path / f"{banner}-CCM-Config.yml"
            
            # Dump YAML
            yaml_str = yaml.dump(
                consolidated_yml,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
                width=1000
            )
            
            # Post-process to remove quotes from keys
            yaml_str = fix_yaml_keys(yaml_str)
            
            # Write to file
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(yaml_str)
            
            results[banner] = f"✅ Created: {output_file}"
            print(f"✅ Generated consolidated YAML: {output_file}")
            
        except Exception as e:
            results[banner] = f"❌ Failed: {str(e)[:100]}"
            print(f"❌ Failed for banner {banner}: {str(e)}")
    
    return results


if __name__ == '__main__':
    import sys
    
    ccm_dir = sys.argv[1] if len(sys.argv) > 1 else 'output/ccm_config'
    results = generate_yml_files(ccm_dir)
    
    # Summary
    successful = sum(1 for v in results.values() if '✅' in v)
    failed = sum(1 for v in results.values() if '❌' in v)
    print(f"\n📊 Summary: {successful} ✅ | {failed} ❌")
