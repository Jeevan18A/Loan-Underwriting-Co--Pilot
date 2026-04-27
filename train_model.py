#!/usr/bin/env python3
"""
Comprehensive training script for Loan Underwriting Copilot
"""

import os
import sys
import joblib
import pandas as pd
import numpy as np
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data.loader import load_data
from src.data.preprocessing import create_train_test_split
from src.data.feature_engineering import create_features, select_important_features
from src.models.train import train_models
from src.models.evaluate import evaluate
from src.models.ensemble import create_ensemble

def main():
    print("🚀 Starting Loan Underwriting Model Training...")
    
    # Create directories
    os.makedirs('models/saved', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('reports', exist_ok=True)
    
    # Load data
    print("📊 Loading data...")
    train_path = "../train-FIN_ANA_DATA .xls"
    test_path = "../test-FIN_ANA_DATA .xls"
    
    try:
        train_df = pd.read_excel(train_path)
        test_df = pd.read_excel(test_path)
        print(f"✅ Training data shape: {train_df.shape}")
        print(f"✅ Test data shape: {test_df.shape}")
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return
    
    # Feature engineering
    print("🔧 Engineering features...")
    train_df = create_features(train_df)
    test_df = create_features(test_df)
    
    # Create train/test split
    print("🔄 Splitting data...")
    X_train, X_test, y_train, y_test, encoders, scaler, num_imputer, cat_imputer = create_train_test_split(train_df)
    
    # Select important features
    X_train = select_important_features(X_train)
    X_test = X_test[X_train.columns]  # Align test features
    
    print(f"✅ Final training features: {X_train.shape[1]}")
    print(f"✅ Training samples: {len(X_train)}")
    print(f"✅ Test samples: {len(X_test)}")
    
    # Train models
    print("🤖 Training models...")
    rf_model, xgb_model = train_models(X_train, y_train)
    
    # Create ensemble
    print("🎯 Creating ensemble model...")
    from sklearn.ensemble import VotingClassifier
    from sklearn.linear_model import LogisticRegression
    
    ensemble_model = VotingClassifier(
        estimators=[
            ('rf', rf_model),
            ('xgb', xgb_model),
            ('meta', LogisticRegression(random_state=42))
        ],
        voting='soft'
    )
    
    # Fit ensemble on training data
    ensemble_model.fit(X_train, y_train)
    
    # Evaluate models
    print("📈 Evaluating models...")
    
    # Random Forest evaluation
    rf_pred = rf_model.predict_proba(X_test)[:, 1]
    rf_metrics = evaluate(y_test, rf_pred)
    print(f"📊 Random Forest - Accuracy: {rf_metrics['accuracy']:.4f}, AUC: {rf_metrics['auc']:.4f}")
    
    # XGBoost evaluation
    xgb_pred = xgb_model.predict_proba(X_test)[:, 1]
    xgb_metrics = evaluate(y_test, xgb_pred)
    print(f"📊 XGBoost - Accuracy: {xgb_metrics['accuracy']:.4f}, AUC: {xgb_metrics['auc']:.4f}")
    
    # Ensemble evaluation
    ensemble_pred = ensemble_model.predict_proba(X_test)[:, 1]
    ensemble_metrics = evaluate(y_test, ensemble_pred)
    print(f"📊 Ensemble - Accuracy: {ensemble_metrics['accuracy']:.4f}, AUC: {ensemble_metrics['auc']:.4f}")
    
    # Save preprocessing objects
    print("💾 Saving preprocessing objects...")
    joblib.dump(encoders, 'models/saved/label_encoders.pkl')
    joblib.dump(scaler, 'models/saved/scaler.pkl')
    joblib.dump(num_imputer, 'models/saved/num_imputer.pkl')
    joblib.dump(cat_imputer, 'models/saved/cat_imputer.pkl')
    joblib.dump(X_train.columns.tolist(), 'models/saved/feature_columns.pkl')
    
    # Save ensemble model
    joblib.dump(ensemble_model, 'models/saved/ensemble.pkl')
    
    # Generate feature importance report
    print("📋 Generating feature importance report...")
    feature_importance = pd.DataFrame({
        'feature': X_train.columns,
        'rf_importance': rf_model.feature_importances_,
        'xgb_importance': xgb_model.feature_importances_
    })
    feature_importance['avg_importance'] = (feature_importance['rf_importance'] + feature_importance['xgb_importance']) / 2
    feature_importance = feature_importance.sort_values('avg_importance', ascending=False)
    
    feature_importance.to_csv('reports/feature_importance.csv', index=False)
    
    print("🎉 Training completed successfully!")
    print(f"📁 Models saved in: models/saved/")
    print(f"📁 Reports saved in: reports/")
    print(f"🏆 Best model: Ensemble (AUC: {ensemble_metrics['auc']:.4f})")

if __name__ == "__main__":
    main()
