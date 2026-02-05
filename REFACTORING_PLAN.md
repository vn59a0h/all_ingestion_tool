# 🔧 Code Refactoring & Modularization Plan

## Current State Analysis

### Current Notebooks (5 total)
1. ❌ `1.Parse_SE15_Files.ipynb` - REDUNDANT (merged into main.ipynb)
2. ❌ `2.ccm.ipynb` - REDUNDANT (merged into main.ipynb)
3. ❌ `2.ingestion.ipynb` - REDUNDANT (merged into main.ipynb)
4. ❌ `3.create_buckets.ipynb` - REDUNDANT (merged into main.ipynb)
5. ✅ `main.ipynb` - KEEP (orchestrator notebook with 22 cells)

### Current Module Structure
```
src/utils/
  ├── __init__.py
  ├── abbreviation.py         (NLP tools initialization)
  ├── bucket_creation.py      (Bucket CSV generation)
  ├── ccm_generator.py        (CCM config generation)
  ├── mapping.py              (Column mapping generation)
  ├── parse_se15_files.py     (SAP SE15 parsing)
```

### What Needs Refactoring in main.ipynb

**22 Cells breakdown:**
- Cells 1-7: Data Input & SE15 Detection → Extract to `pipeline/data_loading.py`
- Cell 8: SE15 Parsing → ALREADY IN `parse_se15_files.py` ✓
- Cell 9: Mapping Generation → ALREADY IN `mapping.py` ✓
- Cell 10: CCM Config Generation → ALREADY IN `ccm_generator.py` ✓
- Cell 11: CCM Enrichment → Extract to `pipeline/ccm_enrichment.py`
- Cell 12: CCM Extraction → Extract to `pipeline/ccm_extraction.py`
- Cell 13: Bucket Creation → ALREADY IN `bucket_creation.py` ✓
- Cell 14: Column Name Generation → Extract to `pipeline/column_generation.py`
- Cell 15: DAG Generation → Extract to `pipeline/dag_generation.py`
- Cell 16: Display Dataframe → Keep in notebook
- Cell 17: SQL Generation → Extract to `pipeline/sql_generation.py`
- Cell 18-22: Output Organization & Summary → Extract to `pipeline/output_organization.py`

---

## Proposed New Structure

```
/Users/vn59a0h/Desktop/Tools/
├── main.ipynb                    (Refactored orchestrator - clean & simple)
├── README.md                     (Project documentation)
├── requirements.txt              (Dependencies)
├── setup.py                      (Package installation)
│
├── config/
│   ├── __init__.py
│   ├── settings.py              (Global configuration & constants)
│   └── paths.py                 (Path definitions)
│
├── data/
│   ├── templates/
│   │   ├── incremental_load_dag_template.py
│   │   └── sql_file_template.sql
│   └── word_abbreviations.json
│
├── src/
│   ├── __init__.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── abbreviation.py      (KEEP - NLP utilities)
│   │   ├── parse_se15_files.py  (KEEP - SE15 parsing)
│   │   ├── mapping.py           (KEEP - Mapping generation)
│   │   ├── ccm_generator.py     (KEEP - CCM config generation)
│   │   └── bucket_creation.py   (KEEP - Bucket CSV)
│   │
│   └── pipeline/
│       ├── __init__.py
│       ├── data_loading.py      (NEW - Input CSV, file checking)
│       ├── ccm_enrichment.py    (NEW - CCM enrichment logic)
│       ├── ccm_extraction.py    (NEW - Extract CCM to dataframe)
│       ├── column_generation.py (NEW - opCompnyCode, DAG_Name, SQL_FILE)
│       ├── dag_generation.py    (NEW - DAG file generation)
│       ├── sql_generation.py    (NEW - SQL file generation)
│       └── output_organization.py (NEW - File organization & hierarchy)
│
├── output/
│   ├── Final_Output/
│   ├── generated_dags/
│   ├── generated_sql/
│   ├── ccm_config/
│   └── Parsed_SE15_Files/
│
├── user_input/
│   ├── Table Ingestion.csv
│   └── SE15_Files/
│
├── bucket/
│   └── wmt-intl-dl-sa-*/
│
└── tests/
    ├── __init__.py
    ├── test_data_loading.py
    ├── test_ccm_enrichment.py
    ├── test_sql_generation.py
    └── test_dag_generation.py
```

---

## Implementation Steps

