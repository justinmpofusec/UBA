import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="UBA Dashboard", layout="wide")
st.title("Host-Based User Behaviour Analytics Dashboard")

scored_path = Path("data/scored_windows.csv")
alerts_path = Path("results/alerts.txt")

if not scored_path.exists():
    st.warning("No scored_windows.csv found. Run detect_live.py first.")
    st.stop()

df = pd.read_csv(scored_path)

st.subheader("Summary")
col1, col2, col3 = st.columns(3)
col1.metric("Total Windows", len(df))
col2.metric("Detected Anomalies", int((df["prediction"] == -1).sum()))
col3.metric("Normal Windows", int((df["prediction"] == 1).sum()))

st.subheader("Anomaly Score Distribution")
fig1 = px.histogram(df, x="anomaly_score", color="prediction", nbins=30, title="Anomaly Score Distribution")
st.plotly_chart(fig1, use_container_width=True)

st.subheader("Behavioural Features Over Windows")
feature_options = [
    "failed_logins",
    "successful_logins",
    "sudo_count",
    "invalid_user_attempts",
    "external_ip_count",
    "off_hours_events",
    "duration_seconds"
]
selected_feature = st.selectbox("Select feature", feature_options)
fig2 = px.line(df, x="window_id", y=selected_feature, color="prediction", title=f"{selected_feature} by Window")
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Scored Windows Table")
st.dataframe(df, use_container_width=True)

st.subheader("Alerts")
if alerts_path.exists():
    with open(alerts_path, "r") as f:
        alerts = f.read().strip()
    st.text(alerts if alerts else "No alerts generated.")
else:
    st.info("No alerts.txt found yet.")
