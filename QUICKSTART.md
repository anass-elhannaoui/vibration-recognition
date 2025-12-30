# Quick Start Guide
**Vibration Recognition System - 5-Minute Setup**

## 🚀 Installation Steps

### 1. Install Dependencies
```bash
pip install firebase-admin requests streamlit pandas
```

### 2. Configure Firebase
1. Copy the template file:
   ```bash
   cp serviceAccountKey.json.template serviceAccountKey.json
   ```
2. Download your actual credentials from Firebase Console
3. Replace the contents of `serviceAccountKey.json` with your credentials
4. Update DATABASE_URL in both Python files:
   ```python
   DATABASE_URL = "https://YOUR_PROJECT_ID.firebaseio.com"
   ```

### 3. Start Edge Impulse Runner
```bash
edge-impulse-run-impulse --api-server
```

### 4. Launch Dashboard
```bash
streamlit run dashboard.py
```

Open browser at: **http://localhost:8501**

---

## 🧪 Testing Without Sensor Data

### Generate Test Predictions
```bash
python generate_test_data.py
```

This will create random predictions in Firebase that you can view on the dashboard.

---

## 📝 Running Full Pipeline

If you have sensor data:

1. Create `sensor_stream.ndjson` with format:
```json
{"timestamp": 0, "x": 0.01, "y": -0.02, "z": 9.81}
{"timestamp": 16, "x": 0.02, "y": -0.01, "z": 9.80}
```

2. Run inference:
```bash
python inferenceScript.py
```

---

## 🔧 Troubleshooting

**Edge Impulse API not responding:**
- Ensure runner is started with `--api-server` flag
- Check if port 3000 is available

**Firebase connection failed:**
- Verify `serviceAccountKey.json` exists
- Check database URL is correct

**Dashboard shows no data:**
- Run `generate_test_data.py` to create test predictions
- Check Firebase console for data in `/predictions` and `/latest`

---

See [README.md](README.md) for complete documentation.


Or use Python to generate:
```python
import json
import time

with open("sensor_stream.ndjson", "w") as f:
    for i in range(200):
        data = {
            "timestamp": i * 16,
            "x": 0.01 * (i % 10),
            "y": -0.02,
            "z": 9.81
        }
        f.write(json.dumps(data) + "\n")
```

---

### 🔍 Verify Setup

#### Check Firebase Connection:
```python
from firebase_admin import credentials, db
import firebase_admin

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://YOUR_PROJECT.firebaseio.com"
})

# Test write
db.reference("test").set({"status": "connected"})
print("✓ Firebase connected!")

# Test read
print(db.reference("test").get())
```

#### Check Edge Impulse API:
```bash
curl -X POST http://localhost:3000/classify \
  -H "Content-Type: application/json" \
  -d '{"data":[{"timestamp":0,"x":0.01,"y":-0.02,"z":9.81}]}'
```

Expected response: JSON with classification results

---

### 📊 Expected Output

**inferenceScript.py:**
```
2025-12-29 10:30:00 | INFO | Firebase initialized. DB=https://...
2025-12-29 10:30:00 | INFO | Edge Impulse runner endpoint=http://localhost:3000/classify
2025-12-29 10:30:05 | INFO | Prediction stored: key=-NsX..., label=Empty_Bottle, prob=0.980, latency=23.4ms
```

**dashboard.py:**
- Auto-opens browser to http://localhost:8501
- Shows live metrics: Label, Probability, Timestamp
- Displays time-series chart of predictions
- Auto-refreshes every 2 seconds

---

### 🐛 Quick Fixes

**Problem:** `ModuleNotFoundError: No module named 'firebase_admin'`  
**Fix:** `pip install firebase-admin`

**Problem:** `Connection refused to localhost:3000`  
**Fix:** Start Edge Impulse runner first

**Problem:** Dashboard shows "No data"  
**Fix:** Run inference script to generate predictions

**Problem:** `CERTIFICATE_VERIFY_FAILED`  
**Fix:** Check `serviceAccountKey.json` is valid

---

### 📱 Collect Real Data (Smartphone)

1. Install "Edge Impulse" app (iOS/Android)
2. Login and select your project
3. Go to "Data acquisition" → Start sampling
4. Tap objects: bottles, table, etc.
5. Export data as NDJSON or use Data Forwarder

---

### 🎯 Next Steps

Once everything runs:
1. ✅ Collect more training data
2. ✅ Retrain model in Edge Impulse Studio
3. ✅ Deploy updated model
4. ✅ Monitor dashboard for accuracy
5. ✅ Adjust DSP parameters if needed

---

### 📚 Full Documentation

See `README.md` for complete documentation.

---

**Happy Coding! 🚀**
