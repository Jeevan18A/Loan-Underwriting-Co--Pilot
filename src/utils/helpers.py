import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import pandas as pd

def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/app.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def ensure_directories():
    """Create necessary directories if they don't exist"""
    directories = [
        'data/raw',
        'data/processed',
        'data/uploads',
        'models/saved',
        'reports',
        'logs',
        'tests/fixtures'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def save_json(data: Dict[str, Any], filepath: str):
    """Save data to JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)

def load_json(filepath: str) -> Optional[Dict[str, Any]]:
    """Load data from JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def validate_application_data(data: Dict[str, Any]) -> tuple[bool, str]:
    """Validate loan application data"""
    required_fields = [
        'INVESTMENT_TOTAL', 'ACCCURRENTBALANCE', 'INF_MARITAL_STATUS',
        'INF_GENDER', 'INSTALL_SIZE', 'DUE_PAYMENT', 'COMPENSATION_CHARGED',
        'CLIENT_TYPE', 'REPAY_MODE'
    ]
    
    # Check required fields
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    # Validate data types and ranges
    if data['INVESTMENT_TOTAL'] < 0:
        return False, "Investment total cannot be negative"
    
    if data['ACCCURRENTBALANCE'] < 0:
        return False, "Current balance cannot be negative"
    
    if data['INSTALL_SIZE'] < 0:
        return False, "Installment size cannot be negative"
    
    if data['DUE_PAYMENT'] < 0:
        return False, "Due payment cannot be negative"
    
    # Validate categorical fields
    valid_marital_status = ['M', 'S', 'D', 'W']
    if data['INF_MARITAL_STATUS'] not in valid_marital_status:
        return False, f"Invalid marital status. Must be one of: {valid_marital_status}"
    
    valid_gender = ['M', 'F', 'O']
    if data['INF_GENDER'] not in valid_gender:
        return False, f"Invalid gender. Must be one of: {valid_gender}"
    
    valid_compensation = ['N', 'Y']
    if data['COMPENSATION_CHARGED'] not in valid_compensation:
        return False, f"Invalid compensation charged. Must be one of: {valid_compensation}"
    
    valid_client_type = ['Urban', 'Semi-urban', 'Rural']
    if data['CLIENT_TYPE'] not in valid_client_type:
        return False, f"Invalid client type. Must be one of: {valid_client_type}"
    
    valid_repay_mode = ['N', 'Y']
    if data['REPAY_MODE'] not in valid_repay_mode:
        return False, f"Invalid repay mode. Must be one of: {valid_repay_mode}"
    
    return True, "Validation successful"

def format_currency(amount: float) -> str:
    """Format amount as Indian Rupees"""
    return f"₹{amount:,.2f}"

def calculate_financial_ratios(data: Dict[str, Any]) -> Dict[str, float]:
    """Calculate key financial ratios"""
    ratios = {}
    
    investment = data.get('INVESTMENT_TOTAL', 0)
    balance = data.get('ACCCURRENTBALANCE', 0)
    installment = data.get('INSTALL_SIZE', 0)
    due_payment = data.get('DUE_PAYMENT', 0)
    
    # Investment to balance ratio
    if balance > 0:
        ratios['investment_balance_ratio'] = investment / balance
    else:
        ratios['investment_balance_ratio'] = float('inf') if investment > 0 else 0
    
    # Payment burden ratio
    if investment > 0:
        ratios['payment_burden_ratio'] = installment / investment
    else:
        ratios['payment_burden_ratio'] = float('inf') if installment > 0 else 0
    
    # Due payment ratio
    if installment > 0:
        ratios['due_payment_ratio'] = due_payment / installment
    else:
        ratios['due_payment_ratio'] = 0
    
    return ratios

def generate_application_id() -> str:
    """Generate unique application ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    return f"APP_{timestamp}"

def mask_sensitive_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Mask sensitive data for logging"""
    masked_data = data.copy()
    
    # Mask account number
    if 'ACC_NO' in masked_data:
        acc_no = str(masked_data['ACC_NO'])
        if len(acc_no) > 4:
            masked_data['ACC_NO'] = acc_no[:-4] + 'XXXX'
    
    return masked_data

def get_risk_color_hex(risk_level: str) -> str:
    """Get hex color code for risk level"""
    risk_colors = {
        'VERY LOW': '#22c55e',  # Green
        'LOW': '#84cc16',        # Light green
        'MEDIUM': '#f59e0b',     # Orange
        'HIGH': '#ef4444',        # Red
        'VERY HIGH': '#991b1b'     # Dark red
    }
    return risk_colors.get(risk_level.upper(), '#6b7280')  # Gray default

def export_to_dataframe(data_list: list, filename: str = None) -> pd.DataFrame:
    """Export list of dictionaries to DataFrame"""
    df = pd.DataFrame(data_list)
    
    if filename:
        if filename.endswith('.csv'):
            df.to_csv(filename, index=False)
        elif filename.endswith('.xlsx'):
            df.to_excel(filename, index=False)
        else:
            df.to_csv(f"{filename}.csv", index=False)
    
    return df

def calculate_model_metrics(y_true, y_pred, y_prob):
    """Calculate comprehensive model metrics"""
    from sklearn.metrics import (
        accuracy_score, precision_score, recall_score, f1_score,
        roc_auc_score, confusion_matrix, classification_report
    )
    
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred),
        'recall': recall_score(y_true, y_pred),
        'f1_score': f1_score(y_true, y_pred),
        'roc_auc': roc_auc_score(y_true, y_prob),
        'confusion_matrix': confusion_matrix(y_true, y_pred).tolist(),
        'classification_report': classification_report(y_true, y_pred, output_dict=True)
    }
    
    return metrics

def create_timestamp() -> str:
    """Create formatted timestamp"""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
