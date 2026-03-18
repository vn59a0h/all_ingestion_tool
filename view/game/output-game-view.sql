-----------********** A017 - Game ***********---------------------

USE [game]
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

  FROM [game.ecc].[dbo].[A017]
GO

-----------********** A018 - Game ***********---------------------

USE [game]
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

  FROM [game.ecc].[dbo].[A018]
GO

-----------********** EINE - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[EINE_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[EINE_VW]
GO
create view [ecc].[EINE_VW] AS
SELECT [MANDT]
      ,[INFNR]
      ,[EKORG]
      ,[ESOKZ]
      ,[WERKS]
      ,[LOEKZ]
      ,[ERDAT]
      ,[ERNAM]
      ,[EKGRP]
      ,[WAERS]
      ,[BONUS]
      ,[MGBON]
      ,[MINBM]
      ,[NORBM]
      ,[APLFZ]
      ,[UEBTO]
      ,[UEBTK]
      ,[UNTTO]
      ,[ANGNR]
      ,[ANGDT]
      ,[ANFNR]
      ,[ANFPS]
      ,[ABSKZ]
      ,[AMODV]
      ,[AMODB]
      ,[AMOBM]
      ,[AMOBW]
      ,[AMOAM]
      ,[AMOAW]
      ,[AMORS]
      ,[BSTYP]
      ,[EBELN]
      ,[EBELP]
      ,[DATLB]
      ,[NETPR]
      ,[PEINH]
      ,[BPRME]
      ,[PRDAT]
      ,[BPUMZ]
      ,[BPUMN]
      ,[MTXNO]
      ,[WEBRE]
      ,[EFFPR]
      ,[EKKOL]
      ,[SKTOF]
      ,[KZABS]
      ,[MWSKZ]
      ,[TXDAT_FROM]
      ,[TAX_COUNTRY]
      ,[BWTAR]
      ,[EBONU]
      ,[EVERS]
      ,[EXPRF]
      ,[BSTAE]
      ,[MEPRF]
      ,[INCO1]
      ,[INCO2]
      ,[XERSN]
      ,[EBON2]
      ,[EBON3]
      ,[EBONF]
      ,[MHDRZ]
      ,[VERID]
      ,[BSTMA]
      ,[RDPRF]
      ,[MEGRU]
      ,[J_1BNBM]
      ,[SPE_CRE_REF_DOC]
      ,[IPRKZ]
      ,[CO_ORDER]
      ,[VENDOR_RMA_REQ]
      ,[DIFF_INVOICE]
      ,[INCOV]
      ,[INCO2_L]
      ,[INCO3_L]
      ,[INCO2_KEY]
      ,[INCO3_KEY]
      ,[INCO4_KEY]
      ,[AUT_SOURCE]
      ,[DUMMY_EINE_INCL_EEW_PS]
      ,[ISEOPBLOCKED]
      ,[FSH_DCI_CORR]
      ,[FSH_RLT]
      ,[FSH_MLT]
      ,[FSH_PLT]
      ,[FSH_TLT]
      ,[MRPIND]
      ,[SGT_SSREL]
      ,[TRANSPORT_CHAIN]
      ,[STAGING_TIME]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[EINE]
GO

-----------********** KONBBYH - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[KONBBYH_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[KONBBYH_VW]
GO
create view [ecc].[KONBBYH_VW] AS
SELECT [MANDT]
      ,[BBYNR]
      ,[CRDATE]
      ,[CRNAME]
      ,[CHDATE]
      ,[CHNAME]
      ,[CATEG]
      ,[TYPE]
      ,[POINT]
      ,[MAXCOUNT]
      ,[BPROF]
      ,[DATAB]
      ,[DATBI]
      ,[AKTNR]
      ,[BUYCON]
      ,[GETCON]
      ,[CRAPPL]
      ,[CRDOCN]
      ,[STATUS]
      ,[BBYCURH]
      ,[OFFER_ID]
      ,[NEWMAIN]
      ,[LIMITNR]
      ,[BUY_PRQVAL_MIN]
      ,[BUY_PRQCUR]
      ,[SYNCH_TO_PROMO]
      ,[ZZPOS_BBYSIGN1]
      ,[ZZPOS_BBYSIGN2]
      ,[ZZPOS_BBYSIGN3]
      ,[ZZPOS_BBYCELLD]
      ,[ZZHYB_BBREL]
      ,[ZZPOS_ST]
      ,[ZZPOS_ET]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[KONBBYH]
GO

-----------********** KONBBYPRQ - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[KONBBYPRQ_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[KONBBYPRQ_VW]
GO
create view [ecc].[KONBBYPRQ_VW] AS
SELECT [MANDT]
      ,[BBYNR]
      ,[PRQNR]
      ,[MATPOSNR]
      ,[PRQTYPE]
      ,[GRPGNR]
      ,[MATNR]
      ,[MATQUAN]
      ,[MATUNIT]
      ,[SUMFLAG]
      ,[DISCTYPE]
      ,[PRQVAL_MIN]
      ,[PRQCUR]
      ,[STGRP]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[KONBBYPRQ]
GO

-----------********** KONDN - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[KONDN_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[KONDN_VW]
GO
create view [ecc].[KONDN_VW] AS
SELECT [MANDT]
      ,[KNUMH]
      ,[KNRMM]
      ,[KNRNM]
      ,[KNRME]
      ,[KNRZM]
      ,[KNREZ]
      ,[KNRMAT]
      ,[KNRRR]
      ,[KNRDD]
      ,[KNR_PI]
      ,[KNR_AG]
      ,[KNR_SQ]
      ,[KNR_AK]
      ,[KVEWE]
      ,[KOTABNR]
      ,[KAPPL]
      ,[KSCHL]
      ,[LSTANR]
      ,[BBYNR]
      ,[BBYTYPE]
      ,[BBYPER]
      ,[BBYVAL]
      ,[BBYCUR]
      ,[BBYREQNR]
      ,[BBYRQMIN]
      ,[BBYRQMAX]
      ,[BBYCUSCARD]
      ,[BBYSCALETYPE]
      ,[BBYRQCUR]
      ,[GRPNR]
      ,[BGINT]
      ,[KPEIN]
      ,[KMEIN]
      ,[MQUAN]
      ,[VRKME]
      ,[STFKZ]
      ,[SUMFLAG]
      ,[REWREF]
      ,[STPLGR]
      ,[FILGR]
      ,[VKORG]
      ,[VTWEG]
      ,[STGRP]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[KONDN]
GO

-----------********** KOTN201 - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[KOTN201_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[KOTN201_VW]
GO
create view [ecc].[KOTN201_VW] AS
SELECT [MANDT]
      ,[KAPPL]
      ,[KSCHL]
      ,[VKORG]
      ,[VTWEG]
      ,[BBYNR]
      ,[MATNR]
      ,[VRKME]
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
GO

-----------********** KOTN202 - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[KOTN202_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[KOTN202_VW]
GO
create view [ecc].[KOTN202_VW] AS
SELECT [MANDT]
      ,[KAPPL]
      ,[KSCHL]
      ,[VKORG]
      ,[VTWEG]
      ,[PLTYP]
      ,[BBYNR]
      ,[MATNR]
      ,[VRKME]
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

  FROM [game.ecc].[dbo].[KOTN202]
GO

-----------********** MAST - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[MAST_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[MAST_VW]
GO
create view [ecc].[MAST_VW] AS
SELECT [MANDT]
      ,[MATNR]
      ,[WERKS]
      ,[STLAN]
      ,[STLNR]
      ,[STLAL]
      ,[LOSVN]
      ,[LOSBS]
      ,[ANDAT]
      ,[ANNAM]
      ,[AEDAT]
      ,[AENAM]
      ,[CSLTY]
      ,[MATERIAL_BOM_KEY]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[MAST]
GO

-----------********** STPO - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[STPO_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[STPO_VW]
GO
create view [ecc].[STPO_VW] AS
SELECT [MANDT]
      ,[STLTY]
      ,[STLNR]
      ,[STLKN]
      ,[STPOZ]
      ,[DATUV]
      ,[TECHV]
      ,[AENNR]
      ,[LKENZ]
      ,[VGKNT]
      ,[VGPZL]
      ,[ANDAT]
      ,[ANNAM]
      ,[AEDAT]
      ,[AENAM]
      ,[IDNRK]
      ,[PSWRK]
      ,[POSTP]
      ,[POSNR]
      ,[SORTF]
      ,[MEINS]
      ,[MENGE]
      ,[FMENG]
      ,[AUSCH]
      ,[AVOAU]
      ,[NETAU]
      ,[SCHGT]
      ,[BEIKZ]
      ,[ERSKZ]
      ,[RVREL]
      ,[SANFE]
      ,[SANIN]
      ,[SANKA]
      ,[SANKO]
      ,[SANVS]
      ,[STKKZ]
      ,[REKRI]
      ,[REKRS]
      ,[CADPO]
      ,[NFMAT]
      ,[NLFZT]
      ,[VERTI]
      ,[ALPOS]
      ,[EWAHR]
      ,[EKGRP]
      ,[LIFZT]
      ,[LIFNR]
      ,[PREIS]
      ,[PEINH]
      ,[WAERS]
      ,[SAKTO]
      ,[ROANZ]
      ,[ROMS1]
      ,[ROMS2]
      ,[ROMS3]
      ,[ROMEI]
      ,[ROMEN]
      ,[RFORM]
      ,[UPSKZ]
      ,[VALKZ]
      ,[LTXSP]
      ,[POTX1]
      ,[POTX2]
      ,[OBJTY]
      ,[MATKL]
      ,[WEBAZ]
      ,[DOKAR]
      ,[DOKNR]
      ,[DOKVR]
      ,[DOKTL]
      ,[CSSTR]
      ,[CLASS]
      ,[KLART]
      ,[POTPR]
      ,[AWAKZ]
      ,[INSKZ]
      ,[VCEKZ]
      ,[VSTKZ]
      ,[VACKZ]
      ,[EKORG]
      ,[CLOBK]
      ,[CLMUL]
      ,[CLALT]
      ,[CVIEW]
      ,[KNOBJ]
      ,[LGORT]
      ,[KZKUP]
      ,[INTRM]
      ,[TPEKZ]
      ,[STVKN]
      ,[DVDAT]
      ,[DVNAM]
      ,[DSPST]
      ,[ALPST]
      ,[ALPRF]
      ,[ALPGR]
      ,[KZNFP]
      ,[NFGRP]
      ,[NFEAG]
      ,[KNDVB]
      ,[KNDBZ]
      ,[KSTTY]
      ,[KSTNR]
      ,[KSTKN]
      ,[KSTPZ]
      ,[CLSZU]
      ,[KZCLB]
      ,[AEHLP]
      ,[PRVBE]
      ,[NLFZV]
      ,[NLFMV]
      ,[IDPOS]
      ,[IDHIS]
      ,[IDVAR]
      ,[ALEKZ]
      ,[ITMID]
      ,[GUID]
      ,[ITSOB]
      ,[RFPNT]
      ,[GUIDX]
      ,[SGT_CMKZ]
      ,[SGT_CATV]
      ,[VALID_TO]
      ,[VALID_TO_RKEY]
      ,[ECN_TO]
      ,[ECN_TO_RKEY]
      ,[ABLAD]
      ,[WEMPF]
      ,[STVKN_VERSN]
      ,[LASTCHANGEDATETIME]
      ,[PRELIMINARY_MATERIAL]
      ,[SFWIND]
      ,[DUMMY_STPO_INCL_EEW_PS]
      ,[CUFACTOR]
      ,[/SAPMP/MET_LRCH]
      ,[/SAPMP/MAX_FERTL]
      ,[/SAPMP/FIX_AS_J]
      ,[/SAPMP/FIX_AS_E]
      ,[/SAPMP/FIX_AS_L]
      ,[/SAPMP/ABL_ZAHL]
      ,[/SAPMP/RUND_FAKT]
      ,[FSH_VMKZ]
      ,[FSH_PGQR]
      ,[FSH_PGQRRF]
      ,[FSH_CRITICAL_COMP]
      ,[FSH_CRITICAL_LEVEL]
      ,[FUNCID]
      ,[SERVICEDURATION]
      ,[SERVICEDURATIONUNIT]
      ,[PRODUCTTYPE]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[STPO]
GO

-----------********** WAKH - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[WAKH_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[WAKH_VW]
GO
create view [ecc].[WAKH_VW] AS
SELECT [MANDT]
      ,[AKTNR]
      ,[AKTYP]
      ,[AKART]
      ,[WAELA]
      ,[WAERA]
      ,[VGLAK]
      ,[LISRE]
      ,[AUFAR]
      ,[BEKTY]
      ,[KSBEK]
      ,[AKVST]
      ,[AKAST]
      ,[AKBST]
      ,[VKGST]
      ,[EKGST]
      ,[BEKST]
      ,[AKNBS]
      ,[AKNFG]
      ,[AKNBF]
      ,[AKNTH]
      ,[AKNPO]
      ,[AKNWM]
      ,[AKNTX]
      ,[NEKKO]
      ,[NVKKO]
      ,[NARTS]
      ,[ATNPO]
      ,[VTART]
      ,[EKDAB]
      ,[EKDBI]
      ,[VKDAB]
      ,[VKDBI]
      ,[ALIVO]
      ,[ALIBI]
      ,[SPDAB]
      ,[SPGRU]
      ,[EKKON]
      ,[VKKON]
      ,[KOBOG]
      ,[EKORG]
      ,[EKGRP]
      ,[VKORG]
      ,[VTWEG]
      ,[PLUEP]
      ,[PLUEN]
      ,[PLUVP]
      ,[PLMGE]
      ,[PLANZ]
      ,[MELAK]
      ,[MELRA]
      ,[PDUEP]
      ,[PDUEN]
      ,[PDUVP]
      ,[PDMGE]
      ,[PDANZ]
      ,[VAUEP]
      ,[VAUEN]
      ,[VAUVP]
      ,[VAMGE]
      ,[RFIND]
      ,[VAANZ]
      ,[ERNAM]
      ,[ERDAT]
      ,[AENAM]
      ,[AEDAT]
      ,[KOBVK]
      ,[FADAT]
      ,[SADAT]
      ,[FLDAT]
      ,[SLDAT]
      ,[ADDIBELNR]
      ,[VZKON]
      ,[KALKE]
      ,[PLTYP]
      ,[NO_KALK]
      ,[EKERV]
      ,[RFCDEST]
      ,[ERAPPL]
      ,[KSCHL_PERC]
      ,[KSCHL_VAL]
      ,[PLUNP]
      ,[PLURE]
      ,[PLULO]
      ,[MEDIA_TYPE]
      ,[CUSTOMER_TYPE]
      ,[ALLOW_PMAT_IGNO]
      ,[ITEMS_4_BBY]
      ,[ALLOW_DISP_MAT]
      ,[INIT_SLS_PRICE]
      ,[REF_PROMO]
      ,[CGPL_GUID]
      ,[EXTERNAL_ID]
      ,[IS_REF_PROMO]
      ,[BEKST2]
      ,[ERDOCN]
      ,[HIER_ID]
      ,[BPROF]
      ,[ZTIMES]
      ,[ZTIMEE]
      ,[ZPAGE]
      ,[ZPRNTHOUSE]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[WAKH]
GO

-----------********** WAKP - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[WAKP_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[WAKP_VW]
GO
create view [ecc].[WAKP_VW] AS
SELECT [MANDT]
      ,[AKTNR]
      ,[ARTNR]
      ,[MEBME]
      ,[AKPOS]
      ,[SATNR]
      ,[MATKL]
      ,[AKTHE]
      ,[BZQFI]
      ,[AKBSP]
      ,[NBPOS]
      ,[RESKZ]
      ,[BEKTY]
      ,[SPDAT]
      ,[SPGRU]
      ,[EKORG]
      ,[EKGRP]
      ,[VKORG]
      ,[VTWEG]
      ,[AKLIZ]
      ,[PUMVP]
      ,[PUMEP]
      ,[PUMEN]
      ,[PABBM]
      ,[PABLM]
      ,[AUFME]
      ,[PLVKP]
      ,[VPEIN]
      ,[PLEKP]
      ,[PLEKN]
      ,[EPEIN]
      ,[WAEEK]
      ,[WAELA]
      ,[MEINS]
      ,[MELOG]
      ,[MEBPR]
      ,[MEAUF]
      ,[RGART]
      ,[MIAMG]
      ,[NDISP]
      ,[FBDAT]
      ,[SBDAT]
      ,[FLDAT]
      ,[SLDAT]
      ,[APSTP]
      ,[BEDAT]
      ,[VREGE]
      ,[ABELN]
      ,[ABELP]
      ,[ETIAG]
      ,[EKKPS]
      ,[VKKPS]
      ,[EKKON]
      ,[VKKON]
      ,[ACTIV]
      ,[ERNAM]
      ,[ERDAT]
      ,[AENAM]
      ,[AEDAT]
      ,[ECKPKZ]
      ,[VZKON]
      ,[VZKPS]
      ,[EPRGR]
      ,[NVKP]
      ,[VK_AKTIV_AB]
      ,[VK_AKTIV_BI]
      ,[BATNR]
      ,[EKERV]
      ,[REB_VALUE]
      ,[REB_PERC]
      ,[REB_STATUS]
      ,[NO_KALK]
      ,[ASTRA]
      ,[OFFER_TYPE]
      ,[OFFER_TYPE_DSC]
      ,[OFFER_ID]
      ,[OFFER_ID_DSC]
      ,[OFFER_PRDGRP]
      ,[OFFER_PRDGRP_DSC]
      ,[ITEM_CREAT_INDIC]
      ,[PABBM_OFFER_PRC]
      ,[PABBM_OFFER_DSC]
      ,[ASTRA_VAR]
      ,[ZPAGEN]
      ,[ZPAGET]
      ,[ZATTR]
      ,[ZFEATURE]
      ,[ZCOMMENT]
      ,[ZUPLIFTQTY]
      ,[ZPOSITION]
      ,[ZIMAGEST]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[WAKP]
GO

-----------********** WRF_BRANDS - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[WRF_BRANDS_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[WRF_BRANDS_VW]
GO
create view [ecc].[WRF_BRANDS_VW] AS
SELECT [MANDT]
      ,[BRAND_ID]
      ,[BRAND_TYPE]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[WRF_BRANDS]
GO

-----------********** WRF6 - Game ***********---------------------

USE [game]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
IF OBJECT_ID('[ecc].[WRF6_VW]', 'V') IS NOT NULL
    DROP VIEW [ecc].[WRF6_VW]
GO
create view [ecc].[WRF6_VW] AS
SELECT [MANDT]
      ,[LOCNR]
      ,[MATKL]
      ,[SSTUF]
      ,[SORBR]
      ,[ABTNR]
      ,[PRIOT]
      ,[DISPR]
      ,[PROPR]
      ,[PRIMW]
      ,[UPROF]
      ,[WDAUS]
      ,[RQGRP]
      ,[FBPRO]
      ,[PLTYP_P]
      ,[PSTRA]
      ,[MGINT]
  ,CAST(CONCAT(
	  SUBSTRING( cast([SLTTIME] as varchar(255)),1,4),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),5,2),'-',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),7,2),' ',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),9,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),11,2),':',
	  SUBSTRING( cast([SLTTIME] as varchar(255)),13,2)
	  ) AS VARCHAR(255)) DS_LOAD_START_TS

  FROM [game.ecc].[dbo].[WRF6]
GO
