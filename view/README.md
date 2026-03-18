# View Generator

Automatically converts SSMS `SELECT TOP` queries into `CREATE VIEW` statements with `SLTTIME` → `DS_LOAD_START_TS` timestamp formatting.

## Folder Structure

```
view/
├── generate_views.py          # Main script
├── verify_views.py            # Verification script
├── builders/
│   ├── input-builders-view.sql
│   └── output-builders-view.sql
├── game/
│   ├── input-game-view.sql
│   └── output-game-view.sql
└── makro/
    ├── input-makro-view.sql
    └── output-makro-view.sql
```

## Step 1: Prepare Input

1. Open SSMS, right-click a table → **Select Top 1000 Rows**
2. Copy the generated query (it looks like this):

```sql
/****** Script for SelectTopNRows command from SSMS  ******/
SELECT TOP (1000) [MANDT]
      ,[KAPPL]
      ,[KSCHL]
      ,[SLTTIME]
  FROM [builders.ecc].[dbo].[A017]
```

3. Paste it into the correct input file based on the banner:
   - **Builders** tables → `builders/input-builders-view.sql`
   - **Game** tables → `game/input-game-view.sql`
   - **Makro** tables → `makro/input-makro-view.sql`

4. You can paste **multiple tables** into the same file — just paste them one after another.

### Rules

- Every table **must** have a `[SLTTIME]` column (error if missing).
- The `FROM` clause must be in format: `[banner.ecc].[dbo].[TABLE]`
- SSMS comments like `/****** Script for ... ******/` are ignored automatically.

## Step 2: Generate Output

```bash
cd view
python3 generate_views.py
```

The script will:
- Scan all banner folders (`builders/`, `game/`, `makro/`)
- Read each `input-<banner>-view.sql`
- Generate `output-<banner>-view.sql` in the same folder
- Skip folders with no input file

### Example Output

```
[BUILDERS] Processing input-builders-view.sql...
  Found 13 table(s) -> output-builders-view.sql

[GAME] Processing input-game-view.sql...
  Found 13 table(s) -> output-game-view.sql

Done: 26 view(s) generated across 2 banner(s).
```

## Step 3: Use the Output

1. Open the generated `output-<banner>-view.sql`
2. Copy the contents and run in SSMS

Each view includes:
- `USE [banner]` + `GO` preamble
- `DROP VIEW IF EXISTS` (safe to re-run)
- `CREATE VIEW [ecc].[TABLE_VW]` with all columns
- `[SLTTIME]` replaced with formatted `DS_LOAD_START_TS`

## Adding a New Banner

1. Create a new folder: `view/<banner>/`
2. Add input file: `view/<banner>/input-<banner>-view.sql`
3. Run `python3 generate_views.py` — it picks up new folders automatically
