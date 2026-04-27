import json
from datetime import datetime
from typing import Dict, Any

def generate_report(prediction: float, features: Dict[str, Any], explanation: Dict = None) -> str:
    """
    Generate comprehensive loan underwriting report with risk analysis
    
    Args:
        prediction: Probability of default (0-1)
        features: Dictionary of input features
        explanation: Feature importance explanation (optional)
    
    Returns:
        Comprehensive credit memo report
    """
    
    # Determine risk level and recommendation
    if prediction > 0.7:
        risk_level = "VERY HIGH RISK"
        recommendation = "REJECT LOAN"
        urgency = "IMMEDIATE ATTENTION REQUIRED"
    elif prediction > 0.6:
        risk_level = "HIGH RISK"
        recommendation = "REJECT LOAN"
        urgency = "HIGH PRIORITY"
    elif prediction > 0.4:
        risk_level = "MEDIUM RISK"
        recommendation = "REVIEW WITH ADDITIONAL DOCUMENTATION"
        urgency = "MODERATE PRIORITY"
    elif prediction > 0.2:
        risk_level = "LOW RISK"
        recommendation = "APPROVE WITH STANDARD TERMS"
        urgency = "STANDARD PROCESSING"
    else:
        risk_level = "VERY LOW RISK"
        recommendation = "APPROVE WITH PREFERENTIAL TERMS"
        urgency = "EXPEDITED PROCESSING"
    
    # Extract key financial metrics
    investment_total = features.get('INVESTMENT_TOTAL', 0)
    current_balance = features.get('ACCCURRENTBALANCE', 0)
    due_payment = features.get('DUE_PAYMENT', 0)
    client_type = features.get('CLIENT_TYPE', 'Unknown')
    compensation_charged = features.get('COMPENSATION_CHARGED', 'N')
    
    # Generate risk flags
    risk_flags = []
    
    if due_payment > 0:
        risk_flags.append("⚠️ Outstanding payments detected")
    
    if current_balance <= 0:
        risk_flags.append("⚠️ Zero or negative account balance")
    
    if compensation_charged == 'Y':
        risk_flags.append("⚠️ Compensation charges applied")
    
    if client_type == 'Rural':
        risk_flags.append("ℹ️ Rural location - may require additional verification")
    
    if investment_total < 1000000:  # Less than 10 lakh
        risk_flags.append("ℹ️ Low investment amount")
    
    # Generate positive indicators
    positive_indicators = []
    
    if due_payment == 0:
        positive_indicators.append("✅ No outstanding payments")
    
    if current_balance > 0:
        positive_indicators.append("✅ Positive account balance")
    
    if investment_total > 10000000:  # More than 1 crore
        positive_indicators.append("✅ High investment portfolio")
    
    if compensation_charged == 'N':
        positive_indicators.append("✅ No compensation charges")
    
    # Create the comprehensive report
    report = f"""
# LOAN UNDERWRITING CREDIT MEMO

**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Application ID:** {features.get('ACC_NO', 'N/A')}  

---

## 🎯 EXECUTIVE SUMMARY

**Risk Level:** {risk_level}  
**Default Probability:** {prediction:.1%}  
**Recommendation:** {recommendation}  
**Processing Priority:** {urgency}  

---

## 📊 FINANCIAL OVERVIEW

| Metric | Value | Assessment |
|--------|--------|------------|
| Total Investment | ₹{investment_total:,.2f} | {"Strong" if investment_total > 10000000 else "Moderate" if investment_total > 1000000 else "Limited"} |
| Current Balance | ₹{current_balance:,.2f} | {"Healthy" if current_balance > 0 else "Concerning"} |
| Due Payments | ₹{due_payment:,.2f} | {"Clear" if due_payment == 0 else "Overdue"} |
| Client Type | {client_type} | {"Urban" if client_type == "Urban" else "Semi-Urban" if client_type == "Semi-urban" else "Rural"} |
| Compensation Status | {compensation_charged} | {"Clean" if compensation_charged == 'N' else "Flagged"} |

---

## 🚨 RISK FLAGS

"""
    
    if risk_flags:
        for flag in risk_flags:
            report += f"{flag}\n"
    else:
        report += "✅ No significant risk flags identified\n"
    
    report += "\n## ✅ POSITIVE INDICATORS\n"
    
    if positive_indicators:
        for indicator in positive_indicators:
            report += f"{indicator}\n"
    else:
        report += "ℹ️ Limited positive indicators identified\n"
    
    # Add feature importance explanation if available
    if explanation and 'explanation' in explanation:
        report += "\n## 📈 KEY FACTORS INFLUENCING DECISION\n\n"
        for i, factor in enumerate(explanation['explanation'][:5], 1):
            feature_name = factor['feature'].replace('_', ' ').title()
            importance = factor['importance']
            report += f"{i}. **{feature_name}**: {importance:.3f} impact score\n"
    
    # Add detailed recommendations
    report += f"""
---

## 💡 DETAILED RECOMMENDATIONS

### Primary Action: {recommendation}

"""
    
    if prediction > 0.6:
        report += """
**Risk Mitigation Required:**
- Request additional collateral documentation
- Verify income sources through recent bank statements
- Consider reducing loan amount by 25-40%
- Implement stricter monitoring schedule
- Require guarantor if proceeding

**Alternative Options:**
- Offer secured loan with asset backing
- Suggest smaller loan amount with gradual increase
- Recommend credit improvement plan before reapplication
"""
    elif prediction > 0.4:
        report += """
**Conditions for Approval:**
- Request recent GST returns and ITR filings
- Verify business continuity (minimum 2 years)
- Obtain character reference from existing bank
- Consider moderate loan amount reduction (10-20%)

**Monitoring Requirements:**
- Quarterly financial review
- Monthly payment tracking
- Early warning system for payment delays
"""
    else:
        report += """
**Standard Approval Process:**
- Proceed with normal underwriting timeline
- Offer competitive interest rates
- Consider relationship-based pricing
- Minimal additional documentation required

**Value-added Services:**
- Priority processing available
- Flexible repayment options
- Relationship manager assignment
"""
    
    report += f"""

---

## 📋 COMPLIANCE & NEXT STEPS

**Credit Committee Review:** {"Required" if prediction > 0.5 else "Not Required"}  
**Documentation Needed:** {"Enhanced" if prediction > 0.6 else "Standard" if prediction > 0.3 else "Basic"}  
**Expected Timeline:** {"5-7 working days" if prediction > 0.6 else "3-5 working days" if prediction > 0.3 else "1-2 working days"}  

**Analyst:** AI Underwriting Copilot  
**Review Required:** Human Underwriter  
**Final Authority:** Credit Committee

---

*This report was generated by the Loan Underwriting Copilot AI system. Human review and validation are required before final credit decisions.*
"""
    
    return report

