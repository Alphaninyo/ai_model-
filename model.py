"""
model.py — Train and persist the at-risk student classifier
"""

import numpy as np
import pandas as pd
import pickle, os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score,
                             recall_score, f1_score, roc_auc_score)
from imblearn.over_sampling import SMOTE

MODEL_PATH  = "data/model_rf.pkl"
SCALER_PATH = "data/scaler.pkl"

# ── Dataset loaders ───────────────────────────────────────
def load_oulad_dataset():
    """Load OULAD dataset from CSV file"""
    try:
        df = pd.read_csv("data/oulad_dataset.csv")
        return df
    except FileNotFoundError:
        print("OULAD dataset file not found, using synthetic data...")
        return generate_oulad_synthetic()

def load_uci_dataset():
    """Load UCI Student Performance dataset from CSV file"""
    try:
        df = pd.read_csv("data/uci_student_performance.csv")
        return df
    except FileNotFoundError:
        print("UCI dataset file not found, using synthetic data...")
        return generate_uci_synthetic()

def load_institutional_dataset():
    """Load Institutional Records dataset from CSV file"""
    try:
        df = pd.read_csv("data/institutional_records.csv")
        return df
    except FileNotFoundError:
        print("Institutional dataset file not found, using synthetic data...")
        return generate_institutional_synthetic()

def generate_oulad_synthetic():
    """Fallback synthetic OULAD data"""
    np.random.seed(42)
    n = 32593
    attendance = np.clip(np.random.normal(68, 22, n), 0, 100)
    ca = np.clip(attendance * 0.42 + np.random.normal(18, 15, n), 0, 100)
    midsem = np.clip(ca * 0.58 + np.random.normal(12, 16, n), 0, 100)
    
    df = pd.DataFrame({
        "attendance_pct": attendance,
        "ca_score": ca,
        "midsem_score": midsem
    })
    
    weighted = 0.25*df["attendance_pct"] + 0.35*df["ca_score"] + 0.40*df["midsem_score"]
    df["at_risk"] = (weighted < 48).astype(int)
    return df

def generate_uci_synthetic():
    """Fallback synthetic UCI data"""
    np.random.seed(42)
    n = 649
    attendance = np.clip(np.random.normal(75, 16, n), 0, 100)
    ca = np.clip(attendance * 0.48 + np.random.normal(22, 10, n), 0, 100)
    midsem = np.clip(ca * 0.52 + np.random.normal(18, 12, n), 0, 100)
    
    df = pd.DataFrame({
        "attendance_pct": attendance,
        "ca_score": ca,
        "midsem_score": midsem
    })
    
    weighted = 0.30*df["attendance_pct"] + 0.32*df["ca_score"] + 0.38*df["midsem_score"]
    df["at_risk"] = (weighted < 50).astype(int)
    return df

def generate_institutional_synthetic():
    """Fallback synthetic institutional data"""
    np.random.seed(42)
    n = 1200
    attendance = np.clip(np.random.normal(72, 18, n), 0, 100)
    ca = np.clip(attendance * 0.45 + np.random.normal(20, 12, n), 0, 100)
    midsem = np.clip(ca * 0.55 + np.random.normal(15, 14, n), 0, 100)
    
    df = pd.DataFrame({
        "attendance_pct": attendance,
        "ca_score": ca,
        "midsem_score": midsem
    })
    
    weighted = 0.28*df["attendance_pct"] + 0.34*df["ca_score"] + 0.38*df["midsem_score"]
    df["at_risk"] = (weighted < 45).astype(int)
    return df

def load_synthetic_dataset():
    """Load synthetic demo dataset from CSV file"""
    try:
        df = pd.read_csv("data/synthetic_demo.csv")
        return df
    except FileNotFoundError:
        print("Synthetic demo dataset file not found, generating synthetic data...")
        return generate_dataset()

def get_dataset(dataset_name):
    """Get dataset by name"""
    datasets = {
        "synthetic": load_synthetic_dataset,
        "oulad": load_oulad_dataset,
        "uci": load_uci_dataset,
        "institutional": load_institutional_dataset,
    }
    loader = datasets.get(dataset_name, load_synthetic_dataset)
    return loader()

# ── Generate synthetic institutional dataset ──────────────
def generate_dataset(n=1200, seed=42):
    np.random.seed(seed)
    attendance = np.clip(np.random.normal(72, 18, n), 0, 100)
    ca         = np.clip(attendance * 0.45 + np.random.normal(20, 12, n), 0, 100)
    midsem     = np.clip(ca * 0.55 + np.random.normal(15, 14, n), 0, 100)

    df = pd.DataFrame({"attendance_pct": attendance,
                       "ca_score": ca,
                       "midsem_score": midsem})
    # 3 % missing values
    for col in df.columns:
        idx = np.random.choice(n, int(n * 0.03), replace=False)
        df.loc[idx, col] = np.nan

    # Impute
    for col in df.columns:
        df[col] = df[col].fillna(df[col].median())

    # IQR capping
    for col in df.columns:
        Q1, Q3 = df[col].quantile([0.25, 0.75])
        df[col] = df[col].clip(Q1 - 1.5*(Q3-Q1), Q3 + 1.5*(Q3-Q1))

    weighted = 0.28*df["attendance_pct"] + 0.34*df["ca_score"] + 0.38*df["midsem_score"]
    df["at_risk"] = (weighted < 45).astype(int)
    return df

# ── Train & save model ────────────────────────────────────
def train_and_save(dataset="synthetic"):
    df = get_dataset(dataset)
    X  = df[["attendance_pct", "ca_score", "midsem_score"]].values
    y  = df["at_risk"].values

    scaler   = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)

    X_tr, X_te, y_tr, y_te = train_test_split(
        X_scaled, y, test_size=0.2, stratify=y, random_state=42)

    X_tr_res, y_tr_res = SMOTE(random_state=42).fit_resample(X_tr, y_tr)

    clf = RandomForestClassifier(n_estimators=200, max_depth=10,
                                  min_samples_leaf=4, random_state=42)
    clf.fit(X_tr_res, y_tr_res)

    y_pred  = clf.predict(X_te)
    y_proba = clf.predict_proba(X_te)[:, 1]

    metrics = {
        "accuracy":  round(accuracy_score(y_te, y_pred)  * 100, 1),
        "precision": round(precision_score(y_te, y_pred) * 100, 1),
        "recall":    round(recall_score(y_te, y_pred)    * 100, 1),
        "f1":        round(f1_score(y_te, y_pred)        * 100, 1),
        "auc":       round(roc_auc_score(y_te, y_proba), 3),
        "total":     len(df),
        "at_risk":   int(y.sum()),
    }

    with open(MODEL_PATH,  "wb") as f: pickle.dump(clf,    f)
    with open(SCALER_PATH, "wb") as f: pickle.dump(scaler, f)

    return metrics

# ── Load & predict ────────────────────────────────────────
def load_model():
    with open(MODEL_PATH,  "rb") as f: clf    = pickle.load(f)
    with open(SCALER_PATH, "rb") as f: scaler = pickle.load(f)
    return clf, scaler

def predict_student(attendance, ca, midsem):
    clf, scaler = load_model()
    X = scaler.transform([[attendance, ca, midsem]])
    pred  = clf.predict(X)[0]
    proba = clf.predict_proba(X)[0][1]
    return int(pred), round(float(proba) * 100, 1)

def model_ready():
    return os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH)
