-----------********** A017 - Builders ***********---------------------

USE [builders]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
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

  FROM [builders.ecc].[dbo].[A017]

-----------********** EINE - Builders ***********---------------------

USE [builders]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
create view [ecc].[EINE_VW] AS
SELECT [MANDT]
      ,[INFNR]
      ,[EKORG]
      ,[WERKS]
      ,[ESOKZ]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [builders.ecc].[dbo].[EINE]

-----------********** KOTN201 - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
create view [ecc].[KOTN201_VW] AS
SELECT [MANDT]
      ,[VKORG]
      ,[VTWEG]
      ,[MATNR]
      ,[KUNNR]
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

  FROM [game.ecc].[dbo].[KOTN201]

-----------********** MAST - Makro ***********---------------------

USE [makro]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
create view [ecc].[MAST_VW] AS
SELECT [MANDT]
      ,[MATNR]
      ,[WERKS]
      ,[STLAN]
      ,[STLNR]
      ,[STLAL]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [makro.ecc].[dbo].[MAST]
