"""CCM enrichment helpers: read CCM config files and map them to dataframe rows."""

from pathlib import Path
import json
import pandas as pd
from typing import Dict, Tuple


def load_ccm_configs(ccm_base_dir: str = 'output/ccm_config') -> Dict[Tuple[str,str], dict]:
    """
    Load all CCM JSON files under ccm_base_dir and return a mapping keyed by (table, banner).
    Expected filename pattern: {banner}-{table}.json inside folder output/ccm_config/{table}/
    """
    base = Path(ccm_base_dir)
    mapping = {}
    if not base.exists():
        return mapping

    for table_dir in base.iterdir():
        if not table_dir.is_dir():
            continue
        table_name = table_dir.name
        for jf in table_dir.glob('*.json'):
            try:
                data = json.loads(jf.read_text())
                parts = jf.stem.split('-')
                banner = parts[0] if parts else 'UNKNOWN'
                mapping[(table_name, banner)] = data
            except Exception:
                continue
    return mapping


def extract_ccm_to_dataframe(df: pd.DataFrame, ccm_base_dir: str = 'output/ccm_config') -> pd.DataFrame:
    """
    For each row in df, attach CCM config path and populate columns from CCM JSON where applicable.
    Returns a copy of df with added columns: CCM_Config_Path and any keys found in CCM JSON.
    Preserves original values if CCM enrichment didn't populate them.
    """
    df = df.copy()
    ccm_map = load_ccm_configs(ccm_base_dir)

    ccm_paths = {}
    enriched_values = {}

    for idx, row in df.iterrows():
        table_name = row.get('SAP Table Name')
        banner = row.get('Banner')
        ccm = ccm_map.get((table_name, banner))
        if ccm:
            path = Path(ccm_base_dir) / table_name / f"{banner}-{table_name}.json"
            ccm_paths[(table_name, banner)] = str(path)
            # flatten top-level keys into columns (only primitives and small structures)
            for k, v in ccm.items():
                if k in ('columnMapping','column_mappings'):
                    # don't expand large mappings here
                    continue
                try:
                    # Only override if CCM value is non-empty (preserve original if CCM is empty)
                    if v and v != '':
                        if isinstance(v, (str,int,float,bool)):
                            enriched_values.setdefault(idx, {})[k] = v
                        else:
                            enriched_values.setdefault(idx, {})[k] = json.dumps(v)
                except Exception:
                    enriched_values.setdefault(idx, {})[k] = str(v)

    # Add CCM path column
    def get_ccm_path(r):
        return ccm_paths.get((r['SAP Table Name'], r['Banner']), 'Not Generated')

    df['CCM_Config_Path'] = df.apply(get_ccm_path, axis=1)

    # Apply enriched values (only override if they exist)
    for idx, kv in enriched_values.items():
        for k, v in kv.items():
            df.at[idx, k] = v

    return df


def update_ccm_paths(df: pd.DataFrame, ccm_map: dict) -> pd.DataFrame:
    """
    Given an explicit mapping {(table,banner): path}, update df['CCM_Config_Path'] accordingly.
    """
    df = df.copy()
    def getter(r):
        return ccm_map.get((r['SAP Table Name'], r['Banner']), 'Not Generated')
    df['CCM_Config_Path'] = df.apply(getter, axis=1)
    return df
