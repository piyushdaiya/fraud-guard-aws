import redis
import json
import os
import time

redis_host = os.getenv('REDIS_HOST', 'localhost')
r = redis.Redis(host=redis_host, port=6379, db=0)

def update_aggregates(txn):
    user_id = txn['user_id']
    amount = txn['amount']
    
    # Real-time Feature Engineering (Rolling Window)
    velocity_key = f"user:{user_id}:velocity"
    volume_key = f"user:{user_id}:volume"
    
    # Incr Velocity
    new_velocity = r.incr(velocity_key)
    r.expire(velocity_key, 600) # 10 min window
    
    # Incr Volume
    new_volume = r.incrbyfloat(volume_key, amount)
    r.expire(volume_key, 600)
    
    return {
        "velocity_10m": int(new_velocity),
        "volume_10m": float(new_volume),
        "current_amount": amount,
        "transaction_id": txn['transaction_id']
    }

def process():
    print("⚙️ [Processor] Listening on 'tx_stream'...")
    while True:
        # Blocking Pop: waits until data is available
        _, msg = r.brpop('tx_stream')
        txn = json.loads(msg)
        
        features = update_aggregates(txn)
        
        # Push to Inference Queue (Simulating HTTP Request to SageMaker)
        r.lpush('inference_queue', json.dumps(features))
        print(f"   [Processor] -> Features calculated for {txn['transaction_id']}")

if __name__ == "__main__":
    process()