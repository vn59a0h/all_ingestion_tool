"""Bucket info enrichment: attach bucket IDs to dataframe and update CCM configs.

Handles two CSV formats produced by the bucket-creation tooling:
  - **Dev**: standard comma-separated CSV (all values on a single line).
  - **Prod**: tab-separated file where the ``labels`` column contains a
    multi-line pretty-printed JSON block that breaks naive ``read_csv``.
"""

from pathlib import Path
import json
import pandas as pd
from typing import Optional, Dict, List, Tuple


# ------------------------------------------------------------------ helpers ---

def _find_all_bucket_info(search_dir: str) -> List[Path]:
    """Return every bucket-output CSV found under *search_dir*.

    Matches the naming convention ``{env}-{sensitivity}-output.csv``
    (e.g. ``prod-se-output.csv``) as well as the legacy name
    ``FinalBucketInfo.csv`` for backward compatibility.
    """
    base = Path(search_dir)
    if not base.exists():
        return []
    # New naming: *-output.csv  |  Legacy: FinalBucketInfo.csv
    matches = set(base.glob('**/*-output.csv')) | set(base.glob('**/FinalBucketInfo.csv'))
    return sorted(matches)


def _detect_separator(path: Path) -> str:
    """Sniff the first line of *path* and return '\\t' or ','."""
    with open(path, 'r', encoding='utf-8') as fh:
        header = fh.readline()
    return '\t' if '\t' in header else ','


def _parse_standard_csv(path: Path) -> pd.DataFrame:
    """Parse a normal comma-separated bucket output CSV (dev format)."""
    return pd.read_csv(path)


def _parse_tsv_multiline(path: Path) -> pd.DataFrame:
    """Parse the tab-separated bucket output CSV whose ``labels`` column
    spans multiple lines (prod format).

    Strategy:
      1. Read the header to learn column names and find the index of
         ``labels``.
      2. Walk subsequent lines.  A line whose first tab-field equals a
         known ``bucketNameType`` value (e.g. ``hash``) starts a **new
         record**.  The tab-fields on that line cover columns 0 …
         ``labels_idx - 1`` (plus possibly an empty ``labels`` start).
      3. Lines that follow (until the *next* record-start or EOF) are
         continuation data: the multi-line JSON for ``labels`` and the
         trailing columns (``wmt.storage_uploader``, …).
      4. After collecting every raw chunk we reconstruct one dict per
         record and return as a DataFrame.
    """
    with open(path, 'r', encoding='utf-8') as fh:
        raw_lines = fh.read().splitlines()

    if not raw_lines:
        return pd.DataFrame()

    headers = raw_lines[0].split('\t')
    labels_idx = headers.index('labels') if 'labels' in headers else -1
    num_cols = len(headers)

    # Collect raw record chunks: each chunk = list of lines
    chunks: List[List[str]] = []
    current: List[str] = []

    for line in raw_lines[1:]:
        fields = line.split('\t')
        # A new record starts when the first field is a known bucketNameType
        if fields[0].strip().lower() in ('hash', 'custom', 'given'):
            if current:
                chunks.append(current)
            current = [line]
        else:
            current.append(line)
    if current:
        chunks.append(current)

    # Parse each chunk into a dict
    rows = []
    for chunk in chunks:
        # First line has the main tab-separated values
        first_fields = chunk[0].split('\t')

        # The remaining lines form the labels JSON + trailing fields.
        # Re-join and try to separate JSON from the trailing tab-fields.
        rest_text = '\n'.join(chunk[1:])

        # Find JSON boundaries
        json_start = rest_text.find('{')
        json_end = rest_text.rfind('}')

        labels_str = ''
        trailing_fields: List[str] = []

        if json_start != -1 and json_end != -1:
            labels_str = rest_text[json_start:json_end + 1]
            after_json = rest_text[json_end + 1:].strip()
            if after_json:
                trailing_fields = after_json.split('\t')
                # Remove empty leading element from split
                trailing_fields = [f for f in trailing_fields if f != '']
        elif rest_text.strip():
            trailing_fields = rest_text.strip().split('\t')
            trailing_fields = [f for f in trailing_fields if f != '']

        # Build the full field list: first_fields + labels + trailing_fields
        # first_fields covers columns up to (and including) `labels` position
        # or possibly fewer if trailing content was on a separate line.
        record = {}
        for i, val in enumerate(first_fields):
            if i < num_cols:
                record[headers[i]] = val.strip()

        # Assign labels
        if labels_idx >= 0:
            record['labels'] = labels_str

        # Assign trailing columns (those after labels)
        if labels_idx >= 0 and trailing_fields:
            trailing_headers = headers[labels_idx + 1:]
            for j, th in enumerate(trailing_headers):
                if j < len(trailing_fields):
                    record[th] = trailing_fields[j].strip()

        rows.append(record)

    return pd.DataFrame(rows)


