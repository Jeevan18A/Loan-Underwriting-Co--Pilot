import shap
import joblib

def explain(data):
    model = joblib.load("models/saved/xgboost.pkl")

    explainer = shap.Explainer(model)
    shap_values = explainer(data)

    return shap_values