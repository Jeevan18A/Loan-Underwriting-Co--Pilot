#!/usr/bin/env python3
"""
Quick test to verify loan decision logic
"""

import requests
import json

def test_loan_decision(name, application_data):
    """Test a single loan application"""
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/predict",
            json={
                "application": application_data,
                "include_explanation": True
            },
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n=== {name} ===")
            print(f"Probability: {result['prediction']:.1%}")
            print(f"Risk Level: {result['risk_level']}")
            print(f"Recommendation: {result['recommendation']}")
            
            # Check if decision makes sense
            prob = result['prediction']
            if prob > 0.6:
                expected = "REJECT LOAN"
            elif prob > 0.4:
                expected = "REVIEW WITH ADDITIONAL DOCUMENTATION"
            else:
                expected = "APPROVE LOAN"
            
            if result['recommendation'] == expected:
                print("✅ Decision logic working correctly")
            else:
                print(f"❌ Expected: {expected}")
            
            return result
        else:
            print(f"API Error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Connection Error: {e}")
        return None

print("🔍 Testing Loan Decision Logic...")

# Test Case 1: High Risk (should reject)
high_risk = {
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

# Test Case 2: Very High Risk (should reject)
very_high_risk = {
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

# Test Case 3: Low Risk (should approve)
low_risk = {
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

# Test Case 4: Medium Risk (should review)
medium_risk = {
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

test_loan_decision("HIGH RISK (Should Reject)", high_risk)
test_loan_decision("VERY HIGH RISK (Should Reject)", very_high_risk)
test_loan_decision("LOW RISK (Should Approve)", low_risk)
test_loan_decision("MEDIUM RISK (Should Review)", medium_risk)

print("\n🎯 Decision Thresholds:")
print("0.00 - 0.40 (0-40%) = APPROVE LOAN")
print("0.41 - 0.60 (41-60%) = REVIEW WITH ADDITIONAL DOCUMENTATION")
print("0.61 - 1.00 (61-100%) = REJECT LOAN")
