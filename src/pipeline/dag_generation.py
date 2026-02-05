"""DAG generation helpers: render DAG template files per-table."""

from pathlib import Path
import pandas as pd
from typing import Optional


def generate_dag_files(df: pd.DataFrame, template_path: str = 'data/templates/incremental_load_dag_template.py', output_dir: str = 'output/generated_dags') -> dict:
    """
    Generate DAG files from template for each row in df.
    Returns a dict mapping (sap_table, banner) -> status message.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    results = {}

    for idx, row in df.iterrows():
        sap_table = row.get('SAP Table Name')
        banner = row.get('Banner')
        dag_name = row.get('DAG_Name')
        load_type = row.get('Load Type') if pd.notna(row.get('Load Type')) else 'Incremental'
        
        # Choose template based on load type
        if load_type.lower() == 'full':
            current_template_path = template_path.replace('incremental_load_dag_template.py', 'full_load_dag_template.py')
        else:
            current_template_path = template_path
        
        tmpl = Path(current_template_path)
        if not tmpl.exists():
            raise FileNotFoundError(f"DAG template not found: {current_template_path}")
        
        template_content = tmpl.read_text()
        
        try:
            sensitivity = row.get('dataSensitivity') if pd.notna(row.get('dataSensitivity')) else 'ns'
            banner_val = banner
            source_system = row.get('sourceSystem', 'ECC') if pd.notna(row.get('sourceSystem')) else 'ECC'
            business_domain = row.get('businessDomain', 'Merchandise') if pd.notna(row.get('businessDomain')) else 'Merchandise'
            
            # Extract display name without domain code: "Finance (finance)" -> "Finance"
            business_domain_display = business_domain.split('(')[0].strip() if business_domain else 'Merchandise'
            
            dl_table_name = row.get('dlTableName') if pd.notna(row.get('dlTableName')) else f"mdd_{sap_table.lower()}"
            dl_schema_name = row.get('dlSchemaName') if pd.notna(row.get('dlSchemaName')) else 'sa_mdse_dl_tables'
            sap_table_name = sap_table
            data_sensitivity = str(sensitivity).upper()
            cluster_name = f"{dl_schema_name.lower().replace('_','-')}-{dl_table_name.lower().replace('_','-')}"
            schedule_val = row.get('DAG Schedule Time') if pd.notna(row.get('DAG Schedule Time')) else '0 21 * * *'

            dag_content = template_content
            dag_content = dag_content.replace('SENSITIVITY="__SENSITIVITY__"', f'SENSITIVITY="{sensitivity.upper()}"')
            dag_content = dag_content.replace('"__DATA_SENSITIVITY__"', f'"{data_sensitivity}"')
            dag_content = dag_content.replace('"__BANNER_UPPER__"', f'"{banner_val.upper()}"')
            dag_content = dag_content.replace('"__DL_TABLE_NAME_UPPER__"', f'"{dl_table_name.upper()}"')
            dag_content = dag_content.replace('"__SOURCE_SYSTEM__"', f'"{source_system.upper()}"')
            dag_content = dag_content.replace('"__BUSINESS_DOMAIN__"', f'"{business_domain_display}"')
            dag_content = dag_content.replace('CLUSTER_NAME = "__CLUSTER_NAME__"', f'CLUSTER_NAME = "{cluster_name}"')
            dag_content = dag_content.replace('BANNER_NAME="__BANNER_LOWER__"', f'BANNER_NAME="{banner_val.lower()}"')
            dag_content = dag_content.replace('TABLE_NAME="__SAP_TABLE_NAME__"', f'TABLE_NAME="{sap_table_name}"')
            dag_content = dag_content.replace('SCHEDULE="__SCHEDULE__"', f'SCHEDULE="{schedule_val}"')

            dag_file_path = out / dag_name
            dag_file_path.write_text(dag_content)
            results[(sap_table, banner)] = f"Created ✅: {dag_file_path}"
        except Exception as e:
            results[(sap_table, banner)] = f"Failed ❌: {str(e)[:120]}"
    return results
