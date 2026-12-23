import os
import streamlit as st
import pandas as pd
from master_agent import MasterAgent

st.set_page_config(page_title="3-Way Matching System", page_icon="📊", layout="wide")

st.title("📊 3-Way Matching & Reconciliation System")
st.write("Upload your Invoice and GRN Excel files or use default datasets to run automatic reconciliation.")

# Layout for file uploads
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Invoice File")
    invoice_file = st.file_uploader("Upload Invoice (Excel)", type=["xlsx", "xls"], key="inv")

with col2:
    st.subheader("2. GRN File")
    grn_file = st.file_uploader("Upload GRN (Excel)", type=["xlsx", "xls"], key="grn")

# Process input file paths
inv_path = None
grn_path = None

if invoice_file:
    inv_path = "temp_inv.xlsx"
    with open(inv_path, "wb") as f:
        f.write(invoice_file.getbuffer())
elif os.path.exists("data/invoices.xlsx"):
    inv_path = "data/invoices.xlsx"

if grn_file:
    grn_path = "temp_grn.xlsx"
    with open(grn_path, "wb") as f:
        f.write(grn_file.getbuffer())
elif os.path.exists("data/grns.xlsx"):
    grn_path = "data/grns.xlsx"

# Run Reconciliation Button
if st.button("🚀 Run Reconciliation", type="primary"):
    if inv_path and grn_path:
        try:
            # Initialize and run reconciliation agent
            agent = MasterAgent(inv_path, grn_path)
            result_df = agent.reconcile()

            st.success("Reconciliation completed successfully!")

            # Summary Metrics
            st.subheader("Summary Metrics")
            m1, m2, m3, m4 = st.columns(4)
            
            total = len(result_df)
            matched = len(result_df[result_df['reconciliation_status'] == 'MATCHED - APPROVED FOR PAYMENT'])
            mismatch = len(result_df[result_df['reconciliation_status'] == 'QUANTITY_MISMATCH'])
            missing = len(result_df[result_df['reconciliation_status'] == 'MISSING_DOCUMENT'])

            m1.metric("Total Items", total)
            m2.metric("Matched & Approved", matched)
            m3.metric("Quantity Mismatch", mismatch)
            m4.metric("Missing Document", missing)

            # Display Data Table
            st.subheader("Reconciliation Results")
            st.dataframe(result_df, use_container_width=True)

            # Export Option
            csv_data = result_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Report (CSV)",
                data=csv_data,
                file_name="reconciliation_report.csv",
                mime="text/csv",
            )
        except Exception as e:
            st.error(f"Error during reconciliation: {e}")
    else:
        st.warning("Please upload both files or ensure default files exist in the `data/` folder.")
