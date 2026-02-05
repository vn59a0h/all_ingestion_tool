# 📋 Complete Table Ingestion CSV Reference

## **Final CSV Structure (All Columns)**

```csv
"SAP Table Name","Banner","Load Type","Business Domain","Source System","DAG Schedule Time"
```

---

## **Column Guide**

### 1️⃣ **SAP Table Name** *(Required)*
- **Type:** Text
- **Format:** Uppercase (e.g., A071, MBEW, KONP, MEAN)
- **Source:** SAP ERP system
- **Example:** "A071", "MBEW", "KONP"
- **Notes:** Must have corresponding SE15 file in `user_input/SE15_Files/{TableName}/`

### 2️⃣ **Banner** *(Required)*
- **Type:** Dropdown
- **Valid Values:**
  - `Game`
  - `Makro`
  - `Builders`
  - `Massmart`
- **Example:** "Game", "Makro", "Builders", "Massmart"
- **Notes:** Each banner may have different column names and mappings

### 3️⃣ **Load Type** *(Required)*
- **Type:** Dropdown
- **Valid Values:**
  - `Incremental` - Load only new/changed records
  - `Full` - Load all records
- **Example:** "Incremental", "Full"
- **Notes:** Controls refresh mode in bucket configuration

### 4️⃣ **Business Domain** *(Required)* ⭐ **NEW**
- **Type:** Dropdown
- **Format:** `"Display Name (domain_code)"`
- **Valid Values:**
  - `Merchandise (mdse)`
  - `Material/Batch (mb)`
  - `Finance (finance)`
  - `Customer (cust)`
  - `Supply Chain (supply_chain)`
- **Example:** "Merchandise (mdse)"
- **Notes:**
  - Determines schema base name
  - Combined with auto-detected sensitivity for final schema
  - Code extracts domain_code automatically

### 5️⃣ **Source System** *(Required)* ⭐ **NEW**
- **Type:** Text/Dropdown
- **Format:** Uppercase (auto-normalized)
- **Common Values:**
  - `ECC` - SAP ERP Central Component
  - `CAR` - Customer Accounts Receivable
  - `EWM` - Extended Warehouse Management
  - `S4` - SAP S/4HANA
  - `BW` - SAP BusinessWarehouse
- **Custom Values:** Allowed (any text uppercase)
- **Example:** "ECC", "CAR", "EWM"
- **Notes:**
  - Used to construct icdsTableName: `banner.source_system.table`
  - No hardcoding - fully user-configurable
  - Different tables can have different source systems

### 6️⃣ **DAG Schedule Time** *(Required)*
- **Type:** Cron Expression
- **Format:** `"minute hour * * *"` (Airflow/cron format)
- **Example:** "30 0 * * *" (daily at 12:30 AM)
- **Notes:**
  - Defines when the DAG runs
  - Standard cron syntax

---

## **Data Sensitivity (Auto-Detected)**

The pipeline **automatically detects** this from SE15 files:
- `hs` (Highly Secure) → `_highsecure` in schema name
- `se` (Sensitive) → `_secure` in schema name
- `ns` (Non-sensitive) → `_tables` in schema name

**Users do NOT select this** - it's determined by column classification.

---

## **Schema Construction Logic**

### Formula
```
Final Schema = sa_{domain_code}_dl_{sensitivity_suffix}
```

### Example Flows

**Flow 1: Merchandise table with Sensitive data**
```
User Input:
  - Business Domain: "Merchandise (mdse)"
  - Source System: "ECC"

Extracted: domain_code = "mdse"

SE15 Analysis: Detects sensitivity = "se" (Sensitive)

Schema Mapping: mdse + se = sa_mdse_dl_secure ✅
```

**Flow 2: Customer table with Highly Secure data**
```
User Input:
  - Business Domain: "Customer (cust)"
  - Source System: "CAR"

Extracted: domain_code = "cust"

SE15 Analysis: Detects sensitivity = "hs" (Highly Secure)

Schema Mapping: cust + hs = sa_cust_dl_highsecure ✅
```

**Flow 3: Material/Batch table with Non-sensitive data**
```
User Input:
  - Business Domain: "Material/Batch (mb)"
  - Source System: "EWM"

Extracted: domain_code = "mb"

SE15 Analysis: Detects sensitivity = "ns" (Non-sensitive)

Schema Mapping: mb + ns = sa_mb_dl_tables ✅
```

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

---

## **Excel Setup Instructions**

### 1. **SAP Table Name Column**
- No validation (free text)
- Ensure file exists at `user_input/SE15_Files/{table}/`

### 2. **Banner Column**
Data Validation → List:
```
Game
Makro
Builders
Massmart
```

### 3. **Load Type Column**
Data Validation → List:
```
Incremental
Full
```

### 4. **Business Domain Column** ⭐
Data Validation → List:
```
Merchandise (mdse)
Material/Batch (mb)
Finance (finance)
Customer (cust)
Supply Chain (supply_chain)
```

### 5. **Source System Column** ⭐
Data Validation → List (allow custom):
```
ECC
CAR
EWM
S4
BW
```
Allow typing custom values

### 6. **DAG Schedule Time Column**
- No validation (free text with helper text)
- Provide examples in comments

---

## **Validation & Safety**

✅ **SAP Table Name:** Must have SE15 file
✅ **Banner:** Must be in dropdown (4 options)
✅ **Load Type:** Must be in dropdown (2 options)
✅ **Business Domain:** Must be in dropdown (5 options) → Maps to predefined schemas
✅ **Source System:** User-configurable → Applied to icdsTableName
✅ **DAG Schedule Time:** Valid cron expression
✅ **Sensitivity:** Auto-detected from SE15 files
✅ **Schema:** Dynamically constructed from domain + sensitivity
✅ **Validation:** Code enforces all rules - no invalid schemas can be created

**Result: 100% Safe, User-Configurable, Schema-Validated Pipeline! 🛡️**

---

## **Files Referenced**

- **CSV File:** `/Users/vn59a0h/Desktop/Tools/user_input/Table Ingestion.csv`
- **Schema Config:** `/Users/vn59a0h/Desktop/Tools/config/schemas.json`
- **Validator:** `/Users/vn59a0h/Desktop/Tools/src/pipeline/schema_validator.py`
- **Data Loader:** `/Users/vn59a0h/Desktop/Tools/src/pipeline/data_loading.py`