def _parse_bucket_info(path: Path) -> pd.DataFrame:
    """Auto-detect format and parse a bucket output CSV."""
    sep = _detect_separator(path)
    if sep == '\t':
        return _parse_tsv_multiline(path)
    return _parse_standard_csv(path)


# -------------------------------------------------------------- public API ---

def attach_bucket_info(df: pd.DataFrame, bucket_info_path: Optional[str] = None, search_dir: str = 'output/Final_Output/bucket', environment: str = 'dev') -> pd.DataFrame:
    """Attach bucket_name to *df* using the bucket output CSV that matches
    the requested *environment* ('dev' or 'prod').  If a specific
    *bucket_info_path* is given it is used directly.
    """
    df = df.copy()

    if bucket_info_path:
        paths = [Path(bucket_info_path)]
    else:
        paths = _find_all_bucket_info(search_dir)
        # Keep only files whose parent folder name contains the target env
        paths = [p for p in paths if environment in p.parent.name]

    if not paths:
        return df

    # Merge bucket maps from matched files
    bucket_map: Dict[Tuple[str, str], Tuple[str, str]] = {}  # (db, tbl) -> (bucket_name, env)

    for path in paths:
        if not path.exists():
            continue
        try:
            info = _parse_bucket_info(path)
        except Exception:
            continue

        required_cols = {'databaseName', 'tableName', 'bucket_name'}
        if not required_cols.issubset(set(info.columns)):
            continue

        info = info.copy()
        info['databaseName'] = info['databaseName'].astype(str).str.strip().str.lower()
        info['tableName'] = info['tableName'].astype(str).str.strip().str.lower()
        info['bucket_name'] = info['bucket_name'].astype(str).str.strip()

        env_label = info['env'].iloc[0] if 'env' in info.columns and len(info) > 0 else environment

        for _, r in info.iterrows():
            bname = str(r.get('bucket_name', '')).strip()
            if bname and bname.lower() != 'nan':
                bucket_map[(r['databaseName'], r['tableName'])] = (bname, str(env_label).strip())

    def lookup_bucket(row: pd.Series) -> Optional[str]:
        db = str(row.get('dlSchemaName') or row.get('Target Schema') or '').strip().lower()
        tbl = str(row.get('dlTableName') or row.get('Table Name') or '').strip().lower()
        if not db or not tbl:
            return None
        entry = bucket_map.get((db, tbl))
        return entry[0] if entry else None

    def lookup_env(row: pd.Series) -> Optional[str]:
        db = str(row.get('dlSchemaName') or row.get('Target Schema') or '').strip().lower()
        tbl = str(row.get('dlTableName') or row.get('Table Name') or '').strip().lower()
        entry = bucket_map.get((db, tbl))
        return entry[1] if entry else None

    df['bucket_name'] = df.apply(lookup_bucket, axis=1)
    df['bucket_env'] = df.apply(lookup_env, axis=1)
    df['bucket_info_paths'] = ', '.join(str(p) for p in paths)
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
            ccm['targetCatalogBucket'] = f"gs://{bucket_name}/{dl_table_name}/"
            ccm_path.write_text(json.dumps(ccm, indent=4, ensure_ascii=False))
            results[(sap_table, banner)] = 'Updated ✅'
        except Exception as e:
            results[(sap_table, banner)] = f'Failed ❌: {str(e)[:80]}'

    return results
