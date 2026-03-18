import re

input_text = open('input.sql').read()
output_text = open('output_vw.sql').read()

in_pattern = re.compile(
    r'SELECT\s+TOP\s*\(\s*\d+\s*\)\s*(.*?)\s*FROM\s+\[([^\]]+)\]\.\[dbo\]\.\[([^\]]+)\]',
    re.IGNORECASE | re.DOTALL
)

print(f"{'Table':<15} {'In cols':<10} {'Out cols':<12} {'DS_LOAD':<10} {'Status'}")
print("-" * 60)

for m in in_pattern.finditer(input_text):
    cols_raw = m.group(1).strip()
    table = m.group(3)
    cols = [c.strip() for c in re.split(r'\s*,\s*', cols_raw) if c.strip()]
    total_in = len(cols)
    has_slttime = any('SLTTIME' in c.upper() for c in cols)
    non_slt = total_in - (1 if has_slttime else 0)

    view_pattern = re.compile(
        rf'create view \[ecc\]\.\[{table}_VW\] AS\n(.*?)(?:\n\n  FROM|\n  FROM)',
        re.DOTALL
    )
    vm = view_pattern.search(output_text)
    if vm:
        view_body = vm.group(1)
        reg_cols = len(re.findall(r'\[(?!SLTTIME)[A-Z0-9_]+\]', view_body))
        has_ds = 'DS_LOAD_START_TS' in view_body
        ok = reg_cols == non_slt and has_ds
        print(f"{table:<15} {total_in:<10} {reg_cols:<12} {'YES' if has_ds else 'NO':<10} {'OK' if ok else 'MISMATCH'}")
    else:
        print(f"{table:<15} {total_in:<10} {'NOT FOUND':<12}")
