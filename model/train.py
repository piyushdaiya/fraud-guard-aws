import pandas as pd
import numpy as np
import xgboost as xgb
import joblib
import os

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, "fraud_xgb.pkl")

def train_model():
    print("🎓 Generating synthetic data...")
    # Simple synthetic data
    np.random.seed(42)
    n = 1000
    X = pd.DataFrame({
        "velocity_10m": np.random.randint(1, 20, n),
        "volume_10m": np.random.uniform(10, 5000, n),
        "current_amount": np.random.uniform(5, 1000, n)
    })
    y = np.random.randint(0, 2, n)
    
    print("🎓 Training XGBoost...")
    model = xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss')
    model.fit(X, y)
    
    joblib.dump(model, MODEL_PATH)
    print(f"✅ Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train_model()