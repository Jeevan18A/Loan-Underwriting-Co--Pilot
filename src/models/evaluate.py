from sklearn.metrics import accuracy_score, roc_auc_score

def evaluate(y_true, y_pred):
    acc = accuracy_score(y_true, y_pred > 0.5)
    auc = roc_auc_score(y_true, y_pred)

    return {
        "accuracy": acc,
        "auc": auc
    }