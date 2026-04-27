# 🏦 Loan Approval/Rejection Criteria Guide

## 📊 Decision Logic Overview

The Loan Underwriting Copilot uses a **probability-based decision system** with clear thresholds:

### **🎯 Default Probability Thresholds**

| Default Probability | Risk Level | Decision | Color Code |
|-------------------|------------|----------|------------|
| **0.00 - 0.20** | VERY LOW | ✅ **APPROVE LOAN** | 🟢 Green |
| **0.21 - 0.40** | LOW | ✅ **APPROVE LOAN** | 🟢 Green |
| **0.41 - 0.60** | MEDIUM | 🟡 **REVIEW WITH ADDITIONAL DOCUMENTATION** | 🟡 Yellow |
| **0.61 - 0.70** | HIGH | 🔴 **REJECT LOAN** | 🔴 Red |
| **0.71 - 1.00** | VERY HIGH | 🔴 **REJECT LOAN** | 🔴 Red |

---

## 🔍 Key Factors Influencing Decisions

### **📈 Positive Factors (Lead to Approval)**
- **High Investment Total** (> ₹10,000,000)
- **Good Current Balance** (> ₹1,000,000)
- **No Due Payments** (DUE_PAYMENT = 0)
- **No Compensation Charges** (COMPENSATION_CHARGED = 'N')
- **Urban Client Type** (CLIENT_TYPE = 'Urban')
- **Good Repayment Mode** (REPAY_MODE = 'N')

### **📉 Negative Factors (Lead to Rejection)**
- **Low Investment Total** (< ₹2,000,000)
- **Zero/Negative Balance** (ACCCURRENTBALANCE <= 0)
- **High Due Payments** (DUE_PAYMENT > ₹50,000)
- **Compensation Charges Applied** (COMPENSATION_CHARGED = 'Y')
- **Rural Client Type** (CLIENT_TYPE = 'Rural')
- **Large Installment Size** (> ₹100,000)

---

## 🧪 Test Cases to Verify Decision Logic

### **✅ APPROVAL Test Cases**

#### **Test Case 1: Ideal Candidate (Should Approve)**
```json
{
  "ACC_NO": 27010017245,
  "INVESTMENT_TOTAL": 15000000,
  "ACCCURRENTBALANCE": 2000000,
  "INF_MARITAL_STATUS": "M",
  "INF_GENDER": "M",
  "INSTALL_SIZE": 25000.0,
  "DUE_PAYMENT": 0,
  "COMPENSATION_CHARGED": "N",
  "CLIENT_TYPE": "Urban",
  "REPAY_MODE": "N"
}
```
**Expected Result**: ✅ APPROVE LOAN | Probability: ~2-15% | Risk: VERY LOW/LOW

#### **Test Case 2: Good Profile (Should Approve)**
```json
{
  "ACC_NO": 27010017421,
  "INVESTMENT_TOTAL": 8000000,
  "ACCCURRENTBALANCE": 1500000,
  "INF_MARITAL_STATUS": "S",
  "INF_GENDER": "F",
  "INSTALL_SIZE": 35000.0,
  "DUE_PAYMENT": 5000,
  "COMPENSATION_CHARGED": "N",
  "CLIENT_TYPE": "Semi-urban",
  "REPAY_MODE": "N"
}
```
**Expected Result**: ✅ APPROVE LOAN | Probability: ~15-35% | Risk: LOW

---

### **🟡 REVIEW Test Cases**

#### **Test Case 3: Borderline Case (Should Review)**
```json
{
  "ACC_NO": 27010017436,
  "INVESTMENT_TOTAL": 5000000,
  "ACCCURRENTBALANCE": 500000,
  "INF_MARITAL_STATUS": "S",
  "INF_GENDER": "F",
  "INSTALL_SIZE": 75000.0,
  "DUE_PAYMENT": 25000,
  "COMPENSATION_CHARGED": "N",
  "CLIENT_TYPE": "Semi-urban",
  "REPAY_MODE": "N"
}
```
**Expected Result**: 🟡 REVIEW WITH ADDITIONAL DOCUMENTATION | Probability: ~45-55% | Risk: MEDIUM

#### **Test Case 4: Mixed Signals (Should Review)**
```json
{
  "ACC_NO": 27010017489,
  "INVESTMENT_TOTAL": 6000000,
  "ACCCURRENTBALANCE": 200000,
  "INF_MARITAL_STATUS": "M",
  "INF_GENDER": "M",
  "INSTALL_SIZE": 80000.0,
  "DUE_PAYMENT": 30000,
  "COMPENSATION_CHARGED": "N",
  "CLIENT_TYPE": "Urban",
  "REPAY_MODE": "Y"
}
```
**Expected Result**: 🟡 REVIEW WITH ADDITIONAL DOCUMENTATION | Probability: ~40-60% | Risk: MEDIUM

---

### **❌ REJECTION Test Cases**

#### **Test Case 5: High Risk (Should Reject)**
```json
{
  "ACC_NO": 27010017458,
  "INVESTMENT_TOTAL": 1000000,
  "ACCCURRENTBALANCE": 0,
  "INF_MARITAL_STATUS": "M",
  "INF_GENDER": "M",
  "INSTALL_SIZE": 150000.0,
  "DUE_PAYMENT": 100000,
  "COMPENSATION_CHARGED": "Y",
  "CLIENT_TYPE": "Rural",
  "REPAY_MODE": "N"
}
```
**Expected Result**: ❌ REJECT LOAN | Probability: ~70-90% | Risk: VERY HIGH

