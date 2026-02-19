"""Convert CCM JSON files to YAML format."""

import json
import yaml
from pathlib import Path
from typing import Dict, Any


class QuotedStringDumper(yaml.SafeDumper):
    """Custom YAML dumper that quotes all strings."""
    pass


def quoted_str_representer(dumper, data):
    """Represent strings with quotes."""
    if '\n' in data or ':' in data or '{' in data:
        return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='"')
    return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='"')


QuotedStringDumper.add_representer(str, quoted_str_representer)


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
                # For columnMapping, convert dict to JSON string
                default_val = json.dumps(prop_value, separators=(', ', ': '))
            else:
                default_val = str(prop_value)
            
            yml_structure[table_name]['properties'][prop_key] = {
                'description': '',
                'type': 'STRING',
                'kind': 'SINGLE',
                'defaultValue': default_val
            }
    
    return yml_structure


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
            
            # Write YAML file with custom representer for clean output
            with open(yml_file, 'w', encoding='utf-8') as f:
                yaml.dump(
                    yml_structure,
                    f,
                    Dumper=QuotedStringDumper,
                    default_flow_style=False,
                    sort_keys=False,
                    allow_unicode=True,
                    width=1000  # Prevent line wrapping on long defaultValue
                )
            
            results[str(json_file)] = f"✅ Created: {yml_file}"
            # print(f"✅ Generated YAML: {yml_file}")
            
        except Exception as e:
            results[str(json_file)] = f"❌ Failed: {str(e)[:100]}"
            # print(f"❌ Failed to process {json_file}: {str(e)}")
    
    return results


if __name__ == '__main__':
    import sys
    
    ccm_dir = sys.argv[1] if len(sys.argv) > 1 else 'output/ccm_config'
    results = generate_yml_files(ccm_dir)
    
    # Summary
    successful = sum(1 for v in results.values() if '✅' in v)
    failed = sum(1 for v in results.values() if '❌' in v)
    print(f"\n📊 Summary: {successful} ✅ | {failed} ❌")
