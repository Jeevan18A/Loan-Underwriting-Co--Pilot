#!/usr/bin/env python3
"""
Quick test script to verify loan approval/rejection logic
"""

import requests
import json
import time

API_BASE_URL = "http://localhost:8000/api/v1"

def test_application(test_name, application_data, expected_decision):
    """Test a single loan application"""
    print(f"\n🧪 Testing: {test_name}")
    print("=" * 50)
    
    try:
        response = requests.post(f"{API_BASE_URL}/predict", json={
            "application": application_data,
            "include_explanation": True
        }, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            probability = result['prediction']
            risk_level = result['risk_level']
            recommendation = result['recommendation']
            
            print(f"📊 Default Probability: {probability:.1%}")
            print(f"🎯 Risk Level: {risk_level}")
            print(f"🏆 Recommendation: {recommendation}")
            
            # Check if decision matches expectation
            if recommendation == expected_decision:
                print("✅ PASS: Decision matches expectation")
            else:
                print(f"❌ FAIL: Expected {expected_decision}, got {recommendation}")
            
            # Show top 3 risk factors
            if result.get('explanation'):
                print("\n🔍 Top 3 Risk Factors:")
                for i, factor in enumerate(result['explanation'][:3], 1):
                    print(f"  {i}. {factor['feature']}: {factor['importance']:.3f}")
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Connection Error: {e}")

def main():
    print("🏦 Loan Underwriting Decision Test Suite")
    print("=" * 60)
    
    # Test cases
    test_cases = [
        {
            "name": "Ideal Candidate (Should Approve)",
            "data": {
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
            "expected": "APPROVE LOAN"
        },
        {
            "name": "Good Profile (Should Approve)",
            "data": {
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
            },
            "expected": "APPROVE LOAN"
        },
        {
            "name": "Borderline Case (Should Review)",
            "data": {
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
            },
            "expected": "REVIEW WITH ADDITIONAL DOCUMENTATION"
        },
        {
            "name": "High Risk (Should Reject)",
            "data": {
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
            "expected": "REJECT LOAN"
        },
        {
            "name": "Very Poor Profile (Should Reject)",
            "data": {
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
            },
            "expected": "REJECT LOAN"
        }
    ]
    
    # Run all test cases
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}/{len(test_cases)}")
        test_application(test_case["name"], test_case["data"], test_case["expected"])
        time.sleep(1)  # Small delay between requests
    
    print(f"\n{'='*60}")
    print("🎉 Test Suite Completed!")
    print("\n📊 Summary:")
    print("- Check above results for PASS/FAIL status")
    print("- All probabilities should be between 0-1")
    print("- Risk levels should match probability ranges")
    print("- Recommendations should follow the decision logic")

if __name__ == "__main__":
    main()
