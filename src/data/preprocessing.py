import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split

def preprocess(df, target_col='QUALITY_OF_LOAN', fit_encoders=True):
    """
    Comprehensive preprocessing for loan underwriting data
    """
    df = df.copy()
    
    # Drop duplicates and unnecessary columns
    df = df.drop_duplicates()
    if 'ACC_NO' in df.columns:
        df = df.drop('ACC_NO', axis=1)
    
    # Handle target variable
    if target_col in df.columns:
        y = (df[target_col] == 'B').astype(int)  # B = Bad loan (1), G = Good loan (0)
        df = df.drop(target_col, axis=1)
    else:
        y = None
    
    # Separate numerical & categorical columns
    num_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    cat_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    # Handle missing values
    if num_cols:
        num_imputer = SimpleImputer(strategy='median')
        if fit_encoders:
            df[num_cols] = num_imputer.fit_transform(df[num_cols])
        else:
            df[num_cols] = num_imputer.transform(df[num_cols])
    
    if cat_cols:
        cat_imputer = SimpleImputer(strategy='most_frequent')
        if fit_encoders:
            df[cat_cols] = cat_imputer.fit_transform(df[cat_cols])
        else:
            df[cat_cols] = cat_imputer.transform(df[cat_cols])
    
    # Encode categorical variables
    label_encoders = {}
    for col in cat_cols:
        # Ensure all values are strings before encoding
        df[col] = df[col].astype(str)
        le = LabelEncoder()
        if fit_encoders:
            df[col] = le.fit_transform(df[col])
            label_encoders[col] = le
        else:
            # Handle unseen categories
            if col in label_encoders:
                # Map unseen categories to most frequent class
                unique_values = set(df[col].unique())
                known_values = set(label_encoders[col].classes_)
                unseen_values = unique_values - known_values
                
                if unseen_values:
                    most_frequent = label_encoders[col].classes_[0]
                    df[col] = df[col].apply(lambda x: most_frequent if x not in known_values else x)
                
                df[col] = label_encoders[col].transform(df[col])
            else:
                df[col] = le.fit_transform(df[col])
                label_encoders[col] = le
    
    # Scale numerical features
    scaler = StandardScaler()
    if num_cols:
        if fit_encoders:
            df[num_cols] = scaler.fit_transform(df[num_cols])
        else:
            df[num_cols] = scaler.transform(df[num_cols])
    
    if fit_encoders:
        return df, y, label_encoders, scaler, num_imputer, cat_imputer
    else:
        return df, y

def create_train_test_split(df, test_size=0.2, random_state=42):
    """Create train/test split with preprocessing"""
    X, y, encoders, scaler, num_imputer, cat_imputer = preprocess(df, fit_encoders=True)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    
    return X_train, X_test, y_train, y_test, encoders, scaler, num_imputer, cat_imputer