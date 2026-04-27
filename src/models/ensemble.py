from sklearn.ensemble import VotingClassifier
from sklearn.linear_model import LogisticRegression
import joblib

def create_ensemble(rf_model, xgb_model):
    """
    Create an ensemble model combining Random Forest and XGBoost
    """
    # Create voting classifier
    ensemble = VotingClassifier(
        estimators=[
            ('rf', rf_model),
            ('xgb', xgb_model),
            ('meta', LogisticRegression(random_state=42))
        ],
        voting='soft'  # Use probability averaging
    )
    
    # Fit the ensemble on training data
    # Note: In practice, you'd want to fit this on the original training data
    # For now, we'll return the ensemble unfitted and fit it in the training script
    
    return ensemble

def load_ensemble():
    """
    Load the saved ensemble model
    """
    try:
        ensemble = joblib.load("models/saved/ensemble.pkl")
        return ensemble
    except FileNotFoundError:
        print("Ensemble model not found. Please train the model first.")
        return None

def predict_ensemble(data):
    """
    Make predictions using the ensemble model
    """
    ensemble = load_ensemble()
    if ensemble is None:
        return None
    
    return ensemble.predict_proba(data)[:, 1]