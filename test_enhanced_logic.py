#!/usr/bin/env python3
"""
Test the enhanced decision logic directly
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.api.enhanced_decision_logic import get_enhanced_recommendation, classify_enhanced_risk

def test_enhanced_decision():
    """Test the enhanced decision logic"""
    
    print("🔍 Testing Enhanced Loan Decision Logic")
    print("=" * 60)
    
    # Test cases with same model probabilities but different risk factors
    test_cases = [
        {
            "name": "HIGH RISK (Should Reject)",
            "prediction": 0.093,  # Same as before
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
            }
        },
        {
            "name": "VERY HIGH RISK (Should Reject)",
            "prediction": 0.210,  # Same as before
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
            }
        },
        {
            "name": "LOW RISK (Should Approve)",
            "prediction": 0.019,  # Same as before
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
            }
        },
        {
            "name": "MEDIUM RISK (Should Review)",
            "prediction": 0.084,  # Same as before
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
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n=== {test_case['name']} ===")
        print(f"Original Model Probability: {test_case['prediction']:.1%}")
        
        # Calculate risk score manually to show the logic
        data = test_case['data']
        due_payment = data.get('DUE_PAYMENT', 0)
        balance = data.get('ACCCURRENTBALANCE', 0)
        investment = data.get('INVESTMENT_TOTAL', 0)
        compensation_charged = data.get('COMPENSATION_CHARGED', 'N')
        installment_size = data.get('INSTALL_SIZE', 0)
        client_type = data.get('CLIENT_TYPE', 'Urban')
        
        risk_score = 0
        
        # Due payment risk
        if due_payment > 100000:
            risk_score += 30
        elif due_payment > 50000:
            risk_score += 20
        elif due_payment > 10000:
            risk_score += 10
        elif due_payment > 0:
            risk_score += 5
        
        # Balance risk
        if balance <= 0:
            risk_score += 25
        elif balance < 100000:
            risk_score += 15
        elif balance < 500000:
            risk_score += 5
        
        # Investment risk
        if investment < 1000000:
            risk_score += 20
        elif investment < 5000000:
            risk_score += 10
        elif investment < 10000000:
            risk_score += 5
        
        # Compensation charged
        if compensation_charged == 'Y':
            risk_score += 15
        
        # Installment burden
        if installment_size > 100000:
            risk_score += 10
        elif installment_size > 75000:
            risk_score += 5
        
        # Client type risk
        if client_type == 'Rural':
            risk_score += 5
        elif client_type == 'Semi-urban':
            risk_score += 2
        
        # Adjusted probability
        adjusted_prediction = test_case['prediction'] + (risk_score / 100) * 0.8
        adjusted_prediction = min(adjusted_prediction, 1.0)
        
        print(f"Risk Score: {risk_score}/100")
        print(f"Adjusted Probability: {adjusted_prediction:.1%}")
        
        # Get enhanced recommendation
        recommendation = get_enhanced_recommendation(test_case['prediction'], data)
        risk_level = classify_enhanced_risk(test_case['prediction'], data)
        
        print(f"Enhanced Risk Level: {risk_level}")
        print(f"Enhanced Recommendation: {recommendation}")
        
        # Check if it makes sense
        if "HIGH RISK" in test_case['name'] and "REJECT" in recommendation:
            print("✅ Enhanced logic working correctly!")
        elif "LOW RISK" in test_case['name'] and "APPROVE" in recommendation:
            print("✅ Enhanced logic working correctly!")
        elif "MEDIUM RISK" in test_case['name'] and "REVIEW" in recommendation:
            print("✅ Enhanced logic working correctly!")
        else:
            print("❌ Enhanced logic needs adjustment")
    
    print("\n" + "=" * 60)
    print("🎯 Enhanced Decision Logic Summary:")
    print("- Uses risk factors to adjust model predictions")
    print("- Accounts for data imbalance in training")
    print("- Provides more realistic loan decisions")
    print("- Reduces false approvals for high-risk applications")

if __name__ == "__main__":
    test_enhanced_decision()
