"""SQL generation helpers: render SQL templates with separated PK and business columns."""

from pathlib import Path
import pandas as pd
import json
from typing import Dict


def _read_mapping(mapping_path: str) -> Dict[str, dict]:
    p = Path(mapping_path)
    if not p.exists():
        return {}
    try:
        mp = json.loads(p.read_text())
        return mp
    except Exception:
        return {}


def _parse_columns_from_mapping(mp: Dict) -> (list, list):
    """
    Return (pk_lines, business_lines) based on mapping JSON structure.
    Each line is formatted: `  `"`{col}` string COMMENT '...',`
    """
    pk = []
    biz = []
    if not mp:
        return pk, biz

    # preferred: column_mappings
    if 'column_mappings' in mp and isinstance(mp['column_mappings'], dict):
        for sap_col, meta in mp['column_mappings'].items():
            target = meta.get('target_name') or meta.get('target') or meta.get('name')
            desc = meta.get('winning_description') or meta.get('description') or ''
            is_key = str(meta.get('is_key', False)).lower() in ('true','1','yes')
            if target:
                line = f"  `{target}` string COMMENT '{sap_col} | {desc}'"
                if is_key:
                    pk.append(line)
                else:
                    biz.append(line)
        return pk, biz

    # fallback: columns list
    if 'columns' in mp and isinstance(mp['columns'], list):
        for c in mp['columns']:
            name = c.get('target') or c.get('dl_name') or c.get('name') or c.get('target_name')
            desc = c.get('description') or c.get('comment') or ''
            is_key = str(c.get('is_key', False)).lower() in ('true','1','yes')
            if name:
                line = f"  `{name}` string COMMENT '{desc}'"
                if is_key:
                    pk.append(line)
                else:
                    biz.append(line)
        return pk, biz

    # deeper fallback: try to find columns under banner_data
    if 'banner_data' in mp and isinstance(mp['banner_data'], dict):
        for binfo in mp['banner_data'].values():
            cols = binfo.get('Columns') or []
            for c in cols:
                name = c.get('name') or c.get('target')
                desc = c.get('description','')
                is_key = str(c.get('is_key', False)).lower() in ('true','1','yes')
                if name:
                    line = f"  `{name}` string COMMENT '{desc}'"
                    if is_key:
                        pk.append(line)
                    else:
                        biz.append(line)
        return pk, biz

    return pk, biz


def generate_sql_files(df: pd.DataFrame, template_path: str = 'data/templates/sql_file_template.sql', output_dir: str = 'output/generated_sql') -> dict:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    tmpl = Path(template_path)
    if not tmpl.exists():
        raise FileNotFoundError(f"SQL template not found: {template_path}")

    template_text = tmpl.read_text()
    results = {}

    for idx, row in df.iterrows():
        sap_table = row.get('SAP Table Name')
        banner = row.get('Banner')
        try:
            dl_table = row.get('dlTableName') if pd.notna(row.get('dlTableName')) else f"mdd_{sap_table.lower()}"
            dl_schema = row.get('dlSchemaName') if pd.notna(row.get('dlSchemaName')) else (row.get('Target Schema') or 'sa_mdse_dl_tables')
            mapping_path = row.get('Mapping_File_Path') if pd.notna(row.get('Mapping_File_Path')) else f"output/Parsed_SE15_Files/{sap_table}/{sap_table}_mapping.json"
            ccm_path = row.get('CCM_Config_Path') if pd.notna(row.get('CCM_Config_Path')) else None

            # Build target name
            target_full = f"{dl_schema}.{dl_table}"

            # Use bucket_name if provided; otherwise try CCM config; fallback to placeholder
            location_path = None
            bucket_name = row.get('bucket_name') if pd.notna(row.get('bucket_name')) else None
            if bucket_name:
                location_path = f"gs://{bucket_name}/{dl_table.lower()}"
            else:
                if ccm_path and Path(ccm_path).exists():
                    try:
                        ccm = json.loads(Path(ccm_path).read_text())
                        # search for location keys
                        for key in ('path','location','targetpath','target_path','targetCatalogBucket'):
                            val = ccm.get(key)
                            if isinstance(val, str) and val:
                                location_path = val
                                break
                    except Exception:
                        pass

            if not location_path:
                location_path = f"gs://<REPLACE_BUCKET>/{dl_table.lower()}"

            # Read mapping and parse columns
            mp = _read_mapping(mapping_path)
            pk_lines, biz_lines = _parse_columns_from_mapping(mp)

            # Format for template: comma-separated lines with trailing commas where appropriate
            def join_lines(lines):
                if not lines:
                    return ''
                return ',\n'.join(lines) + ','

            pk_section = join_lines(pk_lines)
            biz_section = join_lines(biz_lines)

            sql_text = template_text
            sql_text = sql_text.replace('__TARGET_FULL_NAME__', target_full)
            sql_text = sql_text.replace('__LOCATION_PATH__', location_path)
            sql_text = sql_text.replace('__PRIMARY_KEY_COLUMNS__', pk_section)
            sql_text = sql_text.replace('__BUSINESS_COLUMNS__', biz_section)

            out_file = out / f"{dl_table.lower()}.sql"
            out_file.write_text(sql_text)
            results[(sap_table, banner)] = f"Created ✅: {out_file}"
        except Exception as e:
            results[(sap_table, banner)] = f"Failed ❌: {str(e)[:140]}"
    return results