### Phase 1: Create Infrastructure
1. ✅ Create `config/` module with settings and paths
2. ✅ Create `src/pipeline/` module structure
3. ✅ Create `tests/` module structure

### Phase 2: Extract Modular Functions
1. ✅ Extract `data_loading.py` (read CSV, check SE15 files)
2. ✅ Extract `ccm_enrichment.py` (enrich CCM with load type)
3. ✅ Extract `ccm_extraction.py` (extract CCM keys to dataframe)
4. ✅ Extract `column_generation.py` (opCompnyCode, DAG_Name, SQL_FILE)
5. ✅ Extract `dag_generation.py` (DAG file generation)
6. ✅ Extract `sql_generation.py` (SQL file generation)
7. ✅ Extract `output_organization.py` (organize final output)

### Phase 3: Refactor main.ipynb
1. ✅ Replace cell logic with function imports
2. ✅ Make notebook clean and readable (10-12 cells only)
3. ✅ Keep orchestration logic, move implementation

### Phase 4: Clean Up
1. ✅ Archive redundant notebooks (1-3.ipynb)
2. ✅ Create README with usage instructions
3. ✅ Create unit tests

### Phase 5: Documentation
1. ✅ Add docstrings to all modules
2. ✅ Create ARCHITECTURE.md
3. ✅ Create DEVELOPMENT.md

---

## Benefits of This Refactoring

| Aspect | Before | After |
|--------|--------|-------|
| **Reusability** | Hardcoded in notebook | Reusable functions in modules |
| **Testability** | Can't test cells | Can write unit tests |
| **Maintainability** | 1000+ lines in notebook | Clean 100-line notebook |
| **Modularity** | Monolithic | 7 focused modules |
| **Duplication** | 5 notebooks with duplicate code | 1 main notebook |
| **Type Hints** | None | Full type annotations |
| **Error Handling** | Try/except in cells | Proper exception handling |
| **Documentation** | Comments only | Docstrings + README |

---

## Key Design Principles

### 1. Single Responsibility
- Each module does one thing well
- Functions have clear purposes

### 2. DRY (Don't Repeat Yourself)
- No duplicate code across notebooks
- Reusable pipeline components

### 3. Type Safety
- Type hints on all functions
- Clear input/output contracts

### 4. Configuration Over Code
- Settings in `config/settings.py`
- Paths in `config/paths.py`
- Easy to modify behavior

### 5. Error Handling
- Proper exception handling
- Informative error messages
- Graceful degradation

### 6. Testing
- Unit tests for critical logic
- Test data fixtures
- Coverage reports

---

## Function Extraction Summary

### `pipeline/data_loading.py`
```python
def load_ingestion_csv(csv_path: str) -> pd.DataFrame
def check_se15_files(df: pd.DataFrame) -> pd.DataFrame
def filter_present_files(df: pd.DataFrame) -> pd.DataFrame
```

### `pipeline/ccm_enrichment.py`
```python
def enrich_ccm_configs(table_name: str, config_dir: str, user_config: dict) -> dict
def derive_load_type(row: pd.Series) -> str
```

### `pipeline/ccm_extraction.py`
```python
def extract_ccm_to_dataframe(df: pd.DataFrame) -> pd.DataFrame
```

### `pipeline/column_generation.py`
```python
def get_op_company_code(banner: str) -> str
def generate_dag_name(row: pd.Series) -> str
def generate_sql_file_name(row: pd.Series) -> str
def add_generated_columns(df: pd.DataFrame) -> pd.DataFrame
```

### `pipeline/dag_generation.py`
```python
def generate_dag_files(df: pd.DataFrame, template_path: str, output_dir: str) -> dict
def build_cluster_name(schema: str, table: str) -> str
```

### `pipeline/sql_generation.py`
```python
def generate_sql_files(df: pd.DataFrame, template_path: str, output_dir: str) -> dict
def parse_column_mappings(mapping_json: dict) -> tuple[list, list]
def format_sql_columns(pk_cols: list, business_cols: list) -> str
```

### `pipeline/output_organization.py`
```python
def organize_output_files(df: pd.DataFrame, source_dirs: dict, final_output_dir: str) -> dict
def create_hierarchy_structure(organized_data: dict) -> str
```

---

## Next Steps

Ready to proceed with implementation:

1. **Create infrastructure files**
2. **Extract modules one by one**
3. **Refactor main.ipynb to be clean**
4. **Add comprehensive documentation**
5. **Write unit tests**

Let me know when you're ready to start! 🚀
