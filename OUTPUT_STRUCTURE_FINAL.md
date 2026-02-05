# Final Output Structure - Visualization

```
Final_Output/
  |_target_schema_name (sa_mdse_dl_tables)
    |_target_table_name (mak_artcl_per_site)
      |_generated_dag_file(INTLDLDAT-SAMAK-INC-SA_MDSE_DL_TABLES-MAK_ARTCL_PER_SITE.PY)
      |_generated_sql_file(mak_artcl_per_site.sql)
      |_Banner_SAP_Table_Docs (Makro_A071_Docs)
        |_ccm_config_file (Makro-A071.json)
    |_target_table_name (mak_artcl_valn)
      |_generated_dag_file(INTLDLDAT-SAMAK-FULL-SA_MDSE_DL_TABLES-MAK_ARTCL_VALN.PY)
      |_generated_sql_file(mak_artcl_valn.sql)
      |_Banner_SAP_Table_Docs (Makro_MBEW_Docs)
        |_ccm_config_file (Makro-MBEW.json)
    |_target_table_name (mdd_artcl_per_site)
      |_generated_dag_file(INTLDLDAT-SAMDD-INC-SA_MDSE_DL_TABLES-MDD_ARTCL_PER_SITE.PY)
      |_generated_sql_file(mdd_artcl_per_site.sql)
      |_Banner_SAP_Table_Docs (Game_A071_Docs)
        |_ccm_config_file (Game-A071.json)
    |_target_table_name (mdd_artcl_valn)
      |_generated_dag_file(INTLDLDAT-SAMDD-FULL-SA_MDSE_DL_TABLES-MDD_ARTCL_VALN.PY)
      |_generated_sql_file(mdd_artcl_valn.sql)
      |_Banner_SAP_Table_Docs (Game_MBEW_Docs)
        |_ccm_config_file (Game-MBEW.json)
    |_target_table_name (mdd_mean)
      |_generated_dag_file(INTLDLDAT-SAMM-FULL-SA_MDSE_DL_SECURE-MM_MEAN.PY)
      |_generated_sql_file(MM_mean.sql)
      |_Banner_SAP_Table_Docs (Massmart_MEAN_Docs)
        |_ccm_config_file (Massmart-MEAN.json)
    |_target_table_name (msb_artcl_per_site)
      |_generated_dag_file(INTLDLDAT-SAMSB-INC-SA_MDSE_DL_TABLES-MSB_ARTCL_PER_SITE.PY)
      |_generated_sql_file(msb_artcl_per_site.sql)
      |_Banner_SAP_Table_Docs (Builders_A071_Docs)
        |_ccm_config_file (Builders-A071.json)
    |_target_table_name (msb_artcl_valn)
      |_generated_dag_file(INTLDLDAT-SAMSB-FULL-SA_MDSE_DL_TABLES-MSB_ARTCL_VALN.PY)
      |_generated_sql_file(msb_artcl_valn.sql)
      |_Banner_SAP_Table_Docs (Builders_MBEW_Docs)
        |_ccm_config_file (Builders-MBEW.json)

```

## Summary Statistics

| Metric | Count |
|--------|-------|
| Target Schemas | 1 (sa_mdse_dl_tables) |
| Target Tables | 7 |
| Generated DAG Files | 7 |
| Generated SQL Files | 7 |
| Banner Doc Folders | 7 |
| CCM Config Files | 7 |
| **Total Files** | **21** |

## File Organization Rules Applied

1. **Schema Level**: Grouped by target schema name (`dlSchemaName`)
2. **Table Level**: Grouped by target table name (`dlTableName`)
3. **DAG Files**: Named with pattern `INTLDLDAT-SA{CODE}-{LOAD_TYPE}-{SCHEMA}-{TABLE}.PY`
4. **SQL Files**: Named with pattern `{dlTableName}.sql`
5. **Banner Docs**: Folder named `{Banner}_{SAP_Table_Name}_Docs`
6. **CCM Config**: Stored inside Banner_Docs folder with name `{Banner}-{SAP_Table_Name}.json`

## Location
📁 **Path**: `/Users/vn59a0h/Desktop/Tools/output/Final_Output/`

All files are organized and ready for deployment!
