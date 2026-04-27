import joblib
import pandas as pd
import numpy as np
import sys
import os

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from data.preprocessing import preprocess
from data.feature_engineering import create_features, select_important_features

def load_models():
    """Load all trained models and preprocessing objects"""
    try:
        rf = joblib.load("models/saved/rf.pkl")
        xgb = joblib.load("models/saved/xgboost.pkl")
        ensemble = joblib.load("models/saved/ensemble.pkl")
        encoders = joblib.load("models/saved/label_encoders.pkl")
        scaler = joblib.load("models/saved/scaler.pkl")
        num_imputer = joblib.load("models/saved/num_imputer.pkl")
        cat_imputer = joblib.load("models/saved/cat_imputer.pkl")
        feature_columns = joblib.load("models/saved/feature_columns.pkl")
        
        return {
            'rf': rf,
            'xgb': xgb,
            'ensemble': ensemble,
            'encoders': encoders,
            'scaler': scaler,
            'num_imputer': num_imputer,
            'cat_imputer': cat_imputer,
            'feature_columns': feature_columns
        }
    except FileNotFoundError as e:
        print(f"Model files not found: {e}")
        print("Please run train_model.py first to train and save the models.")
        return None

def preprocess_input(data, models_dict):
    """Preprocess input data using saved preprocessing objects"""
    df = pd.DataFrame([data]) if isinstance(data, dict) else data.copy()
    
    # Apply feature engineering
    df = create_features(df)
    
    # Apply preprocessing using saved objects
    # Drop unnecessary columns
    if 'ACC_NO' in df.columns:
        df = df.drop('ACC_NO', axis=1)
    if 'QUALITY_OF_LOAN' in df.columns:
        df = df.drop('QUALITY_OF_LOAN', axis=1)
    
    # Handle missing values using saved imputers
    num_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    cat_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    if num_cols:
        df[num_cols] = models_dict['num_imputer'].transform(df[num_cols])
    
    if cat_cols:
        df[cat_cols] = models_dict['cat_imputer'].transform(df[cat_cols])
    
    # Encode categorical variables using saved encoders
    for col in cat_cols:
        if col in models_dict['encoders']:
            # Handle unseen categories
            unique_values = set(df[col].unique())
            known_values = set(models_dict['encoders'][col].classes_)
            unseen_values = unique_values - known_values
            
            if unseen_values:
                # Map unseen values to most frequent class
                most_frequent = models_dict['encoders'][col].classes_[0]
                df[col] = df[col].apply(lambda x: most_frequent if x not in known_values else x)
            
            df[col] = models_dict['encoders'][col].transform(df[col])
    
    # Scale numerical features
    if num_cols:
        df[num_cols] = models_dict['scaler'].transform(df[num_cols])
    
    # Ensure all required features are present
    missing_features = set(models_dict['feature_columns']) - set(df.columns)
    for feature in missing_features:
        df[feature] = 0
    
    # Select only the features used during training
    df = df[models_dict['feature_columns']]
    
    return df

def predict(data, use_ensemble=True):
    """
    Make prediction on new data
    
    Args:
        data: Dictionary or DataFrame with input features
        use_ensemble: Whether to use ensemble model (default: True)
    
    Returns:
        Prediction probability (0-1)
    """
    models_dict = load_models()
    if models_dict is None:
        return None
    
    # Preprocess input
    processed_data = preprocess_input(data, models_dict)
    
    if use_ensemble:
        # Use ensemble model
        prediction = models_dict['ensemble'].predict_proba(processed_data)[:, 1]
    else:
        # Use individual models and average their predictions
        rf_pred = models_dict['rf'].predict_proba(processed_data)[:, 1]
        xgb_pred = models_dict['xgb'].predict_proba(processed_data)[:, 1]
        prediction = (rf_pred + xgb_pred) / 2
    
    return prediction[0] if len(prediction) == 1 else prediction

def predict_with_explanation(data):
    """
    Make prediction with feature importance explanation
    """
    models_dict = load_models()
    if models_dict is None:
        return None
    
    prediction = predict(data)
    processed_data = preprocess_input(data, models_dict)
    
    # Get feature importance from Random Forest
    feature_importance = models_dict['rf'].feature_importances_
    feature_names = models_dict['feature_columns']
    
    # Create explanation
    explanation = pd.DataFrame({
        'feature': feature_names,
        'importance': feature_importance,
        'value': processed_data.iloc[0].values
    })
    explanation = explanation.sort_values('importance', ascending=False).head(10)
    
    return {
        'prediction': prediction,
        'risk_level': 'HIGH' if prediction > 0.6 else 'MEDIUM' if prediction > 0.3 else 'LOW',
        'explanation': explanation.to_dict('records')
    }