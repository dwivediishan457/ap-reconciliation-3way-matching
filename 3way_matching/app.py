import streamlit as st
import pandas as pd
from master_agent import MasterAgent

st.title("3-Way Matching Reconciliation Dashboard")

uploaded_inv = st.file_uploader("Upload Invoices Excel", type=["xlsx"])
uploaded_grn = st.file_uploader("Upload GRN Excel", type=["xlsx"])

if uploaded_inv and uploaded_grn:
    with open("temp_inv.xlsx", "wb") as f:
        f.write(uploaded_inv.getbuffer())
    with open("temp_grn.xlsx", "wb") as f:
        f.write(uploaded_grn.getbuffer())

    reconciler = MasterAgent("temp_inv.xlsx", "temp_grn.xlsx")
    results = reconciler.reconcile()

    st.subheader("Reconciliation Results")
    st.dataframe(results)
