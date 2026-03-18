"""Support handover sheet generator: create support documentation for generated DAGs."""

from pathlib import Path
import pandas as pd
from datetime import datetime
from typing import Optional


def generate_support_handover(df: pd.DataFrame, output_dir: str = 'output/support_handover') -> dict:
    """
    Generate support handover sheet for each DAG.
    Returns a dict mapping (sap_table, banner) -> status message.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    results = {}

    # Prepare handover data
    handover_rows = []

    for idx, row in df.iterrows():
        try:
            sap_table = row.get('SAP Table Name')
            banner = row.get('Banner')
            dag_name = row.get('DAG_Name')
            load_type = row.get('Load Type') if pd.notna(row.get('Load Type')) else 'Incremental'

            sensitivity = row.get('dataSensitivity') if pd.notna(row.get('dataSensitivity')) else 'ns'
            banner_val = banner
            source_system = row.get('sourceSystem', 'ECC') if pd.notna(row.get('sourceSystem')) else 'ECC'
            business_domain = row.get('businessDomain', 'Merchandise') if pd.notna(row.get('businessDomain')) else 'Merchandise'
            business_domain_display = business_domain.split('(')[0].strip() if business_domain else 'Merchandise'

            dl_table_name = row.get('dlTableName') if pd.notna(row.get('dlTableName')) else f"mdd_{str(sap_table).lower()}"
            dl_schema_name = row.get('dlSchemaName') if pd.notna(row.get('dlSchemaName')) else 'sa_mdse_dl_tables'
            data_sensitivity = str(sensitivity).upper()
            cluster_name = f"{dl_schema_name.lower().replace('_','-')}-{dl_table_name.lower().replace('_','-')}"
            schedule_val = row.get('DAG Schedule Time') if pd.notna(row.get('DAG Schedule Time')) else '0 21 * * *'

            banner_norm = str(banner).strip().lower() if pd.notna(banner) else ''
            market_mapping = {
                'game': 'South Africa',
                'makro': 'South Africa',
                'builders': 'South Africa',
                'massmart': 'South Africa',
            }
            market = market_mapping.get(banner_norm, 'South Africa')

            op_company_code_mapping = {
                'game': 'SAMDD',
                'builder': 'SAMSB',
                'builders': 'SAMSB',
                'makro': 'SAMAK',
                'massmart': 'SAMM',
            }
            op_company_code = op_company_code_mapping.get(banner_norm, '')

            source_connection = f"ICDS MS SQL - ICDS({str(banner_val).title()}) : (Walmart)"
            target_details = f"{dl_schema_name}.{dl_table_name}"
            tags = f"Massmart-eComm, P2, Ephemeral, SA, {data_sensitivity}, {str(banner_val).upper()}, {dl_table_name.upper()}, {source_system}, Supply Chain, SLT"
            bucket_name = row.get('bucket_name') if pd.notna(row.get('bucket_name')) else None
            if bucket_name:
                target_bucket = f"gs://{bucket_name}/{dl_table_name}"
            else:
                target_bucket = "<REPLACE_BUCKET>"

            handover_row = {
                'dag_id': dag_name if pd.notna(dag_name) else f"sa_{str(banner_norm)}_{str(sap_table).lower()}",
                'release_name': '',
                'market': market,
                'priority': 'P2',
                'domain': business_domain_display,
                'target_details': target_details,
                'tags': tags,
                'target_bucket': target_bucket,
                'op_company_code': op_company_code,
                'source_connection': source_connection,
                'source_database': source_system,
                'geo_region_code': 'ZA',
                'load_type': load_type,
                'user': '',
                'engineering_dl': '',
                'spotlight_status': '',
                'framework': 'Airflow',
                'schedule': schedule_val,
                'is_supported': 'Yes',
                'application_name': 'Massmart-eComm',
                'product_name': 'Data Platform',
                'dag_sla_time': '',
                'runbook': '',
                'support_handoff_date': datetime.now().strftime('%Y-%m-%d'),
                'jobs_type': 'Batch',
                'cluster_name': cluster_name,
                'clusters_type': 'ephemeral',
                'source_application_name': source_system,
                'dag_owner': '',
                'is_sla_next_day': '',
                'business_dl': '',
                'data_sla_time': '',
                'source_details': str(sap_table),
            }
            handover_rows.append(handover_row)
            results[(sap_table, banner)] = "Success"

        except Exception as e:
            results[(row.get('SAP Table Name'), row.get('Banner'))] = f"Failed: {e}"

    # Create DataFrame from handover rows
    handover_df = pd.DataFrame(handover_rows)

    # Define column order (same as example)
    columns_order = [
        'dag_id', 'release_name', 'market', 'priority', 'domain', 'target_details', 'tags',
        'target_bucket', 'op_company_code', 'source_connection', 'source_database', 'geo_region_code',
        'load_type', 'user', 'engineering_dl', 'spotlight_status', 'framework', 'schedule',
        'is_supported', 'application_name', 'product_name', 'dag_sla_time', 'runbook',
        'support_handoff_date', 'jobs_type', 'cluster_name', 'clusters_type', 'source_application_name',
        'dag_owner', 'is_sla_next_day', 'business_dl', 'data_sla_time', 'source_details'
    ]

    # Safe column alignment (works even when some keys are missing)
    handover_df = handover_df.reindex(columns=columns_order)

    # Write to Excel
    output_file = out / 'Support_Handover_Sheet.xlsx'
    handover_df.to_excel(output_file, index=False, engine='openpyxl')

    return results
