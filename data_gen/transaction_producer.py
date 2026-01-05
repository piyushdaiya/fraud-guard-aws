import time
import random
import json
import redis
import os
from datetime import datetime

# Connect to Redis
redis_host = os.getenv('REDIS_HOST', 'localhost')
r = redis.Redis(host=redis_host, port=6379, db=0)

def generate_transaction():
    user_id = random.randint(1000, 1010)
    amount = round(random.uniform(5.00, 5000.00), 2)
    
    # Drift Simulation: High amounts after 8 PM
    if datetime.now().hour > 20: 
        amount = amount * 5
        
    return {
        "transaction_id": f"txn_{int(time.time()*1000)}",
        "user_id": user_id,
        "amount": amount,
        "timestamp": time.time()
    }

def produce():
    print("🚀 [Gen] Starting Traffic Generation...")
    while True:
        txn = generate_transaction()
        # Push to 'tx_stream' list (Simulating Kinesis Ingest)
        r.lpush('tx_stream', json.dumps(txn))
        print(f"   [Gen] -> Sent User {txn['user_id']} Amount ${txn['amount']}")
        time.sleep(1) # 1 txn/sec

if __name__ == "__main__":
    produce()