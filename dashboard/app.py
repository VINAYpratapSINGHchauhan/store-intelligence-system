# PROMPT: Streamlit dashboard polling the Store Intelligence API
# CHANGES MADE: Added auto-refresh, anomaly alerts, heatmap bar chart
import streamlit as st

st.set_page_config(page_title="Store Intelligence")

st.title("Store Intelligence Dashboard")

st.success("Dashboard is running successfully")

import requests, time
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="Store Intelligence", layout="wide")
st_autorefresh(interval=5000, key="refresh")  # refresh every 5s

API = st.sidebar.text_input("API URL", value="http://api:8000")
STORE = st.sidebar.text_input("Store ID", value="store_001")
DATE = st.sidebar.date_input("Date")

st.title("Store Intelligence Dashboard")

# Metrics row
metrics = requests.get(f"{API}/stores/{STORE}/metrics", params={"date": str(DATE)}).json()
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Unique Visitors", metrics.get("unique_visitors", 0))
c2.metric("Conversion Rate", f"{metrics.get('conversion_rate', 0)*100:.1f}%")
c3.metric("Avg Dwell (s)", f"{metrics.get('avg_dwell_ms', 0)//1000}")
c4.metric("Peak Queue", metrics.get("peak_queue_depth", 0))
c5.metric("Data Confidence", metrics.get("data_confidence", "—"))

# Funnel
st.subheader("Visitor Funnel")
funnel = requests.get(f"{API}/stores/{STORE}/funnel", params={"date": str(DATE)}).json()
if funnel.get("funnel"):
    import pandas as pd
    df = pd.DataFrame(funnel["funnel"])
    st.bar_chart(df.set_index("zone")["visitors"])

# Heatmap
st.subheader("Zone Heatmap")
heatmap = requests.get(f"{API}/stores/{STORE}/heatmap", params={"date": str(DATE)}).json()
if heatmap.get("zones"):
    df2 = pd.DataFrame(heatmap["zones"])
    st.dataframe(df2[["zone_id","heat_score","visit_count","avg_dwell_ms","data_confidence"]])

# Anomalies
st.subheader("Active Anomalies")
anomalies = requests.get(f"{API}/stores/{STORE}/anomalies").json()
for a in anomalies.get("anomalies", []):
    color = {"CRITICAL": "🔴", "WARN": "🟡", "INFO": "🔵"}.get(a["severity"], "⚪")
    st.warning(f"{color} **{a['anomaly_type']}** — {a['suggested_action']} (current: {a['current_value']})")