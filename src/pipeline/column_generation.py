"""Column generation module - derives operational columns from dataframe."""

import pandas as pd
from config.settings import BANNER_CODE_MAP, LOAD_TYPE_ABBREV


def get_op_company_code(banner: str) -> str:
    """
    Convert banner name to operational company code.
    
    Args:
        banner: Banner name (Game, Makro, Builders, Massmart, etc.)
        
    Returns:
        Company code (MDD, MAK, MSB, MM, UNK)
    """
    if pd.isna(banner):
        return 'UNK'
    return BANNER_CODE_MAP.get(str(banner).strip(), 'UNK')


def abbreviate_load_type(load_val: str) -> str:
    """
    Abbreviate load type to standard code.
    
    Args:
        load_val: Load type string (incremental, full, etc.)
        
    Returns:
        Abbreviated load type (INC, FULL, etc.)
    """
    if pd.isna(load_val):
        return 'INC'
    
    s = str(load_val).strip().lower()
    
    if s.startswith('inc'):
        return 'INC'
    if s.startswith('full'):
        return 'FULL'
    
    # Check abbreviations map
    return LOAD_TYPE_ABBREV.get(s, s.upper())


def generate_dag_name(row: pd.Series) -> str:
    """
    Generate DAG filename from row data.
    
    Format: INTLDLDAT-SA{OPCODE}-{LOAD_TYPE}-{SCHEMA}-{TABLE}.PY
    
    Args:
        row: DataFrame row with banner, load type, schema, table info
        
    Returns:
        Generated DAG filename
    """
    # Op company code
    op_code = get_op_company_code(row.get('Banner'))
    
    # Load type: prefer enriched CCM column, then ingestion column
    load_src = row.get('tableLoadType') if pd.notna(row.get('tableLoadType')) else row.get('Load Type')
    load_abbrev = abbreviate_load_type(load_src)
    
    # Schema: required from dlSchemaName
    if pd.notna(row.get('dlSchemaName')) and str(row.get('dlSchemaName')).strip() != '':
        schema = str(row.get('dlSchemaName')).upper()
    else:
        raise ValueError("dlSchemaName is required for DAG generation")
    
    # DL table name: from CCM if available, else derive from op code + SAP name as last resort
    if pd.notna(row.get('dlTableName')) and str(row.get('dlTableName')).strip() != '':
        dl_table = str(row.get('dlTableName')).upper()
    else:
        # Fallback only if dlTableName wasn't populated by CCM enrichment
        sap = row.get('SAP Table Name') or 'UNKNOWN'
        dl_table = f"{op_code}_{str(sap).upper()}"
    
    # Build DAG name in ALL CAPS (except .py extension which is lowercase)
    dag_name = f"INTLDLDAT-SA{op_code}-{load_abbrev}-{schema}-{dl_table}".upper()+".py"
    return dag_name


def generate_sql_file_name(row: pd.Series) -> str:
    """
    Generate SQL filename from row data.
    
    Format: {dl_table_name}.sql or {op_code}_{sap_table_name}.sql
    
    Args:
        row: DataFrame row with table name info
        
    Returns:
        Generated SQL filename
    """
    if pd.notna(row.get('dlTableName')) and str(row.get('dlTableName')).strip() != '':
        sql_file = f"{str(row.get('dlTableName')).lower()}.sql"
    else:
        # Fallback: derive from op code + SAP table name if dlTableName wasn't enriched
        sap = row.get('SAP Table Name') or 'UNKNOWN'
        op_code = get_op_company_code(row.get('Banner'))
        sql_file = f"{op_code}_{str(sap).lower()}.sql"
    
    return sql_file


def populate_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Populate derived column names in dataframe.
    
    Adds columns: opCompnyCode, DAG_Name, SQL_FILE
    
    Args:
        df: Input dataframe
        
    Returns:
        DataFrame with populated column names
    """
    df = df.copy()
    
    
    # Generate opCompnyCode
    df['opCompnyCode'] = df['Banner'].apply(get_op_company_code)
    
    # Generate DAG_Name
    df['DAG_Name'] = df.apply(generate_dag_name, axis=1)
    
    # Generate SQL_FILE
    df['SQL_FILE'] = df.apply(generate_sql_file_name, axis=1)
    
    return df
