"""
Inference Script for Vibration-based Object Recognition
========================================================
This script performs real-time inference using Edge Impulse model deployed as API.
It reads accelerometer data (tri-axis), sends it to the Edge Impulse runner,
and stores predictions in Firebase Realtime Database for dashboard visualization.

Author: Anass El Hannaoui
Date: December 2025
Project: Vibration Tactile Recognition System (IoT/AI)
"""

import os
import time
import json
import signal
import logging
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import requests
import firebase_admin
from firebase_admin import credentials, db

# ----------------------------
# Logging Configuration
# ----------------------------
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("inference")

# ----------------------------
# Config (ENV first)
# ----------------------------
RUNNER_URL = os.getenv("EI_RUNNER_URL", "http://localhost:3000/classify")  # Embedded API server [web:79]
RUNNER_TIMEOUT_S = float(os.getenv("EI_RUNNER_TIMEOUT_S", "10"))

FIREBASE_SERVICE_ACCOUNT = os.getenv("FIREBASE_SERVICE_ACCOUNT", "serviceAccountKey.json")
FIREBASE_DB_URL = os.getenv("FIREBASE_DB_URL", "https://vibrationclassifier-default-rtdb.firebaseio.com")

# Window config (must match your impulse settings)
WINDOW_SIZE_MS = int(os.getenv("WINDOW_SIZE_MS", "2000"))
FREQUENCY_HZ = float(os.getenv("FREQUENCY_HZ", "62.5"))

# Source of raw samples:
# NDJSON where each line is: {"timestamp": <ms>, "x": <float>, "y": <float>, "z": <float>}
SENSOR_NDJSON_PATH = os.getenv("SENSOR_NDJSON_PATH", "sensor_stream.ndjson")

_stop = False

def _handle_sigterm(*_args):
    global _stop
    _stop = True

signal.signal(signal.SIGINT, _handle_sigterm)
signal.signal(signal.SIGTERM, _handle_sigterm)

@dataclass
class Sample:
    timestamp: int  # milliseconds
    x: float
    y: float
    z: float


def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate(FIREBASE_SERVICE_ACCOUNT)
        firebase_admin.initialize_app(cred, {"databaseURL": FIREBASE_DB_URL})


def firebase_write_prediction(label: str, scores: Dict[str, float], latency_ms: Optional[float] = None):
    now_s = int(time.time())
    payload = {
        "label": label,
        "scores": scores,
        "prob": float(scores.get(label, 0.0)),
        "time": now_s,
        "meta": {
            "source": "ei-runner-api",
            "window_ms": WINDOW_SIZE_MS,
            "frequency_hz": FREQUENCY_HZ,
        },
    }
    if latency_ms is not None:
        payload["meta"]["inference_ms"] = float(latency_ms)

    pred_ref = db.reference("predictions")
    key = pred_ref.push(payload).key

    latest_ref = db.reference("latest")
    latest_ref.set({**payload, "id": key})
    return key


def read_ndjson_stream(path: str):
    with open(path, "r", encoding="utf-8") as f:
        if os.getenv("NDJSON_START_AT_END", "0") == "1":
            f.seek(0, os.SEEK_END)

        while not _stop:
            line = f.readline()
            if not line:
                time.sleep(0.05)
                continue

            line = line.strip()
            if not line:
                continue

            try:
                obj = json.loads(line)
                yield Sample(
                    timestamp=int(obj["timestamp"]),
                    x=float(obj["x"]),
                    y=float(obj["y"]),
                    z=float(obj["z"]),
                )
            except Exception as e:
                logger.warning("Bad NDJSON line skipped: %s (%s)", line[:120], e)


def make_windows(samples_iter, window_ms: int) -> List[Sample]:
    buf: List[Sample] = []
    start_ts: Optional[int] = None

    for s in samples_iter:
        if start_ts is None:
            start_ts = s.timestamp
        buf.append(s)

        if (s.timestamp - start_ts) >= window_ms:
            yield buf
            buf = []
            start_ts = None


def call_runner_classify(window: List[Sample]) -> Tuple[str, Dict[str, float], Optional[float]]:
    t0 = window[0].timestamp
    data = [{"timestamp": int(s.timestamp - t0), "x": s.x, "y": s.y, "z": s.z} for s in window]

    resp = requests.post(RUNNER_URL, json={"data": data}, timeout=RUNNER_TIMEOUT_S)
    resp.raise_for_status()
    out = resp.json()

    scores = None
    latency_ms = None

    if isinstance(out, dict):
        if "result" in out and isinstance(out["result"], dict):
            scores = out["result"]
        elif "result" in out and isinstance(out["result"], list) and out["result"]:
            if isinstance(out["result"][0], dict):
                scores = out["result"][0]

        for k in ["timing", "performance", "time_ms"]:
            if k in out and isinstance(out[k], dict):
                latency_ms = out[k].get("classification") or out[k].get("inference") or out[k].get("total")

    if not isinstance(scores, dict) or not scores:
        raise ValueError(f"Unexpected runner response schema: {out}")

    label = max(scores.items(), key=lambda kv: float(kv[1]))[0]
    scores = {k: float(v) for k, v in scores.items()}
    return label, scores, latency_ms


def main():
    init_firebase()
    logger.info("Firebase initialized. DB=%s", FIREBASE_DB_URL)
    logger.info("Runner endpoint=%s", RUNNER_URL)
    logger.info("Reading stream=%s", SENSOR_NDJSON_PATH)

    samples = read_ndjson_stream(SENSOR_NDJSON_PATH)
    windows = make_windows(samples, WINDOW_SIZE_MS)

    while not _stop:
        try:
            window = next(windows)
            label, scores, latency_ms = call_runner_classify(window)
            key = firebase_write_prediction(label, scores, latency_ms=latency_ms)
            logger.info("Wrote prediction key=%s label=%s prob=%.3f", key, label, scores[label])
        except StopIteration:
            break
        except requests.RequestException as e:
            logger.error("Runner request failed: %s", e)
            time.sleep(1.0)
        except Exception as e:
            logger.exception("Inference pipeline error: %s", e)
            time.sleep(0.5)

    logger.info("Shutting down gracefully.")


if __name__ == "__main__":
    main()