#### **Test Case 6: Very Poor Profile (Should Reject)**
```json
{
  "ACC_NO": 27010017512,
  "INVESTMENT_TOTAL": 500000,
  "ACCCURRENTBALANCE": -10000,
  "INF_MARITAL_STATUS": "D",
  "INF_GENDER": "M",
  "INSTALL_SIZE": 200000.0,
  "DUE_PAYMENT": 150000,
  "COMPENSATION_CHARGED": "Y",
  "CLIENT_TYPE": "Rural",
  "REPAY_MODE": "Y"
}
```
**Expected Result**: ❌ REJECT LOAN | Probability: ~80-95% | Risk: VERY HIGH

---

## 🔬 How to Test These Cases

### **Method 1: Through Web Interface**
1. Open http://localhost:8501
2. Go to **"📝 Smart Application"** tab
3. Enter the test case data manually
4. Click **"🔮 Analyze Application"**
5. Check the results

### **Method 2: Through API**
```bash
# Test Case 1 (Should Approve)
curl -X POST "http://localhost:8000/api/v1/predict" \
-H "Content-Type: application/json" \
-d '{
  "application": {
    "ACC_NO": 27010017245,
    "INVESTMENT_TOTAL": 15000000,
    "ACCCURRENTBALANCE": 2000000,
    "INF_MARITAL_STATUS": "M",
    "INF_GENDER": "M",
    "INSTALL_SIZE": 25000.0,
    "DUE_PAYMENT": 0,
    "COMPENSATION_CHARGED": "N",
    "CLIENT_TYPE": "Urban",
    "REPAY_MODE": "N"
  },
  "include_explanation": true
}'

# Test Case 5 (Should Reject)
curl -X POST "http://localhost:8000/api/v1/predict" \
-H "Content-Type: application/json" \
-d '{
  "application": {
    "ACC_NO": 27010017458,
    "INVESTMENT_TOTAL": 1000000,
    "ACCCURRENTBALANCE": 0,
    "INF_MARITAL_STATUS": "M",
    "INF_GENDER": "M",
    "INSTALL_SIZE": 150000.0,
    "DUE_PAYMENT": 100000,
    "COMPENSATION_CHARGED": "Y",
    "CLIENT_TYPE": "Rural",
    "REPAY_MODE": "N"
  },
  "include_explanation": true
}'
```

### **Method 3: Through Quick Assessment Tab**
1. Open http://localhost:8501
2. Go to **"🎯 Quick Assessment"** tab
3. Click on sample applications to see pre-configured test cases

---

## 📊 Expected Results Summary

| Test Case | Investment | Balance | Due Payment | Expected Decision | Expected Probability |
|-----------|------------|---------|-------------|-------------------|---------------------|
| 1 (Ideal) | ₹15M | ₹2M | ₹0 | ✅ APPROVE | 2-15% |
| 2 (Good) | ₹8M | ₹1.5M | ₹5K | ✅ APPROVE | 15-35% |
| 3 (Borderline) | ₹5M | ₹500K | ₹25K | 🟡 REVIEW | 45-55% |
| 4 (Mixed) | ₹6M | ₹200K | ₹30K | 🟡 REVIEW | 40-60% |
| 5 (High Risk) | ₹1M | ₹0 | ₹100K | ❌ REJECT | 70-90% |
| 6 (Very Poor) | ₹500K | -₹10K | ₹150K | ❌ REJECT | 80-95% |

---

## 🔍 Feature Impact Analysis

### **Most Influential Features**
1. **DUE_PAYMENT** - Higher due payments significantly increase default probability
2. **ACCCURRENTBALANCE** - Lower balances indicate higher risk
3. **INVESTMENT_TOTAL** - Higher investments show financial stability
4. **COMPENSATION_CHARGED** - Indicates previous payment issues
5. **INSTALL_SIZE** - Higher installments increase payment burden

### **Less Influential Features**
1. **INF_GENDER** - Minor impact on risk assessment
2. **INF_MARITAL_STATUS** - Slight correlation with stability
3. **ACC_NO** - Account number (no real impact)
4. **CLIENT_TYPE** - Geographic location factor
5. **REPAY_MODE** - Historical repayment behavior

---

## ⚠️ Important Notes

### **Decision Boundaries**
- **0.40 Probability Threshold**: Below this = APPROVE
- **0.60 Probability Threshold**: Above this = REJECT  
- **0.40-0.60 Range**: REVIEW zone requiring additional documentation

### **Model Confidence**
- **Very High Confidence**: < 10% or > 90% probability
- **High Confidence**: 10-25% or 75-90% probability
- **Medium Confidence**: 25-40% or 60-75% probability
- **Low Confidence**: 40-60% probability (REVIEW zone)

### **Real-world Application**
- **APPROVE**: Standard loan processing
- **REVIEW**: Request additional documents (bank statements, income proof)
- **REJECT**: Deny loan application with reason

---

## 🧪 Verification Checklist

### **For Each Test Case, Verify:**
- [ ] Correct risk level classification
- [ ] Appropriate recommendation (APPROVE/REVIEW/REJECT)
- [ ] Probability within expected range
- [ ] Feature importance makes sense
- [ ] Color coding matches risk level
- [ ] Decision explanation is clear

### **System Health Checks:**
- [ ] API responds correctly (< 1 second)
- [ ] Frontend displays results properly
- [ ] All text is visible and readable
- [ ] Charts and visualizations load correctly
- [ ] Credit memo generation works

---

**🎯 Use this guide to thoroughly test and validate your loan approval system!**
