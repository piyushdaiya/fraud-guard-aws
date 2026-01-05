import time
import json
import os
import pandas as pd
from scipy.stats import ks_2samp

LOG_FILE = "/app/logs/inference_logs.jsonl"

def check_drift():
    print("🕵️ [Monitor] Drift Detector started. Checking every 30s...")
    
    baseline_amounts = [50, 100, 45, 60, 55, 40, 500, 20, 10] # Mock Baseline
    
    while True:
        time.sleep(30) # Run every 30 seconds
        
        if not os.path.exists(LOG_FILE):
            print("   [Monitor] Waiting for logs...")
            continue
            
        # Load recent logs
        live_amounts = []
        try:
            with open(LOG_FILE, "r") as f:
                for line in f:
                    entry = json.loads(line)
                    live_amounts.append(entry['features']['current_amount'])
        except Exception as e:
            print(f"   [Monitor] Error reading logs: {e}")
            continue

        if len(live_amounts) < 10:
            print("   [Monitor] Not enough data to compute stats yet.")
            continue
            
        # Statistical Test (KS Test)
        # We take the last 50 transactions to check for immediate drift
        recent_window = live_amounts[-50:]
        stat, p_value = ks_2samp(baseline_amounts, recent_window)
        
        status = "🔴 DRIFT DETECTED" if p_value < 0.05 else "🟢 SYSTEM HEALTHY"
        print(f"   [Monitor] {status} | P-Value: {p_value:.4f}")

if __name__ == "__main__":
    check_drift()