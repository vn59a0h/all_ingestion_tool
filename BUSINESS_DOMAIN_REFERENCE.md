# Business Domain Dropdowns Reference

Based on the fixed schemas in `config/schemas.json`, here are the EXACT Business Domain options for your dropdown:

## 📋 **Dropdown Options Format**

Use this format in your Table Ingestion.csv: `"Display Name (domain_code)"`

---

## **5 Business Domain Dropdowns**

### 1. **Merchandise (mdse)**
- **Code:** `mdse`
- **Available Sensitivity Levels:** hs, se, ns
- **Generated Schemas:**
  - `sa_mdse_dl_highsecure` (if data sensitivity = hs)
  - `sa_mdse_dl_secure` (if data sensitivity = se)
  - `sa_mdse_dl_tables` (if data sensitivity = ns)

### 2. **Material/Batch (mb)**
- **Code:** `mb`
- **Available Sensitivity Levels:** hs, se, ns
- **Generated Schemas:**
  - `sa_mb_dl_highsecure` (if data sensitivity = hs)
  - `sa_mb_dl_secure` (if data sensitivity = se)
  - `sa_mb_dl_tables` (if data sensitivity = ns)

### 3. **Finance (finance)**
- **Code:** `finance`
- **Available Sensitivity Levels:** hs, se, ns
- **Generated Schemas:**
  - `sa_finance_dl_highsecure` (if data sensitivity = hs)
  - `sa_finance_dl_secure` (if data sensitivity = se)
  - `sa_finance_dl_tables` (if data sensitivity = ns)

### 4. **Customer (cust)**
- **Code:** `cust`
- **Available Sensitivity Levels:** hs, se, ns
- **Generated Schemas:**
  - `sa_cust_dl_highsecure` (if data sensitivity = hs)
  - `sa_cust_dl_secure` (if data sensitivity = se)
  - `sa_cust_dl_tables` (if data sensitivity = ns)

### 5. **Supply Chain (supply_chain)**
- **Code:** `supply_chain`
- **Available Sensitivity Levels:** hs, se, ns
- **Generated Schemas:**
  - `sa_supply_chain_dl_highsecure` (if data sensitivity = hs)
  - `sa_supply_chain_dl_secure` (if data sensitivity = se)
  - `sa_supply_chain_dl_tables` (if data sensitivity = ns)

---

## **How It Works**

1. **User selects** a Business Domain from dropdown (e.g., "Merchandise (mdse)")
2. **Code extracts** the domain code: `mdse`
3. **Pipeline detects** sensitivity level from SE15 files: `se`
4. **Validator looks up** the mapping: `mdse + se = sa_mdse_dl_secure`
5. **Table is placed** in that schema ✅

---

## **Current CSV Example**

```csv
"SAP Table Name","Banner","Load Type","Business Domain","DAG Schedule Time"
"A071","Game","Incremental","Merchandise (mdse)","30 0 * * *"
"MBEW","Game","Full","Material/Batch (mb)","30 0 * * *"
"KONP","Builders","Full","Finance (finance)","30 0 * * *"
"MEAN","Massmart","Full","Customer (cust)","30 0 * * *"
```

---

## **For Excel/Google Sheets Data Validation**

If setting up data validation dropdowns, use these **exactly**:

```
Merchandise (mdse)
Material/Batch (mb)
Finance (finance)
Customer (cust)
Supply Chain (supply_chain)
```

---

## **Sensitivity Levels (Auto-Detected)**

The pipeline automatically detects these from SE15 files - **NO user input needed**:
- `hs` (Highly Secure)
- `se` (Sensitive)
- `ns` (Non-sensitive)

---

## **Safety Check**

Every combination is **100% predefined**:
- 5 domains × 3 sensitivities = **15 possible schemas**
- All 15 exist in `config/schemas.json` ✅
- No ad-hoc schemas possible ✅
- Validation enforced in code ✅
