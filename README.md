# Vibration Recognition System 🎯

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Edge Impulse](https://img.shields.io/badge/Edge%20Impulse-ML-green)](https://edgeimpulse.com/)
[![Firebase](https://img.shields.io/badge/Firebase-Realtime%20DB-orange)](https://firebase.google.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)](https://streamlit.io/)

**Edge AI-powered object classification using vibration signatures**

**Author:** Anass El Hannaoui | ENSAO 2025 | IoT/AI Project

---

## 📋 Overview

This project implements a complete vibration-based object recognition system using Edge AI, combining on-device machine learning with cloud storage and real-time visualization.

### Classified Objects
- 🍾 **Empty Bottle** - Empty plastic bottle
- 🍾 **Full Bottle** - Full plastic bottle  
- 😴 **Idle** - No activity (smartphone at rest)
- 🪵 **Wooden Table** - Tapping on wooden surface

### Performance
- **Overall Accuracy**: 90%
- **Sampling Rate**: 62.5 Hz (tri-axis accelerometer)
- **Window Size**: 2000 ms
- **Inference Latency**: ~25 ms

---

## 🏗️ Architecture

```
Smartphone Sensor → inferenceScript.py → Edge Impulse API → Firebase → Streamlit Dashboard
   (62.5 Hz)           (windowing)        (FFT + NN)      (storage)    (visualization)
```

**Technical Stack:**
- **DSP**: Butterworth filter (10 Hz, order 6) + 64-point FFT
- **Model**: Neural Network (45→20→20→4), INT8 quantization
- **Database**: Firebase Realtime Database (dual-path storage)
- **Dashboard**: Streamlit with real-time updates

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Firebase account with Realtime Database
- Edge Impulse trained model

### Installation

```bash
# 1. Clone repository
git clone <your-repo-url>
cd vibration-recognition-repo

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure Firebase
# Copy template and add your credentials
cp serviceAccountKey.json.template serviceAccountKey.json
# Edit serviceAccountKey.json with your Firebase credentials
# Update DATABASE_URL in both Python files

# 4. Start Edge Impulse runner
edge-impulse-run-impulse --api-server

# 5. Launch dashboard
streamlit run dashboard.py
```

Open browser at: **http://localhost:8501**

---

## 📁 Project Structure

```
vibration-recognition-repo/
├── inferenceScript.py              # Inference pipeline
├── dashboard.py                    # Streamlit dashboard
├── generate_test_data.py           # Test data generator
├── requirements.txt                # Python dependencies
├── QUICKSTART.md                   # Detailed setup guide
├── .gitignore                      # Git exclusions
├── .env.template                   # Environment variables template
├── serviceAccountKey.json.template # Firebase credentials template
└── sensor_stream.ndjson.sample     # Sample sensor data
```

---

## 🎓 Academic Context

This project demonstrates:
- **Edge Computing** - TinyML on resource-constrained devices
- **Real-time Pipeline** - Sensor → Processing → Storage → Visualization  
- **Cloud Integration** - Firebase for scalable data persistence
- **Signal Processing** - FFT-based feature extraction

Developed as part of the IoT/AI course at ENSAO (École Nationale des Sciences Appliquées d'Oujda).

---

## 📚 Documentation

- [QUICKSTART.md](QUICKSTART.md) - Detailed setup instructions
- Edge Impulse Project: [Link to your project]
- Firebase Console: [Link to your Firebase project]

---

## 🔧 Usage

### Running Inference (with real sensor data)
```bash
python inferenceScript.py
```

### Generating Test Data
```bash
python generate_test_data.py
```

### Viewing Dashboard
```bash
streamlit run dashboard.py
```

---

## 📊 Results

| Class        | Precision | Recall | F1-Score |
|--------------|-----------|--------|----------|
| Empty Bottle | 100%      | 100%   | 100%     |
| Full Bottle  | 100%      | 100%   | 100%     |
| Idle         | 88%       | 90%    | 89%      |
| Wooden Table | 74%       | 61%    | 67%      |

**Overall Accuracy**: 90%

---

## 📝 License

Academic project - ENSAO 2025

---

**Author**: Anass El Hannaoui  
**Institution**: ENSAO (École Nationale des Sciences Appliquées d'Oujda)  
**Program**: 5ème année, Ingénierie Data Science et Cloud Computing  
**Year**: 2025

2. Enable Realtime Database
3. Download service account key:
   - Go to Project Settings → Service Accounts
   - Click "Generate new private key"
   - Save as `serviceAccountKey.json` in the project directory

4. Set database URL in both scripts:
```python
DATABASE_URL = "https://YOUR_PROJECT_ID.firebaseio.com"
```

### 3. Deploy Edge Impulse Model

#### Option A: Use Edge Impulse Studio
1. Train your model on [Edge Impulse Studio](https://studio.edgeimpulse.com)
2. Go to **Deployment** → **Node.js**
3. Download and extract the package
4. Run the server:
   ```bash
   cd edge-impulse-standalone
   npm install
   node build/edge-impulse-runner.js --api-key YOUR_API_KEY
   ```
   Default: `http://localhost:3000/classify`

#### Option B: Use Pre-built Binary
```bash
edge-impulse-run-impulse --api-server
```

### 4. Prepare Sensor Data

Create a NDJSON file (`sensor_stream.ndjson`) with accelerometer samples:

```json
{"timestamp": 1000, "x": 0.01, "y": -0.02, "z": 9.81}
{"timestamp": 1016, "x": 0.03, "y": -0.01, "z": 9.79}
{"timestamp": 1032, "x": 0.02, "y": 0.00, "z": 9.82}
```

**Fields:**
- `timestamp`: Milliseconds (monotonic)
- `x`, `y`, `z`: Acceleration in m/s² (float)

**Note:** For live data, you can use Edge Impulse Data Forwarder or a custom smartphone app.

---

## 🎮 Running the System

### Terminal 1: Start Edge Impulse Runner
```bash
cd edge-impulse-standalone
node build/edge-impulse-runner.js
```
Wait for: `Server listening on http://0.0.0.0:3000`

### Terminal 2: Start Inference Script
```bash
python inferenceScript.py
```
Expected output:
```
2025-12-29 10:30:00 | INFO | Firebase initialized. DB=https://your-project.firebaseio.com
2025-12-29 10:30:00 | INFO | Edge Impulse runner endpoint=http://localhost:3000/classify
2025-12-29 10:30:05 | INFO | Prediction stored: key=-NsX..., label=Empty_Bottle, prob=0.980, latency=23.4ms
```

### Terminal 3: Start Dashboard
```bash
streamlit run dashboard.py
```
Opens browser at: `http://localhost:8501`

---

## 📊 Dashboard Features

### Live Metrics
- **Latest Prediction**: Current class label with confidence
- **Timestamp**: Real-time update indicator
- **Class Scores**: Probability distribution across all 4 classes

### Historical View
- **Time-series Chart**: Confidence evolution over time
- **Statistics**: Mean, min, max probability
- **Configurable History**: Last 10-200 predictions

### Controls (Sidebar)
- **Refresh Rate**: 1-10 seconds
- **History Size**: Number of predictions to display
- **Class List**: Reference of 4 classes

---

## 📁 Project Structure

```
vibration-recognition-repo/
├── inferenceScript.py      # Main inference loop (data → Edge Impulse → Firebase)
├── dashboard.py            # Streamlit visualization dashboard
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── QUICKSTART.md          # 5-minute setup guide
├── .gitignore             # Git ignore patterns
├── serviceAccountKey.json # Firebase credentials (DO NOT COMMIT!)
└── sensor_stream.ndjson   # Input data stream (tri-axis accelerometer)
```

---

## 🔬 Technical Details

### Signal Processing Pipeline
1. **Acquisition**: Tri-axis accelerometer @ 62.5 Hz
2. **Windowing**: 2000 ms sliding windows (stride ~1986 ms)
3. **Filtering**: Butterworth low-pass (fc=10 Hz, order=6)
4. **FFT**: 64-point FFT with log-spectrum and overlap
5. **Features**: 45 spectral features (FFT bins + RMS/skewness/kurtosis)

### Neural Network
- **Architecture**: Fully-connected (45 → 20 → 20 → 4)
- **Training**: 50 epochs, lr=0.0005, batch=32, validation=20%
- **Quantization**: INT8 post-training (4× memory reduction)
- **Performance**: 90% validation accuracy, 0.43 loss

### Firebase Schema
```json
{
  "latest": {
    "id": "-NsXabc123...",
    "label": "Empty_Bottle",
    "prob": 0.98,
    "time": 1735468200,
    "scores": {
      "Empty_Bottle": 0.98,
      "Full_Bottle": 0.01,
      "Idle": 0.005,
      "Wooden_Table": 0.005
    },
    "meta": {
      "source": "ei-runner-api",
      "window_ms": 2000,
      "frequency_hz": 62.5,
      "inference_ms": 23.4
    }
  },
  "predictions": {
    "-NsXabc123...": { /* same structure */ },
    "-NsXabc456...": { /* ... */ }
  }
}
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Firebase Connection Error
```
google.auth.exceptions.DefaultCredentialsError
```
**Solution:** Verify `serviceAccountKey.json` path and Firebase URL.

#### 2. Edge Impulse API Timeout
```
requests.exceptions.Timeout: Request to http://localhost:3000/classify timed out
```
**Solution:** 
- Check Edge Impulse runner is running: `curl http://localhost:3000`
- Increase timeout: Set `EI_RUNNER_TIMEOUT_S=30` environment variable

#### 3. Streamlit Auto-Refresh Issues
**Solution:** Ensure no browser ad-blockers interfere with WebSocket connections.

#### 4. NDJSON Parse Errors
```
WARNING | Bad NDJSON line skipped: {...}
```
**Solution:** Validate JSON format (each line must be valid JSON with `timestamp`, `x`, `y`, `z`).

---

## 📈 Performance Metrics

### Model Evaluation (Validation Set)
| Metric | Value |
|--------|-------|
| Accuracy | 90.0% |
| Loss (Cross-entropy) | 0.43 |
| F1-score (Empty_Bottle) | 1.00 |
| F1-score (Full_Bottle) | 1.00 |
| F1-score (Idle) | 0.89 |
| F1-score (Wooden_Table) | 0.67 |

### Inference Performance
- **Latency**: ~20-30 ms (Edge Impulse API on PC)
- **Memory**: <100 KB (quantized INT8 model)
- **Throughput**: ~0.5 Hz (limited by 2000 ms window)

---

## 🔮 Future Improvements

1. **Dataset Expansion**
   - Collect more `Wooden_Table` samples (currently 50% confusion)
   - Add variations: different tap strengths, positions
   - Augmentation: synthetic noise, time-shifting

2. **DSP Optimization**
   - Experiment with cutoff frequency (5-15 Hz range)
   - Test different FFT lengths (32, 128)
   - Compare wavelet transforms vs. FFT

3. **Model Enhancements**
   - Try CNN for spatial patterns
   - Add LSTM for temporal dynamics
   - Ensemble methods (voting)

4. **Production Features**
   - Low-confidence alerts (prob < 0.7)
   - Anomaly detection (OOD samples)
   - Model versioning & A/B testing
   - Mobile app for data collection

---

## 📚 References

1. Edge Impulse Documentation: https://docs.edgeimpulse.com
2. Firebase Realtime Database: https://firebase.google.com/docs/database
3. Streamlit Docs: https://docs.streamlit.io
4. TinyML Book: Pete Warden & Daniel Situnayake (O'Reilly, 2019)

---

## 📄 License

Academic project - ENSAO 2025

---

## 👤 Contact

**Anass El Hannaoui**  
Student, ENSAO - 5th Year  
Data Science & Cloud Computing Engineering

For questions or collaboration: [Your Email/GitHub]
# vibration-recognition git init git commit -m first commit git branch -M main git remote add origin https://github.com/anass-elhannaoui/vibration-recognition.git git push -u origin main
