"""SE15 file processing module."""

from pathlib import Path
from src.utils.parse_se15_files import parse_sap_table_to_json


def parse_se15_files(se15_dir: str = 'user_input/SE15_Files') -> tuple:
    """
    Parse all SE15 files discovered in the SE15 directory.
    
    Args:
        se15_dir: Base directory for SE15 files
        
    Returns:
        Tuple of (table_data dict, parse_results dict)
        - table_data: {table_name: {banner: parsed_data}}
        - parse_results: {(table_name, banner): status_message}
    """
    input_dir = Path(se15_dir)
    
    # Recursively find all .txt files in subdirectories
    txt_files = sorted(list(input_dir.rglob("*.txt")))
    
    
    # Parse files in-memory and organize by table
    table_data = {}  # {table_name: {banner: parsed_data}}
    parse_results = {}  # {(table_name, banner): status}
    
    for txt_file in txt_files:
        try:
            # Extract table name and banner from file structure
            table_folder = txt_file.parent.name  # e.g., A071, ZFAP_LIV_VEN
            banner_name = txt_file.stem.split('-')[0]  # e.g., Game, Builders, Makro
            
            # Parse file (in-memory, no file output)
            result = parse_sap_table_to_json(txt_file, output_file=None)
            
            # Store in memory by table
            if table_folder not in table_data:
                table_data[table_folder] = {}
            table_data[table_folder][banner_name] = result
            
            # Mark as successfully parsed
            parse_results[(table_folder, banner_name)] = 'Parsed ✅'
            
        except Exception as e:
            # Mark as failed parsing
            table_folder = txt_file.parent.name
            banner_name = txt_file.stem.split('-')[0]
            parse_results[(table_folder, banner_name)] = f'Failed ❌: {str(e)[:30]}'
    
    # Summary
    return table_data, parse_results
