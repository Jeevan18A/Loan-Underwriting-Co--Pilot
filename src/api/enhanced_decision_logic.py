"""
Enhanced decision logic that accounts for data imbalance
"""

def get_enhanced_recommendation(prediction: float, application_data: dict) -> str:
    """
    Get recommendation based on prediction and risk factors
    Accounts for the fact that the model was trained on imbalanced data
    """
    
    # Extract key risk factors
    due_payment = application_data.get('DUE_PAYMENT', 0)
    balance = application_data.get('ACCCURRENTBALANCE', 0)
    investment = application_data.get('INVESTMENT_TOTAL', 0)
    compensation_charged = application_data.get('COMPENSATION_CHARGED', 'N')
    installment_size = application_data.get('INSTALL_SIZE', 0)
    client_type = application_data.get('CLIENT_TYPE', 'Urban')
    
    # Calculate risk score based on key factors
    risk_score = 0
    
    # Due payment risk (most important factor)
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
    
    # Investment risk (inverse - lower investment = higher risk)
    if investment < 1000000:
        risk_score += 20
    elif investment < 5000000:
        risk_score += 10
    elif investment < 10000000:
        risk_score += 5
    
    # Compensation charged (major red flag)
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
    
    # Adjust model prediction based on risk score
    # Since the model is biased towards low probabilities, we amplify it
    adjusted_prediction = prediction + (risk_score / 100) * 0.9
    
    # Cap at 1.0
    adjusted_prediction = min(adjusted_prediction, 1.0)
    
    # Make decision based on adjusted probability
    if adjusted_prediction > 0.6:
        return "REJECT LOAN"
    elif adjusted_prediction > 0.4:
        return "REVIEW WITH ADDITIONAL DOCUMENTATION"
    else:
        return "APPROVE LOAN"

def classify_enhanced_risk(prediction: float, application_data: dict) -> str:
    """
    Classify risk level using enhanced logic
    """
    due_payment = application_data.get('DUE_PAYMENT', 0)
    balance = application_data.get('ACCCURRENTBALANCE', 0)
    compensation_charged = application_data.get('COMPENSATION_CHARGED', 'N')
    
    # Quick risk flags
    red_flags = 0
    if due_payment > 50000:
        red_flags += 1
    if balance <= 0:
        red_flags += 1
    if compensation_charged == 'Y':
        red_flags += 1
    
    # Adjust risk classification based on red flags
    if red_flags >= 2:
        # Force higher risk if multiple red flags
        if prediction > 0.3:
            return "VERY HIGH"
        elif prediction > 0.2:
            return "HIGH"
        else:
            return "MEDIUM"
    else:
        # Use normal classification
        if prediction > 0.7:
            return "VERY HIGH"
        elif prediction > 0.6:
            return "HIGH"
        elif prediction > 0.4:
            return "MEDIUM"
        elif prediction > 0.2:
            return "LOW"
        else:
            return "VERY LOW"
