"""Data loading module - handles CSV input and file discovery."""

import os
from pathlib import Path
import pandas as pd


def load_ingestion_data(csv_path: str = 'user_input/Table Ingestion.csv') -> pd.DataFrame:
    """
    Load user ingestion data from CSV file.
    
    Args:
        csv_path: Path to the ingestion CSV file
        
    Returns:
        DataFrame with ingestion data
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Ingestion CSV not found: {csv_path}")
    
    df = pd.read_csv(csv_path)
    print(f"✅ Loaded ingestion data: {len(df)} records from {csv_path}")
    return df.copy()


def check_se15_files(df: pd.DataFrame, se15_base_dir: str = 'user_input/SE15_Files') -> pd.DataFrame:
    """
    Check if SE15 files exist for each SAP table in the dataframe.
    
    Args:
        df: Input dataframe with SAP table information
        se15_base_dir: Base directory for SE15 files
        
    Returns:
        DataFrame with added SE15_Files_Path and SE_File_Status columns
    """
    df = df.copy()
    
    # Prepare SE15 file paths
    df['SE15_Files_Path'] = (
        se15_base_dir + '/' + 
        df['SAP Table Name'] + '/' + 
        df['Banner'] + '-' + df['SAP Table Name'] + '.txt'
    )
    
    # Check file existence
    df['SE_File_Status'] = df['SE15_Files_Path'].apply(
        lambda path: 'Present' if os.path.exists(path) else 'Not Present'
    )
    
    print(f"✅ SE15 file status checked for {len(df)} records")
    return df


def filter_missing_se15(df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter out records where SE15 files are not present.
    
    Args:
        df: Input dataframe with SE_File_Status column
        
    Returns:
        Filtered dataframe with only records having Present SE15 files
    """
    df = df.copy()
    
    not_present = df[df['SE_File_Status'] == 'Not Present']
    not_present_count = len(not_present)
    
    if not_present_count > 0:
        print(f"\n⚠️  WARNING: {not_present_count} records have SE15 file NOT PRESENT")
        print("\nRecords to be excluded from further processing:")
        print(not_present[['SAP Table Name', 'Banner', 'SE_File_Status']])
        print("\n" + "-" * 110)
    
    # Filter to keep only Present records
    df_filtered = df[df['SE_File_Status'] == 'Present'].copy()
    
    print(f"\n✅ Processing will continue for {len(df_filtered)} records with Present SE15 files")
    return df_filtered


def discover_se15_files(se15_dir: str = 'user_input/SE15_Files') -> list:
    """
    Discover all SE15 .txt files in the SE15 directory.
    
    Args:
        se15_dir: Base directory for SE15 files
        
    Returns:
        Sorted list of SE15 .txt file paths
    """
    se15_path = Path(se15_dir)
    
    if not se15_path.exists():
        raise FileNotFoundError(f"SE15 directory not found: {se15_dir}")
    
    txt_files = sorted(list(se15_path.rglob("*.txt")))
    print(f"✅ Discovered {len(txt_files)} SE15 files")
    
    return txt_files
