import pandas as pd
import numpy as np

def create_features(df):
    """
    Create financial features and risk indicators for loan underwriting
    """
    df = df.copy()
    
    # Financial ratios based on available columns
    if 'INVESTMENT_TOTAL' in df.columns and 'ACCCURRENTBALANCE' in df.columns:
        # Investment to current balance ratio
        df['investment_balance_ratio'] = df['INVESTMENT_TOTAL'] / (df['ACCCURRENTBALANCE'] + 1)
        
        # Total financial exposure
        df['total_exposure'] = df['INVESTMENT_TOTAL'] + df['ACCCURRENTBALANCE']
        
        # Investment concentration (higher = more concentrated risk)
        df['investment_concentration'] = df['INVESTMENT_TOTAL'] / (df['total_exposure'] + 1)
    
    # Payment behavior features
    if 'INSTALL_SIZE' in df.columns and 'DUE_PAYMENT' in df.columns:
        # Payment ratio (installment size vs due payment)
        df['payment_ratio'] = df['INSTALL_SIZE'] / (df['DUE_PAYMENT'] + 1)
        
        # Payment burden
        df['payment_burden'] = df['INSTALL_SIZE'] / (df['INVESTMENT_TOTAL'] + 1)
        
        # Overdue indicator
        df['is_overdue'] = (df['DUE_PAYMENT'] > 0).astype(int)
    
    # Risk scoring based on compensation
    if 'COMPENSATION_CHARGED' in df.columns:
        df['has_compensation'] = (df['COMPENSATION_CHARGED'] == 'Y').astype(int)
    
    # Client type risk encoding
    if 'CLIENT_TYPE' in df.columns:
        # Map client types to risk scores (example mapping)
        risk_mapping = {'Urban': 0, 'Semi-urban': 1, 'Rural': 2}
        df['client_risk_score'] = df['CLIENT_TYPE'].map(risk_mapping).fillna(1)
    
    # Gender and marital status combinations
    if 'INF_GENDER' in df.columns and 'INF_MARITAL_STATUS' in df.columns:
        # Create combined demographic risk factor
        df['demographic_risk'] = df['INF_GENDER'] + '_' + df['INF_MARITAL_STATUS']
    
    # Repayment mode risk
    if 'REPAY_MODE' in df.columns:
        df['repayment_risk'] = (df['REPAY_MODE'] == 'N').astype(int)  # N might indicate issues
    
    # Log transformations for skewed features
    for col in ['INVESTMENT_TOTAL', 'ACCCURRENTBALANCE', 'DUE_PAYMENT']:
        if col in df.columns:
            df[f'{col}_log'] = np.log1p(df[col])
    
    # Interaction terms
    if all(col in df.columns for col in ['INVESTMENT_TOTAL', 'INSTALL_SIZE']):
        df['investment_installment_interaction'] = df['INVESTMENT_TOTAL'] * df['INSTALL_SIZE']
    
    # Financial stability indicators
    if 'ACCCURRENTBALANCE' in df.columns:
        df['has_positive_balance'] = (df['ACCCURRENTBALANCE'] > 0).astype(int)
        df['balance_stability'] = np.where(df['ACCCURRENTBALANCE'] > 0, 
                                          df['ACCCURRENTBALANCE'] / (df['INVESTMENT_TOTAL'] + 1), 0)
    
    return df

def select_important_features(df, threshold=0.01):
    """
    Select features based on variance threshold
    """
    # Remove features with very low variance
    variance = df.var()
    important_features = variance[variance > threshold].index.tolist()
    return df[important_features]