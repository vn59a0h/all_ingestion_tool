-----------********** A017 - Makro ***********---------------------

USE [makro]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[A017_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[A017_VW]
GO
create view [ecc].[A017_VW] AS
SELECT [MANDT]
      ,[KAPPL]
      ,[KSCHL]
      ,[LIFNR]
      ,[MATNR]
      ,[EKORG]
      ,[WERKS]
      ,[ESOKZ]
      ,[DATBI]
      ,[DATAB]
      ,[KNUMH]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [makro.ecc].[dbo].[A017]
GO

-----------********** A018 - Makro ***********---------------------

USE [makro]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[A018_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[A018_VW]
GO
create view [ecc].[A018_VW] AS
SELECT [MANDT]
      ,[KAPPL]
      ,[KSCHL]
      ,[LIFNR]
      ,[MATNR]
      ,[EKORG]
      ,[ESOKZ]
      ,[DATBI]
      ,[DATAB]
      ,[KNUMH]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [makro.ecc].[dbo].[A018]
GO

-----------********** ZMK_GAP_SCN_HDR - Makro ***********---------------------

USE [makro]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[ZMK_GAP_SCN_HDR_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[ZMK_GAP_SCN_HDR_VW]
GO
create view [ecc].[ZMK_GAP_SCN_HDR_VW] AS
SELECT [MANDT]
      ,[SITE]
      ,[UNIQ_ID]
      ,[GAP_TYPE]
      ,[CREATED_BY]
      ,[CREATED_ON]
      ,[CREATE_AT]
      ,[STATUS]
      ,[BLIND_CNT_TEXT]
      ,[BMC_NO]
      ,[BMC_DESCRIPTION]
      ,[BMC_ARTL_COUNT]
      ,[STORE_USER_ASSIGNED]
      ,[STORE_USER_NAME]
      ,[GAP_SCAN_COUNT]
      ,[REPLENISHMENT_COUNT]
      ,[AUDIT_COUNT]
      ,[SCANNED_PER]
      ,[LAST_CHANGED_BY]
      ,[LAST_CHANGED_ON]
      ,[LAST_CHANGED_AT]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [makro.ecc].[dbo].[ZMK_GAP_SCN_HDR]
GO

-----------********** ZMK_GAP_SCN_ITM - Makro ***********---------------------

USE [makro]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[ZMK_GAP_SCN_ITM_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[ZMK_GAP_SCN_ITM_VW]
GO
create view [ecc].[ZMK_GAP_SCN_ITM_VW] AS
SELECT [MANDT]
      ,[UNIQ_ID]
      ,[GTIN]
      ,[ARTICLE_NUMBER]
      ,[UOM]
      ,[ARTICLE_DESC]
      ,[BMC_NO]
      ,[BMC_DESC]
      ,[SCANNED_BY]
      ,[SCANNED_BY_NAME]
      ,[SCANNED_DATE]
      ,[SCANNED_TIME]
      ,[SCANNED_TYPE]
      ,[REPLESH_REQ]
      ,[REMARKS]
      ,[SOH]
      ,[LAST_GOODS_REC]
      ,[LAST_GOODS_QTY]
      ,[LAS_GOODS_QTY_UOM]
      ,[AVG_SALES]
      ,[AVG_SALES_CURR]
      ,[LAST_CHANGED_BY]
      ,[LAST_CHANGED_ON]
      ,[LAST_CHANGED_AT]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [makro.ecc].[dbo].[ZMK_GAP_SCN_ITM]
GO
