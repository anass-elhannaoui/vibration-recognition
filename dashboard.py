"""
Streamlit Dashboard for Vibration Recognition System
Author: Anass El Hannaoui | ENSAO 2025
"""

import os
import time
import pandas as pd
import streamlit as st
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, db

SERVICE_ACCOUNT_PATH = os.getenv("FIREBASE_SERVICE_ACCOUNT", "serviceAccountKey.json")
DATABASE_URL = os.getenv("FIREBASE_DB_URL", "https://vibrationclassifier-default-rtdb.firebaseio.com")

PRED_PATH = "predictions"
LATEST_PATH = "latest"
CLASS_LABELS = ["Empty_Bottle", "Full_Bottle", "Idle", "Wooden_Table"]


def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
        firebase_admin.initialize_app(cred, {"databaseURL": DATABASE_URL})


def fetch_latest():
    ref = db.reference(LATEST_PATH)
    return ref.get() or {}


def fetch_last_predictions(limit=50):
    ref = db.reference(PRED_PATH)
    data = ref.order_by_key().limit_to_last(limit).get() or {}
    rows = []
    for k, v in data.items():
        row = {"id": k}
        if isinstance(v, dict):
            row.update(v)
        rows.append(row)

    df = pd.DataFrame(rows)
    if not df.empty:
        if "time" in df.columns:
            df["time"] = pd.to_numeric(df["time"], errors="coerce")
            df["datetime"] = pd.to_datetime(df["time"], unit="s", errors="coerce")
        if "prob" in df.columns:
            df["prob"] = pd.to_numeric(df["prob"], errors="coerce")
        df = df.sort_values("time")
    return df


def main():
    st.set_page_config(
        page_title="Vibration Classifier Dashboard", 
        layout="wide",
        page_icon="📊"
    )
    
    st.title("📊 Vibration Recognition Dashboard")
    st.markdown("**Edge AI + Firebase Real-time Classification**")
    st.markdown("---")

    init_firebase()

    with st.sidebar:
        st.header("⚙️ Settings")
        refresh_s = st.slider("Refresh interval (seconds)", 1, 10, 2)
        hist_n = st.slider("History size", 10, 200, 50, step=10)
        
        st.markdown("---")
        st.subheader("Model Classes")
        for i, label in enumerate(CLASS_LABELS, 1):
            st.write(f"{i}. `{label}`")
        
        st.markdown("---")
        st.caption("🔄 Auto-refresh enabled")

    placeholder_top = st.empty()
    col1, col2 = st.columns([1, 2])

    while True:
        latest = fetch_latest()
        df = fetch_last_predictions(limit=hist_n)

        with placeholder_top.container():
            st.subheader("🎯 Latest Prediction")
            if latest:
                metric_cols = st.columns(3)
                with metric_cols[0]:
                    st.metric("Label", latest.get('label', 'N/A'))
                with metric_cols[1]:
                    prob_val = latest.get('prob', 0)
                    st.metric("Probability", f"{prob_val:.2%}" if isinstance(prob_val, (int, float)) else 'N/A')
                with metric_cols[2]:
                    timestamp = latest.get('time', 'N/A')
                    if isinstance(timestamp, (int, float)):
                        dt = datetime.fromtimestamp(timestamp).strftime("%H:%M:%S")
                        st.metric("Time", dt)
                    else:
                        st.metric("Timestamp", timestamp)
                
                # Display all class scores if available
                if 'scores' in latest and isinstance(latest['scores'], dict):
                    st.subheader("📈 Class Scores")
                    score_cols = st.columns(len(latest['scores']))
                    for i, (cls, score) in enumerate(sorted(latest['scores'].items())):
                        with score_cols[i]:
                            st.metric(cls, f"{score:.2%}")
            else:
                st.info("⏳ No data available yet")

        with col1:
            st.subheader("📋 Prediction History")
            if df.empty:
                st.info("⏳ No predictions available yet")
            else:
                show_cols = [c for c in ["datetime", "label", "prob", "time", "id"] if c in df.columns]
                if "prob" in df.columns:
                    display_df = df[show_cols].copy()
                    display_df["prob"] = display_df["prob"].apply(lambda x: f"{x:.2%}" if pd.notna(x) else "N/A")
                    st.dataframe(display_df, use_container_width=True, hide_index=True)
                else:
                    st.dataframe(df[show_cols], use_container_width=True, hide_index=True)

        with col2:
            st.subheader("📉 Probability Over Time")
            if not df.empty and "datetime" in df.columns and "prob" in df.columns:
                chart_df = df.dropna(subset=["datetime", "prob"]).set_index("datetime")[["prob"]]
                st.line_chart(chart_df, use_container_width=True)
                st.caption(f"Avg: {df['prob'].mean():.2%} | Min: {df['prob'].min():.2%} | Max: {df['prob'].max():.2%}")
            else:
                st.info("⏳ Insufficient data for chart")

        time.sleep(refresh_s)
        st.rerun()


if __name__ == "__main__":
    main()
