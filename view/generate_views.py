"""
Generate CREATE VIEW SQL from SELECT TOP queries.

Input:  A .sql file with one or more SELECT TOP(N) queries (no markers needed).
        FROM must be in format: [db.schema].[dbo].[TABLE]
        [SLTTIME] column must exist in every query (error if missing).

Output: A single .sql file with CREATE VIEW statements for all tables.

Usage:
    python generate_views.py input.sql output_vw.sql
    python generate_views.py input.sql                  # writes to output_vw.sql by default
"""

import re
import sys
from pathlib import Path


def parse_input_queries(sql_text: str) -> list[dict]:
    """
    Split raw SQL text into individual SELECT TOP query blocks.
    Returns list of dicts with columns, from_full, db_name, schema_name, table_name.
    """
    # Match: SELECT TOP (N) <columns> FROM [db.schema].[dbo].[TABLE]
    pattern = re.compile(
        r'SELECT\s+TOP\s*\(\s*\d+\s*\)\s*(.*?)\s*FROM\s+'
        r'\[([^\]]+)\]\.\[dbo\]\.\[([^\]]+)\]',
        re.IGNORECASE | re.DOTALL
    )

    blocks = []
    errors = []

    for match in pattern.finditer(sql_text):
        columns_raw = match.group(1).strip()
        db_schema_part = match.group(2)   # e.g. "builders.ecc"
        table_name = match.group(3)       # e.g. "A017"

        # Full FROM reference as-is
        from_full = f"[{db_schema_part}].[dbo].[{table_name}]"

        # Parse columns: split on commas, strip whitespace
        col_parts = re.split(r'\s*,\s*', columns_raw)
        columns = [c.strip() for c in col_parts if c.strip()]

        # Split db_schema on first dot → db_name, schema_name
        if '.' in db_schema_part:
            db_name, schema_name = db_schema_part.split('.', 1)
        else:
            db_name = db_schema_part
            schema_name = 'dbo'

        # Validate: [SLTTIME] must be present
        col_names_upper = []
        for c in columns:
            m = re.findall(r'\[(.*?)\]', c)
            col_names_upper.append(m[0].upper() if m else c.upper())

        if 'SLTTIME' not in col_names_upper:
            errors.append(f"ERROR: Table [{table_name}] is missing [SLTTIME] column!")
            continue

        blocks.append({
            'columns': columns,
            'from_full': from_full,
            'db_name': db_name,
            'schema_name': schema_name,
            'table_name': table_name,
        })

    # Report errors but don't stop — process valid tables, fail at end
    for err in errors:
        print(err, file=sys.stderr)

    return blocks, errors


def generate_view_sql(block: dict) -> str:
    """Generate a single CREATE VIEW statement from a parsed block."""
    db = block['db_name']
    schema = block['schema_name']
    table = block['table_name']
    from_full = block['from_full']
    columns = block['columns']

    lines = []

    # Preamble
    lines.append(f"USE [{db}]")
    lines.append("GO")
    lines.append("SET ANSI_NULLS ON")
    lines.append("GO")
    lines.append("SET QUOTED_IDENTIFIER ON")
    lines.append("GO")

    # Drop view if it already exists
    lines.append(f"IF OBJECT_ID('[{schema}].[{table}_VW]', 'V') IS NOT NULL")
    lines.append(f"    DROP VIEW [{schema}].[{table}_VW]")
    lines.append("GO")

    # View header
    lines.append(f"create view [{schema}].[{table}_VW] AS")

    # Build column list
    first_col = True
    for col in columns:
        col_match = re.findall(r'\[(.*?)\]', col)
        col_upper = col_match[0].upper() if col_match else col.upper()

        if col_upper == 'SLTTIME':
            # Replace with timestamp formatting expression
            lines.append("  ,CAST(CONCAT(")
            lines.append("\t  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',")
            lines.append("\t  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',")
            lines.append("\t  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',")
            lines.append("\t  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',")
            lines.append("\t  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',")
            lines.append("\t  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)")
            lines.append("\t  ) AS VARCHAR(255)) DS_LOAD_START_TS")
        else:
            if first_col:
                lines.append(f"SELECT {col}")
                first_col = False
            else:
                lines.append(f"      ,{col}")

    # FROM clause
    lines.append("")
    lines.append(f"  FROM {from_full}")
    lines.append("GO")

    return "\n".join(lines)


def generate_views(input_path: str, output_path: str):
    """Process a single input file and write the output view file."""
    inp = Path(input_path)
    if not inp.exists():
        return 0, 0  # no input, skip silently

    sql_text = inp.read_text(encoding='utf-8')
    blocks, errors = parse_input_queries(sql_text)

    if not blocks and not errors:
        print(f"  WARNING: No SELECT TOP queries found in {input_path}")
        return 0, len(errors)

    for err in errors:
        print(f"  {err}", file=sys.stderr)

    if not blocks:
        return 0, len(errors)

    # Build one big output file with separators
    views = []
    for block in blocks:
        banner = block['db_name'].capitalize()
        header = f"-----------********** {block['table_name']} - {banner} ***********---------------------"
        views.append(header + "\n\n" + generate_view_sql(block))

    output_text = "\n\n".join(views) + "\n"

    out = Path(output_path)
    out.write_text(output_text, encoding='utf-8')

    return len(blocks), len(errors)


def process_all_banners():
    """Scan all subdirectories for input-<banner>-view.sql and generate outputs."""
    script_dir = Path(__file__).parent
    total_tables = 0
    total_errors = 0
    banners_processed = []

    for folder in sorted(script_dir.iterdir()):
        if not folder.is_dir():
            continue

        banner = folder.name
        input_file = folder / f"input-{banner}-view.sql"
        output_file = folder / f"output-{banner}-view.sql"

        if not input_file.exists():
            continue

        print(f"\n[{banner.upper()}] Processing {input_file.name}...")
        count, errs = generate_views(str(input_file), str(output_file))

        if count > 0:
            print(f"  Found {count} table(s) -> {output_file.name}")
            banners_processed.append(banner)
        total_tables += count
        total_errors += errs

    print(f"\nDone: {total_tables} view(s) generated across {len(banners_processed)} banner(s).")
    if total_errors:
        print(f"{total_errors} table(s) skipped due to errors.", file=sys.stderr)


if __name__ == '__main__':
    process_all_banners()
