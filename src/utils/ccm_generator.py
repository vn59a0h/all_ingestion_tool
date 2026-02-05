"""
CCM Configuration Generator Module

This module handles the generation of CCM (Common Configuration Management)
configuration files for deployment on Azure data platforms.
"""

import json
from pathlib import Path


def get_banner_prefix(banner_name):
    """
    Get the prefix for dlTableName based on banner.
    
    Args:
        banner_name: Banner name (e.g., 'Game', 'Builders', 'Makro')
    
    Returns:
        Prefix string (e.g., 'mdd', 'msb', 'mak')
    """
    banner_prefixes = {
        'Game': 'mdd',
        'Builders': 'msb',
        'Makro': 'mak'
    }
    return banner_prefixes.get(banner_name, banner_name.lower()[:3])


def generate_ccm_configs(mapping_dir, output_dir):
    """
    Generate CCM configuration files for all tables and banners.
    
    Args:
        mapping_dir: Path to directory containing mapping JSON files
        output_dir: Path to directory where CCM configs will be saved
    
    Returns:
        List of dicts containing generation results:
        [{
            'banner': 'Game',
            'table': 'A071',
            'file': 'Game-A071.json',
            'folder': 'A071',
            'columns': 15,
            'primary_keys': 3
        }, ...]
    """
    mapping_dir = Path(mapping_dir)
    output_base = Path(output_dir)
    
    # Find all mapping files
    mapping_files = list(mapping_dir.rglob("*_mapping.json"))
    
    print(f"📂 Found {len(mapping_files)} mapping files")
    print(f"{'='*80}\n")
    
    generated_configs = []
    
    for mapping_file in sorted(mapping_files):
        try:
            # Read mapping file
            with open(mapping_file, 'r') as f:
                mapping_data = json.load(f)
            
            table_name = mapping_data['source_table']
            target_table = mapping_data['target_table']
            column_mappings = mapping_data['column_mappings']
            banner_data = mapping_data['banner_data']
            
            print(f"📋 Processing Table: {table_name} ({target_table})")
            
            # Create table-specific folder
            table_output_dir = output_base / table_name
            table_output_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate CCM config for each banner
            for banner, data in sorted(banner_data.items()):
                # Get banner prefix
                banner_prefix = get_banner_prefix(banner)
                
                # Build dlTableName
                dl_table_name = f"{banner_prefix}_{target_table}"
                
                # Build columnMapping (source -> target)
                col_mapping = {}
                for source_col, col_info in column_mappings.items():
                    col_mapping[source_col] = col_info['target_name']
                
                # Add DS_LOAD_START_TS
                col_mapping["DS_LOAD_START_TS"] = "ds_load_ts"
                
                # Extract primary keys (is_key = True)
                primary_keys = []
                for source_col, col_info in sorted(column_mappings.items()):
                    if col_info['is_key'] == 'True' or col_info['is_key'] == True:
                        primary_keys.append(col_info['target_name'])
                
                # Build keyPrimaryKey (comma-separated)
                key_primary_key = ','.join(primary_keys)
                
                # Build icdsTableName
                icds_table_name = f"{banner.lower()}.ecc.{table_name}"
                
                # Build CCM config
                ccm_config = {
                    "Banner": banner,
                    "SAP_Table_Name": table_name,
                    "columnMapping": col_mapping,
                    "dataSensitivity": "se",
                    "dlSchemaName": "sa_mdse_dl_secure",
                    "dlTableName": dl_table_name,
                    "icdsTableName": icds_table_name,
                    "keyPreCombine": "ds_load_ts",
                    "keyPrimaryKey": key_primary_key,
                    "tableLoadType": "incremental",
                    "targetCatalogBucket": f"gs://nan/{dl_table_name}"
                }
                
                # Save CCM config in table-specific folder
                output_file = table_output_dir / f"{banner}-{table_name}.json"
                with open(output_file, 'w') as f:
                    json.dump(ccm_config, f, indent=4, ensure_ascii=False)
                
                generated_configs.append({
                    'banner': banner,
                    'table': table_name,
                    'file': output_file.name,
                    'folder': table_name,
                    'columns': len(col_mapping),
                    'primary_keys': len(primary_keys)
                })
                
                print(f"  ✅ {banner:10} → {table_name}/{output_file.name:30} ({len(col_mapping)} cols, {len(primary_keys)} keys)")
            
            print()
            
        except Exception as e:
            print(f"  ❌ Error processing {mapping_file.name}: {e}")
            print()
    
    # Print summary
    print(f"\n{'='*80}")
    print(f"✅ Generated {len(generated_configs)} CCM config files")
    print(f"📁 Saved to: {output_base}/")
    print(f"\n📂 Folder Structure:")
    print(f"   output/ccm_config/")
    for table in sorted(set(c['table'] for c in generated_configs)):
        banners = [c['banner'] for c in generated_configs if c['table'] == table]
        print(f"   ├── {table}/")
        for banner in sorted(banners):
            print(f"   │   ├── {banner}-{table}.json")
    print(f"\nSummary:")
    print(f"  Total configs: {len(generated_configs)}")
    print(f"  Banners: {len(set(c['banner'] for c in generated_configs))}")
    print(f"  Tables: {len(set(c['table'] for c in generated_configs))}")
    
    return generated_configs
