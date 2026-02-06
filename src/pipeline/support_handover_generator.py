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
            
            dl_table_name = row.get('dlTableName') if pd.notna(row.get('dlTableName')) else f"mdd_{sap_table.lower()}"
            dl_schema_name = row.get('dlSchemaName') if pd.notna(row.get('dlSchemaName')) else 'sa_mdse_dl_tables'
            sap_table_name = sap_table
            data_sensitivity = str(sensitivity).upper()
            cluster_name = f"{dl_schema_name.lower().replace('_','-')}-{dl_table_name.lower().replace('_','-')}"
            schedule_val = row.get('DAG Schedule Time') if pd.notna(row.get('DAG Schedule Time')) else '0 21 * * *'
            
            # Extract op_company_code from DAG name (second segment after INTLDLDAT-)
            dag_name_clean = dag_name.replace('.py', '').replace('.PY', '')
            dag_parts = dag_name_clean.split('-')
            op_company_code = dag_parts[1] if len(dag_parts) > 1 else 'SAMM'
            
            # Extract load_type from DAG name (third segment: INC or FULL)
            load_type = dag_parts[2].lower() if len(dag_parts) > 2 else 'inc'
            
            # Get icdsTableName from CCM config to extract source database
            # Try multiple ways to get the value
            icds_table_name = row.get('icdsTableName') if pd.notna(row.get('icdsTableName')) else None
            if not icds_table_name and 'icdsTableName' in row.index:
                icds_table_name = row['icdsTableName']
            
            # Parse source database from icdsTableName (e.g., "car.dbo.MEAN_VW" -> "CAR.DBO")
            if icds_table_name and isinstance(icds_table_name, str) and '.' in icds_table_name:
                # Take first two parts (e.g., "car.dbo" from "car.dbo.MEAN_VW")
                parts = icds_table_name.split('.')[:2]
                source_database = '.'.join(parts).upper()
            else:
                source_database = source_system
            
            # Extract market (banner) mapping
            market_mapping = {
                'game': 'South Africa',
                'makro': 'South Africa',
                'builders': 'South Africa',
                'massmart': 'South Africa'
            }
            market = market_mapping.get(banner.lower(), banner)
            
            # Use full domain name instead of short code
            domain_full_name = business_domain_display
            
            # Fixed source connection string
            source_connection = "ICDS MS SQL - 10.169.8.44(Massmart) : (Walmart)"
            
            # Build target details
            target_details = f"{dl_schema_name}.{dl_table_name}"
            
            # Build tags string (from DAG template)
            tags = f"Massmart-eComm, P2, Ephemeral, SA, {data_sensitivity}, {banner_val.upper()}, {dl_table_name.upper()}, {source_system}, Supply Chain, SLT"
            
            # Build target bucket - use FinalBucketInfo bucket_name when available
            bucket_name = row.get('bucket_name') if pd.notna(row.get('bucket_name')) else None
            target_bucket = bucket_name if bucket_name else "<REPLACE_BUCKET>"
            
            # Handover row
            handover_row = {
                'dag_id': dag_name_clean,
                'release_name': 'transparent-perihelion-0223',
                'market': market,
                'priority': '2',
                'domain': domain_full_name,
                'target_details': target_details,
                'tags': tags,
                'target_bucket': target_bucket,
                'op_company_code': op_company_code,
                'source_connection': source_connection,
                'source_database': source_database,
                'geo_region_code': 'sa',
                'load_type': load_type,
                'user': 'svcdpzase',
                'engineering_dl': 'intltechdatamassmart@email.wal-mart.com',
                'spotlight_status': 'TRUE',
                'framework': 'custom framework',
                'schedule': schedule_val,
                'is_supported': 'FALSE',
                'application_name': dag_name.replace('.py', '').replace('.PY', ''),
                'product_name': 'massmart',
                'dag_sla_time': '',
                'runbook': 'None',
                'support_handoff_date': datetime.now().strftime('%m/%d/%Y'),
                'jobs_type': 'Ingestion',
                'cluster_name': cluster_name,
                'clusters_type': 'micro',
                'source_application_name': 'SAP',
                'dag_owner': 'Ranjan/Om/Sabari/Sandeep',
                'is_sla_next_day': '',
                'business_dl': '',
                'data_sla_time': '',
                'source_details': ''
            }
            
            handover_rows.append(handover_row)
            results[(sap_table, banner)] = f"Added ✅: {dag_name}"
        
        except Exception as e:
            results[(sap_table, banner)] = f"Failed ❌: {str(e)[:120]}"
    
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
    
    handover_df = handover_df[columns_order]
    
    # Write to Excel
    output_file = out / 'Support_Handover_Sheet.xlsx'
    handover_df.to_excel(output_file, index=False, engine='openpyxl')
    
    return results
