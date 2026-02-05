"""Helpers to organize generated files into Final_Output hierarchy."""

from pathlib import Path
import shutil
import os
import pandas as pd


def organize_output_files(df: pd.DataFrame, final_base: str = 'output/Final_Output') -> dict:
    """
    Organize generated artifacts into final hierarchy:
    final_base/<dl_schema>/<dl_table>/ -> dag, sql, banner_docs/
    Returns dict of (sap_table,banner) -> status
    """
    base = Path(final_base)
    base.mkdir(parents=True, exist_ok=True)
    results = {}

    for idx, row in df.iterrows():
        sap_table = row.get('SAP Table Name')
        banner = row.get('Banner')
        try:
            dl_schema = row.get('dlSchemaName') if pd.notna(row.get('dlSchemaName')) else 'sa_mdse_dl_tables'
            dl_table = row.get('dlTableName') if pd.notna(row.get('dlTableName')) else f"mdd_{sap_table.lower()}"
            dag_name = row.get('DAG_Name')
            sql_file = row.get('SQL_FILE')

            target_dir = base / dl_schema / dl_table
            target_dir.mkdir(parents=True, exist_ok=True)

            # copy DAG if exists
            dag_src = Path('output/generated_dags') / dag_name
            if dag_src.exists():
                shutil.copy2(dag_src, target_dir / dag_name)

            # copy SQL if exists
            sql_src = Path('output/generated_sql') / sql_file
            if sql_src.exists():
                shutil.copy2(sql_src, target_dir / sql_file)

            # copy banner CCM docs
            ccm_path = row.get('CCM_Config_Path')
            if pd.notna(ccm_path) and ccm_path and Path(ccm_path).exists():
                banner_docs_dir = target_dir / f"{banner}_{sap_table}_Docs"
                banner_docs_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(Path(ccm_path), banner_docs_dir / Path(ccm_path).name)

            results[(sap_table, banner)] = 'Organized ✅'
        except Exception as e:
            results[(sap_table, banner)] = f'Failed ❌: {str(e)[:140]}'
    return results
