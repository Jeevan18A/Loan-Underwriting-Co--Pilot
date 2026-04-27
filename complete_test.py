#!/usr/bin/env python3
"""
Complete test suite for the Loan Underwriting Copilot
"""

import requests
import json
import time

API_BASE_URL = "http://localhost:8001/api/v1"

def test_api_health():
    """Test API health check"""
    print("🏥 Testing API Health...")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ API Health Check Passed")
            return True
        else:
            print(f"❌ API Health Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API Health Error: {e}")
        return False

def test_enhanced_decision_logic():
    """Test the enhanced decision logic through API"""
    print("\n🧠 Testing Enhanced Decision Logic...")
    
    test_cases = [
        {
            "name": "HIGH RISK (Should Reject)",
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
            "expected_decision": "REJECT LOAN"
        },
        {
            "name": "LOW RISK (Should Approve)",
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
            "expected_decision": "APPROVE LOAN"
        },
        {
            "name": "MEDIUM RISK (Should Review)",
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
            "expected_decision": "REVIEW WITH ADDITIONAL DOCUMENTATION"
        }
    ]
    
    all_passed = True
    for test_case in test_cases:
        try:
            response = requests.post(
                f"{API_BASE_URL}/predict",
                json={
                    "application": test_case["data"],
                    "include_explanation": True
                },
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                actual_decision = result["recommendation"]
                probability = result["prediction"]
                risk_level = result["risk_level"]
                
                print(f"\n  📋 {test_case['name']}")
                print(f"     Probability: {probability:.1%}")
                print(f"     Risk Level: {risk_level}")
                print(f"     Decision: {actual_decision}")
                print(f"     Expected: {test_case['expected_decision']}")
                
                if actual_decision == test_case["expected_decision"]:
                    print("     ✅ PASS")
                else:
                    print("     ❌ FAIL")
                    all_passed = False
            else:
                print(f"  ❌ API Error: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            print(f"  ❌ Test Error: {e}")
            all_passed = False
    
    return all_passed

def test_model_info():
    """Test model information endpoint"""
    print("\n🤖 Testing Model Information...")
    try:
        response = requests.get(f"{API_BASE_URL}/models/info", timeout=10)
        if response.status_code == 200:
            info = response.json()
            print(f"✅ Model Status: {info['status']}")
            print(f"✅ Features Count: {info['features_count']}")
            print(f"✅ Model Types: {', '.join(info['model_types'])}")
            return True
        else:
            print(f"❌ Model Info Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Model Info Exception: {e}")
        return False

def main():
    """Run complete test suite"""
    print("🚀 Loan Underwriting Copilot - Complete Test Suite")
    print("=" * 60)
    
    # Test API Health
    health_ok = test_api_health()
    
    if not health_ok:
        print("\n❌ API is not running. Please start the API server first:")
        print("   python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8001")
        return
    
    # Test Model Information
    model_ok = test_model_info()
    
    # Test Enhanced Decision Logic
    decision_ok = test_enhanced_decision_logic()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY:")
    print(f"   API Health: {'✅ PASS' if health_ok else '❌ FAIL'}")
    print(f"   Model Info: {'✅ PASS' if model_ok else '❌ FAIL'}")
    print(f"   Decision Logic: {'✅ PASS' if decision_ok else '❌ FAIL'}")
    
    if health_ok and model_ok and decision_ok:
        print("\n🎉 ALL TESTS PASSED! Application is ready for testing.")
        print("\n📱 Access the web application at: http://localhost:8501")
        print("📖 API Documentation at: http://localhost:8001/docs")
    else:
        print("\n⚠️  Some tests failed. Please check the issues above.")
    
    print("\n🧪 Manual Testing Instructions:")
    print("1. Open http://localhost:8501 in your browser")
    print("2. Go to '📝 Smart Application' tab")
    print("3. Enter test data and click '🔮 Analyze Application'")
    print("4. Check if decisions match expected results")
    print("5. Try the '🎯 Quick Assessment' tab for sample applications")

if __name__ == "__main__":
    main()
