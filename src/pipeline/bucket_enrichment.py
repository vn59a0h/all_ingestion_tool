"""Bucket info enrichment: attach bucket IDs to dataframe and update CCM configs."""

from pathlib import Path
import json
import pandas as pd
from typing import Optional, Dict, Tuple


def _find_latest_bucket_info(search_dir: str) -> Optional[Path]:
    base = Path(search_dir)
    if not base.exists():
        return None
    matches = list(base.glob('**/FinalBucketInfo.csv'))
    if not matches:
        return None
    return max(matches, key=lambda p: p.stat().st_mtime)


def attach_bucket_info(df: pd.DataFrame, bucket_info_path: Optional[str] = None, search_dir: str = 'output/Final_Output/bucket') -> pd.DataFrame:
    """Attach bucket_name to df using FinalBucketInfo.csv (databaseName + tableName)."""
    df = df.copy()

    path = Path(bucket_info_path) if bucket_info_path else _find_latest_bucket_info(search_dir)
    if not path or not path.exists():
        return df

    try:
        info = pd.read_csv(path)
    except Exception:
        return df

    required_cols = {'databaseName', 'tableName', 'bucket_name'}
    if not required_cols.issubset(set(info.columns)):
        return df

    info = info.copy()
    info['databaseName'] = info['databaseName'].astype(str).str.strip().str.lower()
    info['tableName'] = info['tableName'].astype(str).str.strip().str.lower()
    info['bucket_name'] = info['bucket_name'].astype(str).str.strip()

    bucket_map = {
        (r['databaseName'], r['tableName']): r['bucket_name']
        for _, r in info.iterrows()
        if r.get('bucket_name') and str(r.get('bucket_name')).strip() != ''
    }

    def lookup_bucket(row: pd.Series) -> Optional[str]:
        db = str(row.get('dlSchemaName') or row.get('Target Schema') or '').strip().lower()
        tbl = str(row.get('dlTableName') or row.get('Table Name') or '').strip().lower()
        if not db or not tbl:
            return None
        return bucket_map.get((db, tbl))

    df['bucket_name'] = df.apply(lookup_bucket, axis=1)
    df['bucket_info_path'] = str(path)
    return df


def update_ccm_bucket_ids(df: pd.DataFrame, ccm_base_dir: str = 'output/ccm_config') -> Dict[Tuple[str, str], str]:
    """Update CCM configs with bucket IDs using df['bucket_name']."""
    results: Dict[Tuple[str, str], str] = {}
    base = Path(ccm_base_dir)
    if not base.exists():
        return results

    for _, row in df.iterrows():
        sap_table = row.get('SAP Table Name')
        banner = row.get('Banner')
        bucket_name = row.get('bucket_name')
        dl_table_name = row.get('dlTableName') if pd.notna(row.get('dlTableName')) else None

        if not sap_table or not banner or not bucket_name or pd.isna(bucket_name) or not dl_table_name:
            continue

        ccm_path = base / sap_table / f"{banner}-{sap_table}.json"
        if not ccm_path.exists():
            results[(sap_table, banner)] = 'CCM missing'
            continue

        try:
            ccm = json.loads(ccm_path.read_text())
            ccm['targetCatalogBucket'] = f"gs://{bucket_name}/{dl_table_name}"
            ccm_path.write_text(json.dumps(ccm, indent=4, ensure_ascii=False))
            results[(sap_table, banner)] = 'Updated ✅'
        except Exception as e:
            results[(sap_table, banner)] = f'Failed ❌: {str(e)[:80]}'

    return results
