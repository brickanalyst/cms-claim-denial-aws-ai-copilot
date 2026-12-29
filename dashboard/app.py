import os
import pandas as pd
import plotly.express as px
import streamlit as st

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.ai_copilot import ask_policy_copilot

st.set_page_config(page_title="CMS Claim Denial Analytics & AI Copilot", layout="wide")


@st.cache_data
def load_data():
    plans = pd.read_csv("data/clean/fact_plan_claims_clean.csv")
    reasons = pd.read_csv("data/clean/fact_denial_reasons_long.csv")
    return plans, reasons


plans_df, reasons_df = load_data()

st.title("U.S. Health Insurance Claim Denial Analytics & AI Policy Copilot")
st.caption("Source: CMS Marketplace Transparency in Coverage PUF (2027) | Grounded AI Appeal Assistant")

# Sidebar filters
st.sidebar.header("Filters")
states = sorted(plans_df["State"].dropna().unique())
sel_state = st.sidebar.selectbox("State", states, index=states.index("FL") if "FL" in states else 0)
state_plans = plans_df[plans_df["State"] == sel_state]

issuers = sorted(state_plans["Issuer_Name"].dropna().unique())
sel_issuer = st.sidebar.selectbox("Issuer", issuers)
issuer_plans = state_plans[state_plans["Issuer_Name"] == sel_issuer]

"""
# Optional API key input in sidebar for live demo
api_key_input = st.sidebar.text_input(
    "Gemini API Key (optional if set in env)",
    type="password",
    value=os.environ.get("GEMINI_API_KEY", ""),
)
"""

default_key = os.environ.get("GEMINI_API_KEY", "")
if not default_key and "GEMINI_API_KEY" in st.secrets:
    default_key = st.secrets["GEMINI_API_KEY"]

saved_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

if saved_key:
    api_key_input = saved_key
    st.sidebar.success("API key loaded securely.")
else:
    api_key_input = st.sidebar.text_input(
        "Gemini API Key",
        type="password",
    )


# KPI Row
c1, c2, c3 = st.columns(3)
in_net_avg = issuer_plans["Issuer_Denial_Rate_In_Network_Pct"].mean()
out_net_avg = issuer_plans["Issuer_Denial_Rate_Out_Of_Network_Pct"].mean()

c1.metric("Plans in Selection", len(issuer_plans))
c2.metric("Avg In-Network Denial %", f"{in_net_avg:.2f}%" if pd.notna(in_net_avg) else "N/A")
c3.metric("Avg Out-of-Network Denial %", f"{out_net_avg:.2f}%" if pd.notna(out_net_avg) else "N/A")

# Denial Reason Chart
sub_reasons = reasons_df[(reasons_df["State"] == sel_state) & (reasons_df["Issuer_Name"] == sel_issuer)]
if not sub_reasons.empty:
    agg = sub_reasons.groupby(["Denial_Reason", "Network_Type"], as_index=False)["Denied_Claims_Count"].sum()
    fig = px.bar(
        agg.sort_values("Denied_Claims_Count", ascending=False).head(10),
        x="Denied_Claims_Count",
        y="Denial_Reason",
        color="Network_Type",
        orientation="h",
        title=f"Top Denial Reasons — {sel_issuer} ({sel_state})",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No itemized plan-level denial counts reported for this issuer.")

# AI Copilot Section
st.divider()
st.subheader("AI Policy & Appeal Copilot")

plan_id = st.selectbox("Select Plan ID to Analyze", issuer_plans["Plan_ID"].unique())
selected_row = issuer_plans[issuer_plans["Plan_ID"] == plan_id].iloc[0]
plan_reasons = sub_reasons[sub_reasons["Plan_ID"] == plan_id].sort_values("Denied_Claims_Count", ascending=False)

user_q = st.text_input(
    "Ask about denial patterns or appeal strategy:",
    "What are the top denial risks for this plan and what documents should I prepare for an appeal?",
)

if st.button("Ask AI Copilot"):
    if not api_key_input:
        st.warning("Please enter your Gemini API Key in the sidebar to run the AI Copilot.")
    else:
        with st.spinner("Analyzing CMS data..."):
            try:
                answer = ask_policy_copilot(user_q, selected_row, plan_reasons, api_key=api_key_input)
                st.markdown(answer)
            except Exception as e:
                st.error(f"Error calling Gemini API: {e}")