def generate_risk_scorecard(features: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a detailed risk scorecard for the applicant
    """
    scores = {}
    max_score = 100
    
    # Investment score (0-25 points)
    investment = features.get('INVESTMENT_TOTAL', 0)
    if investment > 10000000:
        scores['investment'] = 25
    elif investment > 5000000:
        scores['investment'] = 20
    elif investment > 1000000:
        scores['investment'] = 15
    elif investment > 500000:
        scores['investment'] = 10
    else:
        scores['investment'] = 5
    
    # Balance score (0-20 points)
    balance = features.get('ACCCURRENTBALANCE', 0)
    if balance > 1000000:
        scores['balance'] = 20
    elif balance > 500000:
        scores['balance'] = 15
    elif balance > 100000:
        scores['balance'] = 10
    elif balance > 0:
        scores['balance'] = 5
    else:
        scores['balance'] = 0
    
    # Payment history score (0-25 points)
    due_payment = features.get('DUE_PAYMENT', 0)
    if due_payment == 0:
        scores['payment_history'] = 25
    elif due_payment < 10000:
        scores['payment_history'] = 15
    elif due_payment < 50000:
        scores['payment_history'] = 10
    else:
        scores['payment_history'] = 5
    
    # Client type score (0-15 points)
    client_type = features.get('CLIENT_TYPE', 'Unknown')
    if client_type == 'Urban':
        scores['client_type'] = 15
    elif client_type == 'Semi-urban':
        scores['client_type'] = 10
    elif client_type == 'Rural':
        scores['client_type'] = 5
    else:
        scores['client_type'] = 8
    
    # Compensation score (0-15 points)
    compensation = features.get('COMPENSATION_CHARGED', 'N')
    scores['compensation'] = 15 if compensation == 'N' else 5
    
    total_score = sum(scores.values())
    risk_grade = 'A' if total_score >= 80 else 'B' if total_score >= 60 else 'C' if total_score >= 40 else 'D'
    
    return {
        'total_score': total_score,
        'max_score': max_score,
        'risk_grade': risk_grade,
        'breakdown': scores,
        'recommendation': 'APPROVE' if total_score >= 60 else 'REVIEW' if total_score >= 40 else 'REJECT'
    }