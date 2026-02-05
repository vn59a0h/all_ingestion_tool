# SAP Data Pipeline Orchestrator

Automated pipeline for processing SAP SE15 files, generating table mappings, CCM configurations, Airflow DAGs, and BigQuery SQL files.

## Features

- **SE15 File Parsing**: Extracts SAP table metadata from SE15 text files
- **NLP-based Mapping**: Generates target column mappings using NLTK (stemming, lemmatization)
- **CCM Configuration**: Creates Common Configuration Module (CCM) JSON files
- **DAG Generation**: Produces Airflow DAG files for data orchestration
- **SQL Generation**: Creates BigQuery SQL files with separated primary keys and business columns
- **Bucket Management**: Generates GCS bucket configuration CSVs
- **Modular Architecture**: Clean separation of concerns across pipeline modules

## Project Structure

```
.
├── config/                    # Configuration and path definitions
│   ├── settings.py           # Global settings (BANNER_CODE_MAP, load types, etc.)
│   └── paths.py              # Centralized path management
├── src/
│   ├── pipeline/             # Pipeline orchestration modules
│   │   ├── data_loading.py
│   │   ├── se15_processing.py
│   │   ├── column_generation.py
│   │   ├── ccm_enrichment.py
│   │   ├── dag_generation.py
│   │   ├── sql_generation.py
│   │   ├── output_organization.py
│   │   └── run_pipeline.py   # Main orchestrator
│   └── utils/                # Reusable utility modules
│       ├── parse_se15_files.py
│       ├── mapping.py
│       ├── ccm_generator.py
│       ├── abbreviation.py
│       └── bucket_creation.py
├── data/
│   ├── templates/            # DAG and SQL templates
│   └── word_abbreviations.json
├── user_input/
│   ├── Table Ingestion.csv   # Input configuration
│   └── SE15_Files/           # SAP SE15 text files
├── output/
│   ├── Final_Output/         # Final artifacts
│   │   ├── bucket/           # GCS bucket CSVs
│   │   └── sa_mdse_dl_tables/  # DAG, SQL, CCM per table
│   ├── ccm_config/           # Generated CCM configs
│   └── Parsed_SE15_Files/    # Table mappings
├── archive/                  # Archived notebooks (deprecated)
├── setup.sh                  # Environment setup script
└── run.sh                    # Pipeline execution wrapper
```

## Quick Start

### 1. Setup Environment

```bash
./setup.sh
source venv/bin/activate
```

This will:
- Create Python virtual environment
- Install dependencies (pandas, nltk)
- Download NLTK data packages (punkt, stopwords, wordnet)
- Clean up `__pycache__` directories

### 2. Run Pipeline

```bash
./run.sh
```

Or directly:

```bash
python3 -m src.pipeline.run_pipeline
```

### 3. Check Output

```bash
tree output/Final_Output
```

## Input Requirements

### 1. Table Ingestion CSV

Location: `user_input/Table Ingestion.csv`

Required columns:
- SAP Table Name
- Banner (Game, Makro, Builders, Massmart)
- Load Type (Incremental, Full)
- Target Schema
- DAG Schedule Time

### 2. SE15 Files

Location: `user_input/SE15_Files/{table_name}/{banner}-{table_name}.txt`

Example:
```
user_input/SE15_Files/
├── A071/
│   ├── Game-A071.txt
│   ├── Makro-A071.txt
│   └── Builders-A071.txt
└── MBEW/
    ├── Game-MBEW.txt
    ├── Makro-MBEW.txt
    └── Builders-MBEW.txt
```

## Output Structure

```
output/Final_Output/
├── bucket/
│   └── wmt-intl-dl-sa-ns-prod/
│       └── prod-ns-input.csv      # 7 bucket entries
└── sa_mdse_dl_tables/
    ├── mdd_artcl_per_site/
    │   ├── INTLDLDAT-SAMDD-INC-SA_MDSE_DL_TABLES-MDD_ARTCL_PER_SITE.PY
    │   ├── mdd_artcl_per_site.sql
    │   └── Game_A071_Docs/
    │       └── Game-A071.json
    ├── mak_artcl_per_site/
    ├── msb_artcl_per_site/
    ├── mdd_artcl_valn/
    ├── mak_artcl_valn/
    ├── msb_artcl_valn/
    └── mdd_mean/
```

**Total Output**: 19 final artifacts across 7 tables
- 7 DAG files
- 7 SQL files  
- 7 CCM config folders
- 1 bucket CSV (7 entries)

## Pipeline Steps

1. **Data Loading**: Read ingestion CSV, check SE15 file availability
2. **SE15 Parsing**: Parse SAP metadata from text files
3. **Mapping Generation**: Generate target column mappings with NLP
4. **CCM Generation**: Create CCM configuration files
5. **CCM Enrichment**: Enrich with load_type and sensitivity
6. **Bucket Creation**: Generate GCS bucket configuration CSV
7. **Column Generation**: Derive operational columns (DAG names, SQL files)
8. **DAG Generation**: Create Airflow DAG files from templates
9. **SQL Generation**: Create BigQuery SQL with PK/business column separation
10. **Output Organization**: Copy artifacts to Final_Output hierarchy

## Configuration

### Banner to Company Code Mapping

Defined in `config/settings.py`:

```python
BANNER_CODE_MAP = {
    'Game': 'MDD',
    'Makro': 'MAK',
    'Builders': 'MSB',
    'Massmart': 'MM'
}
```

### Templates

- **DAG Template**: `data/templates/incremental_load_dag_template.py`
- **SQL Template**: `data/templates/sql_file_template.sql`

## Dependencies

- Python 3.12+
- pandas
- nltk (with punkt, stopwords, wordnet data)

## Development

### Clean Output

```bash
rm -rf output
./run.sh
```

### Clean Pycache

```bash
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
```

### Run Tests (Future)

```bash
pytest tests/
```

## Troubleshooting

### NLTK Data Missing

If you see `ModuleNotFoundError: No module named 'nltk'`:

```bash
pip install nltk
python3 -c "import ssl; ssl._create_default_https_context = ssl._create_unverified_context; import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('omw-1.4')"
```

### SE15 File Not Present

Check that SE15 files exist in `user_input/SE15_Files/{table}/{banner}-{table}.txt`

## License

Internal use only.
