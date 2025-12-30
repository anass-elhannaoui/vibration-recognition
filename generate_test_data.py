"""Generate test sensor data and push predictions to Firebase
Author: Anass El Hannaoui | ENSAO 2025
"""
import json
import time
import random
from firebase_admin import credentials, db
import firebase_admin

if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred, {
        "databaseURL": "https://vibrationclassifier-default-rtdb.firebaseio.com"
    })

CLASSES = ["Empty_Bottle", "Full_Bottle", "Idle", "Wooden_Table"]

def generate_prediction():
    label = random.choice(CLASSES)
    scores = {}
    for cls in CLASSES:
        if cls == label:
            scores[cls] = random.uniform(0.85, 0.99)
        else:
            scores[cls] = random.uniform(0.001, 0.05)
    
    total = sum(scores.values())
    scores = {k: v/total for k, v in scores.items()}
    
    payload = {
        "label": label,
        "scores": scores,
        "prob": scores[label],
        "time": int(time.time()),
        "meta": {
            "source": "test-generator",
            "window_ms": 2000,
            "frequency_hz": 62.5,
            "inference_ms": random.uniform(15, 35)
        }
    }
    return payload

def main():
    print("🚀 Test Prediction Generator")
    print("Press Ctrl+C to stop\n")
    
    count = 0
    while True:
        try:
            pred = generate_prediction()
            ref_pred = db.reference("predictions")
            key = ref_pred.push(pred).key
            db.reference("latest").set({**pred, "id": key})
            
            count += 1
            print(f"✅ Prediction #{count}: {pred['label']} (prob={pred['prob']:.2%})")
            time.sleep(random.uniform(2, 5))
            
        except KeyboardInterrupt:
            print(f"\n\n🛑 Stopped. Total: {count} predictions")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            time.sleep(1)

if __name__ == "__main__":
    main()
