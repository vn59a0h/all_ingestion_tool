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
    df.columns = [str(c).strip() for c in df.columns]
    
    # Map CSV column names to internal pipeline names
    column_mapping = {'Business Domain': 'businessDomain', 'Source System': 'sourceSystem'}
    df = df.rename(columns=column_mapping)
    
    # Extract short domain code from "Merchandise (mdse)" format
    def extract_domain_code(value):
        """Extract the domain code from format like 'Merchandise (mdse)'"""
        if pd.isna(value):
            return None
        value_str = str(value).strip()
        # Extract text inside parentheses
        if '(' in value_str and ')' in value_str:
            code = value_str.split('(')[1].split(')')[0].strip()
            return code
        return value_str.lower()
    
    df['businessDomainCode'] = df['businessDomain'].apply(extract_domain_code)
    
    # Normalize Source System to uppercase
    if 'sourceSystem' in df.columns:
        df['sourceSystem'] = df['sourceSystem'].astype(str).str.strip().str.upper()
    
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
        pass
    
    # Filter to keep only Present records
    df_filtered = df[df['SE_File_Status'] == 'Present'].copy()
    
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
    return txt_files
