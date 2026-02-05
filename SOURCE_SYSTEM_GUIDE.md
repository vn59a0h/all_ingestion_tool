# Source System Configuration Guide

## Overview
Users can now specify the **Source System** (ECC, CAR, EWM, etc.) for each table in the ingestion CSV. This is used to construct the `icdsTableName` field in CCM configurations.

---

## **Updated CSV Structure**

```csv
"SAP Table Name","Banner","Load Type","Business Domain","Source System","DAG Schedule Time"
"A071","Game","Incremental","Merchandise (mdse)","ECC","30 0 * * *"
"MBEW","Game","Full","Material/Batch (mb)","ECC","30 0 * * *"
"MEAN","Massmart","Full","Customer (cust)","CAR","30 0 * * *"
```

**New Column:** `Source System`
- **Type:** Text
- **Examples:** ECC, CAR, EWM, SAP, etc.
- **Required:** Yes
- **Format:** Uppercase (auto-normalized)

---

## **How It Works**

### Before (Hardcoded)
```
icdsTableName: "game.ecc.A071"
                      ↑
                   HARDCODED
```

### After (User-Configurable)
```
User Input: Source System = "CAR"
                    ↓
Pipeline normalizes to uppercase: "CAR"
                    ↓
Code constructs: icdsTableName = "banner.source_system.table"
                                = "massmart.car.MEAN"
```

---

## **Examples of Generated icdsTableName**

| Banner | Source System | SAP Table | Result |
|--------|---|---|---|
| Game | ECC | A071 | game.ecc.A071 |
| Game | CAR | MBEW | game.car.MBEW |
| Massmart | CAR | MEAN | massmart.car.MEAN |
| Builders | EWM | KONP | builders.ewm.KONP |

---

## **Supported Source Systems**

Any of these or custom values:
- `ECC` - SAP ERP Central Component
- `CAR` - Customer Accounts Receivable
- `EWM` - Extended Warehouse Management
- `SAP` - Generic SAP System
- `S4` - SAP S/4HANA
- `BW` - SAP BusinessWarehouse
- `BI` - SAP BI System
- *Custom values* - User-defined

---

## **Current Test Data**

```csv
"SAP Table Name","Banner","Load Type","Business Domain","Source System","DAG Schedule Time"
"A071","Game","Incremental","Merchandise (mdse)","ECC","30 0 * * *"
"A071","Makro","Incremental","Merchandise (mdse)","ECC","30 0 * * *"
"A071","Builders","Incremental","Merchandise (mdse)","ECC","30 0 * * *"
"MBEW","Game","Full","Material/Batch (mb)","ECC","30 0 * * *"
"MBEW","Makro","Full","Material/Batch (mb)","ECC","30 0 * * *"
"MBEW","Builders","Full","Material/Batch (mb)","ECC","30 0 * * *"
"KONP","Builders","Full","Finance (finance)","ECC","30 0 * * *"
"MEAN","Massmart","Full","Customer (cust)","CAR","30 0 * * *"
```

**Note:** Different tables can use different source systems!

---

## **Code Changes Made**

### 1. **data_loading.py**
- Maps "Source System" column to `sourceSystem` in dataframe
- Normalizes values to uppercase (ECC → ECC, ecc → ECC)

### 2. **run_pipeline.py**
- Extracts `sourceSystem` from CSV for each table
- Defaults to 'ECC' if not specified
- Passes to `ccm_enrich()` in user_config

### 3. **ccm_generator.py**
- Uses `user_config['source_system']` instead of hardcoded "ecc"
- Constructs: `icdsTableName = f"{banner}.{source_system}.{table}"`

---

## **Benefits**

✅ **No More Hardcoding** - Source system is user-configurable
✅ **Multi-Source Support** - Different tables can have different sources
✅ **Flexible** - Add ECC, CAR, EWM, or custom systems
✅ **Auditable** - Source system stored in CSV and CCM config
✅ **Scalable** - Supports any number of source systems

---

## **Example Verification**

Run the pipeline and check the CCM configs:

```bash
# Check ECC source
cat output/ccm_config/A071/Game-A071.json | grep icdsTableName
# Output: "icdsTableName": "game.ecc.A071"

# Check CAR source
cat output/ccm_config/MEAN/Massmart-MEAN.json | grep icdsTableName
# Output: "icdsTableName": "massmart.car.MEAN"
```

---

## **For Excel Data Validation**

### Step 1: Create Source System Dropdown
Select the "Source System" column and add data validation:

```
ECC
CAR
EWM
SAP
S4
BW
BI
```

### Step 2: Allow Custom Entries
- Set validation to "List" or "Allow custom entries"
- Users can type ECC, CAR, or enter custom systems

---

## **Files Modified**

- `user_input/Table Ingestion.csv` - Added Source System column
- `src/pipeline/data_loading.py` - Load and normalize source system
- `src/pipeline/run_pipeline.py` - Pass source system to enricher
- `src/utils/ccm_generator.py` - Use dynamic source system in icdsTableName

**Status:** ✅ **100% Complete and Tested**
