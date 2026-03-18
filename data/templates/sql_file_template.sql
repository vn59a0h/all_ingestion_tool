CREATE EXTERNAL TABLE `__TARGET_FULL_NAME__`(
   -- Hudi Meta Columns
   `_hoodie_commit_time` string COMMENT 'Hudi Meta Column',
   `_hoodie_commit_seqno` string COMMENT 'Hudi Meta Column',
   `_hoodie_record_key` string COMMENT 'Hudi Meta Column',
   `_hoodie_partition_path` string COMMENT 'Hudi Meta Column',
   `_hoodie_file_name` string COMMENT 'Hudi Meta Column',

   -- Primary Key Fields
__PRIMARY_KEY_COLUMNS__
   -- Business Columns
__BUSINESS_COLUMNS__

  -- DS Load Time
  `ds_load_ts` string COMMENT 'DS_LOAD_START_TS | timestamp'
)
ROW FORMAT SERDE
  'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
WITH SERDEPROPERTIES (
   'hoodie.query.as.ro.table'='false',
   'path'='__LOCATION_PATH__')
STORED AS INPUTFORMAT
   'org.apache.hudi.hadoop.HoodieParquetInputFormat'
OUTPUTFORMAT
   'org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat'
LOCATION
   '__LOCATION_PATH__'