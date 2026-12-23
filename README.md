# AP Reconciliation & 3-Way Matching Suite

Local accounts payable reconciliation toolkit combining two complementary Streamlit workflows: **3-Way Matching** (Invoice vs. GRN discrepancy checking) and **Cash & Bank Statement Reconciliation** (matching bank transactions against general ledger records).

> **Demo / Synthetic Data Notice:** The sample Excel workbooks (`invoices.xlsx`, `grns.xlsx`) and CSV files (`bank_statement.csv`, `general_ledger.csv`) included in this repository contain synthetic demo records only. No real client, vendor, or bank data is included. Runtime output files and logs are created locally when you run the apps.

## Features

- **3-Way Matching (`3way_matching/`)**
  - `InvoiceAgent` and `GRNAgent` standardize column headers and unit formats from uploaded `.xlsx` files.
  - `MasterAgent` validates required columns and reconciles invoice records against goods receipt notes.
  - Two Streamlit entry points (`app.py` and `dashboard_app.py`) for quick uploads and default dataset previews.
- **Bank Reconciliation (`bank_reconciliation/`)**
  - Fuzzy/sequence matching engine (`src/matching_engine.py`) comparing bank statements to general ledger entries.
  - Optional AI-assisted matcher (`src/ai_matcher.py`) and database sync helper (`src/db_sync.py`).
  - Synthetic data generator (`generate_sample_data.py`) to recreate sample CSV inputs locally.
  - Streamlit dashboard (`src/app.py`) for running reconciliation and inspecting results.

## Architecture

```text
ap-reconciliation-3way-matching/
├── .gitignore
├── README.md
├── requirements.txt
├── 3way_matching/
│   ├── app.py
│   ├── dashboard_app.py
│   ├── grn_agent.py
│   ├── invoice_agent.py
│   ├── master_agent.py
│   └── data/
│       ├── grns.xlsx
│       └── invoices.xlsx
└── bank_reconciliation/
    ├── generate_sample_data.py
    ├── data/
    │   ├── bank_statement.csv
    │   └── general_ledger.csv
    └── src/
        ├── ai_matcher.py
        ├── app.py
        ├── db_sync.py
        └── matching_engine.py
```

## Tech Stack

- Python
- Streamlit
- Pandas
- OpenPyXL

## Quick Start

```bash
git clone https://github.com/dwivediishan457/ap-reconciliation-3way-matching.git
cd ap-reconciliation-3way-matching
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run either Streamlit workflow:

```bash
# 3-Way Matching
streamlit run 3way_matching/dashboard_app.py

# Bank Statement Reconciliation
streamlit run bank_reconciliation/src/app.py
```

This project is a local portfolio build intended for demonstration and workflow prototyping.
