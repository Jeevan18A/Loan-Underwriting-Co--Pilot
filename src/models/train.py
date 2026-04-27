import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb

def train_models(X, y):

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Random Forest
    rf = RandomForestClassifier(n_estimators=200, max_depth=10)
    rf.fit(X_train, y_train)

    # XGBoost (Best performer generally)
    xgb_model = xgb.XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8
    )
    xgb_model.fit(X_train, y_train)

    joblib.dump(rf, "models/saved/rf.pkl")
    joblib.dump(xgb_model, "models/saved/xgboost.pkl")

    return rf, xgb_model