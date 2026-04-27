import pandas as pd

def load_data(train_path, test_path):
    train = pd.read_excel(train_path)
    test = pd.read_excel(test_path)
    return train, test

def load_csv(path):
    return pd.read_csv(path)