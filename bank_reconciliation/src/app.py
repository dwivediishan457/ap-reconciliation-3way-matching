from pathlib import Path
import subprocess
import pandas as pd
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Cash & Bank Reconciliation Agent",
    page_icon="💰",
    layout="wide",
)

# Base directories
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
REPORT_FILE = DATA_DIR / "reconciliation_report.csv"
BANK_FILE = DATA_DIR / "bank_statement.csv"
LEDGER_FILE = DATA_DIR / "general_ledger.csv"

st.title("💰 Cash & Bank Statement Reconciliation Agent")
st.markdown(
    "Automated financial reconciliation powered by deterministic matching, "
    "fuzzy text analysis, and local Ollama AI intelligence."
)

# --- Sidebar Controls ---
st.sidebar.header("⚡ Agent Controls")

if st.sidebar.button("🔄 Run Matching Engine"):
  with st.spinner("Running core matching engine..."):
    result = subprocess.run(
        ["python", str(BASE_DIR / "src" / "matching_engine.py")],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
      st.sidebar.success("Matching engine executed successfully!")
      st.rerun()
    else:
      st.sidebar.error(f"Error: {result.stderr}")

if st.sidebar.button("🤖 Run AI Auditor (Ollama)"):
  with st.spinner("Running Ollama AI semantic auditor..."):
    result = subprocess.run(
        ["python", str(BASE_DIR / "src" / "ai_matcher.py")],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
      st.sidebar.success("AI reconciliation complete!")
      st.rerun()
    else:
      st.sidebar.error(f"Error: {result.stderr}")


# --- Load Data ---
@st.cache_data
def load_data():
  report_df = (
      pd.read_csv(REPORT_FILE) if REPORT_FILE.is_file() else pd.DataFrame()
  )
  bank_df = pd.read_csv(BANK_FILE) if BANK_FILE.is_file() else pd.DataFrame()
  ledger_df = (
      pd.read_csv(LEDGER_FILE) if LEDGER_FILE.is_file() else pd.DataFrame()
  )
  return report_df, bank_df, ledger_df


report_df, bank_df, ledger_df = load_data()

if report_df.empty:
  st.warning(
      "⚠️ No reconciliation report found. Click **'Run Matching Engine'** in the"
      " sidebar to generate one."
  )
else:
  # --- Metrics Summary Cards ---
  st.subheader("📊 Reconciliation Metrics")

  total_items = len(report_df)
  matched_items = len(report_df[report_df["status"] == "MATCHED"])
  ai_matched = (
      len(report_df[report_df["status"] == "AI_MATCHED"])
      if "AI_MATCHED" in report_df["status"].values
      else 0
  )
  unmatched_bank = len(report_df[report_df["status"] == "UNMATCHED_BANK_ITEM"])
  unmatched_ledger = len(
      report_df[report_df["status"] == "UNMATCHED_LEDGER_ITEM"]
  )

  col1, col2, col3, col4, col5 = st.columns(5)
  col1.metric("Total Records", total_items)
  col2.metric("Clean Matches", matched_items)
  col3.metric("AI Matches", ai_matched)
  col4.metric("Unmatched Bank", unmatched_bank)
  col5.metric("Unmatched Ledger", unmatched_ledger)

  st.markdown("---")

  # --- Tabs for Data Views ---
  tab1, tab2, tab3 = st.tabs(
      ["📋 Reconciliation Report", "🏦 Bank Statement", "📖 General Ledger"]
  )

  with tab1:
    st.subheader("Audit & Reconciliation Report")

    # Filter by status
    status_options = ["ALL"] + list(report_df["status"].unique())
    selected_status = st.selectbox("Filter by Status:", status_options)

    if selected_status != "ALL":
      filtered_report = report_df[report_df["status"] == selected_status]
    else:
      filtered_report = report_df

    st.dataframe(filtered_report, use_container_width=True)

  with tab2:
    st.subheader("Raw Bank Statement Data")
    if not bank_df.empty:
      st.dataframe(bank_df, use_container_width=True)
    else:
      st.info("No bank statement data available.")

  with tab3:
    st.subheader("Raw General Ledger Data")
    if not ledger_df.empty:
      st.dataframe(ledger_df, use_container_width=True)
    else:
      st.info("No general ledger data available.")
