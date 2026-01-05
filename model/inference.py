import joblib
import pandas as pd
import json
import os
import redis
import time

redis_host = os.getenv('REDIS_HOST', 'localhost')
r = redis.Redis(host=redis_host, port=6379, db=0)

# Load Model
MODEL_PATH = os.path.join(os.path.dirname(__file__), "fraud_xgb.pkl")

def load_model():
    if not os.path.exists(MODEL_PATH):
        print("❌ Model not found! Please run train.py first.")
        return None
    return joblib.load(MODEL_PATH)

def run_inference():
    model = load_model()
    if not model: return
    
    print("🧠 [Inference] Ready. Listening on 'inference_queue'...")
    
    # Ensure logs directory exists
    os.makedirs("/app/logs", exist_ok=True)
    
    while True:
        _, msg = r.brpop('inference_queue')
        data = json.loads(msg)
        
        # Prepare for Model
        df = pd.DataFrame([data])
        features_only = df[["velocity_10m", "volume_10m", "current_amount"]]
        
        # Predict
        prob = model.predict_proba(features_only)[0][1]
        is_fraud = prob > 0.7
        
        result = "⛔ BLOCK" if is_fraud else "✅ ALLOW"
        print(f"   [Inference] {result} (Score: {prob:.4f})")
        
        # LOGGING for DRIFT (The Critical Step)
        log_entry = {
            "timestamp": time.time(),
            "features": data,
            "prediction": float(prob)
        }
        with open("/app/logs/inference_logs.jsonl", "a") as f:
            f.write(json.dumps(log_entry) + "\n")

if __name__ == "__main__":
    run_inference()