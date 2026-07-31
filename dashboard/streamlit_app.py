import streamlit as st
import requests
import os

API_URL = os.getenv("DETECTOR_API_URL", "http://localhost:8000")

st.set_page_config(page_title="Adversarial Pattern Detector", layout="wide")
st.title("🛡️ Cross-Session Adversarial Pattern Detector")

st.subheader("Flagged Users")
try:
    alerts = requests.get(f"{API_URL}/alerts", timeout=5).json()
    if alerts:
        st.table(alerts)
    else:
        st.success("No users currently flagged.")
except Exception as e:
    st.error(f"Could not reach detector API at {API_URL}: {e}")

st.divider()
st.subheader("Look up a specific user")
user_id = st.text_input("User ID")
if st.button("Check Risk") and user_id:
    try:
        r = requests.get(f"{API_URL}/users/{user_id}/risk", timeout=5)
        if r.status_code == 404:
            st.warning("No data for this user yet.")
        else:
            data = r.json()
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Probing Score", data["probing_score"])
            col2.metric("Escalation Score", data["escalation_score"])
            col3.metric("Enumeration Score", data["enumeration_score"])
            col4.metric("Total Risk", data["total_risk_score"])
            if data["is_flagged"]:
                st.error(f"🚨 FLAGGED — {data['evidence']}")
            else:
                st.info("Not flagged.")
    except Exception as e:
        st.error(f"Error: {e}")
